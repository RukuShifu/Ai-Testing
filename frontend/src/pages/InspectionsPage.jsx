import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ClipboardCheck, Plus, Eye } from 'lucide-react';
import { inspectionAPI, aircraftAPI, authAPI } from '../api';
import { useAuth } from '../AuthContext';

export default function InspectionsPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [inspections, setInspections] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [aircraft, setAircraft] = useState([]);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({
    aircraft_id: '', technician_id: '', inspection_type: 'routine',
    scheduled_date: '', location: '', notes: '',
  });

  const canCreate = ['admin', 'manager'].includes(user?.role);

  const fetchData = () => {
    setLoading(true);
    Promise.all([
      inspectionAPI.list().then(r => setInspections(r.data)),
      aircraftAPI.list().then(r => setAircraft(r.data)).catch(() => {}),
      canCreate ? authAPI.listUsers().then(r => setUsers(r.data)).catch(() => {}) : Promise.resolve(),
    ]).finally(() => setLoading(false));
  };

  useEffect(() => { fetchData(); }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const data = {
        ...form,
        aircraft_id: parseInt(form.aircraft_id),
        technician_id: parseInt(form.technician_id),
        scheduled_date: new Date(form.scheduled_date).toISOString(),
      };
      await inspectionAPI.create(data);
      setShowModal(false);
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to create inspection');
    }
  };

  const statusBadge = (status) => {
    const map = {
      scheduled: 'badge-info', in_progress: 'badge-warning',
      completed: 'badge-success', cancelled: 'badge-secondary'
    };
    return <span className={`badge ${map[status] || 'badge-secondary'}`}>{status}</span>;
  };

  return (
    <>
      <div className="top-bar">
        <h1><ClipboardCheck size={24} style={{ marginRight: 8 }} />Inspections</h1>
        {canCreate && (
          <button className="btn btn-primary" onClick={() => setShowModal(true)}>
            <Plus size={16} /> New Inspection
          </button>
        )}
      </div>

      <div className="card">
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>ID</th><th>Aircraft</th><th>Type</th><th>Status</th>
                <th>Scheduled Date</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr><td colSpan={6} style={{ textAlign: 'center' }}>Loading...</td></tr>
              ) : inspections.length > 0 ? inspections.map((insp) => (
                <tr key={insp.id}>
                  <td>#{insp.id}</td>
                  <td>{aircraft.find(a => a.id === insp.aircraft_id)?.registration_number || `#${insp.aircraft_id}`}</td>
                  <td>{insp.inspection_type}</td>
                  <td>{statusBadge(insp.status)}</td>
                  <td>{new Date(insp.scheduled_date).toLocaleDateString()}</td>
                  <td>
                    <button className="btn btn-sm btn-outline" onClick={() => navigate(`/inspections/${insp.id}`)}>
                      <Eye size={14} /> View
                    </button>
                  </td>
                </tr>
              )) : (
                <tr><td colSpan={6} style={{ textAlign: 'center', color: '#999' }}>No inspections found</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Create New Inspection</h3>
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Aircraft *</label>
                <select className="form-control" required value={form.aircraft_id}
                  onChange={e => setForm({ ...form, aircraft_id: e.target.value })}>
                  <option value="">Select Aircraft</option>
                  {aircraft.map(ac => (
                    <option key={ac.id} value={ac.id}>{ac.registration_number} - {ac.aircraft_model}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Assigned Technician *</label>
                <select className="form-control" required value={form.technician_id}
                  onChange={e => setForm({ ...form, technician_id: e.target.value })}>
                  <option value="">Select Technician</option>
                  {users.filter(u => u.role === 'technician').map(u => (
                    <option key={u.id} value={u.id}>{u.full_name}</option>
                  ))}
                </select>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div className="form-group">
                  <label>Inspection Type *</label>
                  <select className="form-control" value={form.inspection_type}
                    onChange={e => setForm({ ...form, inspection_type: e.target.value })}>
                    <option value="routine">Routine</option>
                    <option value="pre_flight">Pre-Flight</option>
                    <option value="post_flight">Post-Flight</option>
                    <option value="annual">Annual</option>
                    <option value="special">Special</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>Scheduled Date *</label>
                  <input className="form-control" type="datetime-local" required value={form.scheduled_date}
                    onChange={e => setForm({ ...form, scheduled_date: e.target.value })} />
                </div>
              </div>
              <div className="form-group">
                <label>Location</label>
                <input className="form-control" value={form.location}
                  onChange={e => setForm({ ...form, location: e.target.value })} />
              </div>
              <div className="form-group">
                <label>Notes</label>
                <textarea className="form-control" value={form.notes}
                  onChange={e => setForm({ ...form, notes: e.target.value })} />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-outline" onClick={() => setShowModal(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary">Create Inspection</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
