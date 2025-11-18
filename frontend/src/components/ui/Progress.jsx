const Progress = ({ value, max = 100, className = '', showLabel = false, label = '' }) => {
  const percentage = Math.min(100, Math.max(0, (value / max) * 100))

  return (
    <div className={`w-full ${className}`}>
      {showLabel && label && (
        <div className="flex justify-between items-center mb-2 text-sm">
          <span className="font-medium">{label}</span>
          <span className="text-muted">
            {Math.round(value)}/{max}
          </span>
        </div>
      )}
      <div className="w-full bg-secondary rounded-full h-2.5 overflow-hidden relative">
        <div
          className="h-full bg-gradient-to-r from-primary to-accent transition-all duration-500 ease-out relative overflow-hidden"
          style={{ width: `${percentage}%` }}
        >
          {/* Animated shine effect */}
          <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/30 to-transparent animate-shimmer" />
        </div>
      </div>
    </div>
  )
}

export default Progress
