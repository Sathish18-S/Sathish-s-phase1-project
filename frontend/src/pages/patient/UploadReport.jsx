import React, { useState, useEffect } from 'react';
import { UploadCloud, FileText, CheckCircle2, AlertCircle, ArrowRight, Loader2, User } from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function UploadReport() {
  const { user } = useAuth();
  const isClinician = user?.role === 'DOCTOR' || user?.role === 'ADMIN';
  const [title, setTitle] = useState('');
  const [reportType, setReportType] = useState('LAB_PANEL');
  const [file, setFile] = useState(null);
  const [patients, setPatients] = useState([]);
  const [selectedPatientId, setSelectedPatientId] = useState(user?.patient_profile_id || '');
  const [loading, setLoading] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!isClinician && user?.patient_profile_id) {
      setSelectedPatientId(user.patient_profile_id);
    }
  }, [user, isClinician]);

  useEffect(() => {
    const loadPatients = async () => {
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
    loadPatients();
  }, [isClinician]);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      if (!title) {
        setTitle(e.target.files[0].name.replace(/\.[^/.]+$/, ""));
      }
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a PDF or image medical report file.');
      return;
    }

    if (isClinician && !selectedPatientId) {
      setError('Please select a target patient record.');
      return;
    }

    setLoading(true);
    setError('');
    setAnalysisResult(null);

    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', title || 'Clinical Laboratory Panel');
    formData.append('report_type', reportType);
    if (isClinician && selectedPatientId) {
      formData.append('patient_id', selectedPatientId);
    }

    try {
      const res = await api.post('/reports/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setAnalysisResult(res.data.analysis);
    } catch (err) {
      console.error("Upload failed:", err);
      setError(err.response?.data?.detail || "Report processing failed. Please check file format.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <UploadCloud className="w-6 h-6 text-blue-600" />
            Upload Medical & Laboratory Report
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Upload multi-format clinical documents (PDF, PNG, JPG). Optical character recognition parses biomarker panels, reference ranges, and flags clinical outliers.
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

      {/* Upload Form */}
      <form onSubmit={handleUpload} className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-5">
        {isClinician && (
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5 flex items-center gap-1.5">
              <User className="w-3.5 h-3.5 text-blue-600" />
              Target Patient Record
            </label>
            <select
              value={selectedPatientId}
              onChange={(e) => setSelectedPatientId(e.target.value)}
              className="w-full text-xs px-3.5 py-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {patients.map((p) => (
                <option key={p.patient_id} value={p.patient_id}>
                  {p.full_name} (ID #{p.patient_id} • {p.current_risk_tier})
                </option>
              ))}
            </select>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              Report Title / Description
            </label>
            <input
              type="text"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. Comprehensive Metabolic Panel"
              className="w-full text-xs px-3.5 py-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              Report Category
            </label>
            <select
              value={reportType}
              onChange={(e) => setReportType(e.target.value)}
              className="w-full text-xs px-3.5 py-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="LAB_PANEL">Metabolic / Biochemistry Panel</option>
              <option value="HEMATOLOGY">Hematology / Complete Blood Count (CBC)</option>
              <option value="LIPID_PROFILE">Lipid Profile Panel</option>
              <option value="RENAL_PANEL">Renal Function Panel</option>
              <option value="LIVER_PANEL">Hepatic Function Panel</option>
            </select>
          </div>
        </div>

        {/* File Drop Area */}
        <div className="border-2 border-dashed border-slate-300 hover:border-blue-500 rounded-xl p-8 text-center transition bg-slate-50">
          <input
            type="file"
            id="reportFileInput"
            accept=".pdf,.png,.jpg,.jpeg"
            onChange={handleFileChange}
            className="hidden"
          />
          <label htmlFor="reportFileInput" className="cursor-pointer space-y-3 block">
            <div className="w-12 h-12 rounded-xl bg-blue-50 border border-blue-200 text-blue-600 flex items-center justify-center mx-auto">
              <FileText className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs font-bold text-slate-900">
                {file ? file.name : "Click to select or drag and drop laboratory report"}
              </p>
              <p className="text-[11px] text-slate-500 mt-1">
                Supported formats: PDF, PNG, JPG, JPEG (Maximum file size: 25MB)
              </p>
            </div>
          </label>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 px-4 rounded-lg text-xs font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Parsing Document & Extracting Biomarkers...
            </>
          ) : (
            <>
              Upload & Extract Lab Data
              <ArrowRight className="w-4 h-4" />
            </>
          )}
        </button>
      </form>

      {/* Extraction Results */}
      {analysisResult && (
        <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-6">
          <div className="flex items-center justify-between pb-3 border-b border-slate-100">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-5 h-5 text-emerald-600" />
              <h3 className="font-bold text-sm text-slate-900">
                Report Parsed Successfully ({analysisResult.total_parameters_extracted} Biomarkers Identified)
              </h3>
            </div>
            <span className="text-xs font-mono font-bold px-2.5 py-1 rounded-full bg-red-50 text-red-700 border border-red-200">
              {analysisResult.abnormal_count} Abnormal Values
            </span>
          </div>

          <div className="p-4 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-700 leading-relaxed font-medium">
            {analysisResult.clinical_summary}
          </div>

          {/* Structured Biomarkers Table */}
          <div className="overflow-x-auto rounded-lg border border-slate-200">
            <table className="w-full text-xs text-left border-collapse">
              <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider text-[11px] border-b border-slate-200 font-semibold">
                <tr>
                  <th className="px-4 py-3">Biomarker Parameter</th>
                  <th className="px-4 py-3">Measured Value</th>
                  <th className="px-4 py-3">Reference Interval</th>
                  <th className="px-4 py-3">Interpretation</th>
                  <th className="px-4 py-3">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 text-slate-800">
                {analysisResult.structured_labs?.map((l, idx) => (
                  <tr key={idx} className={l.is_abnormal ? 'bg-red-50/50' : 'hover:bg-slate-50/75'}>
                    <td className="px-4 py-3 font-semibold text-slate-900">{l.parameter_name}</td>
                    <td className="px-4 py-3 font-mono font-bold text-blue-700">
                      {l.measured_value} {l.unit}
                    </td>
                    <td className="px-4 py-3 text-slate-500">
                      {l.reference_min ?? '—'} to {l.reference_max ?? '—'} {l.unit}
                    </td>
                    <td className="px-4 py-3">
                      <span className={l.is_abnormal ? 'text-red-700 font-bold' : 'text-emerald-700 font-medium'}>
                        {l.interpretation}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      {l.is_abnormal ? (
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-red-50 text-red-700 border border-red-200">
                          ABNORMAL
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                          NORMAL
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
