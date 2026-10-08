import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  ShieldAlert, AlertTriangle, CheckCircle2, ArrowRight, User,
  Stethoscope, Clock, Filter, RefreshCw, Activity, ArrowUpRight,
  ChevronRight, Bed, AlertCircle
} from 'lucide-react';
import api from '../../api/client';

export default function PredictiveTriageBoard() {
  const [patients, setPatients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeFilter, setActiveFilter] = useState('ALL');

  const fetchTriageQueue = async () => {
    try {
      const res = await api.get('/monitoring/ward');
      setPatients(res.data);
    } catch (err) {
      console.error("Error fetching triage queue:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTriageQueue();
    const interval = setInterval(fetchTriageQueue, 4000);
    return () => clearInterval(interval);
  }, []);

  const filteredPatients = patients.filter(p => {
    if (activeFilter === 'CRITICAL') return p.acuity_tier === 'CRITICAL';
    if (activeFilter === 'HIGH') return p.acuity_tier === 'HIGH';
    if (activeFilter === 'STABLE') return p.acuity_tier === 'STABLE';
    return true;
  });

  const getAcuityColor = (tier) => {
    switch (tier) {
      case 'CRITICAL':
        return 'bg-red-50 text-red-800 border-red-200';
      case 'HIGH':
        return 'bg-orange-50 text-orange-800 border-orange-200';
      case 'MODERATE':
        return 'bg-amber-50 text-amber-800 border-amber-200';
      default:
        return 'bg-emerald-50 text-emerald-800 border-emerald-200';
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
              <ShieldAlert className="w-6 h-6 text-red-600" />
              Dynamic Clinical Acuity Triage & Patient Priority Queue
            </h1>
          </div>
          <p className="text-sm text-slate-600 mt-1">
            Automated priority ranking based on real-time NEWS2 scores, acute deterioration modeling, and physiological trajectories
          </p>
        </div>

        {/* Filters */}
        <div className="flex items-center gap-2">
          <div className="flex bg-white border border-slate-200 rounded-lg p-1 text-xs font-semibold shadow-sm">
            <button
              onClick={() => setActiveFilter('ALL')}
              className={`px-3 py-1.5 rounded transition ${activeFilter === 'ALL' ? 'bg-blue-600 text-white' : 'text-slate-600 hover:text-slate-900'}`}
            >
              All Caseload ({patients.length})
            </button>
            <button
              onClick={() => setActiveFilter('CRITICAL')}
              className={`px-3 py-1.5 rounded transition ${activeFilter === 'CRITICAL' ? 'bg-red-600 text-white' : 'text-red-700 hover:bg-red-50'}`}
            >
              🔴 Critical
            </button>
            <button
              onClick={() => setActiveFilter('HIGH')}
              className={`px-3 py-1.5 rounded transition ${activeFilter === 'HIGH' ? 'bg-orange-600 text-white' : 'text-orange-700 hover:bg-orange-50'}`}
            >
              🟠 High Acuity
            </button>
            <button
              onClick={() => setActiveFilter('STABLE')}
              className={`px-3 py-1.5 rounded transition ${activeFilter === 'STABLE' ? 'bg-emerald-600 text-white' : 'text-emerald-700 hover:bg-emerald-50'}`}
            >
              🟢 Stable
            </button>
          </div>
        </div>
      </div>

      {/* Priority Triage Cards List */}
      <div className="space-y-4">
        {loading ? (
          <div className="py-16 text-center text-slate-500 font-medium">
            Calculating real-time priority scores across active beds...
          </div>
        ) : filteredPatients.length === 0 ? (
          <div className="bg-white border border-slate-200 rounded-xl p-8 text-center text-sm text-slate-500">
            No patients match current filter selection.
          </div>
        ) : (
          filteredPatients.map((p, idx) => {
            const isCritical = p.acuity_tier === 'CRITICAL';
            const isHigh = p.acuity_tier === 'HIGH';

            return (
              <div
                key={p.patient_id}
                className={`bg-white rounded-xl border p-5 shadow-sm transition hover:shadow-md ${
                  isCritical ? 'border-l-8 border-l-red-600 border-red-200' :
                  isHigh ? 'border-l-8 border-l-orange-500 border-orange-200' :
                  'border-l-8 border-l-slate-300 border-slate-200'
                }`}
              >
                <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
                  {/* Left Column: Priority Rank & Patient Meta */}
                  <div className="flex items-start gap-4">
                    <div className="flex flex-col items-center justify-center w-12 h-12 rounded-xl bg-slate-100 border border-slate-200 text-slate-800 shrink-0 font-bold">
                      <span className="text-[10px] text-slate-500 uppercase">Rank</span>
                      <span className="text-lg leading-none">#{idx + 1}</span>
                    </div>

                    <div>
                      <div className="flex items-center gap-2.5 flex-wrap">
                        <h2 className="text-base font-bold text-slate-900">{p.name}</h2>
                        <span className="text-xs text-slate-500 font-medium">({p.age}y {p.gender})</span>
                        <span className="text-xs font-semibold px-2.5 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200">
                          {p.bed} • {p.ward}
                        </span>
                        <span className={`text-xs font-bold px-2.5 py-0.5 rounded border ${getAcuityColor(p.acuity_tier)}`}>
                          {p.acuity_tier} (NEWS2: {p.news2.score} PTS)
                        </span>
                      </div>

                      <p className="text-xs font-semibold text-slate-700 mt-1">
                        Primary Diagnosis: <span className="text-slate-900 font-bold">{p.admit_diagnosis}</span>
                      </p>

                      {/* Predictive Deterioration Warning */}
                      <div className="mt-2.5 flex items-center gap-3 text-xs">
                        <div className={`px-2.5 py-1 rounded-md font-semibold border flex items-center gap-1.5 ${
                          p.deterioration_risk_percent >= 70 ? 'bg-red-50 text-red-800 border-red-200' :
                          p.deterioration_risk_percent >= 40 ? 'bg-orange-50 text-orange-800 border-orange-200' :
                          'bg-slate-50 text-slate-700 border-slate-200'
                        }`}>
                          <AlertCircle className="w-3.5 h-3.5" />
                          <span>Predicted Acute Deterioration Risk: <strong>{p.deterioration_risk_percent}%</strong></span>
                        </div>

                        <span className="text-slate-500 font-medium">
                          Attending Physician: <strong className="text-slate-800">{p.assigned_doctor}</strong>
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Middle Column: Current Vitals Snapshot */}
                  <div className="grid grid-cols-5 gap-2 text-center bg-slate-50 p-2.5 rounded-lg border border-slate-100 text-xs font-medium shrink-0">
                    <div>
                      <span className="text-[10px] text-slate-500 block">HR</span>
                      <strong className="font-mono text-sm text-slate-900">{p.vitals.hr}</strong>
                      <span className="text-[9px] text-slate-400 block">bpm</span>
                    </div>
                    <div>
                      <span className="text-[10px] text-slate-500 block">SpO2</span>
                      <strong className="font-mono text-sm text-slate-900">{p.vitals.spo2}%</strong>
                      <span className="text-[9px] text-slate-400 block">{p.vitals.o2_sup ? 'O2' : 'RA'}</span>
                    </div>
                    <div>
                      <span className="text-[10px] text-slate-500 block">BP</span>
                      <strong className="font-mono text-sm text-slate-900">{p.vitals.sbp}/{p.vitals.dbp}</strong>
                      <span className="text-[9px] text-slate-400 block">mmHg</span>
                    </div>
                    <div>
                      <span className="text-[10px] text-slate-500 block">RR</span>
                      <strong className="font-mono text-sm text-slate-900">{p.vitals.rr}</strong>
                      <span className="text-[9px] text-slate-400 block">/min</span>
                    </div>
                    <div>
                      <span className="text-[10px] text-slate-500 block">TEMP</span>
                      <strong className="font-mono text-sm text-slate-900">{p.vitals.temp}°</strong>
                      <span className="text-[9px] text-slate-400 block">C</span>
                    </div>
                  </div>

                  {/* Right Column: Doctor Action Button */}
                  <div className="flex lg:flex-col items-center gap-2 shrink-0">
                    <Link
                      to={`/doctor/guide?patient=${p.patient_id}`}
                      className="w-full px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-lg shadow-sm transition flex items-center justify-center gap-1.5"
                    >
                      <Stethoscope className="w-4 h-4" />
                      Open Clinical Guide
                    </Link>
                    <Link
                      to={`/doctor/patients/${p.patient_id}`}
                      className="w-full px-4 py-2 bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 font-semibold text-xs rounded-lg transition flex items-center justify-center gap-1"
                    >
                      Full Chart →
                    </Link>
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
