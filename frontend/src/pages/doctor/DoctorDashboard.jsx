import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Users, ClipboardCheck, Calendar, Activity, ArrowRight,
  Stethoscope, AlertTriangle, CheckCircle2, ShieldAlert, RefreshCw
} from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function DoctorDashboard() {
  const { user } = useAuth();
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchDashboard = async () => {
    setLoading(true);
    try {
      const res = await api.get('/doctors/dashboard');
      setDashboardData(res.data);
    } catch (err) {
      console.error("Error loading doctor dashboard:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboard();
  }, []);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2.5">
            <Stethoscope className="w-6 h-6 text-blue-600" />
            Physician Clinical Workstation
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            {user?.full_name} • {dashboardData?.specialization || 'Attending Physician'} — Active Ward & Clinic Caseload
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Link
            to="/doctor/review-queue"
            className="px-4 py-2 rounded-lg text-xs font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center gap-1.5"
          >
            <ClipboardCheck className="w-4 h-4" />
            Review Queue ({dashboardData?.pending_ai_reviews ?? 1})
          </Link>
          <Link
            to="/doctor/patients"
            className="px-4 py-2 rounded-lg text-xs font-semibold bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 shadow-xs transition flex items-center gap-1.5"
          >
            <Users className="w-4 h-4" />
            Patient Directory
          </Link>
        </div>
      </div>

      <DisclaimerBadge />

      {/* Metrics Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Active Caseload</span>
            <Users className="w-4 h-4 text-blue-600" />
          </div>
          <div className="text-2xl font-extrabold text-slate-900 mt-2">
            {dashboardData?.total_patients ?? 3}
          </div>
          <Link to="/doctor/patients" className="text-xs text-blue-600 hover:underline mt-1 block font-medium">
            Open patient charts →
          </Link>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Pending Reviews</span>
            <ClipboardCheck className="w-4 h-4 text-rose-600" />
          </div>
          <div className="text-2xl font-extrabold text-rose-600 mt-2">
            {dashboardData?.pending_ai_reviews ?? 1}
          </div>
          <Link to="/doctor/review-queue" className="text-xs text-rose-600 hover:underline mt-1 block font-semibold">
            Action required →
          </Link>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Approved Briefs</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="text-2xl font-extrabold text-emerald-700 mt-2">
            {dashboardData?.approved_reviews ?? 0}
          </div>
          <span className="text-xs text-slate-500 mt-1 block font-medium">
            Validated by physician
          </span>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Scheduled Today</span>
            <Calendar className="w-4 h-4 text-purple-600" />
          </div>
          <div className="text-2xl font-extrabold text-slate-900 mt-2">
            {dashboardData?.scheduled_appointments_today ?? 2}
          </div>
          <Link to="/doctor/appointments" className="text-xs text-purple-600 hover:underline mt-1 block font-medium">
            Consultation schedule →
          </Link>
        </div>
      </div>

      {/* Priority Review Queue Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-xs overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <div>
            <h2 className="text-sm font-bold text-slate-900 flex items-center gap-2">
              <ShieldAlert className="w-4 h-4 text-amber-600" />
              Priority Clinical Review Queue
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Cases awaiting physician assessment, clinical verification, and sign-off
            </p>
          </div>
          <Link to="/doctor/review-queue" className="text-xs font-semibold text-blue-600 hover:underline">
            View All ({dashboardData?.pending_ai_reviews ?? 1})
          </Link>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left border-collapse">
            <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider text-[11px] font-semibold border-b border-slate-200">
              <tr>
                <th className="px-5 py-3.5">Patient Name</th>
                <th className="px-5 py-3.5">Acuity Stratification</th>
                <th className="px-5 py-3.5">Generated Timestamp</th>
                <th className="px-5 py-3.5">Review Status</th>
                <th className="px-5 py-3.5 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-800">
              {dashboardData?.priority_review_queue?.map((item) => (
                <tr key={item.orchestration_id} className="hover:bg-slate-50/80 transition">
                  <td className="px-5 py-3.5 font-bold text-slate-900">{item.patient_name}</td>
                  <td className="px-5 py-3.5">
                    <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-red-50 text-red-700 border border-red-200">
                      {item.risk_level}
                    </span>
                  </td>
                  <td className="px-5 py-3.5 text-slate-500 font-mono text-[11px]">{item.created_at}</td>
                  <td className="px-5 py-3.5">
                    <span className="px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-blue-50 text-blue-700 border border-blue-200">
                      {item.status}
                    </span>
                  </td>
                  <td className="px-5 py-3.5 text-right">
                    <Link
                      to="/doctor/review-queue"
                      className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-blue-50 text-blue-700 hover:bg-blue-100 border border-blue-200 transition inline-flex items-center gap-1"
                    >
                      Review Brief <ArrowRight className="w-3 h-3" />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
