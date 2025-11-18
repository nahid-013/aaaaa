const StatBar = ({ value, max = 100, color = 'blue', label, icon, className = '' }) => {
  const percentage = Math.min(100, Math.max(0, (value / max) * 100))

  const colors = {
    blue: 'bg-blue-500',
    green: 'bg-green-500',
    red: 'bg-red-500',
    yellow: 'bg-yellow-500',
    purple: 'bg-purple-500',
  }

  return (
    <div className={`w-full ${className}`}>
      {label && (
        <div className="flex justify-between items-center mb-1 text-sm">
          <span className="font-medium flex items-center gap-1">
            {icon && <span>{icon}</span>}
            {label}
          </span>
          <span className="text-muted">{Math.round(value)}/{max}</span>
        </div>
      )}
      <div className="w-full bg-secondary rounded-full h-2.5 overflow-hidden">
        <div
          className={`h-full transition-all duration-300 ${colors[color] || colors.blue}`}
          style={{ width: `${percentage}%` }}
        />
      </div>
    </div>
  )
}

export default StatBar
