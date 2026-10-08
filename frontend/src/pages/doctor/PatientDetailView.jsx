import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  User, FileText, Activity, Pill, GitMerge, FilePlus2,
  Calendar, ArrowLeft, Plus, CheckCircle2, AlertTriangle, Loader2
} from 'lucide-react';
import api from '../../api/client';
import DisclaimerBadge from '../../components/DisclaimerBadge';
import OrchestrationCard from '../../components/OrchestrationCard';

export default function PatientDetailView() {
  const { id } = useParams();
  const [patientData, setPatientData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showNoteModal, setShowNoteModal] = useState(false);
  const [selectedOrchModal, setSelectedOrchModal] = useState(null);
  const [loadingOrchDetail, setLoadingOrchDetail] = useState(false);
  const [noteForm, setNoteForm] = useState({
    subjective: '',
    objective: '',
    assessment: '',
    plan: ''
  });
  const [submittingNote, setSubmittingNote] = useState(false);
  const [orchestrating, setOrchestrating] = useState(false);

  const fetchChart = async () => {
    try {
      const res = await api.get(`/doctors/patients/${id}`);
      setPatientData(res.data);
    } catch (err) {
      console.error("Error fetching patient chart:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchChart();
  }, [id]);

  const handleCreateNote = async (e) => {
    e.preventDefault();
    setSubmittingNote(true);
    try {
      await api.post('/doctors/notes', {
        patient_id: parseInt(id),
        note_type: 'SOAP',
        subjective: noteForm.subjective,
        objective: noteForm.objective,
        assessment: noteForm.assessment,
        plan: noteForm.plan
      });
      setShowNoteModal(false);
      setNoteForm({ subjective: '', objective: '', assessment: '', plan: '' });
      fetchChart();
    } catch (err) {
      console.error("Error creating clinical note:", err);
      alert("Failed to save clinical note.");
    } finally {
      setSubmittingNote(false);
    }
  };

  const handleTriggerOrchestration = async () => {
    setOrchestrating(true);
    try {
      await api.post('/orchestration/run', {
        patient_id: parseInt(id),
        notes: "Physician-initiated clinical orchestration synthesis."
      });
      fetchChart();
      alert("Clinical decision brief generated successfully!");
    } catch (err) {
      console.error("Orchestration error:", err);
      alert("Failed to generate brief.");
    } finally {
      setOrchestrating(false);
    }
  };

  const handleOpenOrchModal = async (orchId) => {
    setLoadingOrchDetail(true);
    try {
      const res = await api.get(`/orchestration/${orchId}`);
      setSelectedOrchModal(res.data);
    } catch (err) {
      console.error("Error loading orchestration:", err);
      alert("Failed to load brief.");
    } finally {
      setLoadingOrchDetail(false);
    }
  };

  if (loading || !patientData) {
    return (
      <div className="p-12 text-center text-xs text-slate-500 font-medium">
        Loading patient medical record chart...
      </div>
    );
  }

  const p = patientData.patient;

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Top Bar */}
      <div className="flex items-center justify-between pb-2">
        <Link
          to="/doctor/patients"
          className="text-xs font-semibold text-slate-600 hover:text-blue-600 flex items-center gap-1.5 transition"
        >
          <ArrowLeft className="w-4 h-4" /> Back to Patient Directory
        </Link>

        <div className="flex items-center gap-2">
          <button
            onClick={handleTriggerOrchestration}
            disabled={orchestrating}
            className="px-4 py-2 rounded-lg text-xs font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center gap-1.5"
          >
            {orchestrating ? <Loader2 className="w-4 h-4 animate-spin" /> : <GitMerge className="w-4 h-4" />}
            Generate Decision Brief
          </button>
          <button
            onClick={() => setShowNoteModal(true)}
            className="px-4 py-2 rounded-lg text-xs font-bold bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 shadow-xs transition flex items-center gap-1.5"
          >
            <FilePlus2 className="w-4 h-4 text-emerald-600" /> Add Clinical SOAP Note
          </button>
        </div>
      </div>

      <DisclaimerBadge variant="compact" />

      {/* Patient Header Card */}
      <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <div className="w-12 h-12 rounded-xl bg-blue-50 border border-blue-200 flex items-center justify-center text-lg font-bold text-blue-700">
              {p.name?.charAt(0) || 'P'}
            </div>
            <div>
              <h1 className="text-xl font-bold text-slate-900">{p.name}</h1>
              <span className="text-xs text-slate-500 font-medium">
                {p.gender} • DOB: {p.date_of_birth} • Blood: {p.blood_group} • Phone: {p.phone}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3 text-xs font-mono">
            <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 text-center min-w-[75px]">
              <span className="text-slate-500 block text-[10px] font-sans font-semibold">HEIGHT</span>
              <span className="text-slate-900 font-bold">{p.height || '—'} cm</span>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 text-center min-w-[75px]">
              <span className="text-slate-500 block text-[10px] font-sans font-semibold">WEIGHT</span>
              <span className="text-slate-900 font-bold">{p.weight || '—'} kg</span>
            </div>
            <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 text-center min-w-[85px]">
              <span className="text-slate-500 block text-[10px] font-sans font-semibold">ALLERGIES</span>
              <span className="text-amber-700 font-bold">{p.allergies || 'None'}</span>
            </div>
          </div>
        </div>

        {p.history_summary && (
          <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-700 leading-relaxed font-medium">
            <strong className="text-slate-900 block text-[11px] uppercase mb-0.5">Documented Medical History</strong>
            {p.history_summary}
          </div>
        )}
      </div>

      {/* Grid: Labs, Predictions, Notes */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left 7 Cols: Lab Results & Predictions */}
        <div className="lg:col-span-7 space-y-6">
          {/* Lab Biomarkers */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-xs overflow-hidden">
            <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
              <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-2">
                <FileText className="w-4 h-4 text-blue-600" />
                Consolidated Laboratory Biomarkers ({patientData.lab_results?.length || 0})
              </h3>
              <span className="text-xs text-slate-500">Clinical Labs</span>
            </div>

            <div className="overflow-x-auto max-h-80 overflow-y-auto">
              <table className="w-full text-xs text-left border-collapse">
                <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider text-[11px] sticky top-0 border-b border-slate-200 font-semibold">
                  <tr>
                    <th className="px-4 py-3">Parameter</th>
                    <th className="px-4 py-3">Measured Value</th>
                    <th className="px-4 py-3">Reference Range</th>
                    <th className="px-4 py-3">Flag</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 text-slate-800">
                  {patientData.lab_results?.map((l, i) => (
                    <tr key={i} className={l.is_abnormal ? 'bg-red-50/50' : 'hover:bg-slate-50/75'}>
                      <td className="px-4 py-3 font-semibold text-slate-900">{l.parameter}</td>
                      <td className="px-4 py-3 font-mono font-bold text-blue-700">{l.value} {l.unit}</td>
                      <td className="px-4 py-3 text-slate-500">{l.ref_range} {l.unit}</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                          l.is_abnormal ? 'bg-red-100 text-red-800' : 'bg-emerald-100 text-emerald-800'
                        }`}>
                          {l.interpretation}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Predictions History */}
          <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-2">
                <Activity className="w-4 h-4 text-blue-600" />
                Diagnostic Risk Models Executed ({patientData.predictions?.length || 0})
              </h3>
              <span className="text-xs text-slate-500">Risk Assessment</span>
            </div>

            <div className="space-y-2">
              {patientData.predictions?.map((pred) => (
                <div key={pred.id} className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs flex justify-between items-center">
                  <div>
                    <span className="font-bold text-slate-900">{pred.model}</span>
                    <span className="text-slate-500 block text-[11px] font-medium">Finding: {pred.label} • {pred.date}</span>
                  </div>
                  <div className="text-right">
                    <span className="font-mono font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded border border-blue-100">{(pred.probability * 100).toFixed(1)}%</span>
                    <span className="block text-[10px] font-bold text-rose-700 mt-0.5">{pred.urgency}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right 5 Cols: Clinical Notes & Past Orchestrations */}
        <div className="lg:col-span-5 space-y-6">
          {/* Clinical SOAP Notes */}
          <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-2">
                <FilePlus2 className="w-4 h-4 text-emerald-600" />
                Signed Consultation Notes
              </h3>
              <button
                onClick={() => setShowNoteModal(true)}
                className="text-xs font-semibold text-blue-600 hover:underline"
              >
                + Write Note
              </button>
            </div>

            <div className="space-y-3 max-h-80 overflow-y-auto">
              {patientData.clinical_notes?.length === 0 ? (
                <p className="text-xs text-slate-400">No clinical notes recorded yet.</p>
              ) : (
                patientData.clinical_notes?.map((n) => (
                  <div key={n.id} className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs space-y-2">
                    <div className="flex items-center justify-between text-[11px] text-slate-500 pb-1 border-b border-slate-200">
                      <span className="font-bold text-blue-700">{n.type} NOTE</span>
                      <span className="font-mono">{n.date}</span>
                    </div>
                    {n.assessment && (
                      <p className="text-slate-800 font-medium">
                        <strong className="text-slate-600 font-bold">Assessment:</strong> {n.assessment}
                      </p>
                    )}
                    {n.plan && (
                      <p className="text-slate-700">
                        <strong className="text-slate-600 font-bold">Plan:</strong> {n.plan}
                      </p>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Past Orchestrations */}
          <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-2">
                <GitMerge className="w-4 h-4 text-blue-600" />
                Clinical Decision Briefs History
              </h3>
              <span className="text-xs text-slate-500">History</span>
            </div>

            <div className="space-y-2">
              {patientData.orchestrations?.map((orch) => (
                <div
                  key={orch.id}
                  onClick={() => handleOpenOrchModal(orch.id)}
                  className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-xs flex justify-between items-center cursor-pointer hover:border-blue-400 hover:bg-blue-50/40 transition group"
                  title="Click to view clinical decision brief"
                >
                  <div>
                    <span className="font-bold text-slate-900 block group-hover:text-blue-700 transition">
                      Brief #{orch.id} • {orch.risk_level} RISK
                    </span>
                    <span className="text-[11px] text-slate-500">
                      {orch.created_at} • Inspect brief →
                    </span>
                  </div>
                  <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold ${
                    orch.review_status === 'APPROVED' ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' :
                    orch.review_status === 'REJECTED' ? 'bg-rose-50 text-rose-700 border border-rose-200' :
                    orch.review_status === 'MODIFIED' ? 'bg-amber-50 text-amber-700 border border-amber-200' :
                    'bg-blue-50 text-blue-700 border border-blue-200'
                  }`}>
                    {orch.review_status}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Write SOAP Note Modal */}
      {showNoteModal && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-xs z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl border border-slate-200 p-6 w-full max-w-xl space-y-4 shadow-xl">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-base font-bold text-slate-900">Author Signed Clinical SOAP Note</h3>
              <button
                onClick={() => setShowNoteModal(false)}
                className="text-slate-400 hover:text-slate-700 text-xs font-bold"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleCreateNote} className="space-y-3 text-xs">
              <div>
                <label className="block text-slate-700 font-semibold mb-1">Subjective (Patient history, symptoms)</label>
                <textarea
                  rows={2}
                  required
                  value={noteForm.subjective}
                  onChange={(e) => setNoteForm({ ...noteForm, subjective: e.target.value })}
                  placeholder="Patient reports..."
                  className="w-full p-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500 font-sans"
                />
              </div>

              <div>
                <label className="block text-slate-700 font-semibold mb-1">Objective (Physical examination, vitals)</label>
                <textarea
                  rows={2}
                  required
                  value={noteForm.objective}
                  onChange={(e) => setNoteForm({ ...noteForm, objective: e.target.value })}
                  placeholder="Vitals, auscultation, physical findings..."
                  className="w-full p-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500 font-sans"
                />
              </div>

              <div>
                <label className="block text-slate-700 font-semibold mb-1">Assessment (Clinical synthesis & differential)</label>
                <textarea
                  rows={2}
                  required
                  value={noteForm.assessment}
                  onChange={(e) => setNoteForm({ ...noteForm, assessment: e.target.value })}
                  placeholder="Primary assessment and diagnosis..."
                  className="w-full p-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500 font-sans"
                />
              </div>

              <div>
                <label className="block text-slate-700 font-semibold mb-1">Plan (Therapeutic interventions, orders, follow-up)</label>
                <textarea
                  rows={2}
                  required
                  value={noteForm.plan}
                  onChange={(e) => setNoteForm({ ...noteForm, plan: e.target.value })}
                  placeholder="Management steps, medication adjustments, labs ordered..."
                  className="w-full p-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500 font-sans"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowNoteModal(false)}
                  className="px-4 py-2 rounded-lg font-semibold bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submittingNote}
                  className="px-4 py-2 rounded-lg font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition"
                >
                  {submittingNote ? 'Saving Note...' : 'Sign & Save Clinical Note'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* View Clinical Orchestration Modal */}
      {selectedOrchModal && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-xs z-50 flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-white rounded-xl border border-slate-200 p-6 w-full max-w-4xl space-y-4 shadow-2xl my-8 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-base font-bold text-slate-900 flex items-center gap-2">
                <GitMerge className="w-5 h-5 text-blue-600" />
                Clinical Decision Brief #{selectedOrchModal.id}
              </h3>
              <button
                onClick={() => setSelectedOrchModal(null)}
                className="text-slate-600 hover:text-slate-900 text-xs font-bold px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-slate-200 transition"
              >
                ✕ Close
              </button>
            </div>

            <OrchestrationCard
              orchestration={selectedOrchModal}
              isDoctorView={true}
              onSignOffSuccess={() => {
                setSelectedOrchModal(null);
                fetchChart();
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
