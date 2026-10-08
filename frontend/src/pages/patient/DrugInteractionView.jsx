import React, { useState } from 'react';
import { Pill, AlertTriangle, ShieldCheck, Plus, X, ArrowRight, Loader2 } from 'lucide-react';
import api from '../../api/client';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function DrugInteractionView() {
  const [medications, setMedications] = useState([]);
  const [newMed, setNewMed] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const addMedication = (name) => {
    const trimmed = name.trim();
    if (trimmed && !medications.some(m => m.toLowerCase() === trimmed.toLowerCase())) {
      setMedications([...medications, trimmed]);
      setNewMed('');
    }
  };

  const removeMedication = (index) => {
    setMedications(medications.filter((_, idx) => idx !== index));
  };

  const handleCheck = async (e) => {
    if (e) e.preventDefault();
    if (medications.length < 2) {
      alert('Please add at least 2 medications to check for drug-drug interactions.');
      return;
    }

    setLoading(true);
    try {
      const res = await api.post('/ai/drug-interaction', { medications });
      setResult(res.data);
    } catch (err) {
      console.error("Interaction check failed:", err);
      alert("Failed to evaluate drug interactions.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Pill className="w-6 h-6 text-amber-600" />
            Medication Safety & Drug-Drug Interaction Checker
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Screen multi-drug regimens against verified adverse pharmacology interactions and metabolic competition pathways
          </p>
        </div>
      </div>

      <DisclaimerBadge variant="compact" />

      {/* Medication Entry Box */}
      <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
        <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
          Current Medication Regimen ({medications.length} Drugs)
        </h3>

        {/* Chips */}
        <div className="flex flex-wrap gap-2 min-h-[42px] p-3 rounded-lg bg-slate-50 border border-slate-200">
          {medications.map((med, idx) => (
            <span
              key={idx}
              className="inline-flex items-center gap-1.5 px-3 py-1 rounded-md text-xs font-semibold bg-blue-50 text-blue-800 border border-blue-200"
            >
              {med}
              <button
                type="button"
                onClick={() => removeMedication(idx)}
                className="hover:text-red-700 text-slate-400"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </span>
          ))}
        </div>

        {/* Input Bar */}
        <div className="flex gap-3">
          <input
            type="text"
            value={newMed}
            onChange={(e) => setNewMed(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); addMedication(newMed); } }}
            placeholder="Type medication name (e.g. Warfarin, Aspirin, Ibuprofen, Simvastatin) and press Enter"
            className="w-full text-xs px-3.5 py-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          />
          <button
            type="button"
            onClick={() => addMedication(newMed)}
            className="shrink-0 px-4 py-2 rounded-lg text-xs font-semibold bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 transition flex items-center gap-1 shadow-xs"
          >
            <Plus className="w-4 h-4" /> Add
          </button>
        </div>

        {/* Quick Suggestion Chips */}
        <div className="flex flex-wrap items-center gap-1.5 text-xs text-slate-500">
          <span className="text-[11px] font-semibold">Common Prescriptions:</span>
          {['Warfarin', 'Aspirin', 'Ibuprofen', 'Simvastatin', 'Clarithromycin', 'Furosemide'].map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => addMedication(s)}
              className="text-[11px] px-2 py-0.5 rounded-md bg-slate-50 border border-slate-200 text-slate-700 hover:border-blue-400 hover:bg-blue-50/50 transition font-medium"
            >
              + {s}
            </button>
          ))}
        </div>

        <button
          onClick={handleCheck}
          disabled={loading}
          className="w-full py-2.5 px-4 rounded-lg text-xs font-bold bg-amber-500 text-slate-900 hover:bg-amber-400 shadow-xs transition flex items-center justify-center gap-2 mt-2"
        >
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Evaluating Clinical Pharmacology Rules...
            </>
          ) : (
            <>
              Check Medication Safety
              <ArrowRight className="w-4 h-4" />
            </>
          )}
        </button>
      </div>

      {/* Results Box */}
      {result && (
        <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-6">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <div>
              <span className="text-xs font-bold text-slate-500 uppercase tracking-wider block">
                Safety Screening Summary
              </span>
              <h2 className="text-lg font-bold text-slate-900 mt-0.5">
                {result.interactions_found_count > 0 ? `${result.interactions_found_count} Adverse Interactions Flagged` : 'No Severe Drug Interactions Identified'}
              </h2>
            </div>
            <span className={`px-3 py-1 rounded-full text-xs font-bold border ${
              result.safety_status.includes('CRITICAL')
                ? 'bg-red-50 text-red-700 border-red-200'
                : result.safety_status.includes('MAJOR')
                ? 'bg-amber-50 text-amber-700 border-amber-200'
                : 'bg-emerald-50 text-emerald-700 border-emerald-200'
            }`}>
              {result.safety_status.replace(/_/g, ' ')}
            </span>
          </div>

          <div className="space-y-3">
            {result.interactions.map((item, idx) => (
              <div key={idx} className="p-4 rounded-lg bg-slate-50 border border-slate-200 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-sm text-slate-900 flex items-center gap-1.5">
                    <AlertTriangle className="w-4 h-4 text-amber-600" />
                    {item.drug_a} + {item.drug_b}
                  </span>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-50 text-amber-800 border border-amber-200">
                    {item.severity}
                  </span>
                </div>
                <p className="text-xs text-slate-700 font-medium">
                  <strong className="text-slate-900">Mechanism:</strong> {item.mechanism}
                </p>
                <div className="p-2.5 rounded-md bg-blue-50 border border-blue-100 text-xs text-blue-900 font-medium">
                  <strong>Clinical Action:</strong> {item.clinical_recommendation}
                </div>
              </div>
            ))}
          </div>

          <DisclaimerBadge />
        </div>
      )}
    </div>
  );
}
