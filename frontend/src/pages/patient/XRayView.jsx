import React, { useState } from 'react';
import { ScanEye, UploadCloud, AlertCircle, Loader2, ArrowRight } from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';
import GradCamViewer from '../../components/GradCamViewer';

export default function XRayView() {
  const { user } = useAuth();
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [xrayResult, setXrayResult] = useState(null);
  const [error, setError] = useState('');

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a chest radiograph image (PNG/JPG).');
      return;
    }

    setLoading(true);
    setError('');

    const formData = new FormData();
    formData.append('file', file);
    formData.append('patient_id', user?.patient_profile_id || 1);

    try {
      const res = await api.post('/ai/xray', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setXrayResult(res.data);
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
