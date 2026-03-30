import React, { useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';
import {
  LayoutDashboard, Plane, ClipboardCheck, Wrench,
  FileText, User, LogOut, Menu, X
} from 'lucide-react';

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const navItems = [
    { to: '/dashboard', icon: <LayoutDashboard size={18} />, label: 'Dashboard', roles: ['admin', 'manager'] },
    { to: '/aircraft', icon: <Plane size={18} />, label: 'Aircraft', roles: ['admin', 'manager', 'technician'] },
    { to: '/inspections', icon: <ClipboardCheck size={18} />, label: 'Inspections', roles: ['admin', 'manager', 'technician'] },
    { to: '/maintenance', icon: <Wrench size={18} />, label: 'Maintenance', roles: ['admin', 'manager', 'technician'] },
    { to: '/reports', icon: <FileText size={18} />, label: 'Reports', roles: ['admin', 'manager'] },
    { to: '/technician', icon: <User size={18} />, label: 'My Tasks', roles: ['technician'] },
  ];

  const filtered = navItems.filter(item => item.roles.includes(user?.role));

  return (
    <div className="app-layout">
      {/* Mobile toggle */}
      <button
        className="btn btn-primary"
        onClick={() => setSidebarOpen(!sidebarOpen)}
        style={{
          position: 'fixed', top: 12, left: 12, zIndex: 150,
          display: 'none', padding: 8,
        }}
        id="sidebar-toggle"
      >
        {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
      </button>

      {/* Sidebar */}
      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="sidebar-header">
          <h2>✈ ZIGMAR</h2>
          <span>Aircraft Inspection Platform</span>
        </div>
        <nav className="sidebar-nav">
          {filtered.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => isActive ? 'active' : ''}
              onClick={() => setSidebarOpen(false)}
            >
              {item.icon}
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div style={{ padding: '20px', borderTop: '1px solid rgba(255,255,255,0.1)', marginTop: 'auto' }}>
          <div style={{ fontSize: '0.85rem', marginBottom: 8 }}>
            <strong>{user?.full_name}</strong><br />
            <span style={{ color: 'rgba(255,255,255,0.5)' }}>{user?.role}</span>
          </div>
          <button className="btn btn-outline" style={{ color: 'white', borderColor: 'rgba(255,255,255,0.3)', width: '100%' }} onClick={handleLogout}>
            <LogOut size={16} /> Logout
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        <Outlet />
      </main>

      <style>{`
        @media (max-width: 768px) {
          #sidebar-toggle { display: flex !important; }
        }
      `}</style>
    </div>
  );
}
