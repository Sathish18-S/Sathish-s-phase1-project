import React from 'react';
import { Link } from 'react-router-dom';
import {
  Activity, ShieldCheck, GitMerge, ScanEye, FileText,
  Pill, ArrowRight, CheckCircle2, Stethoscope, ChevronRight, Award,
  BookOpen, Users, Clock, Sparkles, HeartPulse, Brain, Shield
} from 'lucide-react';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function LandingPage() {
  return (
    <div className="min-h-[calc(100vh-4rem)] flex flex-col justify-between">
      {/* Hero Section */}
      <section className="relative px-4 pt-12 pb-16 sm:px-6 lg:px-8 max-w-6xl mx-auto text-center space-y-6">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs font-semibold shadow-2xs">
          <HeartPulse className="w-3.5 h-3.5 text-emerald-600" />
          <span>Clinical Orchestration Intelligence System (COIS) — AI-Powered Multi-Modal Clinical Decision Support</span>
        </div>

        <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-slate-900 max-w-4xl mx-auto leading-tight">
          Intelligent Clinical <span className="text-emerald-600">Orchestration</span> for Modern Healthcare
        </h1>

        <p className="text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed font-normal">
          Unifying electronic health records, continuous bedside telemetry, automated laboratory extraction, 
          chest radiograph AI screening, and evidence-based clinical guidance — all under licensed physician governance.
        </p>

        <div className="flex flex-wrap items-center justify-center gap-4 pt-2">
          <Link
            to="/login"
            className="px-6 py-3.5 rounded-lg text-sm font-bold bg-emerald-600 text-white hover:bg-emerald-700 shadow-sm transition flex items-center gap-2"
          >
            <span>Access Clinical Portal</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>

        <div className="max-w-xl mx-auto pt-4">
          <DisclaimerBadge />
        </div>
      </section>

      {/* Core Clinical Capabilities */}
      <section className="px-4 py-12 sm:px-6 lg:px-8 max-w-6xl mx-auto border-t border-slate-200">
        <div className="text-center max-w-2xl mx-auto mb-10">
          <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
            Integrated Clinical Intelligence Modules
          </h2>
          <p className="text-xs sm:text-sm text-slate-500 mt-1.5">
            Engineered for high-reliability hospital workflows, diagnostic precision, and licensed clinician governance
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {[
            { title: 'Multi-Agent Clinical Orchestration', desc: 'Ten specialized autonomous agents coordinate to synthesize multi-modal patient data into unified clinical briefs.', icon: Brain },
            { title: 'Real-Time Ward Telemetry & NEWS2', desc: 'Continuous bedside vital monitoring with National Early Warning Score (NEWS2) acuity triage and deterioration prediction.', icon: HeartPulse },
            { title: 'Automated Lab OCR & Biomarker Extraction', desc: 'OpenCV preprocessing + Tesseract OCR parses 12+ lab biomarkers with unit normalization and reference intervals.', icon: FileText },
            { title: 'Multi-Disease Risk Stratification', desc: 'Validated ensemble ML models (Diabetes, Heart Disease, CKD, Liver) with SHAP explainability and calibrated probabilities.', icon: Activity },
            { title: 'Chest Radiograph AI Screening', desc: 'ResNet18 fine-tuned CNN for pneumonia detection with Grad-CAM visual heatmaps and sensitivity/specificity metrics.', icon: ScanEye },
            { title: 'Drug-Drug Interaction Safety', desc: 'Database-backed pharmacological contraindication screening with patient allergy cross-check and renal safety flagging.', icon: Shield },
            { title: 'Evidence-Based Clinical Pathways', desc: 'Guideline decision support (ADA, ACC/AHA, KDIGO, IDSA, AASLD) with syndrome-specific bedside checklists.', icon: BookOpen },
            { title: 'Automated SOAP Documentation', desc: 'AI-generated structured SOAP drafts (Subjective, Objective, Assessment, Plan) with physician sign-off workflow.', icon: GitMerge },
            { title: 'Follow-Up & Adherence Tracking', desc: 'Automated outpatient scheduling with priority tiers, doctor assignment, and patient-facing adherence monitoring.', icon: Users },
          ].map((agent, i) => {
            const Icon = agent.icon;
            return (
              <div key={i} className="bg-white rounded-xl p-5 border border-slate-200 shadow-xs hover:border-emerald-300 hover:shadow-sm transition duration-200">
                <div className="w-10 h-10 rounded-lg bg-emerald-50 border border-emerald-100 flex items-center justify-center text-emerald-600 mb-3">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-bold text-sm text-slate-900">{agent.title}</h3>
                <p className="text-xs text-slate-600 mt-1 leading-relaxed font-medium">{agent.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Trusted by Healthcare Professionals */}
      <section className="px-4 py-12 sm:px-6 lg:px-8 max-w-6xl mx-auto border-t border-slate-200">
        <div className="text-center max-w-2xl mx-auto mb-10">
          <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
            Built for Clinical Safety & Compliance
          </h2>
          <p className="text-xs sm:text-sm text-slate-500 mt-1.5">
            Every recommendation is advisory — requiring explicit licensed physician review before EHR commitment
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-5">
          {[
            { title: 'Human-in-the-Loop', desc: 'Mandatory physician sign-off on all AI-generated clinical briefs before permanent record commitment.', icon: CheckCircle2 },
            { title: 'Full Audit Trail', desc: 'Immutable timestamped logs of all clinical approvals, modifications, and record accesses.', icon: ShieldCheck },
            { title: 'Role-Based Access', desc: 'Strict RBAC: PATIENT, DOCTOR, ADMIN portals with JWT authentication and data isolation.', icon: Shield },
            { title: 'Explainable AI', desc: 'SHAP feature attributions for tabular models, Grad-CAM heatmaps for imaging — no black-box decisions.', icon: Sparkles },
          ].map((item, i) => {
            const Icon = item.icon;
            return (
              <div key={i} className="bg-white rounded-xl p-5 border border-slate-200 shadow-xs text-center">
                <div className="w-12 h-12 rounded-xl bg-emerald-50 border border-emerald-100 flex items-center justify-center text-emerald-600 mx-auto mb-3">
                  <Icon className="w-6 h-6" />
                </div>
                <h3 className="font-bold text-sm text-slate-900">{item.title}</h3>
                <p className="text-xs text-slate-600 mt-1 leading-relaxed font-medium">{item.desc}</p>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
