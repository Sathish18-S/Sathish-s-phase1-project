import React, { useState, useEffect } from 'react';
import { Database, ShieldCheck, FileSpreadsheet, ExternalLink, RefreshCw } from 'lucide-react';
import api from '../../api/client';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function DatasetManagement() {
  const [datasets, setDatasets] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchDatasets = async () => {
    setLoading(true);
    try {
      const res = await api.get('/admin/datasets');
      setDatasets(res.data);
    } catch (err) {
      console.error("Error fetching datasets:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDatasets();
  }, []);

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Database className="w-6 h-6 text-blue-600" />
            Clinical Training & Benchmark Datasets
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Standard clinical reference cohorts and research data repositories utilized for decision-support algorithm benchmarking
          </p>
        </div>

        <button
          onClick={fetchDatasets}
          className="px-3 py-2 bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 rounded-lg text-xs font-semibold shadow-xs flex items-center gap-1.5 transition self-start sm:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          Refresh
        </button>
      </div>

      <DisclaimerBadge variant="compact" />

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {datasets.map((d, idx) => (
          <div key={idx} className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
            <div className="flex items-start justify-between pb-3 border-b border-slate-100">
              <div>
                <span className="text-[10px] font-bold text-blue-700 uppercase tracking-wider block">
                  {d.condition}
                </span>
                <h3 className="text-base font-bold text-slate-900 mt-0.5">{d.name}</h3>
              </div>
              <span className="text-xs px-2.5 py-1 rounded-lg bg-slate-100 border border-slate-200 text-slate-700 font-mono font-bold">
                {d.samples} Samples
              </span>
            </div>

            <div className="space-y-2 text-xs text-slate-700">
              <div className="flex justify-between py-1.5 border-b border-slate-100">
                <span className="text-slate-500 font-medium">Source Repository:</span>
                <span className="font-semibold text-slate-900">{d.source}</span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-slate-100">
                <span className="text-slate-500 font-medium">Features & Modality:</span>
                <span className="font-semibold text-slate-900">{d.features}</span>
              </div>
              <div className="flex justify-between py-1.5 border-b border-slate-100">
                <span className="text-slate-500 font-medium">License / Usage:</span>
                <span className="font-semibold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">{d.license}</span>
              </div>
              <div className="flex justify-between py-1.5">
                <span className="text-slate-500 font-medium">Evaluation Split:</span>
                <span className="font-semibold text-blue-700">{d.split}</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
