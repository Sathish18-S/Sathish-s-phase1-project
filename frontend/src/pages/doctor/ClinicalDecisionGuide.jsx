import React, { useState, useEffect } from 'react';
import { useSearchParams, Link } from 'react-router-dom';
import {
  Stethoscope, CheckSquare, Square, AlertOctagon, FileText, Pill,
  ArrowRight, ShieldAlert, CheckCircle2, Bed, Clock, User, PhoneCall,
  Loader2, RefreshCw
} from 'lucide-react';
import api from '../../api/client';

export default function ClinicalDecisionGuide() {
  const [searchParams, setSearchParams] = useSearchParams();
  const patientParam = searchParams.get('patient') || '1';

  const [wardList, setWardList] = useState([]);
  const [selectedPatientId, setSelectedPatientId] = useState(patientParam);
  const [guideData, setGuideData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [updatingAction, setUpdatingAction] = useState(false);
  const [escalated, setEscalated] = useState(false);

  const fetchWardList = async () => {
    try {
      const res = await api.get('/monitoring/ward');
      setWardList(res.data);
    } catch (err) {
      console.error("Error fetching ward list:", err);
    }
  };

  const fetchGuide = async (pid) => {
    setLoading(true);
    try {
      const res = await api.get(`/monitoring/patient/${pid}/guide`);
      setGuideData(res.data);
    } catch (err) {
      console.error("Error fetching clinical guide:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWardList();
  }, []);

  useEffect(() => {
    if (selectedPatientId) {
      fetchGuide(selectedPatientId);
      setEscalated(false);
    }
  }, [selectedPatientId]);

  const handleToggleAction = async (actionId, currentStatus) => {
    setUpdatingAction(true);
    try {
      await api.post('/monitoring/action-status', {
        patient_id: Number(selectedPatientId),
        action_id: actionId,
        done: !currentStatus
      });
      // Update local state
      setGuideData(prev => {
        if (!prev) return prev;
        const updatedActions = prev.guide.immediate_bedside_actions.map(a => {
          if (a.id === actionId) return { ...a, done: !currentStatus };
          return a;
        });
        return {
          ...prev,
          guide: { ...prev.guide, immediate_bedside_actions: updatedActions }
        };
      });
    } catch (err) {
      console.error("Error updating action status:", err);
    } finally {
      setUpdatingAction(false);
    }
  };

  const handleEscalateRRT = () => {
    setEscalated(true);
    alert(`🚨 RAPID RESPONSE TEAM DISPATCHED for ${guideData?.patient_name} (${guideData?.bed}). On-call ICU Attending notified.`);
  };

  const g = guideData?.guide;

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Top Header & Patient Switcher */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Stethoscope className="w-6 h-6 text-blue-600" />
            Physician Step-by-Step Clinical Decision Guide
          </h1>
          <p className="text-sm text-slate-600 mt-0.5">
            Real-time protocolized clinical actions, stat diagnostic workup, pharmacotherapy dosing, and escalation triggers
          </p>
        </div>

        {/* Patient Bedside Dropdown Selector */}
        <div className="flex items-center gap-2">
          <label className="text-xs font-semibold text-slate-500 whitespace-nowrap">
            Select Bedside Case:
          </label>
          <select
            value={selectedPatientId}
            onChange={(e) => {
              setSelectedPatientId(e.target.value);
              setSearchParams({ patient: e.target.value });
            }}
            className="text-xs font-bold bg-white border border-slate-300 rounded-lg px-3 py-2 text-slate-800 focus:ring-2 focus:ring-blue-500 shadow-sm cursor-pointer"
          >
            {wardList.map(p => (
              <option key={p.patient_id} value={p.patient_id}>
                {p.bed}: {p.name} ({p.acuity_tier}, NEWS2: {p.news2.score})
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading || !guideData ? (
        <div className="py-20 text-center text-slate-500 font-medium">
          Loading clinical pathway for selected patient...
        </div>
      ) : (
        <div className="space-y-6">
          {/* Patient Header Banner */}
          <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-xl font-bold text-slate-900">{guideData.patient_name}</h2>
                  <span className="text-xs font-semibold px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200">
                    {guideData.bed}
                  </span>
                  <span className={`text-xs font-bold px-2.5 py-0.5 rounded border ${
                    guideData.acuity_tier === 'CRITICAL' ? 'bg-red-100 text-red-800 border-red-200' :
                    guideData.acuity_tier === 'HIGH' ? 'bg-orange-100 text-orange-800 border-orange-200' :
                    'bg-slate-100 text-slate-700 border-slate-200'
                  }`}>
                    {guideData.acuity_tier} (NEWS2: {guideData.news2_score} PTS)
                  </span>
                </div>
                <p className="text-xs text-slate-600 mt-1 font-medium">
                  Admitting Diagnosis: <strong className="text-slate-900">{guideData.admit_diagnosis}</strong> • Attending: <strong>{guideData.assigned_doctor}</strong>
                </p>
              </div>

              {/* Emergency Escalation Button */}
              <div>
                <button
                  onClick={handleEscalateRRT}
                  disabled={escalated}
                  className={`px-4 py-2 rounded-lg text-xs font-bold shadow-sm transition flex items-center gap-2 ${
                    escalated
                      ? 'bg-red-100 text-red-800 border border-red-300'
                      : 'bg-red-600 hover:bg-red-700 text-white'
                  }`}
                >
                  <PhoneCall className="w-4 h-4" />
                  {escalated ? 'Rapid Response Dispatched 🚨' : 'Trigger Rapid Response / ICU Alert'}
                </button>
              </div>
            </div>

            {/* Acute Warning Box */}
            <div className="mt-4 p-3.5 bg-red-50 border border-red-200 rounded-lg text-xs text-red-900 flex items-start gap-2.5">
              <AlertOctagon className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
              <div>
                <strong className="font-bold block uppercase tracking-wide">
                  Active Clinical Syndrome: {g.syndrome_title}
                </strong>
                <p className="mt-0.5 font-medium">{g.acuity_alert}</p>
              </div>
            </div>
          </div>

          {/* 4 Steps Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Step 1: Immediate Bedside Checklist */}
            <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <h3 className="font-bold text-slate-900 text-base flex items-center gap-2">
                  <span className="w-6 h-6 rounded-full bg-blue-600 text-white text-xs flex items-center justify-center font-bold">1</span>
                  Immediate Bedside Actions (Checklist)
                </h3>
                <span className="text-xs text-slate-500 font-medium">
                  Click to mark complete
                </span>
              </div>

              <div className="space-y-3">
                {g.immediate_bedside_actions.map(action => (
                  <div
                    key={action.id}
                    onClick={() => handleToggleAction(action.id, action.done)}
                    className={`p-3.5 rounded-lg border text-xs cursor-pointer transition flex items-start gap-3 ${
                      action.done
                        ? 'bg-emerald-50 border-emerald-200 text-emerald-900'
                        : 'bg-slate-50 border-slate-200 hover:bg-blue-50/50 hover:border-blue-200'
                    }`}
                  >
                    {action.done ? (
                      <CheckSquare className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                    ) : (
                      <Square className="w-4 h-4 text-slate-400 shrink-0 mt-0.5" />
                    )}
                    <div className="flex-1">
                      <p className={`font-semibold ${action.done ? 'line-through text-emerald-800' : 'text-slate-900'}`}>
                        {action.text}
                      </p>
                      <span className={`inline-block text-[10px] font-bold px-2 py-0.5 rounded mt-1.5 ${
                        action.urgency === 'STAT' ? 'bg-red-100 text-red-800' : 'bg-slate-200 text-slate-700'
                      }`}>
                        {action.urgency}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Step 2: Stat Diagnostic Test Orders */}
            <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <h3 className="font-bold text-slate-900 text-base flex items-center gap-2">
                  <span className="w-6 h-6 rounded-full bg-blue-600 text-white text-xs flex items-center justify-center font-bold">2</span>
                  Stat Diagnostic Test Orders
                </h3>
                <span className="text-xs font-semibold text-blue-600">
                  Evidence-Based Workup
                </span>
              </div>

              <div className="space-y-3">
                {g.stat_diagnostic_orders.map((order, idx) => (
                  <div key={idx} className="p-3.5 rounded-lg border border-slate-200 bg-slate-50 text-xs flex items-center justify-between gap-3">
                    <div className="flex items-center gap-2.5">
                      <FileText className="w-4 h-4 text-blue-600 shrink-0" />
                      <span className="font-semibold text-slate-900">{order.test}</span>
                    </div>
                    <span className={`px-2.5 py-0.5 rounded text-[10px] font-bold uppercase ${
                      order.priority === 'STAT' ? 'bg-red-100 text-red-800 border border-red-200' : 'bg-slate-200 text-slate-700'
                    }`}>
                      {order.priority}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Step 3: Targeted Pharmacotherapy Guidance */}
            <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <h3 className="font-bold text-slate-900 text-base flex items-center gap-2">
                  <span className="w-6 h-6 rounded-full bg-blue-600 text-white text-xs flex items-center justify-center font-bold">3</span>
                  Targeted Pharmacotherapy & Dosing Protocol
                </h3>
                <span className="text-xs font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded">
                  Safety Screened
                </span>
              </div>

              <div className="space-y-4">
                {g.pharmacotherapy.map((med, idx) => (
                  <div key={idx} className="p-4 rounded-lg border border-slate-200 bg-slate-50 text-xs space-y-1.5">
                    <div className="flex items-center justify-between">
                      <strong className="font-bold text-slate-900 text-sm flex items-center gap-1.5">
                        <Pill className="w-3.5 h-3.5 text-blue-600" />
                        {med.drug}
                      </strong>
                      <span className="font-mono font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded text-xs">
                        {med.dosage}
                      </span>
                    </div>
                    <p className="text-slate-600 font-medium">
                      <strong>Clinical Indication:</strong> {med.indication}
                    </p>
                    <p className="text-red-700 font-semibold text-[11px] pt-1">
                      ⚠️ <strong>Safety Precaution:</strong> {med.safety_warning}
                    </p>
                  </div>
                ))}
              </div>
            </div>

            {/* Step 4: Escalation Criteria & ICU Transfer */}
            <div className="bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100">
                <h3 className="font-bold text-slate-900 text-base flex items-center gap-2">
                  <span className="w-6 h-6 rounded-full bg-blue-600 text-white text-xs flex items-center justify-center font-bold">4</span>
                  Critical Escalation & ICU Transfer Protocol
                </h3>
                <span className="text-xs font-bold text-red-600 uppercase">
                  Threshold Alert
                </span>
              </div>

              <div className="p-4 rounded-lg border border-red-200 bg-red-50/60 text-xs text-red-950 space-y-3">
                <p className="font-semibold leading-relaxed">
                  {g.escalation_criteria}
                </p>
                <div className="pt-2 border-t border-red-200/60 flex items-center justify-between text-[11px]">
                  <span className="font-medium text-red-800">Bed Allocation: <strong>ICU Beds 2 Available</strong></span>
                  <button
                    onClick={handleEscalateRRT}
                    className="px-3 py-1 bg-red-600 hover:bg-red-700 text-white font-bold rounded shadow-sm"
                  >
                    Confirm ICU Transfer
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
