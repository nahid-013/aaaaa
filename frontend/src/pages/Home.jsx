import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { useTonConnectUI, useTonWallet } from '@tonconnect/ui-react'
import useGameStore from '../store/gameStore'
import { petAPI, userAPI } from '../services/api'
import StarterPetSelection from '../components/StarterPetSelection'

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

  useEffect(() => {
    if (user) {
      loadPets()
    }
  }, [user])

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
    try {
      const response = await petAPI.getUserPets(user.id)
      setPets(response.data)
      calculateStats(response.data)
    } catch (error) {
      console.error('Failed to load pets:', error)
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
    tonConnectUI.openModal()
  }

  const handlePetSelected = () => {
    // Reload pets after starter selection
    loadPets()
    setStarterSelectionActive(false)
  }

  // Show starter pet selection if user has no pets
  if (user && pets && pets.length === 0) {
    return (
      <div className="page">
        <StarterPetSelection onPetSelected={handlePetSelected} />
      </div>
    )
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">{t('home.welcome', { name: user?.first_name || 'Player' })}</h1>
        <p className="page-subtitle">{t('home.levelXP', { level: user?.level, xp: user?.experience })}</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-value">{user?.coins || 0}</div>
          <div className="stat-label">{t('common.coins')}</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{stats.totalPets}</div>
          <div className="stat-label">{t('common.pets')}</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{stats.totalBattles}</div>
          <div className="stat-label">{t('common.battles')}</div>
        </div>
        <div className="stat-card">
          <div className="stat-value">{stats.winRate}%</div>
          <div className="stat-label">{t('common.winRate')}</div>
        </div>
      </div>

      <div className="card" style={{ marginTop: '24px' }}>
        <h3 style={{ marginBottom: '12px' }}>{t('home.tonWallet')}</h3>
        {user?.ton_wallet_address ? (
          <div>
            <p style={{ fontSize: '14px', color: 'var(--tg-theme-hint-color)' }}>
              {t('home.walletConnected')}: {user.ton_wallet_address.slice(0, 8)}...{user.ton_wallet_address.slice(-6)}
            </p>
            <p style={{ fontSize: '20px', fontWeight: 'bold', marginTop: '8px' }}>
              {user.ton_balance?.toFixed(2) || '0.00'} {t('home.tonDonated')}
            </p>
            <button className="action-button" style={{ marginTop: '12px' }} onClick={() => navigate('/wallet')}>
              {t('home.manageWallet')}
            </button>
          </div>
        ) : (
          <div>
            <p style={{ fontSize: '14px', color: 'var(--tg-theme-hint-color)', marginBottom: '12px' }}>
              {t('home.connectWallet')}
            </p>
            <button className="action-button" onClick={() => navigate('/wallet')}>
              {t('wallet.connect')}
            </button>
          </div>
        )}
      </div>

      <div className="action-buttons" style={{ marginTop: '24px' }}>
        <button className="action-button" onClick={() => navigate('/pets')}>
          {t('home.myPets')}
        </button>
        <button className="action-button secondary-button" onClick={() => navigate('/battle')}>
          {t('home.battleBtn')}
        </button>
        <button className="action-button secondary-button" onClick={() => navigate('/rewards')}>
          {t('home.claimRewards')}
        </button>
        {user?.is_admin && (
          <button className="action-button" style={{ backgroundColor: 'var(--tg-theme-destructive-text-color)' }} onClick={() => navigate('/admin')}>
            {t('home.adminPanel')}
          </button>
        )}
      </div>
    </div>
  )
}

export default Home
