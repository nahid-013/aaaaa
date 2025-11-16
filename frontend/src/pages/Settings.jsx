import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import useGameStore from '../store/gameStore'
import LanguageSelector from '../components/LanguageSelector'
import './Settings.css'

const Settings = () => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { user } = useGameStore()

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A'
    return new Date(dateString).toLocaleDateString()
  }

  return (
    <div className="page">
      <div className="page-header">
        <button className="back-button" onClick={() => navigate(-1)}>
          ← {t('common.back')}
        </button>
        <h1 className="page-title">{t('settings.title')}</h1>
      </div>

      {/* Language Settings */}
      <div className="settings-section">
        <h3 className="settings-section-title">
          🌐 {t('settings.language')}
        </h3>
        <div className="settings-card">
          <LanguageSelector />
        </div>
      </div>

      {/* Account Information */}
      <div className="settings-section">
        <h3 className="settings-section-title">
          👤 {t('settings.account')}
        </h3>
        <div className="settings-card">
          <div className="settings-row">
            <span className="settings-label">{t('settings.username')}</span>
            <span className="settings-value">{user?.username || 'N/A'}</span>
          </div>
          <div className="settings-row">
            <span className="settings-label">{t('settings.telegramId')}</span>
            <span className="settings-value">{user?.telegram_id}</span>
          </div>
          <div className="settings-row">
            <span className="settings-label">{t('common.level')}</span>
            <span className="settings-value">{user?.level}</span>
          </div>
          <div className="settings-row">
            <span className="settings-label">{t('settings.memberSince')}</span>
            <span className="settings-value">{formatDate(user?.created_at)}</span>
          </div>
        </div>
      </div>

      {/* Statistics */}
      <div className="settings-section">
        <h3 className="settings-section-title">
          📊 {t('settings.stats')}
        </h3>
        <div className="settings-card">
          <div className="settings-row">
            <span className="settings-label">{t('settings.totalCoins')}</span>
            <span className="settings-value">{user?.coins || 0}</span>
          </div>
          <div className="settings-row">
            <span className="settings-label">{t('settings.totalBattles')}</span>
            <span className="settings-value">{user?.total_battles || 0}</span>
          </div>
          <div className="settings-row">
            <span className="settings-label">{t('settings.totalWins')}</span>
            <span className="settings-value">{user?.total_wins || 0}</span>
          </div>
          <div className="settings-row">
            <span className="settings-label">{t('common.winRate')}</span>
            <span className="settings-value">
              {user?.win_rate ? `${Math.round(user.win_rate * 100)}%` : '0%'}
            </span>
          </div>
          <div className="settings-row">
            <span className="settings-label">{t('settings.rating')}</span>
            <span className="settings-value">{user?.rating || 1000}</span>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Settings
