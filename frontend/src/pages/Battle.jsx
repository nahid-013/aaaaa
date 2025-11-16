import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import useGameStore from '../store/gameStore'
import { petAPI, battleAPI } from '../services/api'
import { hapticFeedback } from '../utils/telegram'

const Battle = () => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const {
    user,
    pets,
    setPets,
    battleTeam,
    addToBattleTeam,
    removeFromBattleTeam,
    clearBattleTeam,
    showNotification
  } = useGameStore()
  const [loading, setLoading] = useState(false)
  const [battleResult, setBattleResult] = useState(null)

  useEffect(() => {
    if (user) {
      loadPets()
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

  const handlePetToggle = (pet) => {
    if (!pet.can_battle) {
      showNotification(t('petDetail.notReady'), 'error')
      return
    }

    hapticFeedback('light')
    if (battleTeam.find(p => p.id === pet.id)) {
      removeFromBattleTeam(pet.id)
    } else {
      if (battleTeam.length >= 3) {
        showNotification(t('battle.selectUpTo3'), 'warning')
        return
      }
      addToBattleTeam(pet)
    }
  }

  const handleStartBattle = async () => {
    if (battleTeam.length === 0) {
      showNotification(t('battle.selectTeam'), 'error')
      return
    }

    try {
      setLoading(true)
      hapticFeedback('medium')

      const petIds = battleTeam.map(p => p.id)
      const response = await battleAPI.create(user.id, petIds)

      hapticFeedback('success')
      setBattleResult(response.data)
      showNotification(
        response.data.winner_id === user.id ? t('battle.victory') : t('battle.defeat'),
        response.data.winner_id === user.id ? 'success' : 'error'
      )
      clearBattleTeam()
      await loadPets()
    } catch (error) {
      console.error('Battle failed:', error)
      showNotification(error.response?.data?.detail || t('common.error'), 'error')
      hapticFeedback('error')
    } finally {
      setLoading(false)
    }
  }

  const availablePets = pets.filter(p => p.can_battle)

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">{t('battle.title')}</h1>
        <p className="page-subtitle">{t('battle.selectTeam')}</p>
      </div>

      {/* Battle Mode Selection */}
      <div style={{ marginBottom: '20px', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
        <button
          className="card"
          onClick={() => navigate('/solo-run')}
          style={{
            padding: '20px',
            cursor: 'pointer',
            border: 'none',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '8px'
          }}
        >
          <div style={{ fontSize: '40px' }}>🏃</div>
          <div style={{ fontWeight: 'bold', fontSize: '16px' }}>{t('battle.soloRun')}</div>
          <div style={{ fontSize: '12px', opacity: 0.9 }}>{t('battle.soloRunDesc')}</div>
        </button>

        <div
          className="card"
          style={{
            padding: '20px',
            background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
            color: 'white',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '8px',
            border: '2px solid rgba(255,255,255,0.3)'
          }}
        >
          <div style={{ fontSize: '40px' }}>⚔️</div>
          <div style={{ fontWeight: 'bold', fontSize: '16px' }}>{t('battle.teamBattle')}</div>
          <div style={{ fontSize: '12px', opacity: 0.9 }}>{t('battle.teamBattleDesc')}</div>
        </div>
      </div>

      {battleResult && (
        <div
          className="card"
          style={{
            marginBottom: '20px',
            background: battleResult.winner_id === user.id
              ? 'linear-gradient(135deg, rgba(76, 175, 80, 0.2), rgba(76, 175, 80, 0.1))'
              : 'linear-gradient(135deg, rgba(244, 67, 54, 0.2), rgba(244, 67, 54, 0.1))'
          }}
        >
          <h3>{battleResult.winner_id === user.id ? `🎉 ${t('battle.victory')}` : `💔 ${t('battle.defeat')}`}</h3>
          <p style={{ marginTop: '12px', fontSize: '14px' }}>
            {t('common.coins')}: {battleResult.coins_reward}, XP: {battleResult.experience_reward}
            {battleResult.ton_reward > 0 && `, ${battleResult.ton_reward} TON!`}
          </p>
          <button
            className="action-button secondary-button"
            style={{ marginTop: '12px' }}
            onClick={() => setBattleResult(null)}
          >
            {t('common.close')}
          </button>
        </div>
      )}

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3>{t('battle.selected', { count: battleTeam.length })}</h3>
        {battleTeam.length === 0 ? (
          <p style={{ color: 'var(--tg-theme-hint-color)', marginTop: '8px', fontSize: '14px' }}>
            {t('battle.selectUpTo3')}
          </p>
        ) : (
          <div style={{ marginTop: '12px' }}>
            {battleTeam.map((pet, index) => (
              <div
                key={pet.id}
                style={{
                  padding: '8px',
                  background: 'rgba(0,0,0,0.05)',
                  borderRadius: '8px',
                  marginBottom: '8px',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center'
                }}
              >
                <span>{index + 1}. {pet.name} (Lvl {pet.level})</span>
                <button
                  onClick={() => removeFromBattleTeam(pet.id)}
                  style={{
                    background: 'transparent',
                    border: 'none',
                    fontSize: '20px',
                    cursor: 'pointer'
                  }}
                >
                  ✕
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {availablePets.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">😴</div>
          <p className="empty-state-text">
            {t('battle.noPetsReady')}
          </p>
        </div>
      ) : (
        <div>
          <h3 style={{ marginBottom: '12px' }}>{t('battle.availablePets')}</h3>
          {availablePets.map(pet => (
            <div
              key={pet.id}
              className="pet-card"
              onClick={() => handlePetToggle(pet)}
              style={{
                border: battleTeam.find(p => p.id === pet.id)
                  ? '2px solid var(--tg-theme-button-color)'
                  : '2px solid transparent'
              }}
            >
              <div className="pet-header">
                <div className="pet-name">{pet.name}</div>
                <span className={`pet-rarity rarity-${pet.rarity}`}>
                  {pet.rarity}
                </span>
              </div>
              <div className="pet-type">
                {t('common.level')} {pet.level} • {t('battle.power')}: {pet.power_level}
              </div>
            </div>
          ))}
        </div>
      )}

      <button
        className="action-button"
        style={{ marginTop: '20px', width: '100%' }}
        onClick={handleStartBattle}
        disabled={loading || battleTeam.length === 0}
      >
        {loading ? t('battle.findingOpponent') : t('battle.startBattle')}
      </button>
    </div>
  )
}

export default Battle
