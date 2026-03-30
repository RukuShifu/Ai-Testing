import React, { useEffect, useState, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Camera, Upload, Cpu, FileText, ArrowLeft, AlertTriangle } from 'lucide-react';
import { inspectionAPI, aiAPI, reportAPI } from '../api';
import { useAuth } from '../AuthContext';

export default function InspectionDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user } = useAuth();
  const fileInputRef = useRef(null);

  const [inspection, setInspection] = useState(null);
  const [photos, setPhotos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [detecting, setDetecting] = useState(null); // photo_id being detected
  const [generating, setGenerating] = useState(false);
  const [area, setArea] = useState('cabin');
  const [selectedPhoto, setSelectedPhoto] = useState(null);

  const canEdit = ['admin', 'manager'].includes(user?.role);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [inspRes, photoRes] = await Promise.all([
        inspectionAPI.get(id),
        inspectionAPI.listPhotos(id),
      ]);
      setInspection(inspRes.data);
      setPhotos(photoRes.data);
    } catch { }
    setLoading(false);
  };

  useEffect(() => { fetchData(); }, [id]);

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('area_inspected', area);
      await inspectionAPI.uploadPhoto(id, formData);
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const handleDetect = async (photoId) => {
    setDetecting(photoId);
    try {
      const res = await aiAPI.detect(photoId);
      alert(`Detection complete! Found ${res.data.detections.length} defect(s) in ${res.data.processing_time_ms}ms`);
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Detection failed. Is YOLOv8 model available?');
    } finally {
      setDetecting(null);
    }
  };

  const handleGenerateReport = async () => {
    setGenerating(true);
    try {
      const res = await reportAPI.generate(parseInt(id));
      alert('Report generated successfully!');
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Report generation failed. Is Ollama running?');
    } finally {
      setGenerating(false);
    }
  };

  const handleStatusUpdate = async (newStatus) => {
    try {
      await inspectionAPI.update(id, { status: newStatus });
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Update failed');
    }
  };

  const statusBadge = (status) => {
    const map = {
      scheduled: 'badge-info', in_progress: 'badge-warning',
      completed: 'badge-success', cancelled: 'badge-secondary'
    };
    return <span className={`badge ${map[status] || 'badge-secondary'}`}>{status}</span>;
  };

  const severityBadge = (sev) => {
    const map = { low: 'badge-info', medium: 'badge-warning', high: 'badge-danger', critical: 'badge-danger' };
    return <span className={`badge ${map[sev] || 'badge-secondary'}`}>{sev}</span>;
  };

  if (loading) return <div style={{ padding: 40, textAlign: 'center' }}>Loading...</div>;
  if (!inspection) return <div style={{ padding: 40 }}>Inspection not found</div>;

  return (
    <>
      <div className="top-bar">
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <button className="btn btn-outline btn-sm" onClick={() => navigate('/inspections')}>
            <ArrowLeft size={16} />
          </button>
          <h1>Inspection #{inspection.id}</h1>
          {statusBadge(inspection.status)}
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          {inspection.status === 'scheduled' && (
            <button className="btn btn-warning btn-sm" onClick={() => handleStatusUpdate('in_progress')}>
              Start Inspection
            </button>
          )}
          {inspection.status === 'in_progress' && (
            <button className="btn btn-success btn-sm" onClick={() => handleStatusUpdate('completed')}>
              Complete
            </button>
          )}
          {canEdit && (
            <button className="btn btn-primary btn-sm" onClick={handleGenerateReport} disabled={generating}>
              <FileText size={14} /> {generating ? 'Generating...' : 'Generate AI Report'}
            </button>
          )}
        </div>
      </div>

      {/* Inspection Info */}
      <div className="card">
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 16 }}>
          <div><strong>Type:</strong> {inspection.inspection_type}</div>
          <div><strong>Aircraft:</strong> #{inspection.aircraft_id}</div>
          <div><strong>Scheduled:</strong> {new Date(inspection.scheduled_date).toLocaleString()}</div>
          <div><strong>Location:</strong> {inspection.location || 'N/A'}</div>
          {inspection.notes && <div style={{ gridColumn: '1 / -1' }}><strong>Notes:</strong> {inspection.notes}</div>}
        </div>
      </div>

      {/* Photo Upload */}
      <div className="card">
        <div className="card-header">
          <h3><Camera size={18} /> Inspection Photos ({photos.length})</h3>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
            <select className="form-control" style={{ width: 'auto' }} value={area}
              onChange={e => setArea(e.target.value)}>
              <option value="cabin">Cabin</option>
              <option value="cockpit">Cockpit</option>
              <option value="exterior">Exterior</option>
              <option value="engine">Engine</option>
              <option value="lavatory">Lavatory</option>
              <option value="galley">Galley</option>
            </select>
            <input type="file" ref={fileInputRef} accept="image/*" capture="environment"
              onChange={handleUpload} style={{ display: 'none' }} />
            <button className="btn btn-primary btn-sm" onClick={() => fileInputRef.current?.click()} disabled={uploading}>
              <Upload size={14} /> {uploading ? 'Uploading...' : 'Upload Photo'}
            </button>
          </div>
        </div>

        {photos.length > 0 ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: 12 }}>
            {photos.map((photo) => (
              <div key={photo.id} style={{
                border: '1px solid #dee2e6', borderRadius: 8, overflow: 'hidden',
                background: '#f8f9fa'
              }}>
                <div style={{ height: 150, display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#eee' }}>
                  <Camera size={40} color="#ccc" />
                </div>
                <div style={{ padding: 10 }}>
                  <div style={{ fontSize: '0.8rem', color: '#666' }}>
                    {photo.area_inspected || 'Unknown area'} | {photo.file_name}
                  </div>
                  <div style={{ display: 'flex', gap: 6, marginTop: 8 }}>
                    {photo.ai_processed ? (
                      <span className="badge badge-success">AI Processed</span>
                    ) : (
                      <button className="btn btn-sm btn-warning" onClick={() => handleDetect(photo.id)}
                        disabled={detecting === photo.id}>
                        <Cpu size={12} /> {detecting === photo.id ? 'Detecting...' : 'Run AI'}
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="upload-zone" onClick={() => fileInputRef.current?.click()}>
            <Upload size={40} color="#ccc" />
            <p style={{ color: '#999', marginTop: 12 }}>Click or tap to upload inspection photos</p>
          </div>
        )}
      </div>

      {/* Defects */}
      {inspection.defects?.length > 0 && (
        <div className="card">
          <div className="card-header">
            <h3><AlertTriangle size={18} /> Detected Defects ({inspection.defects.length})</h3>
          </div>
          <div className="table-container">
            <table>
              <thead>
                <tr><th>Type</th><th>Confidence</th><th>Severity</th><th>Date</th></tr>
              </thead>
              <tbody>
                {inspection.defects.map((d) => (
                  <tr key={d.id}>
                    <td><strong>{d.defect_type}</strong></td>
                    <td>{(d.confidence * 100).toFixed(1)}%</td>
                    <td>{severityBadge(d.severity)}</td>
                    <td>{new Date(d.detected_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </>
  );
}
