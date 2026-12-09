import React, { useState, useEffect } from 'react';
import { Calendar, Clock, User, Plus, CheckCircle2, AlertCircle, XCircle } from 'lucide-react';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function AppointmentsView() {
  const { user } = useAuth();
  const isClinician = user?.role === 'DOCTOR' || user?.role === 'ADMIN';
  const [appointments, setAppointments] = useState([]);
  const [doctors, setDoctors] = useState([]);
  const [patients, setPatients] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [reason, setReason] = useState('');
  const [date, setDate] = useState('');
  const [doctorId, setDoctorId] = useState('');
  const [patientId, setPatientId] = useState('');
  const [loading, setLoading] = useState(true);

  const fetchAppointments = async () => {
    setLoading(true);
    try {
      const res = await api.get('/appointments/');
      setAppointments(res.data || []);
    } catch (err) {
      console.error("Error fetching appointments:", err);
    } finally {
      setLoading(false);
    }
  };

  const fetchBookingMetadata = async () => {
    try {
      const docRes = await api.get('/appointments/doctors');
      const docs = docRes.data || [];
      setDoctors(docs);
      if (docs.length > 0) {
        const defaultDoc = user?.doctor_profile_id && docs.some(d => d.id === user.doctor_profile_id)
          ? user.doctor_profile_id
          : docs[0].id;
        setDoctorId(defaultDoc);
      }
      if (isClinician) {
        const patRes = await api.get('/doctors/patients');
        const pats = patRes.data || [];
        setPatients(pats);
        if (pats.length > 0) {
          setPatientId(pats[0].patient_id);
        }
      }
    } catch (err) {
      console.error("Error fetching booking metadata:", err);
    }
  };

  useEffect(() => {
    fetchAppointments();
    fetchBookingMetadata();
  }, [user]);

  const handleBook = async (e) => {
    e.preventDefault();
    try {
      const targetPatientId = isClinician ? parseInt(patientId) : user?.patient_profile_id;
      if (!targetPatientId || !doctorId) {
        alert("Please select both patient and physician.");
        return;
      }
      await api.post('/appointments/', {
        patient_id: targetPatientId,
        doctor_id: parseInt(doctorId),
        appointment_date: new Date(date).toISOString(),
        reason: reason
      });
      setShowModal(false);
      setReason('');
      setDate('');
      fetchAppointments();
    } catch (err) {
      console.error("Booking failed:", err);
      alert(err.response?.data?.detail || "Booking failed.");
    }
  };

  const handleUpdateStatus = async (apptId, newStatus) => {
    try {
      await api.put(`/appointments/${apptId}/status`, { status: newStatus });
      fetchAppointments();
    } catch (err) {
      console.error("Failed to update appointment:", err);
      alert(err.response?.data?.detail || "Status update failed.");
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 flex items-center gap-2">
            <Calendar className="w-6 h-6 text-blue-600" />
            Clinical Consultations & Appointments
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Manage outpatient physician visits, follow-up evaluations, and specialist consultations
          </p>
        </div>

        <button
          onClick={() => setShowModal(true)}
          className="px-4 py-2 rounded-lg text-xs font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center gap-1.5"
        >
          <Plus className="w-4 h-4" /> Book Consultation
        </button>
      </div>

      <DisclaimerBadge variant="compact" />

      {/* Appointment Cards */}
      <div className="space-y-3">
        {loading ? (
          <div className="bg-white rounded-xl p-12 text-center text-xs text-slate-500 border border-slate-200 shadow-xs">
            Loading consultation schedule...
          </div>
        ) : appointments.length === 0 ? (
          <div className="bg-white rounded-xl p-12 text-center text-xs text-slate-500 border border-slate-200 shadow-xs">
            No scheduled consultations on record. Click 'Book Consultation' to schedule an appointment.
          </div>
        ) : (
          appointments.map((a) => (
            <div key={a.id} className="bg-white rounded-xl p-5 border border-slate-200 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2 flex-wrap">
                  <h3 className="font-bold text-sm text-slate-900">
                    {isClinician
                      ? `Patient: ${a.patient_name || `ID #${a.patient_id}`}`
                      : (a.doctor_name || 'Attending Physician')}
                  </h3>
                  <span className={`px-2.5 py-0.5 rounded-full text-[10px] font-bold border ${
                    a.status === 'COMPLETED'
                      ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                      : a.status === 'CANCELLED'
                      ? 'bg-rose-50 text-rose-700 border-rose-200'
                      : 'bg-blue-50 text-blue-700 border-blue-200'
                  }`}>
                    {a.status}
                  </span>
                </div>
                {isClinician && a.doctor_name && (
                  <p className="text-[11px] text-slate-500 font-medium">Attending: {a.doctor_name}</p>
                )}
                <p className="text-xs text-slate-700 font-medium">
                  <strong className="text-slate-900">Reason:</strong> {a.reason}
                </p>
                <div className="flex items-center gap-4 text-xs text-slate-500 pt-1 font-medium">
                  <span className="flex items-center gap-1.5">
                    <Calendar className="w-3.5 h-3.5 text-blue-600" />
                    {new Date(a.appointment_date).toLocaleDateString()}
                  </span>
                  <span className="flex items-center gap-1.5">
                    <Clock className="w-3.5 h-3.5 text-blue-600" />
                    {new Date(a.appointment_date).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              </div>

              <div className="flex items-center gap-2 flex-wrap">
                {a.status === 'SCHEDULED' && isClinician && (
                  <button
                    onClick={() => handleUpdateStatus(a.id, 'COMPLETED')}
                    className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-emerald-50 text-emerald-700 hover:bg-emerald-100 border border-emerald-200 transition flex items-center gap-1"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5" /> Complete
                  </button>
                )}
                {a.status === 'SCHEDULED' && (
                  <button
                    onClick={() => handleUpdateStatus(a.id, 'CANCELLED')}
                    className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-rose-50 text-rose-700 hover:bg-rose-100 border border-rose-200 transition flex items-center gap-1"
                  >
                    <XCircle className="w-3.5 h-3.5" /> Cancel
                  </button>
                )}
              </div>
            </div>
          ))
        )}
      </div>

      {/* Book Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-xs z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl border border-slate-200 p-6 w-full max-w-md space-y-4 shadow-xl">
            <div className="flex items-center justify-between pb-3 border-b border-slate-100">
              <h3 className="text-base font-bold text-slate-900">Book Clinical Consultation</h3>
              <button
                onClick={() => setShowModal(false)}
                className="text-slate-400 hover:text-slate-700 text-xs font-bold"
              >
                ✕
              </button>
            </div>

            <form onSubmit={handleBook} className="space-y-4 text-xs">
              {isClinician && (
                <div>
                  <label className="block text-slate-700 font-semibold mb-1">Patient</label>
                  <select
                    value={patientId}
                    onChange={(e) => setPatientId(e.target.value)}
                    className="w-full p-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    {patients.map((p) => (
                      <option key={p.patient_id} value={p.patient_id}>
                        {p.full_name} (ID #{p.patient_id})
                      </option>
                    ))}
                  </select>
                </div>
              )}

              <div>
                <label className="block text-slate-700 font-semibold mb-1">Attending Physician</label>
                <select
                  value={doctorId}
                  onChange={(e) => setDoctorId(e.target.value)}
                  className="w-full p-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  {doctors.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.full_name} ({d.specialization})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-slate-700 font-semibold mb-1">Preferred Date & Time</label>
                <input
                  type="datetime-local"
                  required
                  value={date}
                  onChange={(e) => setDate(e.target.value)}
                  className="w-full p-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500 font-sans"
                />
              </div>

              <div>
                <label className="block text-slate-700 font-semibold mb-1">Reason for Consultation</label>
                <textarea
                  rows={3}
                  required
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  placeholder="Describe your symptoms, follow-up purpose, or prescription review inquiry..."
                  className="w-full p-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 font-sans"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 rounded-lg font-semibold bg-white border border-slate-300 text-slate-700 hover:bg-slate-50 transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 rounded-lg font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition"
                >
                  Confirm Booking
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
