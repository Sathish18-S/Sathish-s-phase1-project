import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FileText, Calendar, AlertTriangle, CheckCircle2, ChevronRight, Eye, RefreshCw, UploadCloud } from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function MedicalReportsView() {
  const { user } = useAuth();
  const isClinician = user?.role === 'DOCTOR' || user?.role === 'ADMIN';
  const [reports, setReports] = useState([]);
  const [selectedReport, setSelectedReport] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchReports = async () => {
    setLoading(true);
    try {
      const res = await api.get('/reports/');
      setReports(res.data);
      if (res.data.length > 0) {
        fetchReportDetail(res.data[0].id);
      }
    } catch (err) {
      console.error("Error fetching reports:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReports();
  }, []);

  const fetchReportDetail = async (id) => {
    try {
      const res = await api.get(`/reports/${id}`);
      setSelectedReport(res.data);
    } catch (err) {
      console.error("Error fetching report detail:", err);
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <FileText className="w-6 h-6 text-blue-600" />
            Clinical Laboratory Reports & Records
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Archived diagnostic laboratory documents with automated OCR biomarker extraction and reference interpretations
          </p>
        </div>

        <div className="flex items-center gap-2 self-start sm:self-auto">
          {!isClinician && (
            <Link
              to="/patient/upload"
              className="px-3 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-xs font-bold shadow-xs flex items-center gap-1.5 transition"
            >
              <UploadCloud className="w-3.5 h-3.5" />
              Upload Report
            </Link>
          )}
          <button
            onClick={fetchReports}
            className="px-3 py-2 bg-white hover:bg-slate-50 border border-slate-300 text-slate-700 rounded-lg text-xs font-semibold shadow-xs flex items-center gap-1.5 transition"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>
      </div>

      <DisclaimerBadge variant="compact" />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Reports List */}
        <div className="lg:col-span-4 space-y-3">
          <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
            Document Repository ({reports.length})
          </h3>
          <div className="space-y-2">
            {reports.map((r) => (
              <div
                key={r.id}
                onClick={() => fetchReportDetail(r.id)}
                className={`p-4 rounded-xl border cursor-pointer transition ${
                  selectedReport?.id === r.id
                    ? 'bg-blue-50/70 border-blue-500 shadow-xs ring-1 ring-blue-500/20'
                    : 'bg-white border-slate-200 hover:border-slate-300 hover:bg-slate-50 shadow-xs'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="space-y-1">
                    <span className="text-xs font-bold text-slate-900 block">{r.title}</span>
                    {isClinician && r.patient_name && (
                      <span className="text-[11px] font-semibold text-blue-700 block">{r.patient_name}</span>
                    )}
                    <span className="text-[11px] text-slate-500 font-medium block">{r.report_type} • {r.file_type.toUpperCase()}</span>
                    <span className="text-[10px] text-slate-400 flex items-center gap-1 font-mono">
                      <Calendar className="w-3 h-3 text-slate-400" /> {r.upload_date}
                    </span>
                  </div>
                  {r.abnormal_count > 0 ? (
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-red-50 text-red-700 border border-red-200">
                      {r.abnormal_count} abnormal
                    </span>
                  ) : (
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                      Normal
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Selected Report Details */}
        <div className="lg:col-span-8">
          {selectedReport ? (
            <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-6">
              <div className="flex items-center justify-between pb-4 border-b border-slate-100">
                <div>
                  <h2 className="text-lg font-bold text-slate-900">{selectedReport.title}</h2>
                  <span className="text-xs text-slate-500 font-medium">
                    Uploaded {selectedReport.upload_date} • {selectedReport.lab_results?.length || 0} biomarkers extracted
                  </span>
                </div>
                <span className="text-xs px-2.5 py-1 rounded-lg bg-slate-100 border border-slate-200 text-slate-700 font-mono font-bold">
                  {selectedReport.file_type.toUpperCase()}
                </span>
              </div>

              {selectedReport.raw_text_snippet && (
                <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs font-mono text-slate-700">
                  <span className="text-[10px] uppercase font-bold text-slate-500 block mb-1 font-sans">Extracted OCR Text</span>
                  <p className="whitespace-pre-line leading-relaxed">{selectedReport.raw_text_snippet}</p>
                </div>
              )}

              {/* Lab Results Table */}
              <div className="space-y-3">
                <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                  Extracted Biomarker Panel
                </h3>
                <div className="overflow-x-auto rounded-lg border border-slate-200">
                  <table className="w-full text-xs text-left border-collapse">
                    <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider text-[11px] border-b border-slate-200 font-semibold">
                      <tr>
                        <th className="px-4 py-3">Parameter</th>
                        <th className="px-4 py-3">Measured Result</th>
                        <th className="px-4 py-3">Reference Interval</th>
                        <th className="px-4 py-3">Interpretation</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 text-slate-800">
                      {selectedReport.lab_results?.map((l) => (
                        <tr key={l.id} className={l.is_abnormal ? 'bg-red-50/50' : 'hover:bg-slate-50/75'}>
                          <td className="px-4 py-3 font-semibold text-slate-900">{l.parameter_name}</td>
                          <td className="px-4 py-3 font-mono font-bold text-blue-700">{l.measured_value} {l.unit}</td>
                          <td className="px-4 py-3 text-slate-500">{l.reference_min} - {l.reference_max} {l.unit}</td>
                          <td className="px-4 py-3">
                            <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                              l.is_abnormal ? 'bg-red-100 text-red-800' : 'bg-emerald-100 text-emerald-800'
                            }`}>
                              {l.interpretation}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-xl p-12 text-center text-xs text-slate-500 border border-slate-200 shadow-xs">
              Select a report from the left panel to inspect detailed extracted values.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
