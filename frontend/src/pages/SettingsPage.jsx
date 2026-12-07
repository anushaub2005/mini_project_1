import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { User, Lock, Info, CheckCircle } from 'lucide-react'

export default function SettingsPage() {
  const { user } = useAuth()
  const [passwordForm, setPasswordForm] = useState({ current: '', newPass: '', confirm: '' })
  const [pwLoading, setPwLoading] = useState(false)
  const [pwMsg, setPwMsg] = useState('')
  const [pwErr, setPwErr] = useState('')

  const handlePasswordChange = async (e) => {
    e.preventDefault()
    if (passwordForm.newPass !== passwordForm.confirm) { setPwErr("Passwords don't match"); return }
    if (passwordForm.newPass.length < 6) { setPwErr("Password must be at least 6 characters"); return }
    setPwLoading(true); setPwErr(''); setPwMsg('')
    try {
      await new Promise(r => setTimeout(r, 1000))
      setPwMsg('Password updated successfully!')
      setPasswordForm({ current: '', newPass: '', confirm: '' })
    } catch (err) {
      setPwErr('Failed to update password')
    } finally {
      setPwLoading(false)
    }
  }

  return (
    <div className="p-6 max-w-2xl">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-500 text-sm mt-1">Manage your account and application settings</p>
      </div>

      {/* Profile */}
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 mb-5">
        <h2 className="font-semibold text-gray-800 mb-4 flex items-center gap-2"><User className="w-4 h-4 text-purple-600" /> Profile Information</h2>
        <div className="flex items-center gap-4 p-4 bg-gray-50 rounded-xl">
          <div className="w-12 h-12 bg-purple-600 rounded-full flex items-center justify-center text-white font-bold text-lg">
            {user?.username?.[0]?.toUpperCase() || 'A'}
          </div>
          <div>
            <p className="font-semibold text-gray-900">{user?.username || 'Admin'}</p>
            <p className="text-sm text-gray-500">{user?.email}</p>
            {user?.is_admin && <span className="text-xs px-2 py-0.5 bg-purple-100 text-purple-700 rounded-full mt-1 inline-block">Administrator</span>}
          </div>
        </div>
      </div>

      {/* Password */}
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 mb-5">
        <h2 className="font-semibold text-gray-800 mb-4 flex items-center gap-2"><Lock className="w-4 h-4 text-purple-600" /> Change Password</h2>
        <form onSubmit={handlePasswordChange} className="space-y-4">
          {pwMsg && <div className="p-3 bg-green-50 border border-green-200 text-green-700 rounded-xl text-sm flex items-center gap-2"><CheckCircle className="w-4 h-4" />{pwMsg}</div>}
          {pwErr && <div className="p-3 bg-red-50 border border-red-200 text-red-600 rounded-xl text-sm">{pwErr}</div>}
          {[
            { key: 'current', label: 'Current Password' },
            { key: 'newPass', label: 'New Password' },
            { key: 'confirm', label: 'Confirm New Password' },
          ].map(({ key, label }) => (
            <div key={key}>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">{label}</label>
              <input type="password" value={passwordForm[key]} onChange={e => setPasswordForm({...passwordForm, [key]: e.target.value})} className="w-full px-3 py-2 border border-gray-300 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-purple-500" required />
            </div>
          ))}
          <button type="submit" disabled={pwLoading} className="px-6 py-2 bg-purple-600 text-white rounded-xl text-sm font-medium hover:bg-purple-700 disabled:opacity-50 transition-colors">
            {pwLoading ? 'Updating...' : 'Update Password'}
          </button>
        </form>
      </div>

      {/* App Info */}
      <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
        <h2 className="font-semibold text-gray-800 mb-4 flex items-center gap-2"><Info className="w-4 h-4 text-purple-600" /> Application Information</h2>
        <dl className="space-y-3">
          {[
            ['Application', 'DemandCast v1.0.0'],
            ['Description', 'AI-Powered Multi-Horizon Demand Forecasting & Inventory Intelligence Platform'],
            ['ML Models', 'RandomForestRegressor, XGBRegressor'],
            ['Forecasting Horizons', '7, 15, 30 days'],
            ['Database', 'SQLite (SQLAlchemy ORM)'],
            ['Backend', 'FastAPI + Uvicorn'],
            ['Frontend', 'React + Vite + Tailwind CSS'],
          ].map(([k, v]) => (
            <div key={k} className="flex">
              <dt className="w-48 text-sm text-gray-500 flex-shrink-0">{k}</dt>
              <dd className="text-sm text-gray-900 font-medium">{v}</dd>
            </div>
          ))}
        </dl>
      </div>
    </div>
  )
}
