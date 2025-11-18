import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { ShoppingBag, Coins, Info, Clock, Minus, Plus, Package, Zap } from 'lucide-react'
import useGameStore from '../store/gameStore'
import { caseAPI, userAPI } from '../services/api'
import { hapticFeedback } from '../utils/telegram'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Badge from '../components/ui/Badge'

const Shop = () => {
  const { t } = useTranslation()
  const { user, setUser, showNotification } = useGameStore()
  const [cases, setCases] = useState([])
  const [loading, setLoading] = useState(true)
  const [purchasing, setPurchasing] = useState(null)
  const [quantities, setQuantities] = useState({})
  const [selectedTab, setSelectedTab] = useState('cases') // cases or boosts

  useEffect(() => {
    loadCases()
  }, [])

  const loadCases = async () => {
    try {
      const response = await caseAPI.getAllCases(true)
      setCases(response.data)

      // Initialize quantities
      const initialQuantities = {}
      response.data.forEach(c => {
        initialQuantities[c.id] = 1
      })
      setQuantities(initialQuantities)
    } catch (error) {
      console.error('Failed to load cases:', error)
      showNotification(t('shop.failedToLoad'), 'error')
    } finally {
      setLoading(false)
    }
  }

  const handlePurchase = async (caseItem) => {
    const quantity = quantities[caseItem.id] || 1
    const totalCost = caseItem.price_coins * quantity

    if (user.coins < totalCost) {
      showNotification(t('shop.notEnoughCoins'), 'error')
      hapticFeedback('error')
      return
    }

    try {
      setPurchasing(caseItem.id)
      hapticFeedback('medium')

      const response = await caseAPI.purchaseCase(user.id, caseItem.id, quantity)

      // Update user balance
      const userResponse = await userAPI.getById(user.id)
      setUser(userResponse.data)

      hapticFeedback('success')
      showNotification(response.data.message, 'success')
    } catch (error) {
      console.error('Purchase failed:', error)
      showNotification(error.response?.data?.detail || t('shop.purchaseFailed'), 'error')
      hapticFeedback('error')
    } finally {
      setPurchasing(null)
    }
  }

  const updateQuantity = (caseId, delta) => {
    setQuantities(prev => {
      const newQty = Math.max(1, Math.min(10, (prev[caseId] || 1) + delta))
      return { ...prev, [caseId]: newQty }
    })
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

  // Mock boosts data - replace with actual API call later
  const boosts = [
    {
      id: 1,
      name: t('shop.boosts.speedBoost'),
      description: t('shop.boosts.speedBoostDesc'),
      icon: '⚡',
      duration: '1h',
      effect: '+50% Speed',
      price: 100
    },
    {
      id: 2,
      name: t('shop.boosts.strengthBoost'),
      description: t('shop.boosts.strengthBoostDesc'),
      icon: '💪',
      duration: '1h',
      effect: '+50% Strength',
      price: 100
    },
    {
      id: 3,
      name: t('shop.boosts.xpBoost'),
      description: t('shop.boosts.xpBoostDesc'),
      icon: '⭐',
      duration: '2h',
      effect: '+100% XP',
      price: 150
    },
    {
      id: 4,
      name: t('shop.boosts.coinBoost'),
      description: t('shop.boosts.coinBoostDesc'),
      icon: '💰',
      duration: '2h',
      effect: '+100% Coins',
      price: 150
    }
  ]

  if (loading) {
    return (
      <div className="page">
        <div className="page-header">
          <h1 className="page-title flex items-center gap-2">
            <ShoppingBag size={28} className="text-primary" />
            {t('shop.title')}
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
          <ShoppingBag size={28} className="text-primary" />
          {t('shop.title')}
        </h1>
        <p className="page-subtitle text-muted">{t('shop.subtitle')}</p>
      </div>

      <Card className="text-center mb-6">
        <div className="flex flex-col items-center gap-2">
          <Coins size={32} className="text-yellow-500" />
          <div className="text-3xl font-bold text-primary">
            {user?.coins || 0}
          </div>
          <div className="text-sm text-muted">{t('common.coins')}</div>
        </div>
      </Card>

      {/* Main Tabs: Cases and Boosts */}
      <div className="flex gap-2 mb-6">
        <Button
          variant={selectedTab === 'cases' ? 'primary' : 'secondary'}
          onClick={() => setSelectedTab('cases')}
          className="flex-1 flex items-center justify-center gap-2"
        >
          <Package size={20} />
          {t('shop.cases')}
        </Button>
        <Button
          variant={selectedTab === 'boosts' ? 'primary' : 'secondary'}
          onClick={() => setSelectedTab('boosts')}
          className="flex-1 flex items-center justify-center gap-2"
        >
          <Zap size={20} />
          {t('shop.boosts.title')}
        </Button>
      </div>

      {selectedTab === 'cases' && (
        <>
          <Card className="mb-6 bg-blue-50/50">
            <div className="flex items-start gap-3">
              <Info size={20} className="text-primary flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-bold mb-2">{t('shop.info')}</h3>
                <ul className="text-sm space-y-1 list-disc pl-4">
                  <li>{t('shop.rule1')}</li>
                  <li>{t('shop.rule2')}</li>
                  <li>{t('shop.rule3')}</li>
                </ul>
              </div>
            </div>
          </Card>

          {cases.length === 0 ? (
        <div className="text-center py-10">
          <Package size={48} className="mx-auto mb-4 text-muted" />
          <p className="text-muted">{t('shop.noCasesAvailable')}</p>
        </div>
      ) : (
        <div className="space-y-4">
          {cases.map(caseItem => {
            const quantity = quantities[caseItem.id] || 1
            const totalCost = caseItem.price_coins * quantity
            const canAfford = user.coins >= totalCost
            const rarityVariant = caseItem.rarity.toLowerCase()

            return (
              <Card
                key={caseItem.id}
                className={`border-l-4 transition-opacity ${!canAfford && 'opacity-60'}`}
                style={{ borderLeftColor: getRarityColor(caseItem.rarity) }}
              >
                <div className="flex justify-between items-start mb-3">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-2xl">{getElementEmoji(caseItem.element)}</span>
                      <h3 className="font-bold text-lg">{caseItem.name}</h3>
                    </div>
                    <p className="text-sm text-muted">
                      {caseItem.description}
                    </p>
                  </div>
                  <Badge variant={rarityVariant} className="ml-2">
                    {caseItem.rarity}
                  </Badge>
                </div>

                <div className="bg-secondary/50 rounded-lg p-3 mb-3">
                  <div className="text-xs text-muted mb-2">
                    {t('shop.dropRates')}:
                  </div>
                  <div className="flex flex-wrap gap-2 text-xs">
                    {Object.entries(caseItem.drop_rates).map(([rarity, rate]) => (
                      <span key={rarity} style={{ color: getRarityColor(rarity) }} className="font-semibold">
                        {rarity}: {rate}%
                      </span>
                    ))}
                  </div>
                </div>

                <div className="flex justify-between items-center mb-4 text-sm">
                  <span className="text-muted flex items-center gap-1">
                    <Clock size={16} />
                    {t('shop.unlockTime')}: {Math.floor(caseItem.opening_time_seconds / 60)}m
                  </span>
                  <span className="font-bold text-lg text-primary flex items-center gap-1">
                    <Coins size={20} className="text-yellow-500" />
                    {caseItem.price_coins}
                  </span>
                </div>

                <div className="flex gap-3 items-center">
                  <div className="flex items-center gap-2 bg-secondary rounded-lg p-2">
                    <Button
                      variant="primary"
                      size="sm"
                      onClick={() => updateQuantity(caseItem.id, -1)}
                      disabled={quantity <= 1}
                      className="w-8 h-8 p-0 flex items-center justify-center"
                    >
                      <Minus size={16} />
                    </Button>
                    <span className="min-w-[30px] text-center font-bold">
                      {quantity}
                    </span>
                    <Button
                      variant="primary"
                      size="sm"
                      onClick={() => updateQuantity(caseItem.id, 1)}
                      disabled={quantity >= 10}
                      className="w-8 h-8 p-0 flex items-center justify-center"
                    >
                      <Plus size={16} />
                    </Button>
                  </div>

                  <Button
                    className="flex-1"
                    onClick={() => handlePurchase(caseItem)}
                    disabled={purchasing === caseItem.id || !canAfford}
                  >
                    {purchasing === caseItem.id
                      ? t('shop.purchasing')
                      : `${t('shop.buy')} ${quantity > 1 ? `(${totalCost})` : ''}`
                    }
                  </Button>
                </div>

                {!canAfford && (
                  <p className="text-center mt-2 text-sm text-destructive">
                    {t('shop.notEnoughCoins')}
                  </p>
                )}
              </Card>
            )
          })}
        </div>
          )}
        </>
      )}

      {selectedTab === 'boosts' && (
        <>
          <Card className="mb-6 bg-blue-50/50">
            <div className="flex items-start gap-3">
              <Info size={20} className="text-primary flex-shrink-0 mt-0.5" />
              <div>
                <h3 className="font-bold mb-2">{t('shop.boosts.info')}</h3>
                <p className="text-sm">{t('shop.boosts.infoDesc')}</p>
              </div>
            </div>
          </Card>

          <div className="space-y-4">
            {boosts.map(boost => {
              const canAfford = user.coins >= boost.price

              return (
                <Card
                  key={boost.id}
                  className={`transition-opacity ${!canAfford && 'opacity-60'}`}
                >
                  <div className="flex justify-between items-start mb-3">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="text-2xl">{boost.icon}</span>
                        <h3 className="font-bold text-lg">{boost.name}</h3>
                      </div>
                      <p className="text-sm text-muted">
                        {boost.description}
                      </p>
                    </div>
                  </div>

                  <div className="flex items-center gap-4 mb-4">
                    <div className="flex-1 bg-secondary/50 rounded-lg p-3">
                      <div className="text-xs text-muted mb-1">{t('shop.boosts.effect')}</div>
                      <div className="font-bold text-sm">{boost.effect}</div>
                    </div>
                    <div className="flex-1 bg-secondary/50 rounded-lg p-3">
                      <div className="text-xs text-muted mb-1">{t('shop.boosts.duration')}</div>
                      <div className="font-bold text-sm flex items-center gap-1">
                        <Clock size={14} />
                        {boost.duration}
                      </div>
                    </div>
                  </div>

                  <div className="flex justify-between items-center mb-4">
                    <span className="font-bold text-lg text-primary flex items-center gap-1">
                      <Coins size={20} className="text-yellow-500" />
                      {boost.price}
                    </span>
                  </div>

                  <Button
                    className="w-full"
                    onClick={() => {
                      // Implement boost purchase logic
                      showNotification(t('shop.boosts.comingSoon'), 'info')
                    }}
                    disabled={!canAfford}
                  >
                    {canAfford ? t('shop.buy') : t('shop.notEnoughCoins')}
                  </Button>
                </Card>
              )
            })}
          </div>
        </>
      )}
    </div>
  )
}

export default Shop
