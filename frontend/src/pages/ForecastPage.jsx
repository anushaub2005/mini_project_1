import { useState, useEffect } from 'react'
import { TrendingUp, Zap, AlertCircle, CheckCircle } from 'lucide-react'
import { Line } from 'react-chartjs-2'
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler } from 'chart.js'
import api from '../services/api'
import LoadingSpinner from '../components/ui/LoadingSpinner'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler)

export default function ForecastPage() {
  const [products, setProducts] = useState([])
  const [selectedProduct, setSelectedProduct] = useState('')
  const [discount, setDiscount] = useState(0)
  const [promotion, setPromotion] = useState(0)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/products').then(res => {
      setProducts(res.data)
      if (res.data.length > 0) setSelectedProduct(res.data[0].product_id)
    }).catch(() => {})
  }, [])

  const handleForecast = async () => {
    if (!selectedProduct) return
    setLoading(true)
    setError('')
    setResult(null)
    try {
      const res = await api.post('/forecast/predict', {
        product_id: selectedProduct,
        horizon: 30,
        override_discount: discount > 0 ? discount / 100 : null,
        override_promotion: promotion,
      })
      setResult(res.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Forecast generation failed')
    } finally {
      setLoading(false)
    }
  }

  const selectedProd = products.find(p => p.product_id === selectedProduct)

  const chartData = result?.daily_forecast ? {
    labels: result.daily_forecast.map(d => d.date),
    datasets: [{
      label: 'Predicted Daily Demand',
      data: result.daily_forecast.map(d => d.predicted_demand),
      borderColor: '#8b5cf6',
      backgroundColor: 'rgba(139, 92, 246, 0.1)',
      fill: true,
      tension: 0.4,
      pointRadius: 3,
    }],
  } : null

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">AI Demand Forecasting</h1>
        <p className="text-gray-500 text-sm mt-1">Generate multi-horizon demand predictions using trained ML models</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Input Panel */}
        <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
          <h2 className="font-semibold text-gray-800 mb-4 flex items-center gap-2"><Zap className="w-4 h-4 text-purple-600" /> Forecast Settings</h2>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">Select Product</label>
              <select value={selectedProduct} onChange={e => setSelectedProduct(e.target.value)} className="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-purple-500">
                {products.map(p => <option key={p.product_id} value={p.product_id}>{p.product_name}</option>)}
              </select>
            </div>

            {selectedProd && (
              <div className="p-3 bg-purple-50 rounded-xl text-sm">
                <p className="text-purple-700 font-medium">{selectedProd.product_name}</p>
                <p className="text-purple-500 text-xs mt-0.5">Category: {selectedProd.category} | Stock: {selectedProd.current_stock}</p>
              </div>
            )}

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">Discount Override (%)</label>
              <input type="range" min="0" max="50" value={discount} onChange={e => setDiscount(parseInt(e.target.value))} className="w-full accent-purple-600" />
              <div className="flex justify-between text-xs text-gray-400 mt-1"><span>0%</span><span className="font-medium text-purple-600">{discount}%</span><span>50%</span></div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">Promotion Active</label>
              <div className="flex gap-3">
                {[0, 1].map(v => (
                  <button key={v} onClick={() => setPromotion(v)} className={`flex-1 py-2 rounded-xl text-sm font-medium border transition-all ${promotion === v ? 'bg-purple-600 text-white border-purple-600' : 'border-gray-200 text-gray-600 hover:border-purple-300'}`}>
                    {v === 0 ? 'No Promo' : 'Active Promo'}
                  </button>
                ))}
              </div>
            </div>

            {error && (
              <div className="p-3 bg-red-50 border border-red-200 text-red-600 rounded-xl text-sm flex items-start gap-2">
                <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5" />
                {error}
              </div>
            )}

            <button onClick={handleForecast} disabled={loading || !selectedProduct} className="w-full py-3 bg-purple-600 text-white rounded-xl font-medium hover:bg-purple-700 disabled:opacity-50 transition-all flex items-center justify-center gap-2">
              {loading ? <><LoadingSpinner /><span>Generating...</span></> : <><Zap className="w-4 h-4" /><span>Generate Forecast</span></>}
            </button>
          </div>
        </div>

        {/* Results */}
        <div className="lg:col-span-2 space-y-4">
          {result ? (
            <>
              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
                <div className="flex items-center gap-2 mb-4">
                  <CheckCircle className="w-5 h-5 text-green-500" />
                  <h2 className="font-semibold text-gray-800">Forecast Results</h2>
                  <span className="ml-auto text-xs px-2 py-0.5 bg-purple-100 text-purple-700 rounded-full">{result.model_used}</span>
                </div>

                <div className="grid grid-cols-3 gap-4 mb-5">
                  {[
                    { label: '7-Day Demand', value: Math.round(result.forecast_7), sub: 'units' },
                    { label: '15-Day Demand', value: Math.round(result.forecast_15), sub: 'units' },
                    { label: '30-Day Demand', value: Math.round(result.forecast_30), sub: 'units' },
                  ].map(({ label, value, sub }) => (
                    <div key={label} className="p-4 bg-gradient-to-br from-purple-50 to-indigo-50 rounded-xl text-center border border-purple-100">
                      <p className="text-xs text-gray-500 font-medium">{label}</p>
                      <p className="text-2xl font-bold text-purple-700 mt-1">{value?.toLocaleString()}</p>
                      <p className="text-xs text-gray-400">{sub}</p>
                    </div>
                  ))}
                </div>

                {selectedProd && (
                  <div className="grid grid-cols-2 gap-3 text-sm">
                    <div className="p-3 bg-green-50 rounded-xl">
                      <p className="text-xs text-gray-500">Expected Revenue (30d)</p>
                      <p className="font-semibold text-green-700">₹{(result.forecast_30 * selectedProd.unit_price).toLocaleString('en-IN', {maximumFractionDigits: 0})}</p>
                    </div>
                    <div className="p-3 bg-orange-50 rounded-xl">
                      <p className="text-xs text-gray-500">Recommended Stock</p>
                      <p className="font-semibold text-orange-700">{Math.round(result.forecast_30 * 1.2)} units</p>
                    </div>
                  </div>
                )}
              </div>

              {chartData && (
                <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
                  <h2 className="font-semibold text-gray-800 mb-4">30-Day Daily Demand Forecast</h2>
                  <Line data={chartData} options={{ responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, title: { display: true, text: 'Units' } } } }} height={120} />
                </div>
              )}
            </>
          ) : (
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-12 flex flex-col items-center justify-center text-center">
              <div className="w-16 h-16 bg-purple-50 rounded-2xl flex items-center justify-center mb-4">
                <TrendingUp className="w-8 h-8 text-purple-400" />
              </div>
              <h3 className="text-gray-700 font-semibold mb-2">Ready to Forecast</h3>
              <p className="text-gray-400 text-sm max-w-xs">Select a product and click Generate Forecast to see AI-powered demand predictions</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
