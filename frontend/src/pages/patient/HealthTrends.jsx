import React, { useState, useEffect } from 'react';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, ReferenceLine, Legend
} from 'recharts';
import { Activity, AlertCircle, ArrowUpRight, TrendingUp } from 'lucide-react';
import api from '../../api/client';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function HealthTrends() {
  const [trendsData, setTrendsData] = useState(null);
  const [selectedParam, setSelectedParam] = useState('Glucose');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchTrends = async () => {
      try {
        const res = await api.get('/patients/trends');
        setTrendsData(res.data.trends);
        if (res.data.available_parameters?.length > 0) {
          setSelectedParam(res.data.available_parameters[0]);
        }
      } catch (err) {
        console.error("Error fetching health trends:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchTrends();
  }, []);

  const currentParamData = trendsData?.[selectedParam] || [];
  const refMin = currentParamData[0]?.ref_min;
  const refMax = currentParamData[0]?.ref_max;
  const unit = currentParamData[0]?.unit || '';

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2.5">
            <TrendingUp className="w-6 h-6 text-blue-600" />
            Biometric & Laboratory Trend Analysis
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Temporal trajectory tracking of clinical biomarkers and vital signs against established reference intervals
          </p>
        </div>

        {/* Parameter Selector Buttons */}
        {trendsData && (
          <div className="flex flex-wrap gap-1.5 p-1 rounded-xl bg-white border border-slate-200 shadow-xs text-xs">
            {Object.keys(trendsData).map((param) => (
              <button
                key={param}
                onClick={() => setSelectedParam(param)}
                className={`px-3 py-1.5 rounded-lg font-semibold transition ${
                  selectedParam === param
                    ? 'bg-blue-50 text-blue-700 border border-blue-200 shadow-xs font-bold'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'
                }`}
              >
                {param}
              </button>
            ))}
          </div>
        )}
      </div>

      <DisclaimerBadge variant="compact" />

      {/* Chart Section */}
      <div className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
        <div className="flex items-center justify-between pb-2 border-b border-slate-100">
          <div>
            <h3 className="font-bold text-lg text-slate-900">
              {selectedParam} Trajectory
            </h3>
            <span className="text-xs text-slate-500 font-medium">
              Unit: {unit} • Clinical Reference Interval: {refMin ?? 'N/A'} - {refMax ?? 'N/A'} {unit}
            </span>
          </div>
        </div>

        <div className="h-72 w-full pt-4">
          {currentParamData.length === 0 ? (
            <div className="h-full flex items-center justify-center text-xs text-slate-500 font-medium">
              No historical measurement points recorded for this parameter yet.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={currentParamData} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="date" stroke="#64748b" tick={{ fontSize: 11 }} />
                <YAxis stroke="#64748b" tick={{ fontSize: 11 }} domain={['auto', 'auto']} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', fontSize: '12px', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.1)' }}
                  labelStyle={{ color: '#0f172a', fontWeight: 'bold' }}
                />
                <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
                {refMax && (
                  <ReferenceLine
                    y={refMax}
                    label={{ value: `Upper Normal (${refMax})`, fill: '#e11d48', fontSize: 10, position: 'top' }}
                    stroke="#e11d48"
                    strokeDasharray="4 4"
                  />
                )}
                {refMin && (
                  <ReferenceLine
                    y={refMin}
                    label={{ value: `Lower Normal (${refMin})`, fill: '#059669', fontSize: 10, position: 'bottom' }}
                    stroke="#059669"
                    strokeDasharray="4 4"
                  />
                )}
                <Line
                  type="monotone"
                  dataKey="value"
                  name={`${selectedParam} (${unit})`}
                  stroke="#2563eb"
                  strokeWidth={2.5}
                  dot={{ r: 4, fill: '#2563eb', strokeWidth: 2, stroke: '#ffffff' }}
                  activeDot={{ r: 6 }}
                />
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      {/* Historical Readings Table */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-xs overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <h3 className="font-bold text-sm text-slate-900">
            Historical {selectedParam} Measurements
          </h3>
          <span className="text-xs text-slate-500 font-medium">Verified Lab Tests</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left border-collapse">
            <thead className="bg-slate-50 text-slate-600 uppercase tracking-wider text-[11px] font-semibold border-b border-slate-200">
              <tr>
                <th className="px-5 py-3.5">Test Date</th>
                <th className="px-5 py-3.5">Measured Value</th>
                <th className="px-5 py-3.5">Reference Interval</th>
                <th className="px-5 py-3.5">Clinical Interpretation</th>
                <th className="px-5 py-3.5">Flag</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-800">
              {currentParamData.map((row, idx) => (
                <tr key={idx} className="hover:bg-slate-50/80 transition">
                  <td className="px-5 py-3.5 font-mono text-slate-500 text-[11px]">{row.date}</td>
                  <td className="px-5 py-3.5 font-mono font-bold text-slate-900">
                    {row.value} {row.unit}
                  </td>
                  <td className="px-5 py-3.5 text-slate-500">
                    {row.ref_min} - {row.ref_max} {row.unit}
                  </td>
                  <td className="px-5 py-3.5">
                    <span className={row.is_abnormal ? 'text-red-700 font-bold' : 'text-emerald-700 font-medium'}>
                      {row.is_abnormal ? 'Abnormal Deviation' : 'Within Reference Range'}
                    </span>
                  </td>
                  <td className="px-5 py-3.5">
                    {row.is_abnormal ? (
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-red-50 text-red-700 border border-red-200">
                        ELEVATED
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
    </div>
  );
}
