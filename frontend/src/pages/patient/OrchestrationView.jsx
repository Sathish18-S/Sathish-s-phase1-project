import React, { useState, useEffect } from 'react';
import { GitMerge, RefreshCw, Loader2, AlertCircle, History, Clock, User } from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';
import OrchestrationCard from '../../components/OrchestrationCard';

export default function OrchestrationView() {
  const { user } = useAuth();
  const isClinician = user?.role === 'DOCTOR' || user?.role === 'ADMIN';
  const [patients, setPatients] = useState([]);
  const [selectedPatientId, setSelectedPatientId] = useState(user?.patient_profile_id || '');
  const [orchestration, setOrchestration] = useState(null);
  const [historyList, setHistoryList] = useState([]);
  const [symptomsInput, setSymptomsInput] = useState('');
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    if (!isClinician && user?.patient_profile_id) {
      setSelectedPatientId(user.patient_profile_id);
    }
  }, [user, isClinician]);

  useEffect(() => {
    const loadPatients = async () => {
      if (isClinician) {
        try {
          const res = await api.get('/doctors/patients');
          setPatients(res.data || []);
          if (res.data?.length > 0 && !selectedPatientId) {
            setSelectedPatientId(res.data[0].patient_id);
          }
        } catch (err) {
          console.error("Failed to fetch patients:", err);
          setLoading(false);
        }
      }
    };
    loadPatients();
  }, [isClinician]);

  const fetchLatestOrch = async (patientId) => {
    setLoading(true);
    try {
      if (!patientId) {
        setLoading(false);
        return;
      }

      // Fetch history list
      try {
        const resList = await api.get('/orchestration/', { params: { patient_id: patientId } });
        setHistoryList(resList.data || []);
      } catch (err) {
        console.warn("Could not fetch orchestration history:", err);
      }

      // Fetch latest brief
      try {
        const res = await api.get(`/orchestration/patient/${patientId}/latest`);
        setOrchestration(res.data);
      } catch (err) {
        setOrchestration(null);
        console.warn("Could not fetch latest orchestration:", err);
      }
    } catch (err) {
      console.error("Error fetching orchestration:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedPatientId) {
      fetchLatestOrch(selectedPatientId);
    } else if (!isClinician && user) {
      setLoading(false);
    }
  }, [selectedPatientId, isClinician, user]);

  const handleSelectBrief = async (briefId) => {
    setLoading(true);
    try {
      const res = await api.get(`/orchestration/${briefId}`);
      setOrchestration(res.data);
    } catch (err) {
      console.error("Error loading selected brief:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleRunOrchestration = async () => {
    const patientId = selectedPatientId || user?.patient_profile_id;
    if (!patientId) {
      alert("Patient profile not found. Please select a patient first.");
      return;
    }

    setRunning(true);
    try {
      const res = await api.post('/orchestration/run', {
        patient_id: parseInt(patientId),
        notes: symptomsInput || "Patient clinical orchestration review."
      });
      const resDetail = await api.get(`/orchestration/${res.data.orchestration_id}`);
      setOrchestration(resDetail.data);
      setSymptomsInput('');
      const resList = await api.get('/orchestration/', { params: { patient_id: patientId } });
      setHistoryList(resList.data || []);
    } catch (err) {
      console.error("Orchestration error:", err);
      alert(err.response?.data?.detail || "Failed to trigger clinical synthesis.");
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <GitMerge className="w-6 h-6 text-blue-600" />
            Clinical Synthesis & Diagnostic Overview
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Multimodal clinical brief unifying symptoms, lab results, imaging interpretations, and pharmacotherapy safety
          </p>
        </div>

        <button
          onClick={handleRunOrchestration}
          disabled={running}
          className="px-4 py-2 rounded-lg text-xs font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center gap-1.5"
        >
          {running ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
          Generate Updated Brief
        </button>
      </div>

      <DisclaimerBadge variant="compact" />

      {isClinician && (
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-700">
            <User className="w-4 h-4 text-blue-600" />
            <span>Patient Case Selection:</span>
          </div>
          <select
            value={selectedPatientId}
            onChange={(e) => setSelectedPatientId(e.target.value)}
            className="text-xs font-semibold px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500 min-w-[260px]"
          >
            {patients.map((p) => (
              <option key={p.patient_id} value={p.patient_id}>
                {p.full_name} (ID #{p.patient_id} • {p.current_risk_tier})
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Trigger Option with Symptoms */}
      <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-xs space-y-3">
        <label className="block text-xs font-semibold text-slate-700">
          Enter Active Symptoms or Concerns for Clinical Synthesis (Optional):
        </label>
        <div className="flex gap-3">
          <input
            type="text"
            value={symptomsInput}
            onChange={(e) => setSymptomsInput(e.target.value)}
            placeholder="e.g. Mild shortness of breath on exertion, increased ankle swelling"
            className="w-full text-xs px-3.5 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          />
          <button
            onClick={handleRunOrchestration}
            disabled={running}
            className="shrink-0 px-4 py-2 rounded-lg text-xs font-semibold bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 shadow-xs transition flex items-center gap-1.5"
          >
            {running ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <RefreshCw className="w-3.5 h-3.5" />}
            Update
          </button>
        </div>
      </div>

      {/* Brief History Bar */}
      {historyList.length > 1 && (
        <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs">
          <span className="text-slate-500 flex items-center gap-1 font-semibold shrink-0">
            <History className="w-3.5 h-3.5 text-blue-600" />
            Previous Briefs:
          </span>
          {historyList.map((h) => {
            const isSelected = orchestration?.id === h.id;
            return (
              <button
                key={h.id}
                onClick={() => handleSelectBrief(h.id)}
                className={`px-3 py-1 rounded-lg shrink-0 transition font-medium text-[11px] flex items-center gap-1.5 border ${
                  isSelected
                    ? 'bg-blue-50 text-blue-700 border-blue-200 font-bold shadow-2xs'
                    : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50 hover:text-slate-900'
                }`}
              >
                <span>Brief #{h.id}</span>
                <span className="text-[10px] opacity-75">({h.overall_risk_level})</span>
              </button>
            );
          })}
        </div>
      )}

      {/* Orchestration Card */}
      {loading ? (
        <div className="bg-white rounded-xl p-16 text-center text-xs text-slate-500 border border-slate-200 shadow-xs flex items-center justify-center gap-2">
          <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
          Loading clinical synthesis brief...
        </div>
      ) : orchestration ? (
        <OrchestrationCard
          orchestration={orchestration}
          isDoctorView={isClinician}
          onSignOffSuccess={() => fetchLatestOrch(selectedPatientId)}
        />
      ) : (
        <div className="bg-white rounded-xl p-12 text-center text-xs text-slate-500 border border-slate-200 shadow-xs">
          No clinical brief available yet. Click "Generate Updated Brief" above to compile your records.
        </div>
      )}
    </div>
  );
}
