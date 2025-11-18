import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Package, Lock, Unlock, CheckCircle, Calendar, Clock, Gift } from 'lucide-react'
import useGameStore from '../store/gameStore'
import { caseAPI } from '../services/api'
import { hapticFeedback } from '../utils/telegram'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Badge from '../components/ui/Badge'

const Inventory = () => {
  const { t } = useTranslation()
  const { user, showNotification } = useGameStore()
  const [userCases, setUserCases] = useState([])
  const [loading, setLoading] = useState(true)
  const [processing, setProcessing] = useState(null)
  const [selectedTab, setSelectedTab] = useState('cases') // cases or boosts

  useEffect(() => {
    if (user) {
      loadUserCases()
    }
  }, [user])

  const loadUserCases = async () => {
    try {
      const response = await caseAPI.getUserCases(user.id, false) // exclude opened cases
      // Filter out opened cases on the client side as well
      const activeCases = response.data.filter(uc => !uc.is_opened)
      setUserCases(activeCases)
    } catch (error) {
      console.error('Failed to load user cases:', error)
      showNotification(t('inventory.failedToLoad'), 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleStartUnlock = async (userCase) => {
    try {
      setProcessing(userCase.id)
      hapticFeedback('medium')

      await caseAPI.startUnlocking(user.id, userCase.id)

      hapticFeedback('success')
      showNotification(t('inventory.unlockStarted'), 'success')
      await loadUserCases()
    } catch (error) {
      console.error('Failed to start unlocking:', error)
      showNotification(error.response?.data?.detail || t('inventory.unlockFailed'), 'error')
      hapticFeedback('error')
    } finally {
      setProcessing(null)
    }
  }

  const handleOpenCase = async (userCase) => {
    try {
      setProcessing(userCase.id)
      hapticFeedback('medium')

      const response = await caseAPI.openCase(user.id, userCase.id)

      hapticFeedback('success')
      showNotification(response.data.message, 'success')
      await loadUserCases()
    } catch (error) {
      console.error('Failed to open case:', error)
      showNotification(error.response?.data?.detail || t('inventory.openFailed'), 'error')
      hapticFeedback('error')
    } finally {
      setProcessing(null)
    }
  }

  const getRarityColor = (rarity) => {
    const colors = {
      common: '#9E9E9E',
      rare: '#2196F3',
      epic: '#9C27B0',
      legendary: '#FF9800',
      mythic: '#F44336'
    }
    return colors[rarity] || '#9E9E9E'
  }

  const getElementEmoji = (element) => {
    const emojis = {
      fire: '🔥',
      water: '💧',
      earth: '🌍',
      air: '💨',
      ether: '✨',
      random: '🎲'
    }
    return emojis[element] || '📦'
  }

  const formatTimeRemaining = (seconds) => {
    if (seconds <= 0) return t('inventory.ready')

    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    const secs = seconds % 60

    if (hours > 0) {
      return `${hours}h ${minutes}m`
    } else if (minutes > 0) {
      return `${minutes}m ${secs}s`
    } else {
      return `${secs}s`
    }
  }

  const getCaseStatusBadge = (userCase) => {
    // Note: Opened cases are filtered out, so this shouldn't be called for them
    if (userCase.is_ready_to_open) {
      return { variant: 'success', label: t('inventory.readyToOpen'), icon: Gift }
    }
    if (userCase.is_unlocking) {
      return { variant: 'default', label: t('inventory.unlocking'), icon: Unlock }
    }
    return { variant: 'secondary', label: t('inventory.locked'), icon: Lock }
  }

  if (loading) {
    return (
      <div className="page">
        <div className="page-header">
          <h1 className="page-title flex items-center gap-2">
            <Package size={28} className="text-primary" />
            {t('inventory.title')}
          </h1>
        </div>
        <div className="text-center py-10">
          {t('common.loading')}...
        </div>
      </div>
    )
  }

  return (
    <div className="page">
      <div className="page-header mb-6">
        <h1 className="page-title text-2xl font-bold flex items-center gap-2">
          <Package size={28} className="text-primary" />
          {t('inventory.title')}
        </h1>
        <p className="page-subtitle text-muted">{t('inventory.subtitle')}</p>
      </div>

      {/* Main Tabs: Cases and Boosts */}
      <div className="flex gap-2 mb-6">
        <Button
          variant={selectedTab === 'cases' ? 'primary' : 'secondary'}
          onClick={() => setSelectedTab('cases')}
          className="flex-1 flex items-center justify-center gap-2"
        >
          <Package size={20} />
          {t('inventory.cases')} ({userCases.length})
        </Button>
        <Button
          variant={selectedTab === 'boosts' ? 'primary' : 'secondary'}
          onClick={() => setSelectedTab('boosts')}
          className="flex-1 flex items-center justify-center gap-2"
        >
          <Gift size={20} />
          {t('inventory.boosts')}
        </Button>
      </div>

      {selectedTab === 'cases' && (
        <>
          {userCases.length === 0 ? (
            <div className="text-center py-10">
              <Package size={48} className="mx-auto mb-4 text-muted" />
              <p className="text-muted">{t('inventory.noCases')}</p>
            </div>
          ) : (
            <div className="space-y-4">
              {userCases.map(userCase => {
            const rarityVariant = userCase.case_rarity.toLowerCase()
            const statusBadge = getCaseStatusBadge(userCase)
            const StatusIcon = statusBadge.icon

            return (
              <Card
                key={userCase.id}
                className="border-l-4"
                style={{ borderLeftColor: getRarityColor(userCase.case_rarity) }}
              >
                <div className="flex justify-between items-start mb-3">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-2xl">{getElementEmoji(userCase.case_element)}</span>
                      <h3 className="font-bold text-lg">{userCase.case_name}</h3>
                    </div>
                    <p className="text-xs text-muted flex items-center gap-1">
                      <Calendar size={12} />
                      {t('inventory.received')}: {new Date(userCase.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <div className="flex flex-col gap-2 items-end">
                    <Badge variant={rarityVariant}>
                      {userCase.case_rarity}
                    </Badge>
                    <Badge variant={statusBadge.variant} className="flex items-center gap-1">
                      <StatusIcon size={12} />
                      {statusBadge.label}
                    </Badge>
                  </div>
                </div>

                {/* Show unlock timer for unlocking cases */}
                {userCase.is_unlocking && !userCase.is_ready_to_open && (
                  <div className="mt-3 p-3 bg-blue-50 rounded-lg">
                    <div className="flex justify-between items-center mb-2">
                      <span className="flex items-center gap-2 text-blue-600 font-bold">
                        <Clock size={18} />
                        {t('inventory.unlocking')}
                      </span>
                      <span className="font-bold">
                        {formatTimeRemaining(userCase.time_remaining_seconds)}
                      </span>
                    </div>
                    <div className="h-1.5 bg-secondary rounded-full overflow-hidden">
                      <div
                        className="h-full bg-blue-500 transition-all duration-1000"
                        style={{
                          width: `${Math.max(0, Math.min(100, 100 - (userCase.time_remaining_seconds / 3600) * 100))}%`
                        }}
                      />
                    </div>
                  </div>
                )}

                {/* Show ready badge for ready cases */}
                {userCase.is_ready_to_open && (
                  <div className="mt-3 p-3 bg-green-50 rounded-lg">
                    <div className="flex items-center gap-2 text-green-600 font-bold">
                      <CheckCircle size={18} />
                      {t('inventory.readyToOpen')}
                    </div>
                  </div>
                )}

                {/* Action button */}
                <Button
                  className="mt-3 w-full"
                  onClick={() => {
                    if (userCase.is_ready_to_open) {
                      handleOpenCase(userCase)
                    } else if (!userCase.is_unlocking) {
                      handleStartUnlock(userCase)
                    }
                  }}
                  disabled={processing === userCase.id || (userCase.is_unlocking && !userCase.is_ready_to_open)}
                >
                  {processing === userCase.id
                    ? t('common.processing')
                    : userCase.is_ready_to_open
                      ? t('inventory.openNow')
                      : userCase.is_unlocking
                        ? t('inventory.unlocking')
                        : t('inventory.startUnlock')
                  }
                </Button>
              </Card>
            )
          })}
            </div>
          )}
        </>
      )}

      {selectedTab === 'boosts' && (
        <div className="text-center py-10">
          <Gift size={48} className="mx-auto mb-4 text-muted" />
          <p className="text-muted mb-2">{t('inventory.noBoosts')}</p>
          <p className="text-sm text-muted">{t('inventory.buyBoostsInShop')}</p>
        </div>
      )}
    </div>
  )
}

export default Inventory
