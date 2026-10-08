import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity, FileText, Pill, Calendar, UploadCloud, LineChart,
  ScanEye, MessageSquare, ArrowRight, Clock, AlertTriangle, CheckCircle2
} from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';
import OrchestrationCard from '../../components/OrchestrationCard';

export default function PatientDashboard() {
  const { user } = useAuth();
  const [summary, setSummary] = useState(null);
  const [latestOrchestration, setLatestOrchestration] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const resSum = await api.get('/patients/summary');
        setSummary(resSum.data);

        // Fetch latest orchestration
        const patientId = user?.patient_profile_id;
        if (patientId) {
          try {
            const resOrch = await api.get(`/orchestration/patient/${patientId}/latest`);
            setLatestOrchestration(resOrch.data);
          } catch (e) {
            console.error("Error loading orchestration:", e);
          }
        }
      } catch (err) {
        console.error("Error loading patient dashboard:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [user]);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">
            Welcome back, {user?.full_name}
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Patient Portal • Personal Health Records, Lab Results & Clinical Guidance
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Link
            to="/patient/upload"
            className="px-4 py-2 rounded-lg text-xs font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center gap-1.5"
          >
            <UploadCloud className="w-4 h-4" />
            Upload Lab Report
          </Link>
          <Link
            to="/patient/assistant"
            className="px-4 py-2 rounded-lg text-xs font-semibold bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 shadow-xs transition flex items-center gap-1.5"
          >
            <MessageSquare className="w-4 h-4 text-blue-600" />
            Health Assistant
          </Link>
        </div>
      </div>

      <DisclaimerBadge />

      {/* Metrics Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Uploaded Reports</span>
            <FileText className="w-4 h-4 text-blue-600" />
          </div>
          <div className="text-2xl font-extrabold text-slate-900 mt-2">
            {summary?.total_reports ?? 1}
          </div>
          <Link to="/patient/reports" className="text-xs text-blue-600 hover:underline mt-1 block font-medium">
            View extracted labs →
          </Link>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Risk Assessments</span>
            <Activity className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="text-2xl font-extrabold text-slate-900 mt-2">
            {summary?.total_predictions ?? 0}
          </div>
          <Link to="/patient/prediction" className="text-xs text-emerald-600 hover:underline mt-1 block font-medium">
            Run health assessment →
          </Link>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Active Medications</span>
            <Pill className="w-4 h-4 text-amber-600" />
          </div>
          <div className="text-2xl font-extrabold text-slate-900 mt-2">
            {summary?.active_medications_count ?? 3}
          </div>
          <Link to="/patient/interactions" className="text-xs text-amber-700 hover:underline mt-1 block font-medium">
            Check drug interactions →
          </Link>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Next Consultation</span>
            <Calendar className="w-4 h-4 text-purple-600" />
          </div>
          <div className="text-sm font-bold text-slate-900 mt-2 truncate">
            {summary?.upcoming_appointments?.[0]?.doctor_name || 'No upcoming appointments'}
          </div>
          <Link to="/patient/appointments" className="text-xs text-purple-600 hover:underline mt-1 block font-medium">
            View appointment details →
          </Link>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left 8 Cols: Latest Orchestration Brief */}
        <div className="lg:col-span-8 space-y-6">
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
                <Activity className="w-4 h-4 text-blue-600" />
                Latest Clinical Synthesis Brief
              </h2>
              <Link to="/patient/orchestration" className="text-xs font-semibold text-blue-600 hover:underline">
                Full Details
              </Link>
            </div>

            {latestOrchestration ? (
              <OrchestrationCard orchestration={latestOrchestration} isDoctorView={false} />
            ) : (
              <div className="p-8 text-center text-xs text-slate-500 bg-white rounded-xl border border-slate-200 shadow-xs">
                Loading clinical synthesis brief...
              </div>
            )}
          </div>
        </div>

        {/* Right 4 Cols: Quick Actions & Medications */}
        <div className="lg:col-span-4 space-y-6">
          {/* Quick Actions */}
          <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-xs space-y-3">
            <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
              Health Record Tools
            </h3>
            <div className="grid grid-cols-1 gap-2">
              <Link
                to="/patient/trends"
                className="p-3 rounded-lg bg-slate-50 border border-slate-200 hover:bg-slate-100/70 hover:border-slate-300 transition flex items-center justify-between text-xs"
              >
                <div className="flex items-center gap-2.5">
                  <LineChart className="w-4 h-4 text-blue-600" />
                  <span className="font-semibold text-slate-900">Biometric & Lab Trends</span>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-400" />
              </Link>

              <Link
                to="/patient/xray"
                className="p-3 rounded-lg bg-slate-50 border border-slate-200 hover:bg-slate-100/70 hover:border-slate-300 transition flex items-center justify-between text-xs"
              >
                <div className="flex items-center gap-2.5">
                  <ScanEye className="w-4 h-4 text-teal-600" />
                  <span className="font-semibold text-slate-900">Chest Radiograph AI Screening</span>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-400" />
              </Link>

              <Link
                to="/patient/interactions"
                className="p-3 rounded-lg bg-slate-50 border border-slate-200 hover:bg-slate-100/70 hover:border-slate-300 transition flex items-center justify-between text-xs"
              >
                <div className="flex items-center gap-2.5">
                  <Pill className="w-4 h-4 text-amber-600" />
                  <span className="font-semibold text-slate-900">Medication Safety Checker</span>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-400" />
              </Link>

              <Link
                to="/patient/treatment"
                className="p-3 rounded-lg bg-slate-50 border border-slate-200 hover:bg-slate-100/70 hover:border-slate-300 transition flex items-center justify-between text-xs"
              >
                <div className="flex items-center gap-2.5">
                  <Activity className="w-4 h-4 text-purple-600" />
                  <span className="font-semibold text-slate-900">Guideline Treatment Pathways</span>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-400" />
              </Link>
            </div>
          </div>

          {/* Active Medications List */}
          <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-xs space-y-3">
            <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-1.5">
              <Pill className="w-3.5 h-3.5 text-amber-600" />
              Current Prescriptions
            </h3>
            <div className="space-y-2">
              {summary?.active_medications?.map((m, idx) => (
                <div key={idx} className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 text-xs flex justify-between items-center">
                  <div>
                    <span className="font-bold text-slate-900 block">{m.name}</span>
                    <span className="text-[11px] text-slate-500 font-medium">{m.dosage} • {m.freq}</span>
                  </div>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                    Active
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
