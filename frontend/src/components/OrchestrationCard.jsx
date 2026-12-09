import React, { useState, useEffect } from 'react';
import {
  GitMerge, ShieldAlert, CheckCircle2, AlertTriangle, XCircle,
  FileText, Activity, Pill, BookOpen, Clock, Stethoscope, ChevronDown, ChevronUp, ScanEye,
  ClipboardCheck, CheckSquare
} from 'lucide-react';
import api from '../api/client';
import DisclaimerBadge from './DisclaimerBadge';

export default function OrchestrationCard({
  orchestration,
  isDoctorView = false,
  onSignOffSuccess
}) {
  const initialStatus = orchestration?.review_status || orchestration?.doctor_review_status || 'PENDING';
  const [decisionNotes, setDecisionNotes] = useState('');
  const [signing, setSigning] = useState(false);
  const [reviewStatus, setReviewStatus] = useState(initialStatus);
  const [reviewedNotes, setReviewedNotes] = useState(orchestration?.doctor_decision_notes || '');
  const [isExpanded, setIsExpanded] = useState(true);
  const [commitToSoap, setCommitToSoap] = useState(false);

  useEffect(() => {
    setReviewStatus(orchestration?.review_status || orchestration?.doctor_review_status || 'PENDING');
    setReviewedNotes(orchestration?.doctor_decision_notes || '');
    setDecisionNotes('');
  }, [orchestration?.id, orchestration?.review_status, orchestration?.doctor_review_status, orchestration?.doctor_decision_notes]);

  if (!orchestration) return null;

  const abnormalLabs = orchestration.abnormal_labs ?? orchestration.abnormal_labs_summary ?? [];
  const predictions = orchestration.predictions ?? orchestration.disease_predictions_summary ?? [];
  const drugInteractions = orchestration.drug_interactions ?? orchestration.drug_interactions_flagged ?? [];
  const treatmentOptions = orchestration.treatment_options ?? orchestration.evidence_based_treatment_options ?? [];
  const followUpPlan = orchestration.follow_up_plan ?? orchestration.follow_up_recommendations ?? [];
  const symptoms = orchestration.symptoms ?? orchestration.symptom_analysis ?? null;
  const imaging = orchestration.imaging ?? orchestration.imaging_summary ?? null;

  const handleSignOff = async (status) => {
    if (!decisionNotes.trim() && status !== 'APPROVED') {
      alert('Please provide clinical justification notes for rejection or amendment.');
      return;
    }

    setSigning(true);
    try {
      const res = await api.post(`/orchestration/${orchestration.id}/sign-off`, {
        orchestration_id: orchestration.id,
        status: status,
        doctor_decision_notes: decisionNotes || `Approved by attending physician without modifications.`,
        commit_to_soap: commitToSoap
      });
      setReviewStatus(res.data.status);
      setReviewedNotes(decisionNotes);
      if (onSignOffSuccess) onSignOffSuccess(res.data);
    } catch (err) {
      console.error("Sign-off error:", err);
      alert(err.response?.data?.detail || "Failed to submit sign-off.");
    } finally {
      setSigning(false);
    }
  };

  const getRiskBadge = (risk) => {
    switch (risk?.toUpperCase()) {
      case 'CRITICAL':
        return <span className="px-3 py-0.5 rounded-full text-xs font-bold bg-red-50 text-red-700 border border-red-200">CRITICAL ACUITY</span>;
      case 'HIGH':
        return <span className="px-3 py-0.5 rounded-full text-xs font-bold bg-orange-50 text-orange-700 border border-orange-200">HIGH RISK</span>;
      case 'ELEVATED':
      case 'MODERATE':
        return <span className="px-3 py-0.5 rounded-full text-xs font-bold bg-amber-50 text-amber-700 border border-amber-200">MODERATE RISK</span>;
      default:
        return <span className="px-3 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">STABLE</span>;
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'APPROVED':
        return <span className="inline-flex items-center gap-1 text-xs font-bold text-emerald-700 bg-emerald-50 px-3 py-1 rounded-full border border-emerald-200"><CheckCircle2 className="w-3.5 h-3.5" /> Physician Approved</span>;
      case 'REJECTED':
        return <span className="inline-flex items-center gap-1 text-xs font-bold text-rose-700 bg-rose-50 px-3 py-1 rounded-full border border-rose-200"><XCircle className="w-3.5 h-3.5" /> Plan Rejected</span>;
      case 'MODIFIED':
        return <span className="inline-flex items-center gap-1 text-xs font-bold text-amber-700 bg-amber-50 px-3 py-1 rounded-full border border-amber-200"><AlertTriangle className="w-3.5 h-3.5" /> Plan Modified</span>;
      default:
        return <span className="inline-flex items-center gap-1 text-xs font-bold text-blue-700 bg-blue-50 px-3 py-1 rounded-full border border-blue-200"><Clock className="w-3.5 h-3.5" /> Pending Physician Review</span>;
    }
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-lg bg-blue-50 text-blue-600 border border-blue-100 shrink-0">
            <GitMerge className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2.5 flex-wrap">
              <h3 className="font-bold text-base text-slate-900">
                Multimodal Clinical Decision Synthesis Brief
              </h3>
              {getRiskBadge(orchestration.overall_risk_level)}
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Synthesis of diagnostic inputs: patient intake, laboratory markers, chest imaging, pharmacology, and clinical practice guidelines
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3 self-end sm:self-auto">
          {getStatusBadge(reviewStatus)}
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            className="p-1.5 rounded-lg bg-slate-50 hover:bg-slate-100 border border-slate-200 text-slate-600 transition"
          >
            {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
        </div>
      </div>

      {isExpanded && (
        <>
          {/* Executive Summary */}
          <div className="p-4 rounded-lg bg-blue-50/50 border border-blue-100">
            <h4 className="text-xs font-bold text-blue-900 uppercase tracking-wider mb-2">
              Clinical Assessment & Case Synthesis
            </h4>
            <div className="text-xs text-slate-800 whitespace-pre-line leading-relaxed">
              {orchestration.executive_summary}
            </div>
          </div>

          {/* Multimodal Breakdown Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {/* Abnormal Labs */}
            <div className="p-4 rounded-lg bg-white border border-slate-200 shadow-2xs">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-900 mb-2.5">
                <FileText className="w-4 h-4 text-rose-600" />
                <span>Abnormal Laboratory Biomarkers</span>
              </div>
              {abnormalLabs.length > 0 ? (
                <div className="space-y-1.5 max-h-40 overflow-y-auto pr-1">
                  {abnormalLabs.map((l, i) => (
                    <div key={i} className="text-xs p-2 rounded-lg bg-slate-50 border border-slate-200 flex justify-between items-center">
                      <span className="text-slate-700 font-medium">{l.parameter_name}</span>
                      <span className="font-mono font-bold text-rose-700">
                        {l.measured_value} {l.unit}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-500">No abnormal lab parameters flagged.</p>
              )}
            </div>

            {/* Disease Predictions */}
            <div className="p-4 rounded-lg bg-white border border-slate-200 shadow-2xs">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-900 mb-2.5">
                <Activity className="w-4 h-4 text-blue-600" />
                <span>Diagnostic Risk Stratification</span>
              </div>
              {predictions.length > 0 ? (
                <div className="space-y-1.5 max-h-40 overflow-y-auto pr-1">
                  {predictions.map((p, i) => (
                    <div key={i} className="text-xs p-2 rounded-lg bg-slate-50 border border-slate-200 flex justify-between items-center gap-2">
                      <span className="text-slate-700 truncate max-w-[120px] font-medium">{p.model_name}</span>
                      <span className="font-mono font-bold text-blue-700 bg-blue-50 px-1.5 py-0.5 rounded border border-blue-100">
                        {(p.probability * 100).toFixed(1)}% ({p.label})
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-500">No disease risk models executed.</p>
              )}
            </div>

            {/* Drug Interactions */}
            <div className="p-4 rounded-lg bg-white border border-slate-200 shadow-2xs">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-900 mb-2.5">
                <Pill className="w-4 h-4 text-amber-600" />
                <span>Medication Safety Screening</span>
              </div>
              {drugInteractions.length > 0 ? (
                <div className="space-y-1.5 max-h-40 overflow-y-auto pr-1">
                  {drugInteractions.map((d, i) => (
                    <div key={i} className="text-xs p-2 rounded-lg bg-amber-50/70 border border-amber-200">
                      <span className="font-bold text-amber-900 block">{d.drug_a} + {d.drug_b} ({d.severity})</span>
                      <p className="text-[11px] text-slate-600 line-clamp-2 mt-0.5 font-medium">{d.clinical_recommendation}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-500">No adverse drug interactions detected.</p>
              )}
            </div>
          </div>

          {/* Symptom Triage & Imaging Synthesis */}
          {(symptoms || imaging) && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {symptoms && (
                <div className="p-4 rounded-lg bg-white border border-slate-200 shadow-2xs text-xs space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900 flex items-center gap-1.5">
                      <ShieldAlert className="w-4 h-4 text-orange-600" />
                      Symptom Red-Flag Triage
                    </span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-orange-50 text-orange-700 border border-orange-200">
                      {symptoms.urgency_tier || 'ROUTINE'}
                    </span>
                  </div>
                  {symptoms.red_flags?.length > 0 && (
                    <div className="p-2 rounded bg-red-50 border border-red-200 text-red-800 font-semibold">
                      Red Flags: {symptoms.red_flags.map(r => r.phrase).join(', ')}
                    </div>
                  )}
                  <p className="text-slate-600 font-medium">
                    Specialties: {symptoms.recommended_specialties?.length ? symptoms.recommended_specialties.join(', ') : 'General Medicine'}
                  </p>
                </div>
              )}

              {imaging && (
                <div className="p-4 rounded-lg bg-white border border-slate-200 shadow-2xs text-xs space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900 flex items-center gap-1.5">
                      <ScanEye className="w-4 h-4 text-teal-600" />
                      Chest Radiograph Summary
                    </span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-teal-50 text-teal-700 border border-teal-200">
                      {imaging.urgency || 'ROUTINE'}
                    </span>
                  </div>
                  <div className="flex items-center justify-between p-2 rounded bg-slate-50 border border-slate-200">
                    <span className="font-semibold text-slate-800">{imaging.finding}</span>
                    <span className="font-mono font-bold text-blue-700">{((imaging.probability || 0) * 100).toFixed(1)}%</span>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Guidelines & Follow-Up */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-1">
            <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 text-xs">
              <div className="flex items-center gap-2 font-bold text-slate-900 mb-2">
                <BookOpen className="w-4 h-4 text-emerald-600" />
                <span>Evidence-Based Clinical Guidelines</span>
              </div>
              <ul className="list-disc list-inside space-y-1.5 text-slate-700 font-medium">
                {treatmentOptions.length > 0 ? treatmentOptions.map((opt, i) => (
                  <li key={i}>{typeof opt === 'string' ? opt : opt.recommendation || JSON.stringify(opt)}</li>
                )) : <li>Standard ambulatory lifestyle and dietary counseling.</li>}
              </ul>
            </div>

            <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 text-xs">
              <div className="flex items-center gap-2 font-bold text-slate-900 mb-2">
                <Clock className="w-4 h-4 text-blue-600" />
                <span>Recommended Clinical Follow-up</span>
              </div>
              <ul className="list-disc list-inside space-y-1.5 text-slate-700 font-medium">
                {followUpPlan.length > 0 ? followUpPlan.map((fu, i) => (
                  <li key={i}>{typeof fu === 'string' ? fu : fu.action || JSON.stringify(fu)}</li>
                )) : <li>Routine ambulatory follow-up within standard clinical timeframe.</li>}
              </ul>
            </div>
          </div>

          {/* SOAP Note Draft */}
          {orchestration.soap_draft && (
            <div className="p-4 rounded-lg bg-white border border-slate-200 shadow-2xs space-y-3">
              <div className="flex items-center gap-2 text-xs font-bold text-slate-900">
                <ClipboardCheck className="w-4 h-4 text-emerald-600" />
                <span>Auto-Generated Structured SOAP Note Draft</span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-[11px] space-y-2">
                <div className="p-3 rounded bg-blue-50 border border-blue-100">
                  <span className="font-bold text-blue-900 block mb-1">S — Subjective</span>
                  <p className="text-slate-700 whitespace-pre-wrap">{orchestration.soap_draft.subjective}</p>
                </div>
                <div className="p-3 rounded bg-teal-50 border border-teal-100">
                  <span className="font-bold text-teal-900 block mb-1">O — Objective</span>
                  <p className="text-slate-700 whitespace-pre-wrap">{orchestration.soap_draft.objective}</p>
                </div>
                <div className="p-3 rounded bg-amber-50 border border-amber-100">
                  <span className="font-bold text-amber-900 block mb-1">A — Assessment</span>
                  <p className="text-slate-700 whitespace-pre-wrap">{orchestration.soap_draft.assessment}</p>
                </div>
                <div className="p-3 rounded bg-emerald-50 border border-emerald-100">
                  <span className="font-bold text-emerald-900 block mb-1">P — Plan</span>
                  <p className="text-slate-700 whitespace-pre-wrap">{orchestration.soap_draft.plan}</p>
                </div>
              </div>
            </div>
          )}

          {/* Doctor Governance & Sign-Off Section */}
          {isDoctorView ? (
            <div className="p-5 rounded-xl bg-white border border-slate-200 shadow-xs space-y-4">
              <div className="flex items-center gap-2 text-sm font-bold text-slate-900 pb-2 border-b border-slate-100">
                <Stethoscope className="w-4 h-4 text-blue-600" />
                <span>Attending Physician Clinical Sign-Off</span>
              </div>

              {reviewStatus === 'PENDING' ? (
                <div className="space-y-3">
                  <p className="text-xs text-slate-600 font-medium">
                    Review the clinical synthesis above. Enter clinical assessment notes and record your official diagnostic decision.
                  </p>
                  <textarea
                    rows={2}
                    value={decisionNotes}
                    onChange={(e) => setDecisionNotes(e.target.value)}
                    placeholder="Enter physician assessment notes, adjustments to medication, or orders..."
                    className="w-full text-xs p-3 rounded-lg bg-white border border-slate-300 text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 font-sans"
                  />
                  
                  {/* Commit to SOAP checkbox */}
                  <label className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={commitToSoap}
                      onChange={(e) => setCommitToSoap(e.target.checked)}
                      className="w-4 h-4 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                    />
                    <span className="font-medium">
                      <CheckSquare className="w-3.5 h-3.5 inline-block mr-1 text-blue-600" />
                      Commit to Signed Clinical SOAP Note
                    </span>
                    <span className="text-slate-500">(Creates signed ClinicalNote & Follow-Up records)</span>
                  </label>
                  
                  <div className="flex flex-wrap items-center gap-3">
                    <button
                      onClick={() => handleSignOff('APPROVED')}
                      disabled={signing}
                      className="px-4 py-2 rounded-lg text-xs font-bold bg-emerald-600 text-white hover:bg-emerald-700 shadow-xs transition flex items-center gap-1.5"
                    >
                      <CheckCircle2 className="w-4 h-4" />
                      Approve Clinical Synthesis
                    </button>
                    <button
                      onClick={() => handleSignOff('MODIFIED')}
                      disabled={signing}
                      className="px-4 py-2 rounded-lg text-xs font-bold bg-amber-500 text-slate-900 hover:bg-amber-400 shadow-xs transition flex items-center gap-1.5"
                    >
                      <AlertTriangle className="w-4 h-4" />
                      Modify & Approve
                    </button>
                    <button
                      onClick={() => handleSignOff('REJECTED')}
                      disabled={signing}
                      className="px-4 py-2 rounded-lg text-xs font-bold bg-rose-600 text-white hover:bg-rose-700 shadow-xs transition flex items-center gap-1.5"
                    >
                      <XCircle className="w-4 h-4" />
                      Reject Recommendation
                    </button>
                  </div>
                </div>
              ) : (
                <div className="text-xs space-y-1.5 bg-slate-50 p-3 rounded-lg border border-slate-200">
                  <div className="font-bold text-emerald-700">
                    Decision Recorded: {reviewStatus}
                  </div>
                  <p className="text-slate-700 font-medium">
                    <span className="text-slate-500 font-semibold">Physician Notes:</span> {reviewedNotes || 'Approved as written.'}
                  </p>
                </div>
              )}
            </div>
          ) : (
            <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs flex items-center justify-between">
              <span className="text-slate-500 font-medium">Attending Physician Review Status:</span>
              <span className="font-bold text-slate-900">{reviewStatus}</span>
            </div>
          )}

          <DisclaimerBadge />
        </>
      )}
    </div>
  );
}
