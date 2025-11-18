import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Plus, Users, X } from 'lucide-react'
import useGameStore from '../store/gameStore'
import { petAPI } from '../services/api'
import { hapticFeedback } from '../utils/telegram'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Badge from '../components/ui/Badge'
import StatBar from '../components/ui/StatBar'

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
  const { t } = useTranslation()
  const { user, pets, setPets, showNotification } = useGameStore()
  const [showCreateForm, setShowCreateForm] = useState(false)
  const [newPetName, setNewPetName] = useState('')
  const [newPetType, setNewPetType] = useState('Fire')
  const [loading, setLoading] = useState(false)
  const [loadingPets, setLoadingPets] = useState(false)

  // Ensure pets is always an array
  const petsList = Array.isArray(pets) ? pets : []

  useEffect(() => {
    if (!user || loadingPets) return

    const abortController = new AbortController()

    const loadPets = async () => {
      try {
        setLoadingPets(true)
        const response = await petAPI.getUserPets(user.id)
        if (!abortController.signal.aborted) {
          setPets(response.data)
        }
      } catch (error) {
        if (!abortController.signal.aborted) {
          console.error('Failed to load pets:', error)
        }
      } finally {
        if (!abortController.signal.aborted) {
          setLoadingPets(false)
        }
      }
    }

    loadPets()

    return () => {
      abortController.abort()
    }
  }, [user?.id])

  const loadPets = async () => {
    if (loadingPets) return

    try {
      setLoadingPets(true)
      const response = await petAPI.getUserPets(user.id)
      setPets(response.data)
    } catch (error) {
      console.error('Failed to load pets:', error)
    } finally {
      setLoadingPets(false)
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

  const elementIcons = {
    fire: '🔥',
    water: '💧',
    earth: '🌍',
    air: '💨',
    ether: '✨'
  }

  return (
    <div className="page">
      <div className="page-header mb-6">
        <h1 className="page-title text-2xl font-bold flex items-center gap-2">
          <Users size={28} className="text-primary" />
          {t('pets.title')}
        </h1>
        <p className="page-subtitle text-muted">
          {petsList.length} {petsList.length !== 1 ? t('pets.pets') : t('pets.pet')}
        </p>
      </div>

      {!showCreateForm && user?.is_admin && (
        <Button
          onClick={() => setShowCreateForm(true)}
          className="w-full mb-4 flex items-center justify-center gap-2"
        >
          <Plus size={20} />
          {t('pets.createPet')}
        </Button>
      )}

      {showCreateForm && (
        <Card className="mb-4">
          <h3 className="font-bold mb-4">{t('pets.createNewPet')}</h3>
          <form onSubmit={handleCreatePet} className="space-y-4">
            <input
              type="text"
              placeholder={t('pets.petNamePlaceholder')}
              value={newPetName}
              onChange={(e) => setNewPetName(e.target.value)}
              className="w-full px-4 py-3 border border-border rounded-lg text-base focus:outline-none focus:ring-2 focus:ring-primary"
            />
            <select
              value={newPetType}
              onChange={(e) => setNewPetType(e.target.value)}
              className="w-full px-4 py-3 border border-border rounded-lg text-base focus:outline-none focus:ring-2 focus:ring-primary"
            >
              {PET_TYPES.map(type => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>
            <div className="flex gap-3">
              <Button
                type="submit"
                disabled={loading}
                className="flex-1"
              >
                {loading ? t('pets.creating') : t('pets.createPet')}
              </Button>
              <Button
                type="button"
                variant="secondary"
                onClick={() => {
                  setShowCreateForm(false)
                  setNewPetName('')
                }}
                className="flex-1 flex items-center justify-center gap-2"
              >
                <X size={16} />
                {t('common.cancel')}
              </Button>
            </div>
          </form>
        </Card>
      )}

      {petsList.length === 0 ? (
        <div className="text-center py-10">
          <div className="text-6xl mb-4">🐱</div>
          <p className="text-muted">{t('pets.noPets')}</p>
        </div>
      ) : (
        <div className="space-y-3">
          {petsList.map(pet => (
            <Card
              key={pet.id}
              className="cursor-pointer hover:shadow-lg transition-all duration-200 active:scale-[0.98]"
              onClick={() => handlePetClick(pet)}
            >
              <div className="flex justify-between items-start mb-3">
                <div className="flex items-center gap-3">
                  <div className="text-3xl">
                    {elementIcons[pet.pet_type] || '🐾'}
                  </div>
                  <div>
                    <h3 className="font-bold text-lg">{pet.name}</h3>
                    <p className="text-sm text-muted">
                      {pet.pet_type.charAt(0).toUpperCase() + pet.pet_type.slice(1)} • Level {pet.level} • Gen {pet.generation}
                    </p>
                  </div>
                </div>
                <Badge variant={pet.rarity.toLowerCase()}>
                  {pet.rarity}
                </Badge>
              </div>

              <div className="space-y-3">
                <StatBar
                  value={pet.health}
                  max={100}
                  color="red"
                  label={t('petDetail.health')}
                  icon="❤️"
                />
                <div className="grid grid-cols-2 gap-3 pt-2 border-t text-sm">
                  <div>
                    <span className="text-muted">{t('petDetail.powerLevel')}:</span>
                    <span className="font-bold ml-1">{pet.power_level}</span>
                  </div>
                  <div>
                    <span className="text-muted">{t('petDetail.battles')}:</span>
                    <span className="font-bold ml-1">{pet.wins}W / {pet.losses}L</span>
                  </div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}

export default Pets
