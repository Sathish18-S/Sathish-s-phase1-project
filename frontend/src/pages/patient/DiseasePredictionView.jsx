import React, { useState } from 'react';
import { Activity, ShieldCheck, ArrowRight, BarChart2, AlertCircle, CheckCircle2, Loader2 } from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function DiseasePredictionView() {
  const { user } = useAuth();
  const [diseaseType, setDiseaseType] = useState('diabetes');
  const [loading, setLoading] = useState(false);
  const [predictionResult, setPredictionResult] = useState(null);

  // Form feature states
  const [diabetesFeatures, setDiabetesFeatures] = useState({
    glucose: 145, blood_pressure: 82, skin_thickness: 28, insulin: 125, bmi: 31.4, dpf: 0.65, age: 48
  });

  const [heartFeatures, setHeartFeatures] = useState({
    age: 56, sex: 1, chest_pain_type: 2, resting_bp: 140, cholesterol: 245,
    fasting_bs: 1, resting_ecg: 1, max_hr: 140, exercise_angina: 1, oldpeak: 1.5, st_slope: 1
  });

  const [ckdFeatures, setCkdFeatures] = useState({
    age: 58, blood_pressure: 80, specific_gravity: 1.015, albumin: 2, sugar: 1,
    blood_glucose_random: 160, blood_urea: 48, serum_creatinine: 1.4, sodium: 136, potassium: 4.8, hemoglobin: 11.8
  });

  const [liverFeatures, setLiverFeatures] = useState({
    age: 52, gender: 1, total_bilirubin: 2.1, direct_bilirubin: 0.9, alkaline_phosphotase: 280,
    alamine_aminotransferase: 62, aspartate_aminotransferase: 58, total_proteins: 6.2, albumin: 2.9, albumin_and_globulin_ratio: 0.88
  });

  const handlePredict = async (e) => {
    e.preventDefault();
    setLoading(true);
    setPredictionResult(null);

    let features = {};
    if (diseaseType === 'diabetes') features = diabetesFeatures;
    else if (diseaseType === 'heart') features = heartFeatures;
    else if (diseaseType === 'ckd') features = ckdFeatures;
    else features = liverFeatures;

    try {
      const patientId = user?.patient_profile_id || 1;
      const res = await api.post('/ai/predict', {
        patient_id: patientId,
        disease_type: diseaseType,
        features: features
      });
      setPredictionResult(res.data);
    } catch (err) {
      console.error("Prediction error:", err);
      alert(err.response?.data?.detail || "Prediction request failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Activity className="w-6 h-6 text-blue-600" />
            Diagnostic Risk Assessment Models
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Clinical machine learning models trained on medical benchmark datasets with explainable AI feature attribution
          </p>
        </div>
      </div>

      <DisclaimerBadge variant="compact" />

      {/* Disease Model Selector Tabs */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 p-1.5 rounded-xl bg-white border border-slate-200 shadow-xs">
        {[
          { id: 'diabetes', name: 'Diabetes Mellitus', benchmark: 'PIMA Benchmark' },
          { id: 'heart', name: 'Coronary Heart Disease', benchmark: 'Cleveland Heart' },
          { id: 'ckd', name: 'Chronic Kidney Disease', benchmark: 'UCI CKD Cohort' },
          { id: 'liver', name: 'Hepatic / Liver Disease', benchmark: 'ILPD Benchmark' },
        ].map((m) => (
          <button
            key={m.id}
            onClick={() => { setDiseaseType(m.id); setPredictionResult(null); }}
            className={`p-3 rounded-lg text-left transition ${
              diseaseType === m.id
                ? 'bg-blue-50 text-blue-700 border border-blue-200 shadow-xs font-bold'
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
            }`}
          >
            <div className="text-xs font-semibold">{m.name}</div>
            <div className={`text-[10px] mt-0.5 ${diseaseType === m.id ? 'text-blue-600' : 'text-slate-400'}`}>
              {m.benchmark}
            </div>
          </button>
        ))}
      </div>

      {/* Input Parameters Form */}
      <form onSubmit={handlePredict} className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-6">
        <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
          Input Physiological Biomarkers ({diseaseType.toUpperCase()})
        </h3>

        {/* Diabetes Inputs */}
        {diseaseType === 'diabetes' && (
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Fasting Glucose (mg/dL)</label>
              <input
                type="number"
                value={diabetesFeatures.glucose}
                onChange={(e) => setDiabetesFeatures({ ...diabetesFeatures, glucose: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Diastolic BP (mmHg)</label>
              <input
                type="number"
                value={diabetesFeatures.blood_pressure}
                onChange={(e) => setDiabetesFeatures({ ...diabetesFeatures, blood_pressure: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Body Mass Index (BMI)</label>
              <input
                type="number"
                step="0.1"
                value={diabetesFeatures.bmi}
                onChange={(e) => setDiabetesFeatures({ ...diabetesFeatures, bmi: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Insulin (μU/mL)</label>
              <input
                type="number"
                value={diabetesFeatures.insulin}
                onChange={(e) => setDiabetesFeatures({ ...diabetesFeatures, insulin: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Age (Years)</label>
              <input
                type="number"
                value={diabetesFeatures.age}
                onChange={(e) => setDiabetesFeatures({ ...diabetesFeatures, age: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        )}

        {/* Heart Inputs */}
        {diseaseType === 'heart' && (
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Age (Years)</label>
              <input
                type="number"
                value={heartFeatures.age}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, age: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Resting BP (mmHg)</label>
              <input
                type="number"
                value={heartFeatures.resting_bp}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, resting_bp: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Serum Cholesterol (mg/dL)</label>
              <input
                type="number"
                value={heartFeatures.cholesterol}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, cholesterol: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Max Heart Rate (bpm)</label>
              <input
                type="number"
                value={heartFeatures.max_hr}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, max_hr: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        )}

        {/* CKD Inputs */}
        {diseaseType === 'ckd' && (
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Blood Pressure (mmHg)</label>
              <input
                type="number"
                value={ckdFeatures.blood_pressure}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, blood_pressure: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Serum Creatinine (mg/dL)</label>
              <input
                type="number"
                step="0.1"
                value={ckdFeatures.serum_creatinine}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, serum_creatinine: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Blood Urea (mg/dL)</label>
              <input
                type="number"
                value={ckdFeatures.blood_urea}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, blood_urea: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Hemoglobin (g/dL)</label>
              <input
                type="number"
                step="0.1"
                value={ckdFeatures.hemoglobin}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, hemoglobin: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        )}

        {/* Liver Inputs */}
        {diseaseType === 'liver' && (
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Total Bilirubin (mg/dL)</label>
              <input
                type="number"
                step="0.1"
                value={liverFeatures.total_bilirubin}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, total_bilirubin: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Alkaline Phosphatase</label>
              <input
                type="number"
                value={liverFeatures.alkaline_phosphotase}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, alkaline_phosphotase: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">ALT (SGPT)</label>
              <input
                type="number"
                value={liverFeatures.alamine_aminotransferase}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, alamine_aminotransferase: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Serum Albumin (g/dL)</label>
              <input
                type="number"
                step="0.1"
                value={liverFeatures.albumin}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, albumin: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full py-2.5 px-4 rounded-lg text-xs font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Computing Risk Stratification & Feature Attributions...
            </>
          ) : (
            <>
              Run Diagnostic Model
              <ArrowRight className="w-4 h-4" />
            </>
          )}
        </button>
      </form>

      {/* Prediction & Explainability Results */}
      {predictionResult && (
        <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-100">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-blue-700">
                Model Inference • {predictionResult.prediction.model_name} ({predictionResult.prediction.model_version})
              </span>
              <h2 className="text-xl font-bold text-slate-900 mt-1">
                {predictionResult.prediction.prediction_label}
              </h2>
            </div>
            <div className="text-right">
              <span className="text-xs text-slate-500 block font-medium">Estimated Risk:</span>
              <span className="text-2xl font-mono font-black text-blue-700">
                {(predictionResult.prediction.probability * 100).toFixed(1)}%
              </span>
            </div>
          </div>

          {/* Explainability Breakdown */}
          <div className="space-y-4">
            <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-blue-600" />
              Clinical Explainability & Feature Contribution
            </h3>

            <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-700 leading-relaxed font-medium">
              {predictionResult.explainability.clinician_explanation}
            </div>

            {/* Feature Weights Chart */}
            <div className="space-y-2">
              <span className="text-xs text-slate-500 font-semibold">Primary Contributing Factors:</span>
              {predictionResult.explainability.top_contributing_features?.map((f, i) => (
                <div key={i} className="p-3 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-between text-xs">
                  <span className="font-semibold text-slate-900 capitalize">
                    {f.feature.replace(/_/g, ' ')}
                  </span>
                  <div className="flex items-center gap-3">
                    <span className="font-mono text-slate-500">Val: {f.input_value}</span>
                    <span className="font-mono font-bold text-blue-700 bg-blue-50 px-2 py-0.5 rounded border border-blue-100">Weight: +{f.importance_weight}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <DisclaimerBadge />
        </div>
      )}
    </div>
  );
}
