import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { NotificationProvider } from './context/NotificationContext';
import Navbar from './components/Navbar';
import Sidebar from './components/Sidebar';

// Public Pages
import LandingPage from './pages/public/LandingPage';
import ResearchPage from './pages/public/ResearchPage';
import LoginPage from './pages/public/LoginPage';
import RegisterPage from './pages/public/RegisterPage';

// Patient Pages
import PatientDashboard from './pages/patient/PatientDashboard';
import HealthTrends from './pages/patient/HealthTrends';
import UploadReport from './pages/patient/UploadReport';
import MedicalReportsView from './pages/patient/MedicalReportsView';
import DiseasePredictionView from './pages/patient/DiseasePredictionView';
import XRayView from './pages/patient/XRayView';
import OrchestrationView from './pages/patient/OrchestrationView';
import DrugInteractionView from './pages/patient/DrugInteractionView';
import TreatmentSupportView from './pages/patient/TreatmentSupportView';
import AIAssistantView from './pages/patient/AIAssistantView';
import AppointmentsView from './pages/patient/AppointmentsView';
import PatientProfile from './pages/patient/PatientProfile';

// Doctor Pages
import LivePatientMonitor from './pages/doctor/LivePatientMonitor';
import PredictiveTriageBoard from './pages/doctor/PredictiveTriageBoard';
import ClinicalDecisionGuide from './pages/doctor/ClinicalDecisionGuide';
import ResourceAvailabilityView from './pages/doctor/ResourceAvailabilityView';
import DoctorDashboard from './pages/doctor/DoctorDashboard';
import PatientDirectory from './pages/doctor/PatientDirectory';
import PatientDetailView from './pages/doctor/PatientDetailView';
import AIReviewQueue from './pages/doctor/AIReviewQueue';

// Admin Pages
import AdminDashboard from './pages/admin/AdminDashboard';
import UserManagement from './pages/admin/UserManagement';
import ModelManagement from './pages/admin/ModelManagement';
import DatasetManagement from './pages/admin/DatasetManagement';
import AuditLogViewer from './pages/admin/AuditLogViewer';

// Protected Route Guard
function ProtectedRoute({ children, allowedRoles }) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center text-xs text-slate-400">
        Authenticating session credentials...
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    if (user.role === 'ADMIN') return <Navigate to="/admin/dashboard" replace />;
    if (user.role === 'DOCTOR') return <Navigate to="/doctor/monitor" replace />;
    return <Navigate to="/patient/dashboard" replace />;
  }

  return children;
}

// Layout Wrapper
function Layout({ children }) {
  const { user } = useAuth();
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col font-sans antialiased">
      <Navbar />
      <div className="flex-1 flex">
        {user && <Sidebar />}
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto w-full overflow-y-auto">
          {children}
        </main>
      </div>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <NotificationProvider>
        <BrowserRouter>
          <Layout>
            <Routes>
              {/* Public */}
              <Route path="/" element={<LandingPage />} />
              <Route path="/about" element={<LandingPage />} />
              <Route path="/research" element={<ResearchPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />

              {/* Patient Routes */}
              <Route path="/patient/dashboard" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <PatientDashboard />
                </ProtectedRoute>
              } />
              <Route path="/patient/trends" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <HealthTrends />
                </ProtectedRoute>
              } />
              <Route path="/patient/upload" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <UploadReport />
                </ProtectedRoute>
              } />
              <Route path="/patient/reports" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <MedicalReportsView />
                </ProtectedRoute>
              } />
              <Route path="/patient/prediction" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <DiseasePredictionView />
                </ProtectedRoute>
              } />
              <Route path="/patient/xray" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <XRayView />
                </ProtectedRoute>
              } />
              <Route path="/patient/orchestration" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <OrchestrationView />
                </ProtectedRoute>
              } />
              <Route path="/patient/interactions" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <DrugInteractionView />
                </ProtectedRoute>
              } />
              <Route path="/patient/treatment" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <TreatmentSupportView />
                </ProtectedRoute>
              } />
              <Route path="/patient/assistant" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <AIAssistantView />
                </ProtectedRoute>
              } />
              <Route path="/patient/appointments" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <AppointmentsView />
                </ProtectedRoute>
              } />
              <Route path="/patient/profile" element={
                <ProtectedRoute allowedRoles={['PATIENT']}>
                  <PatientProfile />
                </ProtectedRoute>
              } />

              {/* Doctor Routes */}
              <Route path="/doctor/monitor" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <LivePatientMonitor />
                </ProtectedRoute>
              } />
              <Route path="/doctor/triage" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <PredictiveTriageBoard />
                </ProtectedRoute>
              } />
              <Route path="/doctor/guide" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <ClinicalDecisionGuide />
                </ProtectedRoute>
              } />
              <Route path="/doctor/resources" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <ResourceAvailabilityView />
                </ProtectedRoute>
              } />
              <Route path="/doctor/dashboard" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <LivePatientMonitor />
                </ProtectedRoute>
              } />
              <Route path="/doctor/patients" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <PatientDirectory />
                </ProtectedRoute>
              } />
              <Route path="/doctor/patients/:id" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <PatientDetailView />
                </ProtectedRoute>
              } />
              <Route path="/doctor/review-queue" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <AIReviewQueue />
                </ProtectedRoute>
              } />
              <Route path="/doctor/orchestration" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <OrchestrationView />
                </ProtectedRoute>
              } />
              <Route path="/doctor/prediction" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <DiseasePredictionView />
                </ProtectedRoute>
              } />
              <Route path="/doctor/xray" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <XRayView />
                </ProtectedRoute>
              } />
              <Route path="/doctor/reports" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <MedicalReportsView />
                </ProtectedRoute>
              } />
              <Route path="/doctor/interactions" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <DrugInteractionView />
                </ProtectedRoute>
              } />
              <Route path="/doctor/notes" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <PatientDirectory />
                </ProtectedRoute>
              } />
              <Route path="/doctor/appointments" element={
                <ProtectedRoute allowedRoles={['DOCTOR', 'ADMIN']}>
                  <AppointmentsView />
                </ProtectedRoute>
              } />

              {/* Admin Routes */}
              <Route path="/admin/dashboard" element={
                <ProtectedRoute allowedRoles={['ADMIN']}>
                  <AdminDashboard />
                </ProtectedRoute>
              } />
              <Route path="/admin/users" element={
                <ProtectedRoute allowedRoles={['ADMIN']}>
                  <UserManagement />
                </ProtectedRoute>
              } />
              <Route path="/admin/models" element={
                <ProtectedRoute allowedRoles={['ADMIN']}>
                  <ModelManagement />
                </ProtectedRoute>
              } />
              <Route path="/admin/datasets" element={
                <ProtectedRoute allowedRoles={['ADMIN']}>
                  <DatasetManagement />
                </ProtectedRoute>
              } />
              <Route path="/admin/audit" element={
                <ProtectedRoute allowedRoles={['ADMIN']}>
                  <AuditLogViewer />
                </ProtectedRoute>
              } />

              {/* Fallback */}
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </Layout>
        </BrowserRouter>
      </NotificationProvider>
    </AuthProvider>
  );
}
