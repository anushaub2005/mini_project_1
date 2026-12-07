import { useState, useEffect } from 'react'
import { BarChart3 } from 'lucide-react'
import { Line, Bar } from 'react-chartjs-2'
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend, Filler } from 'chart.js'
import api from '../services/api'
import LoadingSpinner from '../components/ui/LoadingSpinner'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend, Filler)

export default function SalesPage() {
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/sales/analytics').then(res => {
      setAnalytics(res.data)
    }).catch(err => console.error(err)).finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="flex justify-center py-20"><LoadingSpinner /></div>

  const dailyChart = {
    labels: analytics?.daily_trend?.map(d => d.date) || [],
    datasets: [{
      label: 'Daily Revenue (₹)',
      data: analytics?.daily_trend?.map(d => d.revenue) || [],
      borderColor: '#8b5cf6',
      backgroundColor: 'rgba(139, 92, 246, 0.1)',
      fill: true,
      tension: 0.4,
    }, {
      label: 'Units Sold',
      data: analytics?.daily_trend?.map(d => d.qty) || [],
      borderColor: '#06b6d4',
      backgroundColor: 'rgba(6, 182, 212, 0.1)',
      fill: true,
      tension: 0.4,
      yAxisID: 'y1',
    }],
  }

  const catChart = {
    labels: analytics?.by_category?.map(c => c.category) || [],
    datasets: [{
      label: 'Revenue (₹)',
      data: analytics?.by_category?.map(c => c.revenue) || [],
      backgroundColor: ['rgba(139, 92, 246, 0.8)', 'rgba(6, 182, 212, 0.8)', 'rgba(16, 185, 129, 0.8)', 'rgba(245, 158, 11, 0.8)', 'rgba(239, 68, 68, 0.8)'],
      borderRadius: 6,
    }],
  }

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Sales Analytics</h1>
        <p className="text-gray-500 text-sm mt-1">Comprehensive sales performance insights</p>
      </div>

      <div className="grid grid-cols-3 gap-4 mb-6">
        {[
          { label: 'Total Revenue', value: `₹${((analytics?.total_revenue || 0) / 100000).toFixed(1)}L`, sub: 'All time' },
          { label: 'Total Units Sold', value: (analytics?.total_quantity || 0).toLocaleString(), sub: 'All time' },
          { label: 'Last 30 Days Revenue', value: `₹${((analytics?.recent_30d_revenue || 0) / 100000).toFixed(1)}L`, sub: 'Recent 30 days' },
        ].map(({ label, value, sub }) => (
          <div key={label} className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
            <p className="text-sm text-gray-500">{label}</p>
            <p className="text-2xl font-bold text-gray-900 mt-1">{value}</p>
            <p className="text-xs text-gray-400 mt-0.5">{sub}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-4">
        <div className="lg:col-span-2 bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
          <h2 className="font-semibold text-gray-800 mb-4">Daily Sales Trend (Last 30 Days)</h2>
          {analytics?.daily_trend?.length > 0 ? (
            <Line data={dailyChart} options={{
              responsive: true,
              interaction: { mode: 'index', intersect: false },
              plugins: { legend: { position: 'top' } },
              scales: {
                y: { beginAtZero: true, title: { display: true, text: 'Revenue (₹)' } },
                y1: { type: 'linear', display: true, position: 'right', title: { display: true, text: 'Units' }, grid: { drawOnChartArea: false } }
              }
            }} height={120} />
          ) : (
            <div className="flex items-center justify-center h-32 text-gray-400">No recent sales data</div>
          )}
        </div>
        <div className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
          <h2 className="font-semibold text-gray-800 mb-4">Revenue by Category</h2>
          {analytics?.by_category?.length > 0 ? (
            <Bar data={catChart} options={{ responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } }} />
          ) : (
            <div className="flex items-center justify-center h-32 text-gray-400">No category data</div>
          )}
        </div>
      </div>
    </div>
  )
}
