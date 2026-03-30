import React, { useEffect, useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { User, ClipboardCheck, Camera, Upload, Cpu } from 'lucide-react';
import { inspectionAPI, aiAPI } from '../api';
import { useAuth } from '../AuthContext';

/**
 * Technician mobile-first view (PWA optimized).
 * Features: view assigned inspections, upload photos, trigger AI detection.
 */
export default function TechnicianView() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const fileInputRef = useRef(null);

  const [inspections, setInspections] = useState([]);
  const [selectedInspection, setSelectedInspection] = useState(null);
  const [photos, setPhotos] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [detecting, setDetecting] = useState(null);
  const [area, setArea] = useState('cabin');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    inspectionAPI.list()
      .then(r => setInspections(r.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const selectInspection = async (insp) => {
    setSelectedInspection(insp);
    try {
      const [detailRes, photoRes] = await Promise.all([
        inspectionAPI.get(insp.id),
        inspectionAPI.listPhotos(insp.id),
      ]);
      setSelectedInspection(detailRes.data);
      setPhotos(photoRes.data);
    } catch { }
  };

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file || !selectedInspection) return;
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('area_inspected', area);
      await inspectionAPI.uploadPhoto(selectedInspection.id, formData);
      const photoRes = await inspectionAPI.listPhotos(selectedInspection.id);
      setPhotos(photoRes.data);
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
      alert(`Found ${res.data.detections.length} defect(s)`);
      const photoRes = await inspectionAPI.listPhotos(selectedInspection.id);
      setPhotos(photoRes.data);
    } catch (err) {
      alert(err.response?.data?.detail || 'Detection failed');
    } finally {
      setDetecting(null);
    }
  };

  const handleStatusUpdate = async (newStatus) => {
    try {
      await inspectionAPI.update(selectedInspection.id, { status: newStatus });
      const res = await inspectionAPI.get(selectedInspection.id);
      setSelectedInspection(res.data);
      // Refresh list
      const listRes = await inspectionAPI.list();
      setInspections(listRes.data);
    } catch (err) {
      alert(err.response?.data?.detail || 'Update failed');
    }
  };

  const statusColor = (status) => {
    const map = { scheduled: '#17a2b8', in_progress: '#ffc107', completed: '#28a745' };
    return map[status] || '#6c757d';
  };

  if (loading) return <div style={{ padding: 20, textAlign: 'center' }}>Loading...</div>;

  // ── Inspection Detail View ──
  if (selectedInspection) {
    return (
      <div style={{ maxWidth: 600, margin: '0 auto' }}>
        <button className="btn btn-outline btn-sm" onClick={() => setSelectedInspection(null)}
          style={{ marginBottom: 16 }}>
          ← Back to My Tasks
        </button>

        <div className="card">
          <h3 style={{ marginBottom: 12 }}>
            Inspection #{selectedInspection.id}
            <span className="badge" style={{
              background: statusColor(selectedInspection.status) + '22',
              color: statusColor(selectedInspection.status),
              marginLeft: 8,
            }}>{selectedInspection.status}</span>
          </h3>
          <div style={{ fontSize: '0.9rem', color: '#666', lineHeight: 2 }}>
            <div><strong>Type:</strong> {selectedInspection.inspection_type}</div>
            <div><strong>Aircraft:</strong> #{selectedInspection.aircraft_id}</div>
            <div><strong>Date:</strong> {new Date(selectedInspection.scheduled_date).toLocaleString()}</div>
            {selectedInspection.location && <div><strong>Location:</strong> {selectedInspection.location}</div>}
          </div>

          <div style={{ display: 'flex', gap: 8, marginTop: 16 }}>
            {selectedInspection.status === 'scheduled' && (
              <button className="btn btn-warning" onClick={() => handleStatusUpdate('in_progress')} style={{ flex: 1 }}>
                Start Inspection
              </button>
            )}
            {selectedInspection.status === 'in_progress' && (
              <button className="btn btn-success" onClick={() => handleStatusUpdate('completed')} style={{ flex: 1 }}>
                Mark Complete
              </button>
            )}
          </div>
        </div>

        {/* Camera / Upload */}
        <div className="card">
          <h3 style={{ marginBottom: 12 }}><Camera size={18} /> Photos ({photos.length})</h3>

          <div style={{ display: 'flex', gap: 8, marginBottom: 12 }}>
            <select className="form-control" value={area} onChange={e => setArea(e.target.value)}>
              <option value="cabin">Cabin</option>
              <option value="cockpit">Cockpit</option>
              <option value="exterior">Exterior</option>
              <option value="engine">Engine</option>
              <option value="lavatory">Lavatory</option>
              <option value="galley">Galley</option>
            </select>
          </div>

          <input type="file" ref={fileInputRef} accept="image/*" capture="environment"
            onChange={handleUpload} style={{ display: 'none' }} />

          <button className="btn btn-primary" onClick={() => fileInputRef.current?.click()}
            disabled={uploading} style={{ width: '100%', padding: 14, fontSize: '1rem' }}>
            <Camera size={20} /> {uploading ? 'Uploading...' : 'Take Photo / Upload'}
          </button>

          {photos.length > 0 && (
            <div style={{ marginTop: 16 }}>
              {photos.map((photo) => (
                <div key={photo.id} style={{
                  display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                  padding: 10, borderBottom: '1px solid #eee'
                }}>
                  <div>
                    <div style={{ fontWeight: 500, fontSize: '0.9rem' }}>{photo.file_name}</div>
                    <div style={{ fontSize: '0.75rem', color: '#999' }}>{photo.area_inspected}</div>
                  </div>
                  {photo.ai_processed ? (
                    <span className="badge badge-success">Processed</span>
                  ) : (
                    <button className="btn btn-sm btn-warning" onClick={() => handleDetect(photo.id)}
                      disabled={detecting === photo.id}>
                      <Cpu size={12} /> {detecting === photo.id ? '...' : 'Scan'}
                    </button>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Defects found */}
        {selectedInspection.defects?.length > 0 && (
          <div className="card">
            <h3 style={{ marginBottom: 12, color: '#dc3545' }}>
              ⚠ {selectedInspection.defects.length} Defect(s) Found
            </h3>
            {selectedInspection.defects.map((d) => (
              <div key={d.id} style={{
                padding: 10, borderBottom: '1px solid #eee',
                display: 'flex', justifyContent: 'space-between'
              }}>
                <div>
                  <strong>{d.defect_type}</strong>
                  <div style={{ fontSize: '0.8rem', color: '#666' }}>
                    Confidence: {(d.confidence * 100).toFixed(1)}%
                  </div>
                </div>
                <span className={`badge ${d.severity === 'critical' || d.severity === 'high' ? 'badge-danger' : 'badge-warning'}`}>
                  {d.severity}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  }

  // ── Task List View ──
  return (
    <div style={{ maxWidth: 600, margin: '0 auto' }}>
      <div className="top-bar">
        <h1><User size={24} style={{ marginRight: 8 }} />My Tasks</h1>
      </div>

      <div style={{ marginBottom: 16, fontSize: '0.9rem', color: '#666' }}>
        Welcome, <strong>{user?.full_name}</strong>. You have {inspections.length} assigned inspection(s).
      </div>

      {inspections.length > 0 ? inspections.map((insp) => (
        <div key={insp.id} className="card" style={{ cursor: 'pointer' }}
          onClick={() => selectInspection(insp)}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <h4 style={{ marginBottom: 4 }}>
                <ClipboardCheck size={16} style={{ marginRight: 6 }} />
                {insp.inspection_type.replace('_', ' ')} Inspection
              </h4>
              <div style={{ fontSize: '0.85rem', color: '#666' }}>
                Aircraft #{insp.aircraft_id} | {new Date(insp.scheduled_date).toLocaleDateString()}
              </div>
            </div>
            <span className="badge" style={{
              background: statusColor(insp.status) + '22',
              color: statusColor(insp.status),
            }}>{insp.status}</span>
          </div>
        </div>
      )) : (
        <div className="card" style={{ textAlign: 'center', color: '#999' }}>
          No inspections assigned to you.
        </div>
      )}
    </div>
  );
}
