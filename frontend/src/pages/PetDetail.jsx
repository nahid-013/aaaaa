import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Heart, Utensils, Pill, ArrowLeftRight, AlertCircle, Coins, Info } from 'lucide-react'
import useGameStore from '../store/gameStore'
import { petAPI, breedingAPI } from '../services/api'
import { hapticFeedback, showBackButton, hideBackButton } from '../utils/telegram'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Badge from '../components/ui/Badge'
import Modal from '../components/ui/Modal'
import StatBar from '../components/ui/StatBar'

const PetDetail = () => {
  const { petId } = useParams()
  const navigate = useNavigate()
  const { t } = useTranslation()
  const { user, pets, showNotification, updatePet } = useGameStore()
  const [pet, setPet] = useState(null)
  const [loading, setLoading] = useState(true)
  const [showBreedingModal, setShowBreedingModal] = useState(false)
  const [breedingPartner, setBreedingPartner] = useState(null)
  const [breedingInProgress, setBreedingInProgress] = useState(false)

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
        feed: t('petDetail.fedSuccess') || 'Pet fed successfully!',
        play: t('petDetail.playSuccess') || 'Had fun playing with your pet!',
        heal: t('petDetail.healSuccess') || 'Pet healed successfully!'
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

  const canBreed = (pet) => {
    return pet && pet.level >= 10
  }

  const getCompatiblePartners = () => {
    if (!pet || !pets) return []

    return pets.filter(p =>
      p.id !== pet.id && // Not the same pet
      p.level >= 10 && // Level 10+
      p.pet_type === pet.pet_type && // Same element
      p.species_id === pet.species_id && // Same species
      p.generation === pet.generation // Same generation
    )
  }

  const handleBreedingClick = () => {
    if (!canBreed(pet)) {
      showNotification(t('breeding.mustBeLevel10'), 'error')
      return
    }

    const compatiblePartners = getCompatiblePartners()
    if (compatiblePartners.length === 0) {
      showNotification(t('breeding.noCompatiblePartners'), 'warning')
      return
    }

    setShowBreedingModal(true)
  }

  const handleBreedingConfirm = async () => {
    if (!breedingPartner) {
      showNotification(t('breeding.selectPartner'), 'error')
      return
    }

    const breedingCost = 500 * pet.generation

    if (user.coins < breedingCost) {
      showNotification(t('breeding.insufficientFunds'), 'error')
      return
    }

    try {
      setBreedingInProgress(true)
      hapticFeedback('medium')

      await breedingAPI.create(user.id, pet.id, breedingPartner.id)

      hapticFeedback('success')
      showNotification(t('breeding.breedingStarted'), 'success')
      setShowBreedingModal(false)
      setBreedingPartner(null)

      // Navigate back to pets list since this pet will be deleted
      navigate('/pets')
    } catch (error) {
      console.error('Breeding failed:', error)
      showNotification(error.response?.data?.detail || t('breeding.breedingFailed'), 'error')
      hapticFeedback('error')
    } finally {
      setBreedingInProgress(false)
    }
  }

  if (loading) {
    return (
      <div className="page">
        <div className="text-center py-10">{t('common.loading')}</div>
      </div>
    )
  }

  if (!pet) {
    return (
      <div className="page">
        <div className="text-center py-10">{t('petDetail.notFound')}</div>
      </div>
    )
  }

  const compatiblePartners = getCompatiblePartners()
  const breedingCost = 500 * pet.generation

  return (
    <div className="page">
      {/* Pet Header Card */}
      <Card className="mb-4">
        <div className="flex justify-between items-start mb-3">
          <div>
            <h1 className="text-2xl font-bold mb-1">{pet.name}</h1>
            <p className="text-muted text-sm">
              {pet.pet_type.charAt(0).toUpperCase() + pet.pet_type.slice(1)} • Level {pet.level} • Gen {pet.generation}
            </p>
          </div>
          <Badge variant={pet.rarity.toLowerCase()}>
            {pet.rarity}
          </Badge>
        </div>
        <div className="grid grid-cols-3 gap-2 text-sm text-muted">
          <div>
            <span className="font-semibold">{t('petDetail.powerLevel')}:</span> {pet.power_level}
          </div>
          <div>
            <span className="font-semibold">XP:</span> {pet.experience}
          </div>
          <div>
            <span className="font-semibold">{t('petDetail.battles')}:</span> {pet.wins}W / {pet.losses}L
          </div>
        </div>
      </Card>

      {/* Status Card */}
      <Card className="mb-4">
        <h3 className="font-bold mb-4">{t('petDetail.status')}</h3>
        <div className="space-y-3">
          <StatBar value={pet.health} max={100} color="red" label={t('petDetail.health')} icon="❤️" />
          <StatBar value={pet.mood} max={100} color="yellow" label={t('petDetail.mood')} icon="😊" />
          <StatBar value={pet.satiety} max={100} color="green" label={t('petDetail.satiety')} icon="🍖" />
        </div>
      </Card>

      {/* Combat Stats */}
      <Card className="mb-4">
        <h3 className="font-bold mb-4">{t('petDetail.combatStats')}</h3>
        <div className="grid grid-cols-2 gap-4">
          <div className="text-center p-3 bg-secondary rounded-lg">
            <div className="text-2xl font-bold">{pet.strength}</div>
            <div className="text-sm text-muted">💪 {t('petDetail.strength')}</div>
          </div>
          <div className="text-center p-3 bg-secondary rounded-lg">
            <div className="text-2xl font-bold">{pet.speed}</div>
            <div className="text-sm text-muted">⚡ {t('petDetail.speed')}</div>
          </div>
          <div className="text-center p-3 bg-secondary rounded-lg">
            <div className="text-2xl font-bold">{pet.dexterity}</div>
            <div className="text-sm text-muted">🎯 {t('petDetail.dexterity')}</div>
          </div>
          <div className="text-center p-3 bg-secondary rounded-lg">
            <div className="text-2xl font-bold">{pet.intelligence}</div>
            <div className="text-sm text-muted">🧠 {t('petDetail.intelligence')}</div>
          </div>
        </div>
      </Card>

      {/* Action Buttons */}
      <div className="grid grid-cols-3 gap-2 mb-4">
        <Button variant="primary" onClick={() => handleCareAction('feed')} className="flex items-center justify-center gap-1">
          <Utensils size={16} />
          {t('petDetail.feed')}
        </Button>
        <Button variant="secondary" onClick={() => handleCareAction('play')} className="flex items-center justify-center gap-1">
          <Heart size={16} />
          {t('petDetail.play')}
        </Button>
        <Button variant="secondary" onClick={() => handleCareAction('heal')} className="flex items-center justify-center gap-1">
          <Pill size={16} />
          {t('petDetail.heal')}
        </Button>
      </div>

      {/* Breeding Button */}
      <Button
        variant={canBreed(pet) ? 'primary' : 'secondary'}
        className="w-full mb-4 flex items-center justify-center gap-2"
        onClick={handleBreedingClick}
        disabled={!canBreed(pet)}
      >
        <ArrowLeftRight size={20} />
        {canBreed(pet)
          ? `${t('breeding.breed')} (${breedingCost} ${t('common.coins')})`
          : t('breeding.breedingUnavailable')
        }
      </Button>

      {/* Battle Status */}
      {pet.can_battle ? (
        <div className="text-center py-3 bg-green-50 text-green-600 rounded-lg font-medium">
          ✓ {t('petDetail.battleReady')}
        </div>
      ) : (
        <div className="text-center py-3 bg-red-50 text-red-600 rounded-lg font-medium">
          ✗ {t('petDetail.notReady')}
        </div>
      )}

      {/* Breeding Modal */}
      <Modal
        isOpen={showBreedingModal}
        onClose={() => {
          setShowBreedingModal(false)
          setBreedingPartner(null)
        }}
        title={t('breeding.selectPartner')}
      >
        <Modal.Content>
          {/* Info Card */}
          <Card className="mb-4 bg-blue-50/50">
            <div className="flex gap-3">
              <Info size={20} className="text-primary flex-shrink-0 mt-0.5" />
              <div className="text-sm space-y-1">
                <p><strong>{t('breeding.warning')}:</strong> {t('breeding.bothParentsDeleted')}</p>
                <p><strong>{t('breeding.cost')}:</strong> {breedingCost} {t('common.coins')}</p>
                <p><strong>{t('breeding.result')}:</strong> {t('breeding.generation')} {pet.generation + 1} {t('breeding.offspring')}</p>
              </div>
            </div>
          </Card>

          {/* Compatible Partners List */}
          {compatiblePartners.length === 0 ? (
            <div className="text-center py-8 text-muted">
              <AlertCircle size={48} className="mx-auto mb-4 opacity-50" />
              <p>{t('breeding.noCompatiblePartners')}</p>
              <p className="text-sm mt-2">{t('breeding.requirementsNotMet')}</p>
            </div>
          ) : (
            <div className="space-y-2">
              <p className="text-sm font-medium mb-3">
                {t('breeding.selectPartnerPrompt')} ({compatiblePartners.length} {t('breeding.available')})
              </p>
              {compatiblePartners.map(partner => (
                <Card
                  key={partner.id}
                  className={`cursor-pointer transition-all ${
                    breedingPartner?.id === partner.id
                      ? 'ring-2 ring-primary bg-primary/5'
                      : 'hover:bg-secondary/50'
                  }`}
                  onClick={() => setBreedingPartner(partner)}
                >
                  <div className="flex justify-between items-center">
                    <div>
                      <div className="font-bold">{partner.name}</div>
                      <div className="text-sm text-muted">
                        Level {partner.level} • Gen {partner.generation}
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge variant={partner.rarity.toLowerCase()}>
                        {partner.rarity}
                      </Badge>
                      {breedingPartner?.id === partner.id && (
                        <div className="w-6 h-6 rounded-full bg-primary flex items-center justify-center">
                          <span className="text-white text-xs">✓</span>
                        </div>
                      )}
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          )}
        </Modal.Content>

        <Modal.Footer>
          <Button
            variant="secondary"
            onClick={() => {
              setShowBreedingModal(false)
              setBreedingPartner(null)
            }}
            className="flex-1"
          >
            {t('common.cancel')}
          </Button>
          <Button
            variant="primary"
            onClick={handleBreedingConfirm}
            disabled={!breedingPartner || breedingInProgress}
            className="flex-1 flex items-center justify-center gap-2"
          >
            {breedingInProgress ? (
              t('breeding.breeding')
            ) : (
              <>
                <Coins size={16} />
                {t('breeding.confirmBreed')} ({breedingCost})
              </>
            )}
          </Button>
        </Modal.Footer>
      </Modal>
    </div>
  )
}

export default PetDetail
