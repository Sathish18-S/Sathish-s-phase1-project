import React, { useState, useEffect } from 'react';
import { Activity, ShieldCheck, ArrowRight, BarChart2, AlertCircle, CheckCircle2, Loader2, History, User } from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function DiseasePredictionView() {
  const { user } = useAuth();
  const isClinician = user?.role === 'DOCTOR' || user?.role === 'ADMIN';
  const [diseaseType, setDiseaseType] = useState('diabetes');
  const [loading, setLoading] = useState(false);
  const [predictionResult, setPredictionResult] = useState(null);
  const [patients, setPatients] = useState([]);
  const [selectedPatientId, setSelectedPatientId] = useState(user?.patient_profile_id || '');
  const [history, setHistory] = useState([]);

  useEffect(() => {
    if (!isClinician && user?.patient_profile_id) {
      setSelectedPatientId(user.patient_profile_id);
    }
  }, [user, isClinician]);

  useEffect(() => {
    const init = async () => {
      if (isClinician) {
        try {
          const res = await api.get('/doctors/patients');
          setPatients(res.data || []);
          if (res.data?.length > 0 && !selectedPatientId) {
            setSelectedPatientId(res.data[0].patient_id);
          }
        } catch (err) {
          console.error("Failed to fetch patients:", err);
        }
      }
    };
    init();
  }, [isClinician]);

  const fetchHistory = async (pid) => {
    try {
      const params = pid ? { patient_id: pid, limit: 6 } : { limit: 6 };
      const res = await api.get('/ai/predictions/history', { params });
      setHistory(res.data || []);
    } catch (err) {
      console.error("Failed to fetch prediction history:", err);
    }
  };

  useEffect(() => {
    if (selectedPatientId || !isClinician) {
      fetchHistory(selectedPatientId);
    }
  }, [selectedPatientId, isClinician]);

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
      const patientId = isClinician ? parseInt(selectedPatientId) : user?.patient_profile_id;
      if (!patientId) {
        alert("Please select a patient profile first.");
        setLoading(false);
        return;
      }
      const res = await api.post('/ai/predict', {
        patient_id: patientId,
        disease_type: diseaseType,
        features: features
      });
      setPredictionResult(res.data);
      fetchHistory(patientId);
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

      {isClinician && (
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-700">
            <User className="w-4 h-4 text-blue-600" />
            <span>Target Patient Record:</span>
          </div>
          <select
            value={selectedPatientId}
            onChange={(e) => setSelectedPatientId(e.target.value)}
            className="text-xs font-semibold px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500 min-w-[260px]"
          >
            {patients.map((p) => (
              <option key={p.patient_id} value={p.patient_id}>
                {p.full_name} (ID #{p.patient_id} • {p.current_risk_tier})
              </option>
            ))}
          </select>
        </div>
      )}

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

        {/* Diabetes Inputs (7 features) */}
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
              <label className="block text-xs font-medium text-slate-700 mb-1">Skin Thickness (mm)</label>
              <input
                type="number"
                value={diabetesFeatures.skin_thickness}
                onChange={(e) => setDiabetesFeatures({ ...diabetesFeatures, skin_thickness: parseFloat(e.target.value) || 0 })}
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
              <label className="block text-xs font-medium text-slate-700 mb-1">Diabetes Pedigree Function</label>
              <input
                type="number"
                step="0.01"
                value={diabetesFeatures.dpf}
                onChange={(e) => setDiabetesFeatures({ ...diabetesFeatures, dpf: parseFloat(e.target.value) || 0 })}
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

        {/* Heart Inputs (11 features) */}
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
              <label className="block text-xs font-medium text-slate-700 mb-1">Biological Sex</label>
              <select
                value={heartFeatures.sex}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, sex: parseInt(e.target.value) })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              >
                <option value={1}>Male (1)</option>
                <option value={0}>Female (0)</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Chest Pain Type (0-3)</label>
              <select
                value={heartFeatures.chest_pain_type}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, chest_pain_type: parseInt(e.target.value) })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              >
                <option value={0}>0: Typical Angina</option>
                <option value={1}>1: Atypical Angina</option>
                <option value={2}>2: Non-Anginal Pain</option>
                <option value={3}>3: Asymptomatic</option>
              </select>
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
              <label className="block text-xs font-medium text-slate-700 mb-1">Fasting BS &gt; 120 mg/dL</label>
              <select
                value={heartFeatures.fasting_bs}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, fasting_bs: parseInt(e.target.value) })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              >
                <option value={0}>No (0)</option>
                <option value={1}>Yes (1)</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Resting ECG (0-2)</label>
              <select
                value={heartFeatures.resting_ecg}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, resting_ecg: parseInt(e.target.value) })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              >
                <option value={0}>0: Normal</option>
                <option value={1}>1: ST-T Wave Abnormality</option>
                <option value={2}>2: LV Hypertrophy</option>
              </select>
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
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Exercise Induced Angina</label>
              <select
                value={heartFeatures.exercise_angina}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, exercise_angina: parseInt(e.target.value) })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              >
                <option value={0}>No (0)</option>
                <option value={1}>Yes (1)</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">ST Depression (Oldpeak)</label>
              <input
                type="number"
                step="0.1"
                value={heartFeatures.oldpeak}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, oldpeak: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">ST Slope (0-2)</label>
              <select
                value={heartFeatures.st_slope}
                onChange={(e) => setHeartFeatures({ ...heartFeatures, st_slope: parseInt(e.target.value) })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              >
                <option value={0}>0: Upsloping</option>
                <option value={1}>1: Flat</option>
                <option value={2}>2: Downsloping</option>
              </select>
            </div>
          </div>
        )}

        {/* CKD Inputs (11 features) */}
        {diseaseType === 'ckd' && (
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Age (Years)</label>
              <input
                type="number"
                value={ckdFeatures.age}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, age: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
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
              <label className="block text-xs font-medium text-slate-700 mb-1">Specific Gravity</label>
              <input
                type="number"
                step="0.005"
                value={ckdFeatures.specific_gravity}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, specific_gravity: parseFloat(e.target.value) || 1.015 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Urine Albumin (0-5)</label>
              <input
                type="number"
                min="0"
                max="5"
                value={ckdFeatures.albumin}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, albumin: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Urine Sugar (0-5)</label>
              <input
                type="number"
                min="0"
                max="5"
                value={ckdFeatures.sugar}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, sugar: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Random Glucose (mg/dL)</label>
              <input
                type="number"
                value={ckdFeatures.blood_glucose_random}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, blood_glucose_random: parseFloat(e.target.value) || 0 })}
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
              <label className="block text-xs font-medium text-slate-700 mb-1">Serum Sodium (mEq/L)</label>
              <input
                type="number"
                value={ckdFeatures.sodium}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, sodium: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Serum Potassium (mEq/L)</label>
              <input
                type="number"
                step="0.1"
                value={ckdFeatures.potassium}
                onChange={(e) => setCkdFeatures({ ...ckdFeatures, potassium: parseFloat(e.target.value) || 0 })}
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

        {/* Liver Inputs (10 features) */}
        {diseaseType === 'liver' && (
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Age (Years)</label>
              <input
                type="number"
                value={liverFeatures.age}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, age: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Gender</label>
              <select
                value={liverFeatures.gender}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, gender: parseInt(e.target.value) })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              >
                <option value={1}>Male (1)</option>
                <option value={0}>Female (0)</option>
              </select>
            </div>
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
              <label className="block text-xs font-medium text-slate-700 mb-1">Direct Bilirubin (mg/dL)</label>
              <input
                type="number"
                step="0.1"
                value={liverFeatures.direct_bilirubin}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, direct_bilirubin: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Alkaline Phosphatase (U/L)</label>
              <input
                type="number"
                value={liverFeatures.alkaline_phosphotase}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, alkaline_phosphotase: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">ALT / SGPT (U/L)</label>
              <input
                type="number"
                value={liverFeatures.alamine_aminotransferase}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, alamine_aminotransferase: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">AST / SGOT (U/L)</label>
              <input
                type="number"
                value={liverFeatures.aspartate_aminotransferase}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, aspartate_aminotransferase: parseFloat(e.target.value) || 0 })}
                className="w-full text-xs px-3 py-2 rounded-lg bg-white border border-slate-300 text-slate-900 focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Total Proteins (g/dL)</label>
              <input
                type="number"
                step="0.1"
                value={liverFeatures.total_proteins}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, total_proteins: parseFloat(e.target.value) || 0 })}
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
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Albumin / Globulin Ratio</label>
              <input
                type="number"
                step="0.01"
                value={liverFeatures.albumin_and_globulin_ratio}
                onChange={(e) => setLiverFeatures({ ...liverFeatures, albumin_and_globulin_ratio: parseFloat(e.target.value) || 0 })}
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

      {/* Historical Predictions */}
      {history.length > 0 && (
        <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-3">
          <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-2">
            <History className="w-4 h-4 text-blue-600" />
            Recent Risk Assessment History
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {history.map((h) => (
              <div key={h.id} className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs flex items-center justify-between gap-3">
                <div>
                  <span className="font-bold text-slate-900 block">{h.model_name}</span>
                  <span className="text-[11px] text-slate-500 font-medium">{h.prediction_label} • {h.created_at}</span>
                </div>
                <span className="font-mono font-bold text-blue-700 bg-blue-50 px-2.5 py-1 rounded border border-blue-200 shrink-0">
                  {(h.probability * 100).toFixed(1)}%
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
