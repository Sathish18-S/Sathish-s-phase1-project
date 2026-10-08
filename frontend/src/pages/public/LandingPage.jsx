import React from 'react';
import { Link } from 'react-router-dom';
import {
  Activity, ShieldCheck, GitMerge, ScanEye, FileText,
  Pill, ArrowRight, CheckCircle2, Stethoscope, ChevronRight, Award,
  BookOpen, Users, Clock, Sparkles
} from 'lucide-react';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function LandingPage() {
  return (
    <div className="min-h-[calc(100vh-4rem)] flex flex-col justify-between">
      {/* Hero Section */}
      <section className="relative px-4 pt-12 pb-16 sm:px-6 lg:px-8 max-w-6xl mx-auto text-center space-y-6">
        <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-blue-50 border border-blue-200 text-blue-800 text-xs font-semibold shadow-2xs">
          <Activity className="w-3.5 h-3.5 text-blue-600" />
          <span>Clinical Healthcare System • Multimodal Electronic Health Records & Decision Support</span>
        </div>

        <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-slate-900 max-w-4xl mx-auto leading-tight">
          Comprehensive <span className="text-blue-600">Clinical Intelligence</span> & Medical Portal
        </h1>

        <p className="text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed font-normal">
          Unifying patient electronic health records, continuous bedside vitals telemetry, automated laboratory extraction, chest radiograph screening, and evidence-based clinical guidance.
        </p>

        <div className="flex flex-wrap items-center justify-center gap-4 pt-2">
          <Link
            to="/login"
            className="px-6 py-3.5 rounded-lg text-sm font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-sm transition flex items-center gap-2"
          >
            <span>Access Clinical Portal</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
          <Link
            to="/research"
            className="px-6 py-3.5 rounded-lg text-sm font-semibold bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 shadow-xs transition"
          >
            View System Architecture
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
            Integrated Clinical Modules
          </h2>
          <p className="text-xs sm:text-sm text-slate-500 mt-1.5">
            Engineered for high-reliability hospital workflows, diagnostic precision, and licensed clinician governance
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {[
            { title: '1. Patient Intake & Vitals', desc: 'Demographic validation, BMI calculation, and baseline biometrics.', icon: Activity },
            { title: '2. Bedside Deterioration Triage', desc: 'Continuous NEWS2 early warning scoring and deterioration risk queuing.', icon: Stethoscope },
            { title: '3. Lab OCR & Biomarker Extraction', desc: 'Parsing for 12+ lab biomarkers, unit normalization, and reference intervals.', icon: FileText },
            { title: '4. Diagnostic Risk Models', desc: 'Validated clinical risk models for Diabetes, Heart Disease, CKD, and Liver conditions.', icon: Activity },
            { title: '5. Chest Radiograph Screening', desc: 'Chest X-Ray deep CNN inference for pulmonary consolidation with calibrated confidence.', icon: ScanEye },
            { title: '6. Visual Explainability (XAI)', desc: 'Grad-CAM radiological attention heatmaps and clinical feature contribution weights.', icon: ShieldCheck },
            { title: '7. Guideline Decision Pathways', desc: 'Evidence-based clinical guidelines (ADA, ACC/AHA, KDIGO, IDSA) reference.', icon: BookOpen },
            { title: '8. Medication Safety Screening', desc: 'Adverse drug-drug interaction identification and contraindication detection.', icon: Pill },
            { title: '9. Duty Roster & Bed Management', desc: 'Real-time physician on-call roster, ICU bed allocation, and staff coverage.', icon: Users },
            { title: '10. Decision Synthesis Brief', desc: 'Multimodal case synthesis brief formatted for licensed physician sign-off.', icon: GitMerge },
          ].map((agent, i) => {
            const Icon = agent.icon;
            return (
              <div key={i} className="bg-white rounded-xl p-5 border border-slate-200 shadow-xs hover:border-slate-300 transition">
                <div className="w-10 h-10 rounded-lg bg-blue-50 border border-blue-100 flex items-center justify-center text-blue-600 mb-3">
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-bold text-sm text-slate-900">{agent.title}</h3>
                <p className="text-xs text-slate-600 mt-1 leading-relaxed font-medium">{agent.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Pre-Loaded Demo Credentials Card */}
      <section className="px-4 py-8 sm:px-6 lg:px-8 max-w-4xl mx-auto">
        <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs">
          <div className="flex items-center gap-2 mb-4 pb-3 border-b border-slate-100">
            <Award className="w-5 h-5 text-blue-600" />
            <h3 className="font-bold text-sm text-slate-900">Pre-Configured Demonstration Accounts</h3>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="text-purple-700 font-bold block mb-1">SYSTEM ADMINISTRATOR</span>
              <p className="text-slate-800 font-mono">admin@cois.health</p>
              <p className="text-slate-500 font-mono mt-0.5">Password: Admin123!</p>
            </div>
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="text-blue-700 font-bold block mb-1">ATTENDING PHYSICIAN</span>
              <p className="text-slate-800 font-mono">doctor@cois.health</p>
              <p className="text-slate-500 font-mono mt-0.5">Password: Doctor123!</p>
            </div>
            <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="text-emerald-700 font-bold block mb-1">PATIENT PORTAL</span>
              <p className="text-slate-800 font-mono">patient@cois.health</p>
              <p className="text-slate-500 font-mono mt-0.5">Password: Patient123!</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
