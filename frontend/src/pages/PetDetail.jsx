import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import useGameStore from '../store/gameStore'
import { petAPI } from '../services/api'
import { hapticFeedback, showBackButton, hideBackButton } from '../utils/telegram'

const PetDetail = () => {
  const { petId } = useParams()
  const navigate = useNavigate()
  const { showNotification, updatePet } = useGameStore()
  const [pet, setPet] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadPet()
    showBackButton(() => navigate('/pets'))
    return () => hideBackButton()
  }, [petId])

  const loadPet = async () => {
    try {
      const response = await petAPI.getById(parseInt(petId))
      setPet(response.data)
    } catch (error) {
      console.error('Failed to load pet:', error)
      showNotification('Failed to load pet', 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleCareAction = async (action) => {
    try {
      hapticFeedback('medium')
      const response = await petAPI.care(pet.id, action)
      setPet(response.data)
      updatePet(response.data)

      const messages = {
        feed: 'Pet fed successfully!',
        play: 'Had fun playing with your pet!',
        heal: 'Pet healed successfully!'
      }
      showNotification(messages[action], 'success')
      hapticFeedback('success')
    } catch (error) {
      console.error('Care action failed:', error)
      const errorMsg = error.response?.data?.detail || 'Action failed'
      showNotification(errorMsg, 'error')
      hapticFeedback('error')
    }
  }

  if (loading) {
    return <div className="page">Loading...</div>
  }

  if (!pet) {
    return <div className="page">Pet not found</div>
  }

  return (
    <div className="page">
      <div className="card" style={{ marginBottom: '20px' }}>
        <div className="pet-header">
          <h1 className="pet-name">{pet.name}</h1>
          <span className={`pet-rarity rarity-${pet.rarity}`}>
            {pet.rarity}
          </span>
        </div>
        <p className="pet-type">
          {pet.pet_type.charAt(0).toUpperCase() + pet.pet_type.slice(1)} • Level {pet.level} • Generation {pet.generation}
        </p>
        <div style={{ marginTop: '16px' }}>
          <p style={{ fontSize: '14px', color: 'var(--tg-theme-hint-color)' }}>
            Power Level: <strong>{pet.power_level}</strong>
          </p>
          <p style={{ fontSize: '14px', color: 'var(--tg-theme-hint-color)' }}>
            Experience: {pet.experience} XP
          </p>
          <p style={{ fontSize: '14px', color: 'var(--tg-theme-hint-color)' }}>
            Battles: {pet.wins}W / {pet.losses}L
          </p>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3 style={{ marginBottom: '16px' }}>Status</h3>
        <div className="pet-stats">
          <div className="stat-row">
            <span className="stat-name">Health</span>
            <div style={{ flex: 1, margin: '0 12px' }}>
              <div className="stat-bar">
                <div className="stat-bar-fill health-bar" style={{ width: `${pet.health}%` }}></div>
              </div>
            </div>
            <span className="stat-value-small">{Math.round(pet.health)}%</span>
          </div>
          <div className="stat-row">
            <span className="stat-name">Mood</span>
            <div style={{ flex: 1, margin: '0 12px' }}>
              <div className="stat-bar">
                <div className="stat-bar-fill mood-bar" style={{ width: `${pet.mood}%` }}></div>
              </div>
            </div>
            <span className="stat-value-small">{Math.round(pet.mood)}%</span>
          </div>
          <div className="stat-row">
            <span className="stat-name">Satiety</span>
            <div style={{ flex: 1, margin: '0 12px' }}>
              <div className="stat-bar">
                <div className="stat-bar-fill satiety-bar" style={{ width: `${pet.satiety}%` }}></div>
              </div>
            </div>
            <span className="stat-value-small">{Math.round(pet.satiety)}%</span>
          </div>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '20px' }}>
        <h3 style={{ marginBottom: '16px' }}>Combat Stats</h3>
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-value">{pet.strength}</div>
            <div className="stat-label">Strength</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{pet.speed}</div>
            <div className="stat-label">Speed</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{pet.dexterity}</div>
            <div className="stat-label">Dexterity</div>
          </div>
          <div className="stat-card">
            <div className="stat-value">{pet.intelligence}</div>
            <div className="stat-label">Intelligence</div>
          </div>
        </div>
      </div>

      <div className="action-buttons">
        <button className="action-button success-button" onClick={() => handleCareAction('feed')}>
          🍖 Feed
        </button>
        <button className="action-button" onClick={() => handleCareAction('play')}>
          🎾 Play
        </button>
        <button className="action-button secondary-button" onClick={() => handleCareAction('heal')}>
          💊 Heal
        </button>
      </div>

      {pet.can_battle ? (
        <p style={{ textAlign: 'center', color: 'green', marginTop: '16px', fontSize: '14px' }}>
          ✓ Ready for battle!
        </p>
      ) : (
        <p style={{ textAlign: 'center', color: 'red', marginTop: '16px', fontSize: '14px' }}>
          ✗ Not ready for battle (low health, mood, or satiety)
        </p>
      )}
    </div>
  )
}

export default PetDetail
