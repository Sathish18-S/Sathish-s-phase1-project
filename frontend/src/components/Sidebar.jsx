import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, LineChart, UploadCloud, FileText, Activity,
  ScanEye, GitMerge, Pill, BookOpen, MessageSquare, Calendar,
  User, Users, ClipboardCheck, Database, History, BarChart3,
  ShieldCheck, FilePlus2, Radio, ShieldAlert, Stethoscope, Bed
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function Sidebar() {
  const { user } = useAuth();
  if (!user) return null;

  const getLinks = () => {
    switch (user.role) {
      case 'ADMIN':
        return [
          { name: 'System Analytics', path: '/admin/dashboard', icon: LayoutDashboard },
          { name: 'Staff & Accounts', path: '/admin/users', icon: Users },
          { name: 'Diagnostic Models', path: '/admin/models', icon: Activity },
          { name: 'Clinical Datasets', path: '/admin/datasets', icon: Database },
          { name: 'Clinical Audit Trail', path: '/admin/audit', icon: History },
        ];
      case 'DOCTOR':
        return [
          // Primary Clinical Monitoring & Decision Hub
          { name: 'Physician Workstation', path: '/doctor/dashboard', icon: LayoutDashboard, highlight: true },
          { name: 'Bedside Telemetry', path: '/doctor/monitor', icon: Radio, highlight: true },
          { name: 'Acuity Triage Queue', path: '/doctor/triage', icon: ShieldAlert, highlight: true },
          { name: 'Clinical Decision Guide', path: '/doctor/guide', icon: Stethoscope, highlight: true },
          { name: 'Staff & Bed Roster', path: '/doctor/resources', icon: Users, highlight: true },

          // Patient Cohort & Clinical Records
          { name: 'Patient Directory', path: '/doctor/patients', icon: Users },
          { name: 'Physician Review Desk', path: '/doctor/review-queue', icon: ClipboardCheck },
          { name: 'Clinical Orchestration', path: '/doctor/orchestration', icon: GitMerge },
          { name: 'Chest Imaging & Grad-CAM', path: '/doctor/xray', icon: ScanEye },
          { name: 'Diagnostic Risk Models', path: '/doctor/prediction', icon: Activity },
          { name: 'Lab Reports & OCR', path: '/doctor/reports', icon: FileText },
          { name: 'Medication Safety', path: '/doctor/interactions', icon: Pill },
          { name: 'Consultations', path: '/doctor/appointments', icon: Calendar },
        ];
      default: // PATIENT
        return [
          { name: 'Patient Dashboard', path: '/patient/dashboard', icon: LayoutDashboard },
          { name: 'Biometric Trends', path: '/patient/trends', icon: LineChart },
          { name: 'Upload Medical Report', path: '/patient/upload', icon: UploadCloud },
          { name: 'Laboratory Records', path: '/patient/reports', icon: FileText },
          { name: 'Clinical Synthesis', path: '/patient/orchestration', icon: GitMerge },
          { name: 'Chest Imaging Results', path: '/patient/xray', icon: ScanEye },
          { name: 'Disease Risk Assessment', path: '/patient/prediction', icon: Activity },
          { name: 'Treatment Pathways', path: '/patient/treatment', icon: BookOpen },
          { name: 'Medication Safety', path: '/patient/interactions', icon: Pill },
          { name: 'Health & Symptom AI', path: '/patient/assistant', icon: MessageSquare },
          { name: 'My Appointments', path: '/patient/appointments', icon: Calendar },
          { name: 'Medical Profile', path: '/patient/profile', icon: User },
        ];
    }
  };

  const links = getLinks();

  return (
    <>
      {/* Mobile Compact Navigation Bar */}
      <div className="lg:hidden fixed bottom-0 left-0 right-0 z-40 bg-white border-t border-slate-200 px-2 py-1.5 flex items-center gap-1.5 overflow-x-auto shadow-lg">
        {links.map((link) => {
          const Icon = link.icon;
          return (
            <NavLink
              key={link.path}
              to={link.path}
              className={({ isActive }) =>
                `flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-[11px] font-semibold shrink-0 transition ${
                  isActive
                    ? 'bg-blue-50 text-blue-700 border border-blue-200 font-bold'
                    : 'text-slate-600 hover:bg-slate-50'
                }`
              }
            >
              <Icon className="w-3.5 h-3.5 shrink-0" />
              <span>{link.name}</span>
            </NavLink>
          );
        })}
      </div>

      <aside className="w-64 shrink-0 hidden lg:block border-r border-slate-200 bg-white p-3.5 min-h-[calc(100vh-4rem)] shadow-xs">
      <div className="space-y-1">
        {user.role === 'DOCTOR' && (
          <div className="px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Clinical Care Management
          </div>
        )}
        {user.role === 'ADMIN' && (
          <div className="px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-slate-400">
            System Administration
          </div>
        )}
        {user.role === 'PATIENT' && (
          <div className="px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider text-slate-400">
            Health Portal
          </div>
        )}

        {links.map((link) => {
          const Icon = link.icon;
          return (
            <NavLink
              key={link.path}
              to={link.path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-xs font-semibold transition ${
                  isActive
                    ? 'bg-blue-50 text-blue-700 border border-blue-200 shadow-2xs font-bold'
                    : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span className="truncate">{link.name}</span>
            </NavLink>
          );
        })}
      </div>
    </aside>
    </>
  );
}
