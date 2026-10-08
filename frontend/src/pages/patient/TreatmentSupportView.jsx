import React, { useState } from 'react';
import { BookOpen, ShieldCheck, CheckCircle2, AlertTriangle, ArrowRight } from 'lucide-react';
import api from '../../api/client';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function TreatmentSupportView() {
  const [selectedCondition, setSelectedCondition] = useState('diabetes');
  const [guidelines, setGuidelines] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleConditionSelect = async (cond) => {
    setSelectedCondition(cond);
    setLoading(true);
    try {
      const res = await api.post('/ai/treatment-support', {
        condition: cond,
        symptoms: [],
        lab_values: {}
      });
      setGuidelines(res.data);
    } catch (err) {
      console.error("Guidelines error:", err);
    } finally {
      setLoading(false);
    }
  };

  // Load initial guidelines on mount
  React.useEffect(() => {
    handleConditionSelect('diabetes');
  }, []);

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <BookOpen className="w-6 h-6 text-blue-600" />
            Evidence-Based Clinical Guidelines & Treatment Pathways
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Curated clinical management options aligned with established consensus guidelines (ADA, ACC/AHA, KDIGO, IDSA)
          </p>
        </div>
      </div>

      <DisclaimerBadge variant="compact" />

      {/* Condition Buttons */}
      <div className="flex flex-wrap gap-2 p-1.5 rounded-xl bg-white border border-slate-200 shadow-xs text-xs">
        {[
          { id: 'diabetes', name: 'Type 2 Diabetes (ADA)' },
          { id: 'heart', name: 'Cardiovascular / HTN (ACC/AHA)' },
          { id: 'ckd', name: 'Chronic Kidney Disease (KDIGO)' },
          { id: 'pneumonia', name: 'Pneumonia / Respiratory (IDSA)' },
          { id: 'liver', name: 'Hepatic Disease (AASLD)' },
        ].map((c) => (
          <button
            key={c.id}
            onClick={() => handleConditionSelect(c.id)}
            className={`px-3.5 py-2 rounded-lg font-semibold transition ${
              selectedCondition === c.id
                ? 'bg-blue-50 text-blue-700 border border-blue-200 shadow-xs font-bold'
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
            }`}
          >
            {c.name}
          </button>
        ))}
      </div>

      {/* Guidelines Card */}
      {guidelines && (
        <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-6">
          <div className="pb-4 border-b border-slate-100">
            <span className="text-[10px] uppercase font-bold text-blue-700 tracking-wider block">
              Consensus Source
            </span>
            <h2 className="text-lg font-bold text-slate-900 mt-0.5">
              {guidelines.guideline_source}
            </h2>
          </div>

          <div className="space-y-4">
            <div>
              <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-2">
                First-Line Clinical Management Options
              </h3>
              <div className="space-y-2">
                {guidelines.first_line_considerations?.map((item, idx) => (
                  <div key={idx} className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-800 flex items-start gap-2.5 font-medium">
                    <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                    <span>{item}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 text-xs">
                <span className="font-bold text-slate-900 block mb-1">Monitoring Targets</span>
                <p className="text-slate-700 font-medium">{guidelines.monitoring_targets}</p>
              </div>

              <div className="p-4 rounded-lg bg-amber-50 border border-amber-200 text-xs">
                <span className="font-bold text-amber-900 block mb-1">Contraindication & Safety Alerts</span>
                <p className="text-slate-800 font-medium">{guidelines.contraindication_alerts}</p>
              </div>
            </div>
          </div>

          <DisclaimerBadge />
        </div>
      )}
    </div>
  );
}
