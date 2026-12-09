import React, { useState, useEffect } from 'react';
import { ScanEye, UploadCloud, AlertCircle, Loader2, ArrowRight, History, User } from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';
import GradCamViewer from '../../components/GradCamViewer';

export default function XRayView() {
  const { user } = useAuth();
  const isClinician = user?.role === 'DOCTOR' || user?.role === 'ADMIN';
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [xrayResult, setXrayResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [patients, setPatients] = useState([]);
  const [selectedPatientId, setSelectedPatientId] = useState(user?.patient_profile_id || '');
  const [error, setError] = useState('');

  useEffect(() => {
    if (!isClinician && user?.patient_profile_id) {
      setSelectedPatientId(user.patient_profile_id);
    }
  }, [user, isClinician]);

  useEffect(() => {
    const fetchPatients = async () => {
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
    fetchPatients();
  }, [isClinician]);

  const fetchHistory = async (pid) => {
    try {
      const params = pid ? { patient_id: pid, limit: 8 } : { limit: 8 };
      const res = await api.get('/ai/xray/history', { params });
      setHistory(res.data || []);
      if (!xrayResult && res.data?.length > 0) {
        setXrayResult(res.data[0]);
      }
    } catch (err) {
      console.error("Failed to fetch X-Ray history:", err);
    }
  };

  useEffect(() => {
    if (selectedPatientId || !isClinician) {
      fetchHistory(selectedPatientId);
    }
  }, [selectedPatientId, isClinician]);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a chest radiograph image (PNG/JPG).');
      return;
    }

    const patientId = isClinician ? selectedPatientId : user?.patient_profile_id;
    if (!patientId) {
      setError('Patient profile not selected.');
      return;
    }

    setLoading(true);
    setError('');

    const formData = new FormData();
    formData.append('file', file);
    formData.append('patient_id', patientId);

    try {
      const res = await api.post('/ai/xray', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setXrayResult(res.data);
      fetchHistory(patientId);
    } catch (err) {
      console.error("X-Ray inference error:", err);
      setError(err.response?.data?.detail || "Chest radiograph analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <ScanEye className="w-6 h-6 text-blue-600" />
            Chest Radiograph Screening & Grad-CAM Visualizer
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Automated screening for pulmonary consolidation and airspace opacities with visual explainability maps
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
            onChange={(e) => { setSelectedPatientId(e.target.value); setXrayResult(null); }}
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

      {error && (
        <div className="p-3.5 rounded-lg bg-red-50 border border-red-200 text-red-700 text-xs flex items-center gap-2 font-medium">
          <AlertCircle className="w-4 h-4 shrink-0 text-red-600" />
          <span>{error}</span>
        </div>
      )}

      {/* Upload Box */}
      <form onSubmit={handleUpload} className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="w-full">
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              Upload Chest X-Ray (AP / PA View)
            </label>
            <input
              type="file"
              accept="image/*"
              onChange={(e) => setFile(e.target.files?.[0] || null)}
              className="w-full text-xs text-slate-600 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border file:border-slate-300 file:text-xs file:font-semibold file:bg-slate-50 file:text-slate-700 hover:file:bg-slate-100 cursor-pointer"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full sm:w-auto shrink-0 py-2.5 px-5 rounded-lg text-xs font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center justify-center gap-2"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Analyzing Radiograph...
              </>
            ) : (
              <>
                Run X-Ray Screening
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </div>
      </form>

      {/* Previous Studies Strip */}
      {history.length > 0 && (
        <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs">
          <span className="text-slate-500 flex items-center gap-1 font-semibold shrink-0">
            <History className="w-3.5 h-3.5 text-blue-600" />
            Screening History:
          </span>
          {history.map((item) => {
            const active = xrayResult?.image_id === item.image_id;
            return (
              <button
                key={item.image_id}
                onClick={() => setXrayResult(item)}
                className={`px-3 py-1.5 rounded-lg shrink-0 border text-[11px] font-medium transition ${
                  active
                    ? 'bg-blue-50 text-blue-700 border-blue-200 font-bold'
                    : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
                }`}
              >
                #{item.image_id} • {item.analysis.prediction_label} ({item.upload_date})
              </button>
            );
          })}
        </div>
      )}

      {/* Render Grad-CAM Viewer Component */}
      {xrayResult && (
        <GradCamViewer
          originalImageUrl={xrayResult.original_image_url}
          gradcamHeatmapUrl={xrayResult.gradcam_heatmap_url}
          predictionLabel={xrayResult.analysis.prediction_label}
          probability={xrayResult.analysis.probability}
          confidence={xrayResult.analysis.confidence}
          modelVersion={xrayResult.analysis.model_version}
          explanationText={xrayResult.analysis.radiological_interpretation}
        />
      )}
    </div>
  );
}
