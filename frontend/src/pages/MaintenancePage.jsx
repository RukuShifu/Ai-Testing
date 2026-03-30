import React, { useEffect, useState } from 'react';
import { Wrench, Plus } from 'lucide-react';
import { maintenanceAPI, aircraftAPI, authAPI } from '../api';
import { useAuth } from '../AuthContext';

export default function MaintenancePage() {
  const { user } = useAuth();
  const [jobs, setJobs] = useState([]);
  const [aircraft, setAircraft] = useState([]);
  const [users, setUsers] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({
    aircraft_id: '', title: '', description: '', priority: 'medium',
    technician_id: '', estimated_hours: '', estimated_cost: '', scheduled_date: '',
  });

  const canCreate = ['admin', 'manager'].includes(user?.role);

  const fetchData = () => {
    setLoading(true);
    Promise.all([
      maintenanceAPI.list().then(r => setJobs(r.data)),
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
        technician_id: form.technician_id ? parseInt(form.technician_id) : undefined,
        estimated_hours: form.estimated_hours ? parseFloat(form.estimated_hours) : undefined,
        estimated_cost: form.estimated_cost ? parseFloat(form.estimated_cost) : undefined,
        scheduled_date: form.scheduled_date ? new Date(form.scheduled_date).toISOString() : undefined,
      };
      await maintenanceAPI.create(data);
      setShowModal(false);
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to create maintenance job');
    }
  };

  const handleStatusUpdate = async (jobId, newStatus) => {
    try {
      await maintenanceAPI.update(jobId, { status: newStatus });
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Update failed');
    }
  };

  const statusBadge = (status) => {
    const map = {
      pending: 'badge-secondary', scheduled: 'badge-info',
      in_progress: 'badge-warning', completed: 'badge-success', cancelled: 'badge-secondary'
    };
    return <span className={`badge ${map[status] || 'badge-secondary'}`}>{status}</span>;
  };

  const priorityBadge = (priority) => {
    const map = { low: 'badge-info', medium: 'badge-warning', high: 'badge-danger', critical: 'badge-danger' };
    return <span className={`badge ${map[priority] || 'badge-secondary'}`}>{priority}</span>;
  };

  return (
    <>
      <div className="top-bar">
        <h1><Wrench size={24} style={{ marginRight: 8 }} />Maintenance Management</h1>
        {canCreate && (
          <button className="btn btn-primary" onClick={() => setShowModal(true)}>
            <Plus size={16} /> New Job
          </button>
        )}
      </div>

      <div className="card">
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>ID</th><th>Title</th><th>Aircraft</th><th>Priority</th>
                <th>Status</th><th>Est. Cost (MYR)</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr><td colSpan={7} style={{ textAlign: 'center' }}>Loading...</td></tr>
              ) : jobs.length > 0 ? jobs.map((job) => (
                <tr key={job.id}>
                  <td>#{job.id}</td>
                  <td>{job.title}</td>
                  <td>{aircraft.find(a => a.id === job.aircraft_id)?.registration_number || `#${job.aircraft_id}`}</td>
                  <td>{priorityBadge(job.priority)}</td>
                  <td>{statusBadge(job.status)}</td>
                  <td>{job.estimated_cost ? `RM ${job.estimated_cost.toLocaleString()}` : '-'}</td>
                  <td>
                    {job.status === 'pending' && (
                      <button className="btn btn-sm btn-warning" onClick={() => handleStatusUpdate(job.id, 'in_progress')}>
                        Start
                      </button>
                    )}
                    {job.status === 'in_progress' && (
                      <button className="btn btn-sm btn-success" onClick={() => handleStatusUpdate(job.id, 'completed')}>
                        Complete
                      </button>
                    )}
                  </td>
                </tr>
              )) : (
                <tr><td colSpan={7} style={{ textAlign: 'center', color: '#999' }}>No maintenance jobs</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Create Maintenance Job</h3>
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label>Aircraft *</label>
                <select className="form-control" required value={form.aircraft_id}
                  onChange={e => setForm({ ...form, aircraft_id: e.target.value })}>
                  <option value="">Select Aircraft</option>
                  {aircraft.map(ac => (
                    <option key={ac.id} value={ac.id}>{ac.registration_number}</option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Title *</label>
                <input className="form-control" required value={form.title}
                  onChange={e => setForm({ ...form, title: e.target.value })} />
              </div>
              <div className="form-group">
                <label>Description</label>
                <textarea className="form-control" value={form.description}
                  onChange={e => setForm({ ...form, description: e.target.value })} />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div className="form-group">
                  <label>Priority</label>
                  <select className="form-control" value={form.priority}
                    onChange={e => setForm({ ...form, priority: e.target.value })}>
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                    <option value="critical">Critical</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>Assign Technician</label>
                  <select className="form-control" value={form.technician_id}
                    onChange={e => setForm({ ...form, technician_id: e.target.value })}>
                    <option value="">Unassigned</option>
                    {users.filter(u => u.role === 'technician').map(u => (
                      <option key={u.id} value={u.id}>{u.full_name}</option>
                    ))}
                  </select>
                </div>
                <div className="form-group">
                  <label>Estimated Hours</label>
                  <input className="form-control" type="number" step="0.5" value={form.estimated_hours}
                    onChange={e => setForm({ ...form, estimated_hours: e.target.value })} />
                </div>
                <div className="form-group">
                  <label>Estimated Cost (MYR)</label>
                  <input className="form-control" type="number" step="0.01" value={form.estimated_cost}
                    onChange={e => setForm({ ...form, estimated_cost: e.target.value })} />
                </div>
              </div>
              <div className="form-group">
                <label>Scheduled Date</label>
                <input className="form-control" type="datetime-local" value={form.scheduled_date}
                  onChange={e => setForm({ ...form, scheduled_date: e.target.value })} />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-outline" onClick={() => setShowModal(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary">Create Job</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
