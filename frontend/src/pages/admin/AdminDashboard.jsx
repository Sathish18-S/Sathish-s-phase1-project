import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  LayoutDashboard, Users, Activity, FileText, GitMerge,
  ShieldCheck, AlertTriangle, CheckCircle2, History, Database,
  ArrowRight
} from 'lucide-react';
import api from '../../api/client';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function AdminDashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const res = await api.get('/admin/analytics');
        setAnalytics(res.data);
      } catch (err) {
        console.error("Analytics fetch error:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchAnalytics();
  }, []);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <LayoutDashboard className="w-6 h-6 text-blue-600" />
            Hospital EHR System Analytics
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            System health indicators, operational metrics, clinical synthesis counts, and diagnostic throughput
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Link
            to="/admin/models"
            className="px-4 py-2 rounded-lg text-xs font-semibold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition"
          >
            Diagnostic Models & Metrics
          </Link>
          <Link
            to="/admin/audit"
            className="px-4 py-2 rounded-lg text-xs font-semibold bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 shadow-xs transition"
          >
            Security Audit Logs
          </Link>
        </div>
      </div>

      <DisclaimerBadge variant="compact" />

      {/* Operational Metrics Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Registered Accounts</span>
            <div className="w-8 h-8 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
              <Users className="w-4 h-4" />
            </div>
          </div>
          <div className="text-3xl font-extrabold text-slate-900 mt-2">
            {analytics?.counts?.total_users ?? 6}
          </div>
          <div className="text-xs text-slate-500 mt-1">
            {analytics?.counts?.patients ?? 3} Patients • {analytics?.counts?.doctors ?? 2} Clinicians
          </div>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Medical Reports Processed</span>
            <div className="w-8 h-8 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <FileText className="w-4 h-4" />
            </div>
          </div>
          <div className="text-3xl font-extrabold text-slate-900 mt-2">
            {analytics?.counts?.medical_reports_processed ?? 2}
          </div>
          <div className="text-xs text-slate-500 mt-1">
            OCR lab report extraction pipelines active
          </div>
        </div>

        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-xs">
          <div className="flex items-center justify-between text-slate-500">
            <span className="text-xs font-semibold uppercase tracking-wider">Clinical Syntheses</span>
            <div className="w-8 h-8 rounded-lg bg-purple-50 text-purple-600 flex items-center justify-center">
              <GitMerge className="w-4 h-4" />
            </div>
          </div>
          <div className="text-3xl font-extrabold text-slate-900 mt-2">
            {analytics?.counts?.clinical_orchestrations_completed ?? 1}
          </div>
          <div className="text-xs text-slate-500 mt-1">
            Multimodal decision support briefs generated
          </div>
        </div>
      </div>

      {/* Risk Distribution & Model Activity Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Risk Distribution */}
        <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-blue-600" />
              Patient Cohort Acuity Stratification
            </h3>
            <span className="text-xs text-slate-500">Current Caseload</span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
            <div className="p-3 rounded-lg bg-red-50 border border-red-200">
              <span className="text-2xl font-bold font-mono text-red-700">
                {analytics?.risk_stratification_distribution?.CRITICAL ?? 1}
              </span>
              <span className="text-[10px] font-bold text-red-600 block mt-1 uppercase">CRITICAL TIER</span>
            </div>
            <div className="p-3 rounded-lg bg-orange-50 border border-orange-200">
              <span className="text-2xl font-bold font-mono text-orange-700">
                {analytics?.risk_stratification_distribution?.HIGH ?? 0}
              </span>
              <span className="text-[10px] font-bold text-orange-600 block mt-1 uppercase">HIGH ACUITY</span>
            </div>
            <div className="p-3 rounded-lg bg-amber-50 border border-amber-200">
              <span className="text-2xl font-bold font-mono text-amber-700">
                {analytics?.risk_stratification_distribution?.MODERATE ?? 0}
              </span>
              <span className="text-[10px] font-bold text-amber-600 block mt-1 uppercase">MODERATE</span>
            </div>
            <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200">
              <span className="text-2xl font-bold font-mono text-emerald-700">
                {analytics?.risk_stratification_distribution?.LOW ?? 0}
              </span>
              <span className="text-[10px] font-bold text-emerald-600 block mt-1 uppercase">STABLE TIER</span>
            </div>
          </div>
        </div>

        {/* Diagnostic Inferences Breakdown */}
        <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider flex items-center gap-2">
              <Activity className="w-4 h-4 text-blue-600" />
              Diagnostic Model Inferences Run
            </h3>
            <span className="text-xs text-slate-500">Model Registry</span>
          </div>

          <div className="space-y-2">
            {analytics?.model_inferences_breakdown &&
              Object.entries(analytics.model_inferences_breakdown).map(([k, v]) => (
                <div key={k} className="p-3 rounded-lg bg-slate-50 border border-slate-200 flex justify-between items-center text-xs">
                  <span className="text-slate-800 font-semibold">{k}</span>
                  <span className="font-mono font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded border border-blue-100">{v} Inferences</span>
                </div>
              ))}
          </div>
        </div>
      </div>
    </div>
  );
}
