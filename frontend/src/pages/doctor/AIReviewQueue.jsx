import React, { useState, useEffect } from 'react';
import {
  ClipboardCheck, ShieldAlert, CheckCircle2, AlertTriangle, ArrowRight,
  Search, Filter, RefreshCw, User, GitMerge, Clock, Check, XCircle,
  Plus, Loader2, Sparkles, ChevronRight, Stethoscope
} from 'lucide-react';
import api from '../../api/client';
import DisclaimerBadge from '../../components/DisclaimerBadge';
import OrchestrationCard from '../../components/OrchestrationCard';

export default function AIReviewQueue() {
  const [queueData, setQueueData] = useState({ pending_count: 0, pending_queue: [], all_cases: [] });
  const [selectedOrch, setSelectedOrch] = useState(null);
  const [selectedOrchId, setSelectedOrchId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadingDetail, setLoadingDetail] = useState(false);
  const [activeTab, setActiveTab] = useState('PENDING'); // 'PENDING' | 'ALL' | 'CRITICAL'
  const [searchQuery, setSearchQuery] = useState('');
  
  // Modal for running new orchestration
  const [showRunModal, setShowRunModal] = useState(false);
  const [patients, setPatients] = useState([]);
  const [selectedPatientId, setSelectedPatientId] = useState('');
  const [runNotes, setRunNotes] = useState('');
  const [runningAgent, setRunningAgent] = useState(false);

  const fetchQueue = async (targetIdToSelect = null) => {
    try {
      const res = await api.get('/orchestration/queue');
      setQueueData(res.data);

      const items = res.data.pending_queue.length > 0 ? res.data.pending_queue : res.data.all_cases;
      
      let idToLoad = targetIdToSelect;
      if (!idToLoad) {
        if (selectedOrchId && items.some(x => x.id === selectedOrchId)) {
          idToLoad = selectedOrchId;
        } else if (items.length > 0) {
          idToLoad = items[0].id;
        }
      }

      if (idToLoad) {
        loadOrchestrationDetail(idToLoad);
      } else {
        setSelectedOrch(null);
      }
    } catch (err) {
      console.error("Error fetching review queue:", err);
    } finally {
      setLoading(false);
    }
  };

  const loadOrchestrationDetail = async (id) => {
    setLoadingDetail(true);
    try {
      const res = await api.get(`/orchestration/${id}`);
      setSelectedOrch(res.data);
      setSelectedOrchId(id);
    } catch (err) {
      console.error("Error fetching brief detail:", err);
    } finally {
      setLoadingDetail(false);
    }
  };

  const fetchPatientsList = async () => {
    try {
      const res = await api.get('/doctors/patients');
      setPatients(res.data);
      if (res.data.length > 0) {
        setSelectedPatientId(res.data[0].patient_id);
      }
    } catch (err) {
      console.error("Error fetching patient cohort:", err);
    }
  };

  useEffect(() => {
    fetchQueue();
    fetchPatientsList();
  }, []);

  const handleRunNewOrchestration = async (e) => {
    e.preventDefault();
    if (!selectedPatientId) return;
    setRunningAgent(true);
    try {
      const res = await api.post('/orchestration/run', {
        patient_id: parseInt(selectedPatientId),
        notes: runNotes || "Physician requested comprehensive clinical synthesis."
      });
      setShowRunModal(false);
      setRunNotes('');
      await fetchQueue(res.data.orchestration_id);
    } catch (err) {
      console.error("Failed to run orchestration:", err);
      alert(err.response?.data?.detail || "Failed to trigger clinical orchestration.");
    } finally {
      setRunningAgent(false);
    }
  };

  // Filter cases based on tab and search
  const casesToFilter = activeTab === 'PENDING' ? queueData.pending_queue : queueData.all_cases;
  const filteredCases = casesToFilter.filter(item => {
    if (activeTab === 'CRITICAL' && item.overall_risk_level !== 'CRITICAL') return false;
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    return (
      item.patient_name?.toLowerCase().includes(q) ||
      item.overall_risk_level?.toLowerCase().includes(q) ||
      item.review_status?.toLowerCase().includes(q) ||
      String(item.id).includes(q)
    );
  });

  const getRiskColor = (risk) => {
    switch (risk?.toUpperCase()) {
      case 'CRITICAL':
        return 'bg-red-50 text-red-700 border-red-200';
      case 'HIGH':
        return 'bg-orange-50 text-orange-700 border-orange-200';
      case 'MODERATE':
      case 'ELEVATED':
        return 'bg-amber-50 text-amber-700 border-amber-200';
      default:
        return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    }
  };

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <ClipboardCheck className="w-6 h-6 text-blue-600" />
            Physician Clinical Review Desk
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Independent clinical verification, multimodal diagnostic brief review, and physician sign-off queue
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            onClick={() => fetchQueue(selectedOrchId)}
            className="p-2 rounded-lg bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 shadow-xs transition"
            title="Refresh Queue"
          >
            <RefreshCw className="w-4 h-4" />
          </button>

          <button
            onClick={() => setShowRunModal(true)}
            className="px-4 py-2 rounded-lg text-xs font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center gap-1.5"
          >
            <GitMerge className="w-4 h-4" />
            Generate New Brief
          </button>
        </div>
      </div>

      <DisclaimerBadge variant="compact" />

      {/* Main Review Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Side: Case Queue Selector (4 columns) */}
        <div className="lg:col-span-4 bg-white rounded-xl p-4 border border-slate-200 shadow-xs space-y-4">
          {/* Tabs */}
          <div className="flex items-center gap-1 p-1 bg-slate-100 rounded-lg border border-slate-200 text-xs font-semibold">
            <button
              onClick={() => setActiveTab('PENDING')}
              className={`flex-1 py-1.5 px-2 rounded-md transition flex items-center justify-center gap-1.5 ${
                activeTab === 'PENDING'
                  ? 'bg-white text-blue-700 shadow-xs font-bold'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              <span>Pending</span>
              {queueData.pending_count > 0 && (
                <span className={`px-1.5 py-0.2 rounded-full text-[10px] ${
                  activeTab === 'PENDING' ? 'bg-blue-50 text-blue-700 border border-blue-200' : 'bg-red-500 text-white'
                }`}>
                  {queueData.pending_count}
                </span>
              )}
            </button>
            <button
              onClick={() => setActiveTab('CRITICAL')}
              className={`flex-1 py-1.5 px-2 rounded-md transition ${
                activeTab === 'CRITICAL'
                  ? 'bg-white text-red-700 shadow-xs font-bold'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Critical
            </button>
            <button
              onClick={() => setActiveTab('ALL')}
              className={`flex-1 py-1.5 px-2 rounded-md transition ${
                activeTab === 'ALL'
                  ? 'bg-white text-slate-900 shadow-xs font-bold'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              All ({queueData.all_cases?.length || 0})
            </button>
          </div>

          {/* Search Box */}
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-3 top-3 text-slate-400" />
            <input
              type="text"
              placeholder="Search by patient, risk, or ID..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full text-xs pl-8 pr-3 py-2 bg-white border border-slate-300 rounded-lg text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          {/* Queue List */}
          <div className="space-y-2 max-h-[600px] overflow-y-auto pr-1">
            {loading ? (
              <div className="py-12 text-center text-xs text-slate-500 flex items-center justify-center gap-2">
                <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
                Loading case queue...
              </div>
            ) : filteredCases.length === 0 ? (
              <div className="p-8 text-center text-xs text-slate-500 border border-dashed border-slate-200 rounded-xl space-y-1">
                <p className="font-semibold text-slate-700">No cases match selection</p>
                <p className="text-[11px] text-slate-400">
                  {activeTab === 'PENDING' ? 'All clinical briefs have been signed off.' : 'Try clearing your search query.'}
                </p>
              </div>
            ) : (
              filteredCases.map((item) => {
                const isSelected = selectedOrchId === item.id;
                return (
                  <div
                    key={item.id}
                    onClick={() => loadOrchestrationDetail(item.id)}
                    className={`p-3.5 rounded-lg border text-xs cursor-pointer transition flex flex-col gap-2 ${
                      isSelected
                        ? 'bg-blue-50/70 border-blue-500 shadow-xs ring-1 ring-blue-500/20'
                        : 'bg-white border-slate-200 hover:border-slate-300 hover:bg-slate-50'
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-slate-900 flex items-center gap-1.5">
                        <User className="w-3.5 h-3.5 text-blue-600" />
                        {item.patient_name}
                      </span>
                      <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold border ${getRiskColor(item.overall_risk_level)}`}>
                        {item.overall_risk_level}
                      </span>
                    </div>

                    <p className="text-[11px] text-slate-600 line-clamp-2 leading-relaxed font-medium">
                      {item.executive_summary || 'Clinical decision brief prepared for physician evaluation.'}
                    </p>

                    <div className="flex items-center justify-between pt-2 border-t border-slate-100 text-[10px] text-slate-500">
                      <span className="flex items-center gap-1 font-mono">
                        <Clock className="w-3 h-3 text-slate-400" />
                        {item.created_at}
                      </span>
                      <span className={`font-bold uppercase ${
                        item.review_status === 'APPROVED' ? 'text-emerald-700' :
                        item.review_status === 'REJECTED' ? 'text-rose-700' :
                        item.review_status === 'MODIFIED' ? 'text-amber-700' :
                        'text-blue-700'
                      }`}>
                        {item.review_status}
                      </span>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </div>

        {/* Right Side: Detailed Orchestration Brief (8 columns) */}
        <div className="lg:col-span-8">
          {loadingDetail ? (
            <div className="bg-white rounded-xl p-16 text-center text-xs text-slate-500 border border-slate-200 shadow-xs flex flex-col items-center justify-center gap-3">
              <Loader2 className="w-6 h-6 animate-spin text-blue-600" />
              Loading clinical brief #{selectedOrchId}...
            </div>
          ) : selectedOrch ? (
            <OrchestrationCard
              orchestration={selectedOrch}
              isDoctorView={true}
              onSignOffSuccess={() => fetchQueue(selectedOrch.id)}
            />
          ) : (
            <div className="bg-white rounded-xl p-16 text-center text-xs text-slate-500 border border-slate-200 shadow-xs space-y-2">
              <GitMerge className="w-8 h-8 mx-auto text-slate-400" />
              <p className="text-base font-bold text-slate-800">Select a clinical brief from the queue</p>
              <p className="text-xs text-slate-500">
                Choose any patient on the left to inspect multi-agent synthesis, diagnostic indicators, and record clinical decisions.
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Modal: Run New Clinical Orchestration */}
      {showRunModal && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-xs z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl border border-slate-200 p-6 w-full max-w-lg space-y-4 shadow-xl">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                <Sparkles className="w-5 h-5 text-blue-600" />
                Generate Patient Decision Brief
              </h3>
              <button
                onClick={() => setShowRunModal(false)}
                className="text-slate-400 hover:text-slate-700 text-xs font-bold"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleRunNewOrchestration} className="space-y-4 text-xs">
              <div>
                <label className="block text-slate-700 font-semibold mb-1.5">
                  Select Patient from Caseload:
                </label>
                <select
                  value={selectedPatientId}
                  onChange={(e) => setSelectedPatientId(e.target.value)}
                  required
                  className="w-full p-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  {patients.map((p) => (
                    <option key={p.patient_id} value={p.patient_id}>
                      {p.full_name} ({p.gender}, DOB: {p.date_of_birth}) — Risk: {p.current_risk_tier}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-slate-700 font-semibold mb-1.5">
                  Attending Clinical Notes / Presenting Complaint (Optional):
                </label>
                <textarea
                  rows={3}
                  value={runNotes}
                  onChange={(e) => setRunNotes(e.target.value)}
                  placeholder="e.g., Patient presented with bilateral lower limb edema and fatigue. Fasting blood sugar noted at 185 mg/dL."
                  className="w-full p-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 font-sans"
                />
              </div>

              <div className="p-3 rounded-lg bg-blue-50 border border-blue-200 text-blue-900 text-[11px] font-medium">
                Generating brief coordinates diagnostic agents to synthesize lab biomarkers, chest imaging, disease risk scores, and pharmacology safety into a single verified report.
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowRunModal(false)}
                  className="px-4 py-2 rounded-lg font-semibold bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={runningAgent}
                  className="px-4 py-2 rounded-lg font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center gap-1.5"
                >
                  {runningAgent ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      Synthesizing Brief...
                    </>
                  ) : (
                    <>
                      <GitMerge className="w-4 h-4" />
                      Generate Brief
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
