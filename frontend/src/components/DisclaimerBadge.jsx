import React from 'react';
import { AlertTriangle, ShieldCheck } from 'lucide-react';

export default function DisclaimerBadge({ className = '', variant = 'banner' }) {
  if (variant === 'compact') {
    return (
      <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-800 border border-amber-200 shadow-2xs ${className}`}>
        <AlertTriangle className="w-3.5 h-3.5 text-amber-600 shrink-0" />
        Clinical Decision Support System — Requires Licensed Physician Review
      </span>
    );
  }

  return (
    <div className={`rounded-xl border border-amber-200 bg-amber-50/70 p-4 flex items-start gap-3.5 text-slate-700 text-xs shadow-2xs ${className}`}>
      <div className="p-2 rounded-lg bg-amber-100 border border-amber-200 shrink-0 mt-0.5">
        <AlertTriangle className="w-4 h-4 text-amber-700" />
      </div>
      <div className="leading-relaxed">
        <span className="font-bold tracking-wide uppercase text-amber-900 block mb-0.5">
          Clinical Decision Support Notice
        </span>
        This system provides assistive intelligence to clinical staff and is not an autonomous diagnostic device. All patient management decisions, medication verifications, and treatment pathways require review and sign-off by a licensed medical practitioner.
      </div>
    </div>
  );
}
