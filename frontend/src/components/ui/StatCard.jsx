import React from 'react'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'

export default function StatCard({ icon: Icon, label, value, change, changeLabel, color = 'purple', loading = false }) {
  const colorMap = {
    purple: { bg: 'bg-purple-500/10', text: 'text-purple-400', border: 'border-purple-500/20' },
    emerald: { bg: 'bg-emerald-500/10', text: 'text-emerald-400', border: 'border-emerald-500/20' },
    amber: { bg: 'bg-amber-500/10', text: 'text-amber-400', border: 'border-amber-500/20' },
    blue: { bg: 'bg-blue-500/10', text: 'text-blue-400', border: 'border-blue-500/20' },
    red: { bg: 'bg-red-500/10', text: 'text-red-400', border: 'border-red-500/20' },
  }
  const c = colorMap[color] || colorMap.purple

  if (loading) {
    return (
      <div className="bg-[#1e2a45] border border-white/5 rounded-2xl p-6">
        <div className="skeleton h-4 w-24 rounded mb-4" />
        <div className="skeleton h-8 w-32 rounded mb-2" />
        <div className="skeleton h-3 w-20 rounded" />
      </div>
    )
  }

  const isPositive = change > 0
  const isNegative = change < 0

  return (
    <div className={`bg-[#1e2a45] border ${c.border} rounded-2xl p-6 hover:border-purple-500/40 transition-all duration-200 animate-fadeIn`}>
      <div className="flex items-start justify-between mb-4">
        <div className={`${c.bg} ${c.text} p-3 rounded-xl`}>
          {Icon && <Icon size={22} />}
        </div>
        {change !== undefined && (
          <div className={`flex items-center gap-1 text-xs font-medium px-2 py-1 rounded-full ${
            isPositive ? 'bg-emerald-500/10 text-emerald-400' :
            isNegative ? 'bg-red-500/10 text-red-400' :
            'bg-gray-500/10 text-gray-400'
          }`}>
            {isPositive ? <TrendingUp size={12} /> : isNegative ? <TrendingDown size={12} /> : <Minus size={12} />}
            {Math.abs(change)}%
          </div>
        )}
      </div>
      <div className="text-2xl font-bold text-white mb-1">{value}</div>
      <div className="text-sm text-gray-400">{label}</div>
      {changeLabel && <div className="text-xs text-gray-500 mt-1">{changeLabel}</div>}
    </div>
  )
}
