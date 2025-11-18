import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useTonConnectUI, useTonWallet } from '@tonconnect/ui-react'
import { Coins, Users, Trophy, TrendingUp, ShoppingBag, Swords, Gift, Shield, Sparkles, Wallet, Power } from 'lucide-react'
import useGameStore from '../store/gameStore'
import { petAPI, userAPI } from '../services/api'
import StarterPetSelection from '../components/StarterPetSelection'
import Button from '../components/ui/Button'
import Card from '../components/ui/Card'
import Badge from '../components/ui/Badge'
import LevelProgress from '../components/ui/LevelProgress'

const Home = () => {
  const navigate = useNavigate()
  const { t } = useTranslation()
  const { user, pets, setPets, setUser, setStarterSelectionActive } = useGameStore()
  const [tonConnectUI] = useTonConnectUI()
  const wallet = useTonWallet()
  const [stats, setStats] = useState({
    totalPets: 0,
    totalBattles: 0,
    winRate: 0
  })
  const [loadingPets, setLoadingPets] = useState(false)

  useEffect(() => {
    if (!user || loadingPets) return

    const abortController = new AbortController()

    const loadPets = async () => {
      try {
        setLoadingPets(true)
        const response = await petAPI.getUserPets(user.id)
        if (!abortController.signal.aborted) {
          setPets(response.data)
          calculateStats(response.data)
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

  useEffect(() => {
    setStarterSelectionActive(!!user && pets && pets.length === 0)
  }, [user, pets, setStarterSelectionActive])

  useEffect(() => {
    if (wallet?.account?.address && user && user.ton_wallet_address !== wallet.account.address) {
      // Update user's wallet address in backend
      userAPI.update(user.id, {
        ton_wallet_address: wallet.account.address
      }).then((response) => {
        // Updatuser in store
        setUser({ ...user, ton_wallet_address: wallet.account.address })
        console.log('Wallet connected successfully:', wallet.account.address)
      }).catch((error) => {
        console.error('Failed to update wallet address:', error)
      })
    }
  }, [wallet?.account?.address, user])

  const loadPets = async () => {
    if (loadingPets) return

    try {
      setLoadingPets(true)
      const response = await petAPI.getUserPets(user.id)
      setPets(response.data)
      calculateStats(response.data)
    } catch (error) {
      console.error('Failed to load pets:', error)
    } finally {
      setLoadingPets(false)
    }
  }

  const calculateStats = (petsData) => {
    const totalPets = petsData.length
    const totalBattles = petsData.reduce((sum, pet) => sum + pet.total_battles, 0)
    const totalWins = petsData.reduce((sum, pet) => sum + pet.wins, 0)
    const winRate = totalBattles > 0 ? Math.round((totalWins / totalBattles) * 100) : 0

    setStats({ totalPets, totalBattles, winRate })
  }

  const handleCreatePet = async () => {
    navigate('/pets')
  }

  const handleConnectWallet = () => {
    if (wallet) {
      tonConnectUI.disconnect()
    } else {
      tonConnectUI.openModal()
    }
  }

  const handlePetSelected = () => {
    // Reload pets after starter selection
    loadPets()
    setStarterSelectionActive(false)
  }

  const formatWalletAddress = (address) => {
    if (!address) return ''
    return `${address.slice(0, 4)}...${address.slice(-4)}`
  }

  // Show starter pet selection if user has no pets
  if (user && pets && pets.length === 0) {
    return (
      <div className="page">
        <StarterPetSelection onPetSelected={handlePetSelected} />
      </div>
    )
  }

  const getTimerDisplay = (lastFarmedAt) => {
    if (!lastFarmedAt) {
      return { ready: true, timeLeft: '0:00' }
    }

    const now = new Date().getTime()
    const lastFarmed = new Date(lastFarmedAt).getTime()
    const hourInMs = 60 * 60 * 1000
    const elapsed = now - lastFarmed
    const remaining = Math.max(0, hourInMs - elapsed)

    if (remaining === 0) {
      return { ready: true, timeLeft: '0:00' }
    }

    const minutes = Math.floor(remaining / (60 * 1000))
    const seconds = Math.floor((remaining % (60 * 1000)) / 1000)
    return {
      ready: false,
      timeLeft: `${minutes}:${seconds.toString().padStart(2, '0')}`
    }
  }

  // Calculate XP needed for next level (level^2 * 100 formula based on backend)
  const calculateNextLevelXP = (level) => {
    return Math.pow(level + 1, 2) * 100
  }

  const nextLevelXP = user ? calculateNextLevelXP(user.level) : 100

  return (
    <div className="page">
      <div className="page-header mb-6">
        <h1 className="page-title flex items-center gap-2 mb-4">
          <Sparkles className="text-primary" size={28} />
          {t('home.welcome', { name: user?.first_name || 'Player' })}
        </h1>

        {/* Level Progress Bar */}
        <LevelProgress
          level={user?.level || 1}
          currentXP={user?.experience || 0}
          nextLevelXP={nextLevelXP}
          variant="card"
          className="mb-4"
        />
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
        <Card className="text-center hover:shadow-md transition-shadow">
          <div className="flex flex-col items-center gap-2">
            <Coins className="text-yellow-500" size={28} />
            <div className="text-2xl font-bold">{user?.coins || 0}</div>
            <div className="text-sm text-muted">{t('common.coins')}</div>
          </div>
        </Card>
        <Card className="text-center hover:shadow-md transition-shadow">
          <div className="flex flex-col items-center gap-2">
            <Users className="text-blue-500" size={28} />
            <div className="text-2xl font-bold">{stats.totalPets}</div>
            <div className="text-sm text-muted">{t('common.pets')}</div>
          </div>
        </Card>
        <Card className="text-center hover:shadow-md transition-shadow">
          <div className="flex flex-col items-center gap-2">
            <Swords className="text-red-500" size={28} />
            <div className="text-2xl font-bold">{stats.totalBattles}</div>
            <div className="text-sm text-muted">{t('common.battles')}</div>
          </div>
        </Card>
        <Card className="text-center hover:shadow-md transition-shadow">
          <div className="flex flex-col items-center gap-2">
            <Trophy className="text-orange-500" size={28} />
            <div className="text-2xl font-bold">{stats.winRate}%</div>
            <div className="text-sm text-muted">{t('common.winRate')}</div>
          </div>
        </Card>
      </div>

      {/* TON Wallet Connection */}
      <Card className="mt-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-primary/10 rounded-lg">
              <Wallet className="text-primary" size={24} />
            </div>
            <div>
              <h3 className="font-bold text-base">{t('wallet.title')}</h3>
              {wallet ? (
                <p className="text-sm text-muted flex items-center gap-1">
                  <span className="inline-block w-2 h-2 bg-green-500 rounded-full"></span>
                  {formatWalletAddress(wallet.account.address)}
                </p>
              ) : (
                <p className="text-xs text-muted">{t('home.connectWallet')}</p>
              )}
            </div>
          </div>
          <Button
            variant={wallet ? 'destructive' : 'primary'}
            size="sm"
            onClick={handleConnectWallet}
            className="flex items-center gap-2"
          >
            {wallet ? (
              <>
                <Power size={16} />
                {t('wallet.disconnect')}
              </>
            ) : (
              <>
                <Wallet size={16} />
                {t('wallet.connect')}
              </>
            )}
          </Button>
        </div>
      </Card>

      {/* Pet Cards - 3 per row */}
      {pets && pets.length > 0 && (
        <div className="mt-6">
          <h3 className="text-xl font-bold mb-3 flex items-center gap-2">
            <Users size={24} className="text-primary" />
            {t('home.myPets')}
          </h3>
          <div className="grid grid-cols-3 gap-3">
            {pets.slice(0, 9).map(pet => {
              const timer = getTimerDisplay(pet.last_farmed_at)
              const elementIcons = {
                fire: '🔥',
                water: '💧',
                earth: '🌍',
                air: '💨',
                ether: '✨'
              }
              const rarityVariant = pet.rarity.toLowerCase()

              return (
                <Card
                  key={pet.id}
                  className="cursor-pointer hover:shadow-lg transition-all duration-200 active:scale-95 p-3"
                  onClick={() => navigate(`/pets/${pet.id}`)}
                >
                  <div className="text-center">
                    <div className="text-3xl mb-2">
                      {elementIcons[pet.pet_type] || '🐾'}
                    </div>
                    <div className="font-bold text-xs mb-1 truncate" title={pet.name}>
                      {pet.name}
                    </div>
                    <div className="flex items-center justify-center gap-1 mb-2">
                      <Badge variant="secondary" className="text-xs px-1.5 py-0">
                        Lvl {pet.level}
                      </Badge>
                      <Badge variant={rarityVariant} className="text-xs px-1.5 py-0">
                        {pet.rarity}
                      </Badge>
                    </div>
                    <div className="text-xs text-muted space-y-1">
                      <div className="flex justify-between">
                        <span>💪 {pet.strength}</span>
                        <span>🏃 {pet.speed}</span>
                        <span>❤️ {Math.round(pet.health)}%</span>
                      </div>
                      <div className="flex justify-between">
                        <span>😊 {Math.round(pet.mood)}%</span>
                        <span>🍖 {Math.round(pet.satiety)}%</span>
                      </div>
                    </div>
                    <div className={`mt-2 p-1.5 rounded text-xs font-bold flex items-center justify-center gap-1 ${
                      timer.ready
                        ? 'bg-green-500/20 text-green-600'
                        : 'bg-blue-500/20 text-blue-600'
                    }`}>
                      {timer.ready ? (
                        <>
                          <Gift size={12} />
                          {t('home.giftReady')}
                        </>
                      ) : (
                        <>⏱️ {timer.timeLeft}</>
                      )}
                    </div>
                  </div>
                </Card>
              )
            })}
          </div>
          {pets.length > 9 && (
            <Button
              variant="secondary"
              className="w-full mt-3"
              onClick={() => navigate('/pets')}
            >
              {t('home.viewAllPets')} ({pets.length})
            </Button>
          )}
        </div>
      )}

      <div className="grid grid-cols-1 gap-3 mt-6">
        <Button onClick={() => navigate('/shop')} className="w-full flex items-center justify-center gap-2">
          <ShoppingBag size={20} />
          {t('navigation.shop')}
        </Button>
        <Button variant="secondary" onClick={() => navigate('/battle')} className="w-full flex items-center justify-center gap-2">
          <Swords size={20} />
          {t('home.battleBtn')}
        </Button>
        <Button variant="secondary" onClick={() => navigate('/rewards')} className="w-full flex items-center justify-center gap-2">
          <Gift size={20} />
          {t('home.claimRewards')}
        </Button>
        {user?.is_admin && (
          <Button variant="destructive" onClick={() => navigate('/admin')} className="w-full flex items-center justify-center gap-2">
            <Shield size={20} />
            {t('home.adminPanel')}
          </Button>
        )}
      </div>
    </div>
  )
}

export default Home
