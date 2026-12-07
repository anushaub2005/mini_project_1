import React from 'react'
import { AlertCircle, RefreshCw } from 'lucide-react'

export default function ErrorMessage({ message, onRetry }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 animate-fadeIn">
      <div className="bg-red-500/10 text-red-400 p-4 rounded-2xl mb-4">
        <AlertCircle size={28} />
      </div>
      <h3 className="text-base font-semibold text-white mb-1">Something went wrong</h3>
      <p className="text-sm text-gray-400 mb-4 text-center max-w-sm">{message}</p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="flex items-center gap-2 px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white text-sm rounded-lg transition-colors"
        >
          <RefreshCw size={14} />
          Try Again
        </button>
      )}
    </div>
  )
}
