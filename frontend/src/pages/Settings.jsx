import { useState, useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import { ArrowLeft, Volume2, Globe, Send, User, BarChart3, Coins, Trophy, Star, Calendar } from 'lucide-react'
import useGameStore from '../store/gameStore'
import LanguageSelector from '../components/LanguageSelector'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import LevelProgress from '../components/ui/LevelProgress'
import './Settings.css'

const Settings = () => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { user } = useGameStore()
  const [soundEnabled, setSoundEnabled] = useState(true)

  useEffect(() => {
    // Load sound setting from localStorage
    const savedSoundSetting = localStorage.getItem('soundEnabled')
    if (savedSoundSetting !== null) {
      setSoundEnabled(savedSoundSetting === 'true')
    }
  }, [])

  const handleSoundToggle = () => {
    const newValue = !soundEnabled
    setSoundEnabled(newValue)
    localStorage.setItem('soundEnabled', newValue.toString())
  }

  const handleTelegramChannel = () => {
    // Open Telegram channel - replace with your actual channel URL
    const channelUrl = 'https://t.me/hunt_game_official'
    if (window.Telegram?.WebApp) {
      window.Telegram.WebApp.openTelegramLink(channelUrl)
    } else {
      window.open(channelUrl, '_blank')
    }
  }

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A'
    return new Date(dateString).toLocaleDateString()
  }

  // Calculate XP needed for next level (level^2 * 100 formula based on backend)
  const calculateNextLevelXP = (level) => {
    return Math.pow(level + 1, 2) * 100
  }

  const nextLevelXP = user ? calculateNextLevelXP(user.level) : 100

  return (
    <div className="page">
      <div className="page-header mb-6">
        <Button variant="ghost" onClick={() => navigate(-1)} className="mb-2 flex items-center gap-2 px-2">
          <ArrowLeft size={20} />
          {t('common.back')}
        </Button>
        <h1 className="page-title text-2xl font-bold">{t('settings.title')}</h1>
      </div>

      {/* Sound Settings */}
      <div className="mb-6">
        <h3 className="text-lg font-bold mb-3 flex items-center gap-2">
          <Volume2 size={20} className="text-primary" />
          {t('settings.sound')}
        </h3>
        <Card>
          <div className="flex justify-between items-center">
            <span className="font-medium">{t('settings.backgroundMusic')}</span>
            <Button
              onClick={handleSoundToggle}
              variant={soundEnabled ? 'primary' : 'secondary'}
              size="sm"
            >
              {soundEnabled ? t('settings.on') : t('settings.off')}
            </Button>
          </div>
        </Card>
      </div>

      {/* Language Settings */}
      <div className="mb-6">
        <h3 className="text-lg font-bold mb-3 flex items-center gap-2">
          <Globe size={20} className="text-primary" />
          {t('settings.language')}
        </h3>
        <Card>
          <LanguageSelector />
        </Card>
      </div>

      {/* Community */}
      <div className="mb-6">
        <h3 className="text-lg font-bold mb-3 flex items-center gap-2">
          <Send size={20} className="text-primary" />
          {t('settings.community')}
        </h3>
        <Card className="p-0">
          <Button
            onClick={handleTelegramChannel}
            className="w-full bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 flex items-center justify-center gap-2"
          >
            <Send size={20} />
            {t('settings.joinTelegramChannel')}
          </Button>
        </Card>
      </div>

      {/* Account Information */}
      <div className="mb-6">
        <h3 className="text-lg font-bold mb-3 flex items-center gap-2">
          <User size={20} className="text-primary" />
          {t('settings.account')}
        </h3>
        <Card>
          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <span className="text-muted text-sm">{t('settings.username')}</span>
              <span className="font-medium">{user?.username || 'N/A'}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-muted text-sm">{t('settings.telegramId')}</span>
              <span className="font-medium">{user?.telegram_id}</span>
            </div>

            {/* Level Progress */}
            <div className="pt-2 border-t">
              <LevelProgress
                level={user?.level || 1}
                currentXP={user?.experience || 0}
                nextLevelXP={nextLevelXP}
                variant="default"
              />
            </div>

            <div className="flex justify-between items-center">
              <span className="text-muted text-sm flex items-center gap-1">
                <Calendar size={14} />
                {t('settings.memberSince')}
              </span>
              <span className="font-medium">{formatDate(user?.created_at)}</span>
            </div>
          </div>
        </Card>
      </div>

      {/* Statistics */}
      <div className="mb-6">
        <h3 className="text-lg font-bold mb-3 flex items-center gap-2">
          <BarChart3 size={20} className="text-primary" />
          {t('settings.stats')}
        </h3>
        <Card>
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-muted text-sm flex items-center gap-1">
                <Coins size={14} className="text-yellow-500" />
                {t('settings.totalCoins')}
              </span>
              <span className="font-medium">{user?.coins || 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-muted text-sm flex items-center gap-1">
                <Trophy size={14} className="text-blue-500" />
                {t('settings.totalBattles')}
              </span>
              <span className="font-medium">{user?.total_battles || 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-muted text-sm flex items-center gap-1">
                <Trophy size={14} className="text-green-500" />
                {t('settings.totalWins')}
              </span>
              <span className="font-medium">{user?.total_wins || 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-muted text-sm">{t('common.winRate')}</span>
              <span className="font-medium">
                {user?.win_rate ? `${Math.round(user.win_rate * 100)}%` : '0%'}
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-muted text-sm flex items-center gap-1">
                <Star size={14} className="text-orange-500" />
                {t('settings.rating')}
              </span>
              <span className="font-medium">{user?.rating || 1000}</span>
            </div>
          </div>
        </Card>
      </div>
    </div>
  )
}

export default Settings
