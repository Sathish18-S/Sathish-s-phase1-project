import React, { useState, useEffect } from 'react';
import {
  Stethoscope, Bed, Activity, Users, CheckCircle2, AlertTriangle,
  RefreshCw, UserPlus, Phone, ShieldCheck, Clock, Zap
} from 'lucide-react';
import api from '../../api/client';

export default function ResourceAvailabilityView() {
  const [doctors, setDoctors] = useState([]);
  const [resources, setResources] = useState(null);
  const [wardBeds, setWardBeds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [assigning, setAssigning] = useState(false);

  const fetchData = async () => {
    try {
      const [resDocs, resRes, resWard] = await Promise.all([
        api.get('/monitoring/doctors/availability'),
        api.get('/monitoring/resources'),
        api.get('/monitoring/ward')
      ]);
      setDoctors(resDocs.data);
      setResources(resRes.data);
      setWardBeds(resWard.data);
    } catch (err) {
      console.error("Error fetching resource availability:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleStatusChange = async (docId, newStatus) => {
    try {
      await api.put(`/monitoring/doctors/${docId}/status`, { status: newStatus });
      setDoctors(prev => prev.map(d => d.id === docId ? { ...d, status: newStatus } : d));
    } catch (err) {
      console.error("Error updating doctor status:", err);
      alert("Failed to update status.");
    }
  };

  const handleAutoAssign = async (patientId) => {
    setAssigning(true);
    try {
      const availableDoc = doctors.find(d => d.status === 'AVAILABLE') || doctors[0];
      await api.post('/monitoring/assign', {
        patient_id: patientId,
        doctor_name: availableDoc.name
      });
      alert(`Assigned ${availableDoc.name} to Patient #${patientId}`);
      fetchData();
    } catch (err) {
      console.error("Auto-assign error:", err);
    } finally {
      setAssigning(false);
    }
  };

  const getStatusBadge = (status) => {
    switch (status) {
      case 'AVAILABLE':
        return <span className="px-2.5 py-1 rounded-md text-xs font-bold bg-emerald-100 text-emerald-800 border border-emerald-200">AVAILABLE / ON-DUTY</span>;
      case 'IN_CONSULTATION':
        return <span className="px-2.5 py-1 rounded-md text-xs font-bold bg-blue-100 text-blue-800 border border-blue-200">IN CONSULTATION</span>;
      case 'IN_SURGERY':
        return <span className="px-2.5 py-1 rounded-md text-xs font-bold bg-purple-100 text-purple-800 border border-purple-200">IN OR / SURGERY</span>;
      default:
        return <span className="px-2.5 py-1 rounded-md text-xs font-bold bg-slate-100 text-slate-600 border border-slate-200">OFF-DUTY</span>;
    }
  };

  return (
    <div className="space-y-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Users className="w-6 h-6 text-blue-600" />
            Physician Duty Roster & Hospital Resource Availability
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Real-time tracking of physician availability, ICU bed occupancy, and intelligent patient allocation
          </p>
        </div>

        <button
          onClick={fetchData}
          className="p-2 bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 rounded-lg shadow-sm"
          title="Refresh availability"
        >
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      {/* Critical Care Resource Cards */}
      {resources && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <div className="flex items-center justify-between text-slate-500 text-xs font-bold uppercase">
              <span>ICU Beds Occupancy</span>
              <Bed className="w-4 h-4 text-blue-600" />
            </div>
            <div className="text-2xl font-bold text-slate-900 mt-2">
              {resources.icu_beds.occupied} / {resources.icu_beds.total}
            </div>
            <div className="text-xs text-emerald-700 font-semibold mt-1">
              {resources.icu_beds.available} Beds Immediately Free
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <div className="flex items-center justify-between text-slate-500 text-xs font-bold uppercase">
              <span>Mechanical Ventilators</span>
              <Activity className="w-4 h-4 text-purple-600" />
            </div>
            <div className="text-2xl font-bold text-slate-900 mt-2">
              {resources.ventilators.in_use} / {resources.ventilators.total}
            </div>
            <div className="text-xs text-emerald-700 font-semibold mt-1">
              {resources.ventilators.available} Available Units
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <div className="flex items-center justify-between text-slate-500 text-xs font-bold uppercase">
              <span>Stepdown Ward Beds</span>
              <Bed className="w-4 h-4 text-amber-600" />
            </div>
            <div className="text-2xl font-bold text-slate-900 mt-2">
              {resources.stepdown_beds.occupied} / {resources.stepdown_beds.total}
            </div>
            <div className="text-xs text-emerald-700 font-semibold mt-1">
              {resources.stepdown_beds.available} Available
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-4 shadow-sm">
            <div className="flex items-center justify-between text-slate-500 text-xs font-bold uppercase">
              <span>High-Flow O2 Units</span>
              <Activity className="w-4 h-4 text-emerald-600" />
            </div>
            <div className="text-2xl font-bold text-slate-900 mt-2">
              {resources.high_flow_cannulas.in_use} / {resources.high_flow_cannulas.total}
            </div>
            <div className="text-xs text-emerald-700 font-semibold mt-1">
              {resources.high_flow_cannulas.available} Available
            </div>
          </div>
        </div>
      )}

      {/* Doctor Availability Roster Table */}
      <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
        <div className="p-5 border-b border-slate-200 flex items-center justify-between">
          <div>
            <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
              <Stethoscope className="w-5 h-5 text-blue-600" />
              Physician On-Duty Availability Roster
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Current physician status and live caseload tracking for triage routing
            </p>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-slate-50 text-slate-600 font-bold border-b border-slate-200 uppercase tracking-wider text-[11px]">
              <tr>
                <th className="p-3.5">Physician</th>
                <th className="p-3.5">Specialization</th>
                <th className="p-3.5">Ward / Department</th>
                <th className="p-3.5">Current Status</th>
                <th className="p-3.5">Current Activity</th>
                <th className="p-3.5">Caseload</th>
                <th className="p-3.5 text-right">Update Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 font-medium text-slate-700">
              {doctors.map(doc => (
                <tr key={doc.id} className="hover:bg-slate-50/70 transition">
                  <td className="p-3.5 font-bold text-slate-900 flex items-center gap-2">
                    <div className="w-7 h-7 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center font-bold text-xs">
                      {doc.name.replace('Dr. ', '').charAt(0)}
                    </div>
                    <div>
                      <span>{doc.name}</span>
                      <span className="block text-[10px] text-slate-400">{doc.phone}</span>
                    </div>
                  </td>
                  <td className="p-3.5 font-semibold text-slate-800">{doc.specialty}</td>
                  <td className="p-3.5">{doc.ward}</td>
                  <td className="p-3.5">{getStatusBadge(doc.status)}</td>
                  <td className="p-3.5 text-slate-600">
                    {doc.current_patient ? `Bedside: ${doc.current_patient}` : 'Available for immediate triage'}
                  </td>
                  <td className="p-3.5 font-bold text-slate-900">
                    {doc.active_patients_count} Active Patients
                  </td>
                  <td className="p-3.5 text-right">
                    <select
                      value={doc.status}
                      onChange={(e) => handleStatusChange(doc.id, e.target.value)}
                      className="text-xs bg-slate-50 border border-slate-300 rounded px-2 py-1 font-semibold text-slate-700 cursor-pointer focus:ring-1 focus:ring-blue-500"
                    >
                      <option value="AVAILABLE">AVAILABLE</option>
                      <option value="IN_CONSULTATION">IN CONSULTATION</option>
                      <option value="IN_SURGERY">IN SURGERY</option>
                      <option value="OFF_DUTY">OFF-DUTY</option>
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Critical Deteriorating Patients Allocation Queue */}
      <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-4">
        <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
          <Zap className="w-5 h-5 text-amber-500" />
          Smart Patient-to-Doctor Allocation (Highest Acuity First)
        </h2>
        <p className="text-xs text-slate-500">
          Re-route deteriorating patients to available physicians based on specialty match
        </p>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {wardBeds.filter(b => b.acuity_tier === 'CRITICAL' || b.acuity_tier === 'HIGH').map(p => (
            <div key={p.patient_id} className="p-4 rounded-xl border border-slate-200 bg-slate-50 flex items-center justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-bold text-sm text-slate-900">{p.name}</span>
                  <span className="text-xs font-bold text-red-700 bg-red-100 px-2 py-0.5 rounded">
                    {p.acuity_tier} (NEWS2: {p.news2.score})
                  </span>
                </div>
                <span className="text-xs text-slate-500 block mt-0.5">
                  {p.bed} • Assigned: <strong>{p.assigned_doctor}</strong>
                </span>
              </div>

              <button
                onClick={() => handleAutoAssign(p.patient_id)}
                disabled={assigning}
                className="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 text-white font-bold text-xs rounded-lg shadow-sm transition flex items-center gap-1 shrink-0"
              >
                <UserPlus className="w-3.5 h-3.5" />
                Auto-Assign
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
