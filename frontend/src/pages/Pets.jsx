import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import useGameStore from '../store/gameStore'
import { petAPI } from '../services/api'
import { hapticFeedback } from '../utils/telegram'

// Element to Species ID mapping
const ELEMENT_TO_SPECIES = {
  'Fire': 1,
  'Water': 2,
  'Earth': 3,
  'Air': 4,
  'Ether': 5
}

const PET_TYPES = ['Fire', 'Water', 'Earth', 'Air', 'Ether']

const Pets = () => {
  const navigate = useNavigate()
  const { user, pets, setPets, showNotification } = useGameStore()
  const [showCreateForm, setShowCreateForm] = useState(false)
  const [newPetName, setNewPetName] = useState('')
  const [newPetType, setNewPetType] = useState('Fire')
  const [loading, setLoading] = useState(false)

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

  const handleCreatePet = async (e) => {
    e.preventDefault()
    if (!newPetName.trim()) {
      showNotification('Please enter a name', 'error')
      return
    }

    try {
      setLoading(true)
      await petAPI.create(user.id, {
        name: newPetName,
        species_id: ELEMENT_TO_SPECIES[newPetType]
      })
      hapticFeedback('success')
      showNotification('Pet created successfully!', 'success')
      setNewPetName('')
      setShowCreateForm(false)
      await loadPets()
    } catch (error) {
      console.error('Failed to create pet:', error)
      showNotification('Failed to create pet', 'error')
      hapticFeedback('error')
    } finally {
      setLoading(false)
    }
  }

  const handlePetClick = (pet) => {
    hapticFeedback('light')
    navigate(`/pets/${pet.id}`)
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">My Pets</h1>
        <p className="page-subtitle">{pets.length} pet{pets.length !== 1 ? 's' : ''}</p>
      </div>

      {!showCreateForm && user?.is_admin && (
        <button
          className="action-button"
          onClick={() => setShowCreateForm(true)}
          style={{ marginBottom: '20px' }}
        >
          + Create New Pet
        </button>
      )}

      {showCreateForm && (
        <div className="card" style={{ marginBottom: '20px' }}>
          <h3 style={{ marginBottom: '16px' }}>Create New Pet</h3>
          <form onSubmit={handleCreatePet}>
            <input
              type="text"
              placeholder="Pet name"
              value={newPetName}
              onChange={(e) => setNewPetName(e.target.value)}
              style={{
                width: '100%',
                padding: '12px',
                borderRadius: '8px',
                border: '1px solid rgba(0,0,0,0.1)',
                marginBottom: '12px',
                fontSize: '16px'
              }}
            />
            <select
              value={newPetType}
              onChange={(e) => setNewPetType(e.target.value)}
              style={{
                width: '100%',
                padding: '12px',
                borderRadius: '8px',
                border: '1px solid rgba(0,0,0,0.1)',
                marginBottom: '16px',
                fontSize: '16px'
              }}
            >
              {PET_TYPES.map(type => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>
            <div style={{ display: 'flex', gap: '12px' }}>
              <button
                type="submit"
                className="action-button"
                disabled={loading}
                style={{ flex: 1 }}
              >
                {loading ? 'Creating...' : 'Create Pet'}
              </button>
              <button
                type="button"
                className="action-button secondary-button"
                onClick={() => setShowCreateForm(false)}
                style={{ flex: 1 }}
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      {pets.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">🐱</div>
          <p className="empty-state-text">You don't have any pets yet</p>
        </div>
      ) : (
        <div>
          {pets.map(pet => (
            <div
              key={pet.id}
              className="pet-card"
              onClick={() => handlePetClick(pet)}
            >
              <div className="pet-header">
                <div className="pet-name">{pet.name}</div>
                <span className={`pet-rarity rarity-${pet.rarity}`}>
                  {pet.rarity}
                </span>
              </div>
              <div className="pet-type">
                {pet.pet_type.charAt(0).toUpperCase() + pet.pet_type.slice(1)} • Level {pet.level} • Gen {pet.generation}
              </div>
              <div className="pet-stats">
                <div className="stat-row">
                  <span className="stat-name">Health</span>
                  <div style={{ flex: 1, margin: '0 12px' }}>
                    <div className="stat-bar">
                      <div
                        className="stat-bar-fill health-bar"
                        style={{ width: `${pet.health}%` }}
                      ></div>
                    </div>
                  </div>
                  <span className="stat-value-small">{Math.round(pet.health)}%</span>
                </div>
                <div className="stat-row">
                  <span className="stat-name">Power</span>
                  <span className="stat-value-small">{pet.power_level}</span>
                </div>
                <div className="stat-row">
                  <span className="stat-name">Battles</span>
                  <span className="stat-value-small">{pet.wins}W / {pet.losses}L</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default Pets
