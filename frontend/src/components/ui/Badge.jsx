const Badge = ({ children, variant = 'default', className = '' }) => {
  const variants = {
    default: 'bg-primary text-primary-foreground',
    secondary: 'bg-secondary text-secondary-foreground',
    destructive: 'bg-destructive text-destructive-foreground',
    outline: 'border border-border text-foreground',
    success: 'bg-green-500 text-white',
    warning: 'bg-yellow-500 text-white',
    common: 'bg-gray-400 text-white',
    rare: 'bg-blue-500 text-white',
    epic: 'bg-purple-600 text-white',
    legendary: 'bg-orange-500 text-white',
    mythic: 'bg-gradient-to-r from-purple-600 to-pink-600 text-white',
  }

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold ${variants[variant] || variants.default} ${className}`}
    >
      {children}
    </span>
  )
}

export default Badge
