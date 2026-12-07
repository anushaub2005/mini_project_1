import React from 'react'

export default function LoadingSkeleton({ rows = 3, className = '' }) {
  return (
    <div className={`space-y-3 ${className}`}>
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="flex gap-3">
          <div className="skeleton h-4 rounded flex-1" style={{ width: `${60 + Math.random() * 40}%` }} />
        </div>
      ))}
    </div>
  )
}

export function TableSkeleton({ cols = 5, rows = 6 }) {
  return (
    <div className="space-y-2">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="flex gap-4 py-3">
          {Array.from({ length: cols }).map((_, j) => (
            <div key={j} className="skeleton h-4 rounded flex-1" />
          ))}
        </div>
      ))}
    </div>
  )
}

export function CardSkeleton({ count = 4 }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="bg-[#1e2a45] border border-white/5 rounded-2xl p-6 space-y-4">
          <div className="skeleton h-10 w-10 rounded-xl" />
          <div className="skeleton h-7 w-24 rounded" />
          <div className="skeleton h-4 w-32 rounded" />
        </div>
      ))}
    </div>
  )
}
