import React, { useState, useEffect } from 'react';
import { Activity, ShieldCheck, Database, Award, CheckCircle2, RefreshCw } from 'lucide-react';
import api from '../../api/client';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function ModelManagement() {
  const [models, setModels] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchModels = async () => {
    setLoading(true);
    try {
      const res = await api.get('/admin/models');
      setModels(res.data);
    } catch (err) {
      console.error("Error fetching models:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchModels();
  }, []);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Activity className="w-6 h-6 text-blue-600" />
            Diagnostic Model Registry & Validation Performance
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Clinical validation benchmarks, sensitivity, specificity, F1-scores, and confusion matrices for clinical decision support models
          </p>
        </div>

        <button
          onClick={fetchModels}
          className="px-3 py-2 bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 rounded-lg text-xs font-semibold shadow-xs flex items-center gap-1.5 transition self-start sm:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      <DisclaimerBadge variant="compact" />

      {/* Model Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {models.map((m, idx) => (
          <div key={idx} className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-[10px] font-mono font-bold text-blue-700 uppercase tracking-wider block">
                  {m.version} • {m.dataset}
                </span>
                <h3 className="text-base font-bold text-slate-900 mt-0.5">{m.model_name}</h3>
              </div>
              <span className="px-2.5 py-1 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                ACTIVE
              </span>
            </div>

            {/* Performance Metrics Row */}
            <div className="grid grid-cols-3 sm:grid-cols-5 gap-2 text-center">
              <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                <span className="text-[10px] text-slate-500 block font-bold">ACCURACY</span>
                <span className="text-sm font-mono font-extrabold text-slate-900">{(m.accuracy * 100).toFixed(1)}%</span>
              </div>
              <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                <span className="text-[10px] text-slate-500 block font-bold">PRECISION</span>
                <span className="text-sm font-mono font-extrabold text-slate-900">{(m.precision * 100).toFixed(1)}%</span>
              </div>
              <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                <span className="text-[10px] text-slate-500 block font-bold">RECALL</span>
                <span className="text-sm font-mono font-extrabold text-slate-900">{(m.recall * 100).toFixed(1)}%</span>
              </div>
              <div className="p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                <span className="text-[10px] text-slate-500 block font-bold">F1-SCORE</span>
                <span className="text-sm font-mono font-extrabold text-slate-900">{m.f1_score?.toFixed(3)}</span>
              </div>
              <div className="p-2.5 rounded-lg bg-blue-50 border border-blue-200 col-span-3 sm:col-span-1">
                <span className="text-[10px] text-blue-700 block font-bold">ROC-AUC</span>
                <span className="text-sm font-mono font-extrabold text-blue-800">{m.roc_auc?.toFixed(4)}</span>
              </div>
            </div>

            {/* Confusion Matrix Visualization */}
            {m.confusion_matrix && (
              <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 space-y-2 text-xs">
                <span className="text-[10px] font-bold text-slate-600 uppercase tracking-wider block">
                  Validation Test Confusion Matrix
                </span>
                <div className="grid grid-cols-2 gap-2 text-center font-mono">
                  <div className="p-2 rounded bg-white border border-emerald-200 text-emerald-800">
                    <span className="text-[10px] text-slate-500 block">True Negative (TN)</span>
                    <span className="font-bold text-sm">{m.confusion_matrix[0]?.[0]}</span>
                  </div>
                  <div className="p-2 rounded bg-white border border-rose-200 text-rose-800">
                    <span className="text-[10px] text-slate-500 block">False Positive (FP)</span>
                    <span className="font-bold text-sm">{m.confusion_matrix[0]?.[1]}</span>
                  </div>
                  <div className="p-2 rounded bg-white border border-rose-200 text-rose-800">
                    <span className="text-[10px] text-slate-500 block">False Negative (FN)</span>
                    <span className="font-bold text-sm">{m.confusion_matrix[1]?.[0]}</span>
                  </div>
                  <div className="p-2 rounded bg-white border border-emerald-200 text-emerald-800">
                    <span className="text-[10px] text-slate-500 block">True Positive (TP)</span>
                    <span className="font-bold text-sm">{m.confusion_matrix[1]?.[1]}</span>
                  </div>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
