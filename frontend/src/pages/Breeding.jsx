import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import useGameStore from '../store/gameStore'
import { petAPI, breedingAPI } from '../services/api'
import { hapticFeedback } from '../utils/telegram'

const Breeding = () => {
  const { t } = useTranslation()
  const {
    user,
    pets,
    setPets,
    breedingParents,
    addBreedingParent,
    setBreedingParents,
    clearBreedingParents,
    showNotification
  } = useGameStore()
  const [loading, setLoading] = useState(false)
  const [activeBreedings, setActiveBreedings] = useState([])

  useEffect(() => {
    if (user) {
      loadPets()
      loadBreedings()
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

  const loadBreedings = async () => {
    try {
      const response = await breedingAPI.getUserBreedings(user.id)
      setActiveBreedings(response.data.filter(b => b.status !== 'completed'))
    } catch (error) {
      console.error('Failed to load breedings:', error)
    }
  }

  const handlePetToggle = (pet) => {
    if (!pet.can_breed) {
      showNotification(t('breeding.mustBeLevel10'), 'error')
      return
    }

    hapticFeedback('light')
    if (breedingParents.find(p => p.id === pet.id)) {
      setBreedingParents(breedingParents.filter(p => p.id !== pet.id))
    } else {
      if (breedingParents.length >= 2) {
        showNotification(t('breeding.selectBothParents'), 'warning')
        return
      }
      addBreedingParent(pet)
    }
  }

  const handleStartBreeding = async () => {
    if (breedingParents.length !== 2) {
      showNotification(t('breeding.selectBothParents'), 'error')
      return
    }

    if (user.coins < 500) {
      showNotification(t('breeding.insufficientFunds'), 'error')
      return
    }

    try {
      setLoading(true)
      hapticFeedback('medium')

      await breedingAPI.create(
        user.id,
        breedingParents[0].id,
        breedingParents[1].id
      )

      hapticFeedback('success')
      showNotification(t('breeding.breedingStarted'), 'success')
      clearBreedingParents()
      await loadPets()
      await loadBreedings()
    } catch (error) {
      console.error('Breeding failed:', error)
      showNotification(error.response?.data?.detail || t('breeding.breedingFailed'), 'error')
      hapticFeedback('error')
    } finally {
      setLoading(false)
    }
  }

  const handleClaimOffspring = async (breedingId) => {
    try {
      setLoading(true)
      const response = await breedingAPI.complete(breedingId)

      hapticFeedback('success')
      showNotification(response.data.message, 'success')
      await loadPets()
      await loadBreedings()
    } catch (error) {
      console.error('Failed to claim offspring:', error)
      showNotification(error.response?.data?.detail || t('breeding.notReadyYet'), 'error')
      hapticFeedback('error')
    } finally {
      setLoading(false)
    }
  }

  const breedablePets = pets.filter(p => p.can_breed && !p.breeding_cooldown)

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">{t('breeding.title')}</h1>
        <p className="page-subtitle">{t('breeding.subtitle')}</p>
      </div>

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3>ℹ️ {t('breeding.breedingInfo')}</h3>
        <ul style={{ marginTop: '12px', fontSize: '14px', lineHeight: '1.6', paddingLeft: '20px' }}>
          <li>{t('breeding.rule1')}</li>
          <li>{t('breeding.rule2')}</li>
          <li>{t('breeding.rule3')}</li>
          <li>{t('breeding.rule4')}</li>
          <li>{t('breeding.rule5')}</li>
          <li>{t('breeding.rule6')}</li>
        </ul>
      </div>

      {activeBreedings.length > 0 && (
        <div className="card" style={{ marginBottom: '20px' }}>
          <h3>{t('breeding.activeBreedings')}</h3>
          {activeBreedings.map(breeding => (
            <div
              key={breeding.id}
              style={{
                padding: '12px',
                background: 'rgba(0,0,0,0.05)',
                borderRadius: '8px',
                marginTop: '12px'
              }}
            >
              <p style={{ fontSize: '14px' }}>
                {t('breeding.status')}: <strong>{breeding.status}</strong>
              </p>
              <p style={{ fontSize: '12px', color: 'var(--tg-theme-hint-color)', marginTop: '4px' }}>
                {t('breeding.started')}: {new Date(breeding.started_at).toLocaleString()}
              </p>
              {breeding.is_ready ? (
                <button
                  className="action-button success-button"
                  style={{ marginTop: '12px', width: '100%' }}
                  onClick={() => handleClaimOffspring(breeding.id)}
                  disabled={loading}
                >
                  {t('breeding.claimOffspring')}
                </button>
              ) : (
                <p style={{ marginTop: '8px', fontSize: '14px', color: 'var(--tg-theme-hint-color)' }}>
                  {t('breeding.inProgress')}
                </p>
              )}
            </div>
          ))}
        </div>
      )}

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3>{t('breeding.selectedParents', { count: breedingParents.length })}</h3>
        {breedingParents.length === 0 ? (
          <p style={{ color: 'var(--tg-theme-hint-color)', marginTop: '8px', fontSize: '14px' }}>
            {t('breeding.noPetsSelected')}
          </p>
        ) : (
          <div style={{ marginTop: '12px' }}>
            {breedingParents.map((pet, index) => (
              <div
                key={pet.id}
                style={{
                  padding: '8px',
                  background: 'rgba(0,0,0,0.05)',
                  borderRadius: '8px',
                  marginBottom: '8px'
                }}
              >
                <span>{index + 1}. {pet.name} ({t('breeding.lvl')} {pet.level}, {t('breeding.gen')} {pet.generation})</span>
              </div>
            ))}
          </div>
        )}
        <p style={{ fontSize: '12px', color: 'var(--tg-theme-hint-color)', marginTop: '12px' }}>
          {t('breeding.cost', { cost: 500 })} • {t('breeding.yourBalance')}: {user?.coins || 0} {t('common.coins').toLowerCase()}
        </p>
      </div>

      {breedablePets.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">🧬</div>
          <p className="empty-state-text">
            {t('breeding.noPetsAvailable')}
          </p>
        </div>
      ) : (
        <div>
          <h3 style={{ marginBottom: '12px' }}>{t('breeding.availablePets')}</h3>
          {breedablePets.map(pet => (
            <div
              key={pet.id}
              className="pet-card"
              onClick={() => handlePetToggle(pet)}
              style={{
                border: breedingParents.find(p => p.id === pet.id)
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
                {t('common.level')} {pet.level} • {t('pets.generation')} {pet.generation} • {t('breeding.timesBred')}: {pet.times_bred}
              </div>
            </div>
          ))}
        </div>
      )}

      <button
        className="action-button"
        style={{ marginTop: '20px', width: '100%' }}
        onClick={handleStartBreeding}
        disabled={loading || breedingParents.length !== 2 || (user?.coins || 0) < 500}
      >
        {loading ? t('breeding.starting') : t('breeding.startBreeding')}
      </button>
    </div>
  )
}

export default Breeding
