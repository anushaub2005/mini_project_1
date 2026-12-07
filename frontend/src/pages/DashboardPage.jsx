import { useEffect, useState } from 'react'
import { Package, ShoppingCart, TrendingUp, AlertTriangle, DollarSign, Warehouse, Bell, BarChart2 } from 'lucide-react'
import { Line, Bar, Doughnut } from 'react-chartjs-2'
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, ArcElement, Title, Tooltip, Legend, Filler } from 'chart.js'
import api from '../services/api'
import LoadingSpinner from '../components/ui/LoadingSpinner'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, ArcElement, Title, Tooltip, Legend, Filler)

function StatCard({ title, value, subtitle, icon: Icon, color, bgColor }) {
  return (
    <div className="bg-white rounded-2xl p-6 shadow-sm border border-gray-100 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-gray-500 font-medium">{title}</p>
          <p className="text-2xl font-bold text-gray-900 mt-1">{value}</p>
          {subtitle && <p className="text-xs text-gray-400 mt-1">{subtitle}</p>}
        </div>
        <div className={`w-12 h-12 ${bgColor} rounded-xl flex items-center justify-center`}>
          <Icon className={`w-6 h-6 ${color}`} />
        </div>
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const [summary, setSummary] = useState(null)
  const [salesTrends, setSalesTrends] = useState([])
  const [categoryData, setCategoryData] = useState([])
  const [topProducts, setTopProducts] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchAll = async () => {
      try {
        const [sumRes, trendsRes, catRes, topRes] = await Promise.all([
          api.get('/dashboard/summary'),
          api.get('/dashboard/sales-trends'),
          api.get('/dashboard/category-sales'),
          api.get('/dashboard/top-products'),
        ])
        setSummary(sumRes.data)
        setSalesTrends(trendsRes.data)
        setCategoryData(catRes.data)
        setTopProducts(topRes.data)
      } catch (err) {
        console.error('Dashboard error:', err)
      } finally {
        setLoading(false)
      }
    }
    fetchAll()
  }, [])

  if (loading) return <div className="flex items-center justify-center h-full py-20"><LoadingSpinner /></div>

  const salesChartData = {
    labels: salesTrends.map(d => d.month),
    datasets: [
      {
        label: 'Revenue (₹)',
        data: salesTrends.map(d => d.total_revenue),
        borderColor: '#8b5cf6',
        backgroundColor: 'rgba(139, 92, 246, 0.1)',
        fill: true,
        tension: 0.4,
        pointBackgroundColor: '#8b5cf6',
      },
    ],
  }

  const catChartData = {
    labels: categoryData.map(d => d.category),
    datasets: [{
      data: categoryData.map(d => d.total),
      backgroundColor: ['#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#ef4444'],
      borderWidth: 0,
    }],
  }

  const topProdData = {
    labels: topProducts.slice(0, 8).map(p => p.product_name?.substring(0, 20) || p.product_id),
    datasets: [{
      label: 'Units Sold',
      data: topProducts.slice(0, 8).map(p => p.total_qty),
      backgroundColor: 'rgba(139, 92, 246, 0.8)',
      borderRadius: 6,
    }],
  }

  const fmt = (n) => n?.toLocaleString('en-IN') || '0'
  const fmtRev = (n) => n ? `₹${(n/100000).toFixed(1)}L` : '₹0'

  return (
    <div className="p-6">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard Overview</h1>
        <p className="text-gray-500 text-sm mt-1">AI-powered insights for your inventory and demand</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard title="Total Products" value={fmt(summary?.total_products)} subtitle="In catalog" icon={Package} color="text-purple-600" bgColor="bg-purple-50" />
        <StatCard title="Total Revenue" value={fmtRev(summary?.total_revenue)} subtitle="All time" icon={DollarSign} color="text-green-600" bgColor="bg-green-50" />
        <StatCard title="Total Sales" value={fmt(summary?.total_sales)} subtitle="Units sold" icon={ShoppingCart} color="text-blue-600" bgColor="bg-blue-50" />
        <StatCard title="Predicted Demand" value={fmt(summary?.predicted_demand)} subtitle="30-day forecast" icon={TrendingUp} color="text-orange-600" bgColor="bg-orange-50" />
        <StatCard title="Total Inventory" value={fmt(summary?.total_inventory)} subtitle="Current stock" icon={Warehouse} color="text-cyan-600" bgColor="bg-cyan-50" />
        <StatCard title="Low Stock Products" value={fmt(summary?.low_stock_products)} subtitle="Need restock" icon={AlertTriangle} color="text-red-600" bgColor="bg-red-50" />
        <StatCard title="Unread Alerts" value={fmt(summary?.unread_alerts)} subtitle="Require attention" icon={Bell} color="text-yellow-600" bgColor="bg-yellow-50" />
        <StatCard title="Categories" value="5" subtitle="Product categories" icon={BarChart2} color="text-indigo-600" bgColor="bg-indigo-50" />
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-4">
        <div className="lg:col-span-2 bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
          <h2 className="text-base font-semibold text-gray-800 mb-4">Monthly Sales Trend</h2>
          {salesTrends.length > 0 ? (
            <Line data={salesChartData} options={{ responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } }} height={120} />
          ) : (
            <div className="flex items-center justify-center h-32 text-gray-400">No sales data available</div>
          )}
        </div>
        <div className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
          <h2 className="text-base font-semibold text-gray-800 mb-4">Sales by Category</h2>
          {categoryData.length > 0 ? (
            <Doughnut data={catChartData} options={{ responsive: true, plugins: { legend: { position: 'bottom' } } }} />
          ) : (
            <div className="flex items-center justify-center h-32 text-gray-400">No category data</div>
          )}
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
        <h2 className="text-base font-semibold text-gray-800 mb-4">Top Products by Sales Volume</h2>
        {topProducts.length > 0 ? (
          <Bar data={topProdData} options={{ responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } }} height={80} />
        ) : (
          <div className="flex items-center justify-center h-32 text-gray-400">No product data available</div>
        )}
      </div>
    </div>
  )
}
