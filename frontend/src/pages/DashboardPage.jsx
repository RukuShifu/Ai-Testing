import React, { useEffect, useState } from 'react';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend
} from 'recharts';
import { Plane, ClipboardCheck, Wrench, AlertTriangle, Users, CheckCircle } from 'lucide-react';
import { dashboardAPI } from '../api';

const COLORS = ['#1e3a5f', '#e8a838', '#dc3545', '#28a745', '#17a2b8'];

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [defectStats, setDefectStats] = useState([]);
  const [recentInspections, setRecentInspections] = useState([]);
  const [backlog, setBacklog] = useState([]);
  const [productivity, setProductivity] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      dashboardAPI.stats().then(r => setStats(r.data)).catch(() => {}),
      dashboardAPI.defectStats().then(r => setDefectStats(r.data)).catch(() => {}),
      dashboardAPI.recentInspections().then(r => setRecentInspections(r.data)).catch(() => {}),
      dashboardAPI.maintenanceBacklog().then(r => setBacklog(r.data)).catch(() => {}),
      dashboardAPI.technicianProductivity().then(r => setProductivity(r.data)).catch(() => {}),
    ]).finally(() => setLoading(false));
  }, []);

  if (loading) return <div style={{ padding: 40, textAlign: 'center' }}>Loading dashboard...</div>;

  const statCards = stats ? [
    { label: 'Total Aircraft', value: stats.total_aircraft, icon: <Plane size={24} />, color: 'blue' },
    { label: 'Active Inspections', value: stats.active_inspections, icon: <ClipboardCheck size={24} />, color: 'accent' },
    { label: 'Pending Maintenance', value: stats.pending_maintenance, icon: <Wrench size={24} />, color: 'yellow' },
    { label: 'Defects This Month', value: stats.total_defects_this_month, icon: <AlertTriangle size={24} />, color: 'red' },
    { label: 'Technicians', value: stats.total_technicians, icon: <Users size={24} />, color: 'info' },
    { label: 'Completed This Month', value: stats.completed_inspections_this_month, icon: <CheckCircle size={24} />, color: 'green' },
  ] : [];

  const statusBadge = (status) => {
    const map = {
      scheduled: 'badge-info', in_progress: 'badge-warning',
      completed: 'badge-success', cancelled: 'badge-secondary',
      pending: 'badge-warning',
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
        <h1>Management Dashboard</h1>
        <span style={{ color: '#999', fontSize: '0.85rem' }}>
          {new Date().toLocaleDateString('en-MY', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
        </span>
      </div>

      {/* Stat Cards */}
      <div className="stats-grid">
        {statCards.map((s, i) => (
          <div className="stat-card" key={i}>
            <div className={`stat-icon ${s.color}`}>{s.icon}</div>
            <div className="stat-info">
              <h4>{s.value}</h4>
              <p>{s.label}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="charts-grid">
        {/* Defect Distribution */}
        <div className="card">
          <div className="card-header"><h3>Defect Distribution</h3></div>
          {defectStats.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie data={defectStats} dataKey="count" nameKey="defect_type" cx="50%" cy="50%" outerRadius={100} label>
                  {defectStats.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          ) : <p style={{ color: '#999', textAlign: 'center', padding: 40 }}>No defect data yet</p>}
        </div>

        {/* Technician Productivity */}
        <div className="card">
          <div className="card-header"><h3>Technician Productivity</h3></div>
          {productivity.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={productivity}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="completed_this_month" fill="#1e3a5f" name="Completed" />
                <Bar dataKey="active_assignments" fill="#e8a838" name="Active" />
              </BarChart>
            </ResponsiveContainer>
          ) : <p style={{ color: '#999', textAlign: 'center', padding: 40 }}>No productivity data yet</p>}
        </div>
      </div>

      {/* Tables */}
      <div className="charts-grid">
        {/* Recent Inspections */}
        <div className="card">
          <div className="card-header"><h3>Recent Inspections</h3></div>
          <div className="table-container">
            <table>
              <thead>
                <tr><th>ID</th><th>Aircraft</th><th>Type</th><th>Status</th><th>Date</th></tr>
              </thead>
              <tbody>
                {recentInspections.length > 0 ? recentInspections.map((insp) => (
                  <tr key={insp.id}>
                    <td>#{insp.id}</td>
                    <td>Aircraft #{insp.aircraft_id}</td>
                    <td>{insp.inspection_type}</td>
                    <td>{statusBadge(insp.status)}</td>
                    <td>{insp.scheduled_date ? new Date(insp.scheduled_date).toLocaleDateString() : '-'}</td>
                  </tr>
                )) : <tr><td colSpan={5} style={{ textAlign: 'center', color: '#999' }}>No inspections yet</td></tr>}
              </tbody>
            </table>
          </div>
        </div>

        {/* Maintenance Backlog */}
        <div className="card">
          <div className="card-header"><h3>Maintenance Backlog</h3></div>
          <div className="table-container">
            <table>
              <thead>
                <tr><th>Title</th><th>Aircraft</th><th>Priority</th><th>Status</th></tr>
              </thead>
              <tbody>
                {backlog.length > 0 ? backlog.map((job) => (
                  <tr key={job.id}>
                    <td>{job.title}</td>
                    <td>#{job.aircraft_id}</td>
                    <td>{priorityBadge(job.priority)}</td>
                    <td>{statusBadge(job.status)}</td>
                  </tr>
                )) : <tr><td colSpan={4} style={{ textAlign: 'center', color: '#999' }}>No pending jobs</td></tr>}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </>
  );
}
