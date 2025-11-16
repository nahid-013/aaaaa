import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import useGameStore from '../store/gameStore'
import { petAPI, rewardAPI } from '../services/api'
import { hapticFeedback } from '../utils/telegram'

const Rewards = () => {
  const { t } = useTranslation()
  const { user, pets, setPets, showNotification } = useGameStore()
  const [rewardStatus, setRewardStatus] = useState(null)
  const [selectedPetId, setSelectedPetId] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (user) {
      loadPets()
      loadRewardStatus()
    }
  }, [user])

  const loadPets = async () => {
    try {
      const response = await petAPI.getUserPets(user.id)
      setPets(response.data)
    } catch (error) {
      console.error('Failed to load pets:', error)
    }
  }

  const loadRewardStatus = async () => {
    try {
      const response = await rewardAPI.getTodayStatus(user.id)
      setRewardStatus(response.data)
    } catch (error) {
      console.error('Failed to load reward status:', error)
    }
  }

  const handleClaimReward = async () => {
    try {
      setLoading(true)
      hapticFeedback('medium')

      const response = await rewardAPI.claim(user.id, selectedPetId)

      hapticFeedback('success')
      showNotification(response.data.message, 'success')
      await loadRewardStatus()

      // Refresh user data in store
      // In a real app, you'd update the user state with new coins/xp
    } catch (error) {
      console.error('Failed to claim reward:', error)
      showNotification(error.response?.data?.detail || t('rewards.failedToClaim'), 'error')
      hapticFeedback('error')
    } finally {
      setLoading(false)
    }
  }

  const canClaim = rewardStatus?.can_claim_more ?? false
  const claimsLeft = rewardStatus
    ? rewardStatus.max_claims_per_day - rewardStatus.total_claims_today
    : 20

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">{t('rewards.title')}</h1>
        <p className="page-subtitle">{t('rewards.subtitle')}</p>
      </div>

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3>{t('rewards.todaysProgress')}</h3>
        <div className="stats-grid" style={{ marginTop: '16px' }}>
          <div className="stat-card">
            <div className="stat-value">{rewardStatus?.total_claims_today || 0}</div>
            <div className="stat-label">{t('rewards.claimed')}</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{claimsLeft}</div>
            <div className="stat-label">{t('rewards.remaining')}</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{rewardStatus?.coins_collected || 0}</div>
            <div className="stat-label">{t('rewards.coinsToday')}</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{rewardStatus?.ton_collected?.toFixed(2) || '0.00'}</div>
            <div className="stat-label">{t('rewards.tonToday')}</div>
          </div>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3>ℹ️ {t('rewards.rewardInfo')}</h3>
        <ul style={{ marginTop: '12px', fontSize: '14px', lineHeight: '1.6', paddingLeft: '20px' }}>
          <li>{t('rewards.rule1')}</li>
          <li>{t('rewards.rule2')}</li>
          <li>{t('rewards.rule3')}</li>
          <li>{t('rewards.rule4')}</li>
          <li>{t('rewards.rule5')}</li>
        </ul>
      </div>

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3 style={{ marginBottom: '12px' }}>{t('rewards.selectPet')}</h3>
        {pets.length === 0 ? (
          <p style={{ fontSize: '14px', color: 'var(--tg-theme-hint-color)' }}>
            {t('rewards.noPetsAvailable')}
          </p>
        ) : (
          <div style={{ display: 'grid', gap: '8px' }}>
            <div
              onClick={() => setSelectedPetId(null)}
              style={{
                padding: '12px',
                background: selectedPetId === null
                  ? 'var(--tg-theme-button-color)'
                  : 'rgba(0,0,0,0.05)',
                color: selectedPetId === null
                  ? 'var(--tg-theme-button-text-color)'
                  : 'var(--tg-theme-text-color)',
                borderRadius: '8px',
                cursor: 'pointer',
                fontWeight: '600',
                textAlign: 'center'
              }}
            >
              {t('rewards.generalReward')}
            </div>
            {pets.map(pet => (
              <div
                key={pet.id}
                onClick={() => setSelectedPetId(pet.id)}
                style={{
                  padding: '12px',
                  background: selectedPetId === pet.id
                    ? 'var(--tg-theme-button-color)'
                    : 'rgba(0,0,0,0.05)',
                  color: selectedPetId === pet.id
                    ? 'var(--tg-theme-button-text-color)'
                    : 'var(--tg-theme-text-color)',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center'
                }}
              >
                <span>{pet.name} ({t('breeding.lvl')} {pet.level})</span>
                <span className={`pet-rarity rarity-${pet.rarity}`}>
                  {pet.rarity}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      <button
        className="action-button"
        style={{ width: '100%' }}
        onClick={handleClaimReward}
        disabled={loading || !canClaim}
      >
        {loading ? t('rewards.claiming') : canClaim ? t('rewards.claimReward') : t('rewards.noClaimsLeft')}
      </button>

      {!canClaim && (
        <p style={{ textAlign: 'center', marginTop: '12px', fontSize: '14px', color: 'var(--tg-theme-hint-color)' }}>
          {t('rewards.comeBackTomorrow')}
        </p>
      )}
    </div>
  )
}

export default Rewards
