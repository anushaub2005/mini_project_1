import { useState, useEffect } from 'react'
import { Download, FileText } from 'lucide-react'
import api from '../services/api'
import LoadingSpinner from '../components/ui/LoadingSpinner'

export default function ReportsPage() {
  const [forecasts, setForecasts] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/reports/forecast').then(res => setForecasts(res.data)).catch(err => console.error(err)).finally(() => setLoading(false))
  }, [])

  const downloadCSV = async (type) => {
    try {
      const res = await api.get(`/reports/${type}/csv`, { responseType: 'blob' })
      const url = window.URL.createObjectURL(new Blob([res.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `${type}_report.csv`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch (err) {
      alert('Download failed')
    }
  }

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Forecast Reports</h1>
          <p className="text-gray-500 text-sm mt-1">View and export demand forecast reports</p>
        </div>
        <div className="flex gap-3">
          <button onClick={() => downloadCSV('forecast')} className="flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-xl text-sm font-medium hover:bg-purple-700 transition-colors">
            <Download className="w-4 h-4" /> Export Forecasts CSV
          </button>
          <button onClick={() => downloadCSV('sales')} className="flex items-center gap-2 px-4 py-2 border border-gray-200 rounded-xl text-sm text-gray-600 hover:bg-gray-50 transition-colors">
            <Download className="w-4 h-4" /> Export Sales CSV
          </button>
        </div>
      </div>

      {loading ? <div className="flex justify-center py-12"><LoadingSpinner /></div> : (
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-100">
              <tr>
                {['Product ID', 'Product Name', 'Generated At', '7-Day', '15-Day', '30-Day', 'Model'].map(h => (
                  <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {forecasts.length === 0 ? (
                <tr><td colSpan={7} className="text-center py-12 text-gray-400">
                  <FileText className="w-10 h-10 text-gray-200 mx-auto mb-2" />
                  No forecasts yet. Generate forecasts from the Forecast page.
                </td></tr>
              ) : forecasts.map(f => (
                <tr key={f.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3 font-mono text-sm text-purple-600">{f.product_id}</td>
                  <td className="px-4 py-3 text-sm font-medium text-gray-900">{f.product_name}</td>
                  <td className="px-4 py-3 text-sm text-gray-500">{f.generated_at ? new Date(f.generated_at).toLocaleDateString('en-IN') : '-'}</td>
                  <td className="px-4 py-3 text-sm font-semibold text-blue-600">{Math.round(f.forecast_7)}</td>
                  <td className="px-4 py-3 text-sm font-semibold text-indigo-600">{Math.round(f.forecast_15)}</td>
                  <td className="px-4 py-3 text-sm font-semibold text-purple-600">{Math.round(f.forecast_30)}</td>
                  <td className="px-4 py-3"><span className="px-2 py-0.5 bg-purple-50 text-purple-700 rounded-full text-xs font-medium">{f.model_used}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
