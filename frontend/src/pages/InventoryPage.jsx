import { useState, useEffect } from 'react'
import { Warehouse, AlertTriangle, TrendingDown, RefreshCw } from 'lucide-react'
import api from '../services/api'
import LoadingSpinner from '../components/ui/LoadingSpinner'

const STATUS_CONFIG = {
  out_of_stock: { label: 'Out of Stock', className: 'bg-red-100 text-red-700' },
  critical: { label: 'Critical', className: 'bg-red-100 text-red-700' },
  warning: { label: 'Low Stock', className: 'bg-orange-100 text-orange-700' },
  normal: { label: 'Normal', className: 'bg-green-100 text-green-700' },
}

export default function InventoryPage() {
  const [inventory, setInventory] = useState([])
  const [recommendations, setRecommendations] = useState([])
  const [loading, setLoading] = useState(true)
  const [recLoading, setRecLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('inventory')

  const fetchInventory = async () => {
    setLoading(true)
    try {
      const res = await api.get('/inventory')
      setInventory(res.data)
    } catch {}
    setLoading(false)
  }

  const fetchRecommendations = async () => {
    setRecLoading(true)
    try {
      const res = await api.get('/inventory/recommendations')
      setRecommendations(res.data)
    } catch {}
    setRecLoading(false)
  }

  useEffect(() => {
    fetchInventory()
    fetchRecommendations()
  }, [])

  const critical = inventory.filter(i => ['critical', 'out_of_stock'].includes(i.status))
  const warning = inventory.filter(i => i.status === 'warning')
  const normal = inventory.filter(i => i.status === 'normal')

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Inventory Intelligence</h1>
          <p className="text-gray-500 text-sm mt-1">AI-powered inventory management and restocking recommendations</p>
        </div>
        <button onClick={() => { fetchInventory(); fetchRecommendations() }} className="flex items-center gap-2 px-4 py-2 border border-gray-200 rounded-xl text-sm text-gray-600 hover:bg-gray-50">
          <RefreshCw className="w-4 h-4" /> Refresh
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-white rounded-2xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-red-50 rounded-xl flex items-center justify-center"><AlertTriangle className="w-5 h-5 text-red-500" /></div>
            <div>
              <p className="text-xs text-gray-500">Critical</p>
              <p className="text-xl font-bold text-red-600">{critical.length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-2xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-orange-50 rounded-xl flex items-center justify-center"><TrendingDown className="w-5 h-5 text-orange-500" /></div>
            <div>
              <p className="text-xs text-gray-500">Low Stock</p>
              <p className="text-xl font-bold text-orange-600">{warning.length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-2xl p-4 shadow-sm border border-gray-100">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-green-50 rounded-xl flex items-center justify-center"><Warehouse className="w-5 h-5 text-green-500" /></div>
            <div>
              <p className="text-xs text-gray-500">Normal</p>
              <p className="text-xl font-bold text-green-600">{normal.length}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 mb-5">
        {[{ id: 'inventory', label: 'Inventory Status' }, { id: 'recommendations', label: 'Restock Recommendations' }].map(tab => (
          <button key={tab.id} onClick={() => setActiveTab(tab.id)} className={`px-4 py-2 rounded-xl text-sm font-medium transition-all ${activeTab === tab.id ? 'bg-purple-600 text-white' : 'bg-white text-gray-600 border border-gray-200 hover:border-purple-300'}`}>
            {tab.label}
          </button>
        ))}
      </div>

      {activeTab === 'inventory' ? (
        loading ? <div className="flex justify-center py-12"><LoadingSpinner /></div> : (
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-100">
                <tr>
                  {['Product ID', 'Product Name', 'Category', 'Current Stock', 'Safety Stock', 'Reorder Point', 'Status'].map(h => (
                    <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {inventory.length === 0 ? (
                  <tr><td colSpan={7} className="text-center py-12 text-gray-400">No inventory data available</td></tr>
                ) : inventory.map(item => {
                  const cfg = STATUS_CONFIG[item.status] || STATUS_CONFIG.normal
                  return (
                    <tr key={item.product_id} className="hover:bg-gray-50">
                      <td className="px-4 py-3 font-mono text-sm text-purple-600">{item.product_id}</td>
                      <td className="px-4 py-3 text-sm font-medium text-gray-900">{item.product_name}</td>
                      <td className="px-4 py-3 text-sm text-gray-500">{item.category}</td>
                      <td className="px-4 py-3 text-sm font-bold text-gray-900">{item.current_stock}</td>
                      <td className="px-4 py-3 text-sm text-gray-500">{item.safety_stock}</td>
                      <td className="px-4 py-3 text-sm text-gray-500">{item.reorder_point}</td>
                      <td className="px-4 py-3"><span className={`px-2 py-0.5 rounded-full text-xs font-medium ${cfg.className}`}>{cfg.label}</span></td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )
      ) : (
        recLoading ? <div className="flex justify-center py-12"><LoadingSpinner /></div> : (
          <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-100">
                <tr>
                  {['Product', 'Current Stock', 'Predicted Demand', 'Reorder Point', 'Recommended Qty', 'Est. Shortage', 'Stockout In'].map(h => (
                    <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {recommendations.length === 0 ? (
                  <tr><td colSpan={7} className="text-center py-12 text-gray-400">No recommendations yet. Run inventory check to generate.</td></tr>
                ) : recommendations.map(rec => (
                  <tr key={rec.id || rec.product_id} className="hover:bg-gray-50">
                    <td className="px-4 py-3 font-mono text-sm text-purple-600">{rec.product_id}</td>
                    <td className="px-4 py-3 text-sm font-medium">{rec.current_stock}</td>
                    <td className="px-4 py-3 text-sm">{Math.round(rec.predicted_demand_30d || 0)}</td>
                    <td className="px-4 py-3 text-sm">{rec.reorder_point}</td>
                    <td className="px-4 py-3 text-sm font-semibold text-purple-700">{rec.recommended_order_qty}</td>
                    <td className="px-4 py-3 text-sm text-red-600">{rec.estimated_shortage > 0 ? rec.estimated_shortage : '—'}</td>
                    <td className="px-4 py-3 text-sm">{rec.stockout_days_remaining != null ? `${rec.stockout_days_remaining}d` : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )
      )}
    </div>
  )
}
