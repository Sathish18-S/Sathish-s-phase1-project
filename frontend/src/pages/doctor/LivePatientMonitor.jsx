import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity, Heart, Wind, Thermometer, ShieldAlert, ArrowRight,
  Radio, Play, Pause, RefreshCw, Stethoscope, ChevronRight,
  AlertTriangle, CheckCircle2, Bed, Clock
} from 'lucide-react';
import api from '../../api/client';

export default function LivePatientMonitor() {
  const [beds, setBeds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [refreshInterval, setRefreshInterval] = useState(3000); // 3 seconds
  const [selectedBed, setSelectedBed] = useState(null);

  const fetchWardData = async () => {
    try {
      const res = await api.get('/monitoring/ward');
      setBeds(res.data);
      if (!selectedBed && res.data.length > 0) {
        setSelectedBed(res.data[0]);
      } else if (selectedBed) {
        const updated = res.data.find(b => b.patient_id === selectedBed.patient_id);
        if (updated) setSelectedBed(updated);
      }
    } catch (err) {
      console.error("Error fetching ward telemetry:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWardData();
  }, []);

  // Live telemetry ticker
  useEffect(() => {
    if (!autoRefresh) return;
    const timer = setInterval(() => {
      fetchWardData();
    }, refreshInterval);
    return () => clearInterval(timer);
  }, [autoRefresh, refreshInterval, selectedBed]);

  const getAcuityBadge = (tier) => {
    switch (tier) {
      case 'CRITICAL':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-bold bg-red-100 text-red-800 border border-red-200">
            <span className="w-2 h-2 rounded-full bg-red-600 animate-ping" />
            CRITICAL (TIER 1)
          </span>
        );
      case 'HIGH':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-bold bg-orange-100 text-orange-800 border border-orange-200">
            HIGH ACUITY (TIER 2)
          </span>
        );
      case 'MODERATE':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-semibold bg-amber-100 text-amber-800 border border-amber-200">
            MODERATE (TIER 3)
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium bg-emerald-100 text-emerald-800 border border-emerald-200">
            STABLE (TIER 4)
          </span>
        );
    }
  };

  const isAbnormalVital = (param, val) => {
    if (param === 'hr' && (val > 100 || val < 55)) return true;
    if (param === 'spo2' && val < 94) return true;
    if (param === 'sbp' && (val > 150 || val < 90)) return true;
    if (param === 'rr' && (val > 22 || val < 10)) return true;
    if (param === 'temp' && (val > 38.0 || val < 36.0)) return true;
    return false;
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Top Clinical Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
              <Activity className="w-6 h-6 text-blue-600" />
              Patient Telemetry & Bedside Monitoring Station
            </h1>
            <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-200">
              <Radio className="w-3 h-3 text-blue-600 animate-pulse" />
              LIVE TELEMETRY FEED
            </span>
          </div>
          <p className="text-sm text-slate-600 mt-1">
            Real-time physiological streaming with automated NEWS2 early warning scoring and deterioration triage
          </p>
        </div>

        {/* Telemetry Controls */}
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 bg-white border border-slate-200 rounded-lg p-1.5 shadow-sm text-xs font-medium text-slate-700">
            <span className="text-slate-500">Live Stream:</span>
            <button
              onClick={() => setAutoRefresh(!autoRefresh)}
              className={`px-2.5 py-1 rounded flex items-center gap-1 font-semibold ${
                autoRefresh ? 'bg-emerald-600 text-white' : 'bg-slate-200 text-slate-700'
              }`}
            >
              {autoRefresh ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3" />}
              {autoRefresh ? 'Active (Live)' : 'Paused'}
            </button>
            <select
              value={refreshInterval}
              onChange={(e) => setRefreshInterval(Number(e.target.value))}
              className="border-none bg-slate-50 text-slate-800 rounded px-2 py-0.5 font-mono text-xs focus:ring-0 cursor-pointer"
            >
              <option value={2000}>2s Ticker</option>
              <option value={3000}>3s Ticker</option>
              <option value={5000}>5s Ticker</option>
            </select>
          </div>

          <button
            onClick={fetchWardData}
            className="p-2 bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 rounded-lg shadow-sm"
            title="Force refresh"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Ward Telemetry Multi-Bed Wallboard */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {loading ? (
          <div className="col-span-3 py-16 text-center text-slate-500 font-medium">
            Connecting to hospital telemetry streams...
          </div>
        ) : (
          beds.map((bed) => {
            const v = bed.vitals;
            const isCritical = bed.acuity_tier === 'CRITICAL';
            const isHigh = bed.acuity_tier === 'HIGH';

            return (
              <div
                key={bed.patient_id}
                onClick={() => setSelectedBed(bed)}
                className={`bg-white rounded-xl border p-5 transition cursor-pointer shadow-sm ${
                  selectedBed?.patient_id === bed.patient_id
                    ? 'border-blue-500 ring-2 ring-blue-500/20 shadow-md'
                    : 'border-slate-200 hover:border-slate-300'
                } ${isCritical ? 'border-l-4 border-l-red-600' : isHigh ? 'border-l-4 border-l-orange-500' : 'border-l-4 border-l-slate-300'}`}
              >
                {/* Bed & Patient Header */}
                <div className="flex items-start justify-between gap-2 pb-3 border-b border-slate-100">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-bold text-sm text-slate-900">{bed.name}</span>
                      <span className="text-xs text-slate-500 font-medium">({bed.age}y {bed.gender})</span>
                    </div>
                    <span className="text-xs font-semibold text-blue-700 bg-blue-50 px-2 py-0.5 rounded mt-1 inline-block">
                      {bed.bed} • {bed.ward}
                    </span>
                  </div>
                  {getAcuityBadge(bed.acuity_tier)}
                </div>

                {/* Primary Diagnosis */}
                <p className="text-xs text-slate-600 mt-2 font-medium truncate" title={bed.admit_diagnosis}>
                  Dx: {bed.admit_diagnosis}
                </p>

                {/* Live Vitals Numerical Grid */}
                <div className="grid grid-cols-4 gap-2 mt-4 text-center">
                  {/* Heart Rate */}
                  <div className={`p-2 rounded-lg border ${isAbnormalVital('hr', v.hr) ? 'bg-red-50 border-red-200' : 'bg-slate-50 border-slate-100'}`}>
                    <span className="text-[10px] uppercase font-bold text-slate-500 flex items-center justify-center gap-0.5">
                      <Heart className="w-2.5 h-2.5 text-red-500" /> HR
                    </span>
                    <span className={`text-lg font-mono font-bold ${isAbnormalVital('hr', v.hr) ? 'text-red-700' : 'text-slate-900'}`}>
                      {v.hr}
                    </span>
                    <span className="text-[9px] text-slate-400 block">bpm</span>
                  </div>

                  {/* SpO2 */}
                  <div className={`p-2 rounded-lg border ${isAbnormalVital('spo2', v.spo2) ? 'bg-red-50 border-red-200' : 'bg-slate-50 border-slate-100'}`}>
                    <span className="text-[10px] uppercase font-bold text-slate-500 flex items-center justify-center gap-0.5">
                      <Wind className="w-2.5 h-2.5 text-blue-500" /> SpO2
                    </span>
                    <span className={`text-lg font-mono font-bold ${isAbnormalVital('spo2', v.spo2) ? 'text-red-700' : 'text-slate-900'}`}>
                      {v.spo2}%
                    </span>
                    <span className="text-[9px] text-slate-400 block">{v.o2_sup ? 'On O2' : 'Room Air'}</span>
                  </div>

                  {/* Blood Pressure */}
                  <div className={`p-2 rounded-lg border ${isAbnormalVital('sbp', v.sbp) ? 'bg-red-50 border-red-200' : 'bg-slate-50 border-slate-100'}`}>
                    <span className="text-[10px] uppercase font-bold text-slate-500 flex items-center justify-center gap-0.5">
                      BP
                    </span>
                    <span className={`text-sm font-mono font-bold leading-tight block mt-1 ${isAbnormalVital('sbp', v.sbp) ? 'text-red-700' : 'text-slate-900'}`}>
                      {v.sbp}/{v.dbp}
                    </span>
                    <span className="text-[9px] text-slate-400 block">mmHg</span>
                  </div>

                  {/* Respiration Rate */}
                  <div className={`p-2 rounded-lg border ${isAbnormalVital('rr', v.rr) ? 'bg-red-50 border-red-200' : 'bg-slate-50 border-slate-100'}`}>
                    <span className="text-[10px] uppercase font-bold text-slate-500 flex items-center justify-center gap-0.5">
                      RR
                    </span>
                    <span className={`text-lg font-mono font-bold ${isAbnormalVital('rr', v.rr) ? 'text-red-700' : 'text-slate-900'}`}>
                      {v.rr}
                    </span>
                    <span className="text-[9px] text-slate-400 block">/min</span>
                  </div>
                </div>

                {/* Score & Assigned Doctor Footer */}
                <div className="flex items-center justify-between pt-3 mt-3 border-t border-slate-100 text-xs">
                  <div className="flex items-center gap-1.5 font-semibold text-slate-700">
                    <span>NEWS2 Score:</span>
                    <span className={`font-mono px-2 py-0.5 rounded text-xs font-bold ${
                      bed.news2.score >= 7 ? 'bg-red-100 text-red-800' :
                      bed.news2.score >= 5 ? 'bg-orange-100 text-orange-800' :
                      'bg-slate-100 text-slate-700'
                    }`}>
                      {bed.news2.score} pts
                    </span>
                  </div>

                  <Link
                    to={`/doctor/guide?patient=${bed.patient_id}`}
                    className="text-blue-600 hover:text-blue-800 font-semibold flex items-center gap-1 hover:underline"
                    onClick={(e) => e.stopPropagation()}
                  >
                    Clinical Guide →
                  </Link>
                </div>
              </div>
            );
          })
        )}
      </div>

      {/* Selected Bed Detailed Telemetry Strip */}
      {selectedBed && (
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-200">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-slate-500 block">
                Detailed Bedside Monitor
              </span>
              <h2 className="text-lg font-bold text-slate-900">
                {selectedBed.name} — {selectedBed.bed} ({selectedBed.ward})
              </h2>
            </div>

            <div className="flex items-center gap-3">
              <span className="text-xs text-slate-500">
                Attending: <strong>{selectedBed.assigned_doctor}</strong>
              </span>
              <Link
                to={`/doctor/guide?patient=${selectedBed.patient_id}`}
                className="px-3.5 py-1.5 bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold rounded-lg shadow-sm transition flex items-center gap-1"
              >
                <Stethoscope className="w-3.5 h-3.5" />
                Open Step-by-Step Clinical Decision Guide
              </Link>
            </div>
          </div>

          {/* Alert Protocol Banner */}
          <div className={`p-4 rounded-lg border text-xs flex items-start gap-3 ${
            selectedBed.acuity_tier === 'CRITICAL' ? 'bg-red-50 border-red-200 text-red-800' :
            selectedBed.acuity_tier === 'HIGH' ? 'bg-orange-50 border-orange-200 text-orange-800' :
            'bg-slate-50 border-slate-200 text-slate-700'
          }`}>
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-red-600" />
            <div>
              <strong className="font-bold block uppercase tracking-wide">
                Protocol Action Trigger: {selectedBed.news2.acuity_tier} ACUITY
              </strong>
              <p className="mt-0.5 leading-relaxed font-medium">
                {selectedBed.news2.recommended_response}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
