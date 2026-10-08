import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Activity, Lock, Mail, AlertCircle, ArrowRight, ShieldCheck } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import DisclaimerBadge from '../../components/DisclaimerBadge';

export default function LoginPage() {
  const [email, setEmail] = useState('doctor@cois.health');
  const [password, setPassword] = useState('Doctor123!');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const user = await login(email, password);
      if (user.role === 'ADMIN') {
        navigate('/admin/dashboard');
      } else if (user.role === 'DOCTOR') {
        navigate('/doctor/dashboard');
      } else {
        navigate('/patient/dashboard');
      }
    } catch (err) {
      console.error("Login failed:", err);
      setError(err.response?.data?.detail || "Authentication failed. Please verify your credentials.");
    } finally {
      setLoading(false);
    }
  };

  const setRoleCredentials = (role) => {
    if (role === 'doctor') {
      setEmail('doctor@cois.health');
      setPassword('Doctor123!');
    } else if (role === 'patient') {
      setEmail('patient@cois.health');
      setPassword('Patient123!');
    } else if (role === 'admin') {
      setEmail('admin@cois.health');
      setPassword('Admin123!');
    }
  };

  return (
    <div className="min-h-[calc(100vh-4rem)] flex items-center justify-center p-4">
      <div className="w-full max-w-md space-y-6">
        <div className="text-center space-y-2">
          <div className="w-12 h-12 rounded-xl bg-blue-600 flex items-center justify-center text-white shadow-xs mx-auto">
            <Activity className="w-6 h-6 text-white" />
          </div>
          <h2 className="text-2xl font-bold text-slate-900">Hospital Portal Sign In</h2>
          <p className="text-xs text-slate-500">
            Clinical Health System • Electronic Health Records & Decision Support
          </p>
        </div>

        {/* Quick Fill Demo Selector */}
        <div className="flex items-center justify-center gap-2 text-xs bg-white p-2 rounded-lg border border-slate-200 shadow-2xs">
          <span className="text-slate-500 font-medium">Quick Fill:</span>
          <button
            type="button"
            onClick={() => setRoleCredentials('doctor')}
            className="px-2.5 py-1 rounded-md bg-blue-50 text-blue-700 hover:bg-blue-100 font-semibold border border-blue-200 transition"
          >
            Physician
          </button>
          <button
            type="button"
            onClick={() => setRoleCredentials('patient')}
            className="px-2.5 py-1 rounded-md bg-emerald-50 text-emerald-700 hover:bg-emerald-100 font-semibold border border-emerald-200 transition"
          >
            Patient
          </button>
          <button
            type="button"
            onClick={() => setRoleCredentials('admin')}
            className="px-2.5 py-1 rounded-md bg-purple-50 text-purple-700 hover:bg-purple-100 font-semibold border border-purple-200 transition"
          >
            Admin
          </button>
        </div>

        {error && (
          <div className="p-3.5 rounded-lg bg-red-50 border border-red-200 text-red-700 text-xs flex items-center gap-2 font-medium">
            <AlertCircle className="w-4 h-4 shrink-0 text-red-600" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="bg-white rounded-xl p-6 border border-slate-200 shadow-xs space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              Email Address
            </label>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="name@hospital.org"
                className="w-full text-xs pl-10 pr-4 py-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">
              Password
            </label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full text-xs pl-10 pr-4 py-2.5 rounded-lg bg-white border border-slate-300 text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 px-4 rounded-lg text-xs font-bold bg-blue-600 text-white hover:bg-blue-700 shadow-xs transition flex items-center justify-center gap-2 mt-2"
          >
            {loading ? 'Authenticating...' : 'Sign In'}
            <ArrowRight className="w-4 h-4" />
          </button>
        </form>

        <div className="text-center text-xs text-slate-500">
          Need a new clinical or patient account?{' '}
          <Link to="/register" className="text-blue-600 hover:underline font-semibold">
            Register an Account
          </Link>
        </div>

        <DisclaimerBadge variant="compact" className="w-full justify-center" />
      </div>
    </div>
  );
}
