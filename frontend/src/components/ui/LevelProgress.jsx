import { TrendingUp, Star, Award } from 'lucide-react'
import Progress from './Progress'
import Badge from './Badge'

const LevelProgress = ({ level, currentXP, nextLevelXP, className = '', variant = 'default' }) => {
  const percentage = Math.min(100, Math.max(0, (currentXP / nextLevelXP) * 100))

  // Different variants for different displays
  if (variant === 'compact') {
    return (
      <div className={`flex items-center gap-3 ${className}`}>
        <div className="flex items-center gap-2">
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary to-accent flex items-center justify-center text-white font-bold shadow-md">
            {level}
          </div>
          <div className="flex-1 min-w-[120px]">
            <div className="text-xs text-muted mb-1">Level {level}</div>
            <Progress value={currentXP} max={nextLevelXP} />
          </div>
        </div>
        <div className="text-xs text-muted whitespace-nowrap">
          {Math.round(currentXP)}/{nextLevelXP} XP
        </div>
      </div>
    )
  }

  if (variant === 'card') {
    return (
      <div className={`bg-gradient-to-br from-primary/10 to-accent/10 rounded-lg p-4 border border-primary/20 ${className}`}>
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-3">
            <div className="relative">
              <div className="w-16 h-16 rounded-full bg-gradient-to-br from-primary to-accent flex items-center justify-center text-white font-bold text-2xl shadow-lg">
                {level}
              </div>
              <div className="absolute -top-1 -right-1 bg-yellow-400 rounded-full p-1">
                <Star size={12} className="text-white fill-white" />
              </div>
            </div>
            <div>
              <div className="text-sm text-muted flex items-center gap-1">
                <TrendingUp size={14} />
                Current Level
              </div>
              <div className="text-2xl font-bold">Level {level}</div>
            </div>
          </div>
          <Badge variant="secondary" className="flex items-center gap-1">
            <Award size={12} />
            {Math.round(percentage)}%
          </Badge>
        </div>
        <div className="space-y-2">
          <div className="flex justify-between items-center text-sm">
            <span className="text-muted">Progress to Level {level + 1}</span>
            <span className="font-semibold">
              {Math.round(currentXP).toLocaleString()} / {nextLevelXP.toLocaleString()} XP
            </span>
          </div>
          <div className="relative">
            <Progress value={currentXP} max={nextLevelXP} />
            <div className="absolute inset-0 flex items-center justify-center">
              <span className="text-xs font-bold text-white drop-shadow-md">
                {Math.round(percentage)}%
              </span>
            </div>
          </div>
          <div className="text-xs text-muted text-center">
            {(nextLevelXP - currentXP).toLocaleString()} XP to next level
          </div>
        </div>
      </div>
    )
  }

  // Default variant
  return (
    <div className={`flex items-center gap-4 ${className}`}>
      <div className="relative flex-shrink-0">
        <div className="w-14 h-14 rounded-full bg-gradient-to-br from-primary to-accent flex items-center justify-center text-white font-bold text-xl shadow-lg ring-4 ring-primary/20">
          {level}
        </div>
        <div className="absolute -bottom-1 -right-1 bg-yellow-400 rounded-full p-1.5 shadow-md">
          <Star size={10} className="text-white fill-white" />
        </div>
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between mb-1.5">
          <span className="text-sm font-semibold">Level {level}</span>
          <span className="text-xs text-muted">
            {Math.round(currentXP).toLocaleString()} / {nextLevelXP.toLocaleString()} XP
          </span>
        </div>
        <div className="relative">
          <Progress value={currentXP} max={nextLevelXP} />
        </div>
        <div className="text-xs text-muted mt-1">
          {(nextLevelXP - currentXP).toLocaleString()} XP to Level {level + 1}
        </div>
      </div>
    </div>
  )
}

export default LevelProgress
