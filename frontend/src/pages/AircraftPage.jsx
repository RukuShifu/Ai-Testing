import React, { useEffect, useState } from 'react';
import { Plane, Plus } from 'lucide-react';
import { aircraftAPI } from '../api';
import { useAuth } from '../AuthContext';

export default function AircraftPage() {
  const { user } = useAuth();
  const [aircraft, setAircraft] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({
    registration_number: '', aircraft_model: '', manufacturer: '',
    year_manufactured: '', owner: '', operator: '', serial_number: '',
    total_flight_hours: 0, notes: '',
  });

  const canEdit = ['admin', 'manager'].includes(user?.role);

  const fetchAircraft = () => {
    setLoading(true);
    aircraftAPI.list().then(r => setAircraft(r.data)).catch(console.error).finally(() => setLoading(false));
  };

  useEffect(() => { fetchAircraft(); }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const data = { ...form };
      if (data.year_manufactured) data.year_manufactured = parseInt(data.year_manufactured);
      else delete data.year_manufactured;
      data.total_flight_hours = parseFloat(data.total_flight_hours) || 0;
      await aircraftAPI.create(data);
      setShowModal(false);
      setForm({ registration_number: '', aircraft_model: '', manufacturer: '',
        year_manufactured: '', owner: '', operator: '', serial_number: '',
        total_flight_hours: 0, notes: '' });
      fetchAircraft();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to create aircraft');
    }
  };

  const statusBadge = (status) => {
    const map = { active: 'badge-success', grounded: 'badge-danger', in_maintenance: 'badge-warning' };
    return <span className={`badge ${map[status] || 'badge-secondary'}`}>{status}</span>;
  };

  return (
    <>
      <div className="top-bar">
        <h1><Plane size={24} style={{ marginRight: 8 }} />Aircraft Management</h1>
        {canEdit && (
          <button className="btn btn-primary" onClick={() => setShowModal(true)}>
            <Plus size={16} /> Add Aircraft
          </button>
        )}
      </div>

      <div className="card">
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Registration</th><th>Model</th><th>Manufacturer</th>
                <th>Owner</th><th>Flight Hours</th><th>Status</th>
                <th>Last Inspection</th>
              </tr>
            </thead>
            <tbody>
              {loading ? (
                <tr><td colSpan={7} style={{ textAlign: 'center' }}>Loading...</td></tr>
              ) : aircraft.length > 0 ? aircraft.map((ac) => (
                <tr key={ac.id}>
                  <td><strong>{ac.registration_number}</strong></td>
                  <td>{ac.aircraft_model}</td>
                  <td>{ac.manufacturer}</td>
                  <td>{ac.owner}</td>
                  <td>{ac.total_flight_hours?.toLocaleString() || 0}</td>
                  <td>{statusBadge(ac.status)}</td>
                  <td>{ac.last_inspection_date ? new Date(ac.last_inspection_date).toLocaleDateString() : 'Never'}</td>
                </tr>
              )) : (
                <tr><td colSpan={7} style={{ textAlign: 'center', color: '#999' }}>No aircraft registered</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Add Aircraft Modal */}
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Add New Aircraft</h3>
            <form onSubmit={handleSubmit}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                <div className="form-group">
                  <label>Registration Number *</label>
                  <input className="form-control" required value={form.registration_number}
                    onChange={e => setForm({ ...form, registration_number: e.target.value })} />
                </div>
                <div className="form-group">
                  <label>Aircraft Model *</label>
                  <input className="form-control" required value={form.aircraft_model}
                    onChange={e => setForm({ ...form, aircraft_model: e.target.value })} />
                </div>
                <div className="form-group">
                  <label>Manufacturer *</label>
                  <input className="form-control" required value={form.manufacturer}
                    onChange={e => setForm({ ...form, manufacturer: e.target.value })} />
                </div>
                <div className="form-group">
                  <label>Year Manufactured</label>
                  <input className="form-control" type="number" value={form.year_manufactured}
                    onChange={e => setForm({ ...form, year_manufactured: e.target.value })} />
                </div>
                <div className="form-group">
                  <label>Owner *</label>
                  <input className="form-control" required value={form.owner}
                    onChange={e => setForm({ ...form, owner: e.target.value })} />
                </div>
                <div className="form-group">
                  <label>Operator</label>
                  <input className="form-control" value={form.operator}
                    onChange={e => setForm({ ...form, operator: e.target.value })} />
                </div>
                <div className="form-group">
                  <label>Serial Number</label>
                  <input className="form-control" value={form.serial_number}
                    onChange={e => setForm({ ...form, serial_number: e.target.value })} />
                </div>
                <div className="form-group">
                  <label>Total Flight Hours</label>
                  <input className="form-control" type="number" step="0.1" value={form.total_flight_hours}
                    onChange={e => setForm({ ...form, total_flight_hours: e.target.value })} />
                </div>
              </div>
              <div className="form-group">
                <label>Notes</label>
                <textarea className="form-control" value={form.notes}
                  onChange={e => setForm({ ...form, notes: e.target.value })} />
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-outline" onClick={() => setShowModal(false)}>Cancel</button>
                <button type="submit" className="btn btn-primary">Add Aircraft</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
