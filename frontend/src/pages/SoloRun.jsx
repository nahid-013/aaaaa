import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import useGameStore from '../store/gameStore'
import { petAPI, soloRunAPI } from '../services/api'
import { hapticFeedback } from '../utils/telegram'
import RunnerGame from '../components/RunnerGame'
import '../styles/SoloRun.css'

const SoloRun = () => {
  const { user, pets, setPets, showNotification } = useGameStore()
  const [selectedPet, setSelectedPet] = useState(null)
  const [gameStarted, setGameStarted] = useState(false)
  const [loading, setLoading] = useState(false)
  const [runSession, setRunSession] = useState(null)
  const navigate = useNavigate()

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
      showNotification('Failed to load pets', 'error')
    }
  }

  const handlePetSelect = (pet) => {
    if (!pet.can_battle) {
      showNotification(
        `Pet not ready: Health ${pet.health.toFixed(0)}%, Mood ${pet.mood.toFixed(0)}%, Satiety ${pet.satiety.toFixed(0)}%, Energy ${pet.energy}`,
        'error'
      )
      return
    }

    if (pet.energy < 20) {
      showNotification('Pet needs at least 20 energy to run', 'error')
      return
    }

    hapticFeedback('medium')
    setSelectedPet(pet)
  }

  const startRun = async () => {
    if (!selectedPet) {
      showNotification('Please select a pet first', 'warning')
      return
    }

    setLoading(true)
    try {
      const response = await soloRunAPI.start(user.id, selectedPet.id)
      setRunSession(response.data)
      setGameStarted(true)
      hapticFeedback('heavy')
    } catch (error) {
      console.error('Failed to start run:', error)
      showNotification(error.response?.data?.detail || error.message || 'Failed to start run', 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleRunComplete = (metrics) => {
    setGameStarted(false)
    // Navigate to rewards screen or show modal with rewards
    // The RunnerGame component will handle the completion API call
  }

  const handleBackToSelection = () => {
    setGameStarted(false)
    setSelectedPet(null)
    setRunSession(null)
    loadPets() // Reload pets to get updated energy
  }

  if (gameStarted && runSession) {
    return (
      <RunnerGame
        runSession={runSession}
        pet={selectedPet}
        onComplete={handleRunComplete}
        onBack={handleBackToSelection}
      />
    )
  }

  return (
    <div className="solo-run-page">
      <div className="page-header">
        <div className="placeholder" />
        <h1>Solo Run</h1>
        <div className="info-icon" onClick={() => showNotification('Select a pet and run to earn rewards!', 'info')}>
          ℹ️
        </div>
      </div>

      <div className="run-info-card">
        <h3>How to Play</h3>
        <ul>
          <li>🏃 Run for ~30 seconds on a straight path</li>
          <li>⬆️ Jump over obstacles by tapping</li>
          <li>🎁 Earn coins, TON, and cases</li>
          <li>⚡ Costs 20 energy per run</li>
          <li>✨ Perfect runs give bonus rewards!</li>
        </ul>
      </div>

      <div className="pet-selection-section">
        <h2>Select Your Pet</h2>
        <div className="pets-grid">
          {pets && pets.length > 0 ? (
            pets.map(pet => (
              <div
                key={pet.id}
                className={`pet-card ${selectedPet?.id === pet.id ? 'selected' : ''} ${
                  !pet.can_battle || pet.energy < 20 ? 'disabled' : ''
                }`}
                onClick={() => handlePetSelect(pet)}
              >
                <div className="pet-avatar">
                  {pet.pet_type ? pet.pet_type.charAt(0).toUpperCase() : '🐾'}
                </div>
                <div className="pet-info">
                  <h3>{pet.name}</h3>
                  <div className="pet-level">Level {pet.level}</div>
                  <div className="pet-stats-mini">
                    <span>⚡ {pet.energy}/{pet.max_energy}</span>
                    <span>💪 {pet.power_level}</span>
                  </div>
                  {pet.rarity && (
                    <div className={`rarity-badge ${pet.rarity.toLowerCase()}`}>
                      {pet.rarity}
                    </div>
                  )}
                </div>
                {!pet.can_battle && (
                  <div className="not-ready-badge">Not Ready</div>
                )}
                {pet.can_battle && pet.energy < 20 && (
                  <div className="low-energy-badge">Low Energy</div>
                )}
              </div>
            ))
          ) : (
            <div className="no-pets-message">
              <p>No pets available. Get a pet first!</p>
              <button onClick={() => navigate('/pets')}>Go to Pets</button>
            </div>
          )}
        </div>
      </div>

      {selectedPet && (
        <div className="start-run-section">
          <div className="selected-pet-preview">
            <h3>Ready to Run:</h3>
            <div className="selected-pet-info">
              <span className="pet-name">{selectedPet.name}</span>
              <span className="pet-level">Level {selectedPet.level}</span>
              <span className="pet-power">Power: {selectedPet.power_level}</span>
            </div>
          </div>
          <button
            className="start-run-button"
            onClick={startRun}
            disabled={loading}
          >
            {loading ? 'Starting...' : 'Start Run 🏃'}
          </button>
        </div>
      )}
    </div>
  )
}

export default SoloRun
