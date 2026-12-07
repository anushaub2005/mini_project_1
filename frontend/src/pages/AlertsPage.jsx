import { useState, useEffect } from 'react'
import { Bell, CheckCircle, AlertTriangle, Info, XCircle } from 'lucide-react'
import api from '../services/api'
import LoadingSpinner from '../components/ui/LoadingSpinner'

const SEVERITY_CONFIG = {
  critical: { icon: XCircle, className: 'border-red-200 bg-red-50', iconClass: 'text-red-500', labelClass: 'bg-red-100 text-red-700' },
  warning: { icon: AlertTriangle, className: 'border-orange-200 bg-orange-50', iconClass: 'text-orange-500', labelClass: 'bg-orange-100 text-orange-700' },
  info: { icon: Info, className: 'border-blue-200 bg-blue-50', iconClass: 'text-blue-500', labelClass: 'bg-blue-100 text-blue-700' },
}

export default function AlertsPage() {
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')

  const fetchAlerts = async () => {
    try {
      const res = await api.get('/alerts')
      setAlerts(res.data)
    } catch (err) { console.error(err) }
    setLoading(false)
  }

  useEffect(() => { fetchAlerts() }, [])

  const markRead = async (id) => {
    try {
      await api.put(`/alerts/${id}/read`)
      setAlerts(prev => prev.map(a => a.id === id ? { ...a, is_read: true } : a))
    } catch (err) { console.error(err) }
  }

  const markAllRead = async () => {
    const unread = alerts.filter(a => !a.is_read)
    try {
      await Promise.all(unread.map(a => api.put(`/alerts/${a.id}/read`)))
      setAlerts(prev => prev.map(a => ({ ...a, is_read: true })))
    } catch (err) { console.error(err) }
  }

  const filtered = alerts.filter(a => {
    if (filter === 'unread') return !a.is_read
    if (filter === 'critical') return a.severity === 'critical'
    return true
  })

  const unreadCount = alerts.filter(a => !a.is_read).length

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Alerts & Notifications</h1>
          <p className="text-gray-500 text-sm mt-1">{unreadCount} unread alert{unreadCount !== 1 ? 's' : ''}</p>
        </div>
        {unreadCount > 0 && (
          <button onClick={markAllRead} className="flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-xl text-sm font-medium hover:bg-purple-700 transition-colors">
            <CheckCircle className="w-4 h-4" /> Mark All Read
          </button>
        )}
      </div>

      <div className="flex gap-2 mb-5">
        {[{ id: 'all', label: 'All' }, { id: 'unread', label: 'Unread' }, { id: 'critical', label: 'Critical' }].map(f => (
          <button key={f.id} onClick={() => setFilter(f.id)} className={`px-4 py-2 rounded-xl text-sm font-medium transition-all ${filter === f.id ? 'bg-purple-600 text-white' : 'bg-white text-gray-600 border border-gray-200 hover:border-purple-300'}`}>
            {f.label}
          </button>
        ))}
      </div>

      {loading ? <div className="flex justify-center py-12"><LoadingSpinner /></div> : (
        <div className="space-y-3">
          {filtered.length === 0 ? (
            <div className="bg-white rounded-2xl p-12 text-center shadow-sm border border-gray-100">
              <Bell className="w-12 h-12 text-gray-200 mx-auto mb-3" />
              <p className="text-gray-400 font-medium">No alerts found</p>
              <p className="text-gray-300 text-sm mt-1">Alerts are generated when inventory runs low or demand spikes</p>
            </div>
          ) : filtered.map(alert => {
            const cfg = SEVERITY_CONFIG[alert.severity] || SEVERITY_CONFIG.info
            const Icon = cfg.icon
            return (
              <div key={alert.id} className={`rounded-2xl p-4 border ${cfg.className} ${alert.is_read ? 'opacity-60' : ''} flex items-start gap-4 transition-opacity`}>
                <Icon className={`w-5 h-5 mt-0.5 flex-shrink-0 ${cfg.iconClass}`} />
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1 flex-wrap">
                    <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${cfg.labelClass}`}>{alert.severity?.toUpperCase()}</span>
                    <span className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded-full text-xs">{alert.alert_type?.replace('_', ' ')}</span>
                    {alert.product_id && <span className="text-xs text-gray-500 font-mono">{alert.product_id}</span>}
                    <span className="text-xs text-gray-400 ml-auto">{alert.created_at ? new Date(alert.created_at).toLocaleDateString('en-IN') : ''}</span>
                  </div>
                  <p className="text-sm text-gray-700">{alert.message}</p>
                </div>
                {!alert.is_read && (
                  <button onClick={() => markRead(alert.id)} className="flex-shrink-0 p-1.5 text-gray-400 hover:text-green-500 hover:bg-green-50 rounded-lg transition-colors" title="Mark as read">
                    <CheckCircle className="w-4 h-4" />
                  </button>
                )}
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
