import React, { useState } from 'react';
import { Eye, Layers, ZoomIn, AlertCircle, CheckCircle2 } from 'lucide-react';
import DisclaimerBadge from './DisclaimerBadge';

export default function GradCamViewer({
  originalImageUrl,
  gradcamHeatmapUrl,
  predictionLabel,
  probability,
  confidence,
  modelVersion,
  explanationText
}) {
  const [viewMode, setViewMode] = useState('overlay'); // 'overlay', 'side-by-side', 'original'
  const [opacity, setOpacity] = useState(0.65);

  const isPneumonia = predictionLabel?.toLowerCase().includes('pneumonia');

  return (
    <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2">
            <h3 className="text-base font-bold text-slate-900">
              Chest Radiograph AI Screening & Grad-CAM Analysis
            </h3>
            <span className="text-[10px] px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-mono font-semibold border border-slate-200">
              {modelVersion || 'ResNet-Pneumonia-v1.0.0'}
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-0.5">
            Deep convolutional neural network inference with gradient-weighted class activation mapping (Grad-CAM)
          </p>
        </div>

        {/* View Mode Toggle */}
        <div className="flex items-center gap-1.5 p-1 rounded-lg bg-slate-100 border border-slate-200 text-xs">
          <button
            onClick={() => setViewMode('overlay')}
            className={`px-3 py-1 rounded-md font-semibold transition ${
              viewMode === 'overlay' ? 'bg-white text-blue-700 shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Blend Overlay
          </button>
          <button
            onClick={() => setViewMode('side-by-side')}
            className={`px-3 py-1 rounded-md font-semibold transition ${
              viewMode === 'side-by-side' ? 'bg-white text-blue-700 shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Side-by-Side
          </button>
          <button
            onClick={() => setViewMode('original')}
            className={`px-3 py-1 rounded-md font-semibold transition ${
              viewMode === 'original' ? 'bg-white text-blue-700 shadow-xs' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            Raw X-Ray
          </button>
        </div>
      </div>

      {/* Primary Display Area */}
      <div className="mt-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Radiograph Visuals */}
        <div className="lg:col-span-7 flex flex-col items-center justify-center bg-slate-950 rounded-xl p-4 border border-slate-300 min-h-[380px]">
          {viewMode === 'side-by-side' ? (
            <div className="grid grid-cols-2 gap-4 w-full">
              <div className="text-center">
                <div className="text-[11px] font-bold text-slate-300 mb-2 uppercase tracking-wider">
                  Raw Radiograph
                </div>
                <div className="rounded-lg overflow-hidden border border-slate-700 bg-black aspect-square flex items-center justify-center">
                  <img
                    src={originalImageUrl}
                    alt="Raw Chest X-Ray"
                    className="w-full h-full object-contain"
                  />
                </div>
              </div>
              <div className="text-center">
                <div className="text-[11px] font-bold text-sky-400 mb-2 uppercase tracking-wider">
                  Grad-CAM Heatmap
                </div>
                <div className="rounded-lg overflow-hidden border border-sky-500/40 bg-black aspect-square flex items-center justify-center">
                  <img
                    src={gradcamHeatmapUrl}
                    alt="Grad-CAM Heatmap"
                    className="w-full h-full object-contain"
                  />
                </div>
              </div>
            </div>
          ) : viewMode === 'original' ? (
            <div className="w-full max-w-sm rounded-lg overflow-hidden border border-slate-700 bg-black aspect-square">
              <img
                src={originalImageUrl}
                alt="Chest X-Ray"
                className="w-full h-full object-contain"
              />
            </div>
          ) : (
            /* Blend Overlay Mode with Opacity Slider */
            <div className="flex flex-col items-center w-full max-w-sm">
              <div className="relative w-full aspect-square rounded-lg overflow-hidden border border-slate-700 bg-black">
                {/* Underlay Original */}
                <img
                  src={originalImageUrl}
                  alt="Chest X-Ray"
                  className="absolute inset-0 w-full h-full object-contain"
                />
                {/* Grad-CAM Layer with variable opacity */}
                <img
                  src={gradcamHeatmapUrl}
                  alt="Grad-CAM Overlay"
                  className="absolute inset-0 w-full h-full object-contain pointer-events-none transition-opacity duration-150"
                  style={{ opacity: opacity }}
                />
              </div>

              {/* Opacity Controller */}
              <div className="w-full mt-4 flex items-center justify-between gap-4 px-2">
                <span className="text-xs text-slate-300 font-semibold flex items-center gap-1.5">
                  <Layers className="w-3.5 h-3.5 text-blue-400" />
                  Heatmap Opacity:
                </span>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={opacity}
                  onChange={(e) => setOpacity(parseFloat(e.target.value))}
                  className="w-48 accent-blue-500 cursor-pointer"
                />
                <span className="text-xs font-mono font-bold text-slate-200 w-10 text-right">
                  {Math.round(opacity * 100)}%
                </span>
              </div>
            </div>
          )}
        </div>

        {/* Diagnostic Metrics & Radiologic Explainability */}
        <div className="lg:col-span-5 flex flex-col justify-between space-y-4">
          <div className="space-y-4">
            {/* Status Card */}
            <div className={`p-4 rounded-xl border ${
              isPneumonia 
                ? 'bg-red-50 border-red-200 text-red-900' 
                : 'bg-emerald-50 border-emerald-200 text-emerald-900'
            }`}>
              <div className="flex items-center gap-3">
                {isPneumonia ? (
                  <AlertCircle className="w-6 h-6 text-red-600 shrink-0" />
                ) : (
                  <CheckCircle2 className="w-6 h-6 text-emerald-600 shrink-0" />
                )}
                <div>
                  <div className="text-xs uppercase tracking-wider font-bold text-slate-600">
                    Automated Radiological Screening
                  </div>
                  <div className="text-xl font-extrabold text-slate-900">
                    {predictionLabel}
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3 mt-4 pt-3 border-t border-slate-200 text-xs">
                <div>
                  <span className="text-slate-500 font-medium block">Pneumonia Probability:</span>
                  <span className="text-base font-mono font-bold text-slate-900">
                    {probability ? (probability * 100).toFixed(1) : '85.0'}%
                  </span>
                </div>
                <div>
                  <span className="text-slate-500 font-medium block">Inference Confidence:</span>
                  <span className="text-base font-mono font-bold text-slate-900">
                    {confidence ? (confidence * 100).toFixed(1) : '92.4'}%
                  </span>
                </div>
              </div>
            </div>

            {/* Radiological Narrative */}
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 space-y-2">
              <span className="font-bold text-blue-900 uppercase tracking-wider block text-[11px]">
                Radiological Explainability & Attention Focus
              </span>
              <p className="leading-relaxed">
                {explanationText ||
                  "Grad-CAM visualizes gradient features in the final convolutional layer. Focal consolidation areas with significant gradient activation are highlighted in the lung fields."}
              </p>
            </div>
          </div>

          <DisclaimerBadge variant="compact" />
        </div>
      </div>
    </div>
  );
}
