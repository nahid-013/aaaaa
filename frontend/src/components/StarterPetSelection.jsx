import { useState, useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { userAPI } from '../services/api'
import useGameStore from '../store/gameStore'
import './StarterPetSelection.css'

export default function StarterPetSelection({ onPetSelected }) {
  const { t } = useTranslation()
  const [starterOptions, setStarterOptions] = useState([])
  const [selectedOption, setSelectedOption] = useState(null)
  const [petName, setPetName] = useState('')
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const { user, showNotification } = useGameStore()

  useEffect(() => {
    loadStarterOptions()
  }, [])

  const loadStarterOptions = async () => {
    try {
      setLoading(true)
      const response = await userAPI.getStarterPets()
      setStarterOptions(response.data.options)
    } catch (error) {
      console.error('Failed to load starter options:', error)
      showNotification('Failed to load starter pets', 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleSelectOption = (option) => {
    setSelectedOption(option)
    // Auto-fill pet name based on species and element
    setPetName(`${option.element_name} ${option.species_name}`)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!selectedOption) {
      showNotification(t('starterSelection.selectPet'), 'error')
      return
    }

    if (!petName.trim()) {
      showNotification(t('starterSelection.enterPetName'), 'error')
      return
    }

    try {
      setSubmitting(true)
      const response = await userAPI.chooseStarter(
        user.id,
        selectedOption.species_id,
        selectedOption.element_id,
        petName.trim()
      )

      showNotification(response.data.message || t('starterSelection.congratulations', { name: petName }), 'success')

      // Call callback to refresh pets
      if (onPetSelected) {
        onPetSelected(response.data)
      }
    } catch (error) {
      console.error('Failed to choose starter:', error)
      const message = error.response?.data?.detail || t('common.error')
      showNotification(message, 'error')
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return (
      <div className="starter-selection">
        <div className="starter-loading">{t('common.loading')}</div>
      </div>
    )
  }

  return (
    <div className="starter-selection">
      <div className="starter-header">
        <h2>{t('starterSelection.title')}</h2>
        <p>{t('starterSelection.subtitle')}</p>
      </div>

      <div className="starter-grid">
        {starterOptions.map((option) => (
          <div
            key={`${option.species_id}-${option.element_id}`}
            className={`starter-card ${selectedOption?.species_id === option.species_id && selectedOption?.element_id === option.element_id ? 'selected' : ''}`}
            onClick={() => handleSelectOption(option)}
          >
            <div className="starter-icon">
              {option.image_url ? (
                <img src={option.image_url} alt={option.species_name} />
              ) : (
                <div className="starter-emoji">🐱</div>
              )}
            </div>

            <h3>{option.species_name}</h3>
            <div className="starter-element">{option.element_name}</div>
            <p className="starter-description">{option.description}</p>

            <div className="starter-stats">
              <div className="stat-row">
                <span>💪 Strength:</span>
                <span>{option.base_stats.strength}</span>
              </div>
              <div className="stat-row">
                <span>⚡ Speed:</span>
                <span>{option.base_stats.speed}</span>
              </div>
              <div className="stat-row">
                <span>🛡️ Stamina:</span>
                <span>{option.base_stats.stamina}</span>
              </div>
              <div className="stat-row">
                <span>❤️ Health:</span>
                <span>{option.base_stats.health}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {selectedOption && (
        <form className="starter-form" onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="petName">{t('starterSelection.nameYourPet')}</label>
            <input
              type="text"
              id="petName"
              value={petName}
              onChange={(e) => setPetName(e.target.value)}
              placeholder={t('starterSelection.enterName')}
              maxLength={50}
              required
              disabled={submitting}
            />
          </div>

          <button
            type="submit"
            className="btn-choose-starter"
            disabled={submitting}
          >
            {submitting ? t('starterSelection.choosing') : t('starterSelection.chooseButton', { name: selectedOption.species_name })}
          </button>
        </form>
      )}
    </div>
  )
}
