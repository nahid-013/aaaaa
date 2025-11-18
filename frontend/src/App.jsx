import { useEffect, useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import Home from './pages/Home'
import Pets from './pages/Pets'
import PetDetail from './pages/PetDetail'
import Battle from './pages/Battle'
import Breeding from './pages/Breeding'
import Rewards from './pages/Rewards'
import SoloRun from './pages/SoloRun'
import Wallet from './pages/Wallet'
import Admin from './pages/Admin'
import Settings from './pages/Settings'
import Shop from './pages/Shop'
import Inventory from './pages/Inventory'
import Navigation from './components/Navigation'
import Loader from './components/Loader'
import Notification from './components/Notification'
import LanguageSelector from './components/LanguageSelector'
import { getTelegramUser } from './utils/telegram'
import { petAPI, userAPI } from './services/api'
import useGameStore from './store/gameStore'
import './App.css'


function App() {

  const {
    user,
    setUser,
    setPets,
    setLoading,
    loading,
    notification,
    starterSelectionActive,
    setStarterSelectionActive
  } = useGameStore()
  const { i18n } = useTranslation()
  const [initialized, setInitialized] = useState(false)
  const [showLanguageModal, setShowLanguageModal] = useState(false)

  useEffect(() => {
    // Check if language has been selected before
    const selectedLanguage = localStorage.getItem('selectedLanguage')

    if (selectedLanguage) {
      // Apply saved language immediately
      i18n.changeLanguage(selectedLanguage)
      console.log('Applied saved language:', selectedLanguage)
    } else {
      // No language selected yet, show modal
      setShowLanguageModal(true)
    }

    initializeApp()
  }, [])

  const initializeApp = async () => {
    try {
      setLoading(true)

      // Initialize Telegram WebApp
      if (window.Telegram?.WebApp) {
        window.Telegram.WebApp.ready()
        window.Telegram.WebApp.expand()
      }

      const telegramUser = getTelegramUser()
      console.log("rvoermvremnbvirmnvijevr")
      console.log('Telegram User:', telegramUser)

      // Get or create user
      // Ensure telegram_id is a proper integer
      const telegramId = parseInt(telegramUser.id, 10)
      console.log('Parsed Telegram ID:', telegramId)

      let userData
      try {
        const response = await userAPI.getByTelegramId(telegramId)
        userData = response.data
      } catch (error) {
        if (error.response?.status === 404) {
          // Create new user
          const response = await userAPI.create({
            telegram_id: telegramId,
            username: telegramUser.username || '',
            first_name: telegramUser.first_name || '',
            last_name: telegramUser.last_name || ''
          })
          userData = response.data
        } else {
          throw error
        }
      }

      setUser(userData)

      try {
        const petsResponse = await petAPI.getUserPets(userData.id)
        setPets(petsResponse.data)
        setStarterSelectionActive(petsResponse.data.length === 0)
      } catch (petsError) {
        console.error('Failed to load pets during initialization:', petsError)
        setStarterSelectionActive(false)
      }

      setInitialized(true)
    } catch (error) {
      console.error('Failed to initialize app:', error)
      setStarterSelectionActive(false)
    } finally {
      setLoading(false)
    }
  }

  const handleLanguageSelected = () => {
    setShowLanguageModal(false)
  }

  if (loading || !initialized) {
    return <Loader />
  }

  const GuardedRoute = ({ element }) =>
    starterSelectionActive ? <Navigate to="/" replace /> : element

  return (
    <Router>
      <div className="app">
        {showLanguageModal && (
          <LanguageSelector isModal={true} onLanguageSelected={handleLanguageSelected} />
        )}
        {notification && <Notification />}
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/pets" element={<GuardedRoute element={<Pets />} />} />
          <Route path="/pets/:petId" element={<GuardedRoute element={<PetDetail />} />} />
          <Route path="/battle" element={<GuardedRoute element={<Battle />} />} />
          <Route path="/solo-run" element={<GuardedRoute element={<SoloRun />} />} />
          <Route path="/breeding" element={<GuardedRoute element={<Breeding />} />} />
          <Route path="/rewards" element={<GuardedRoute element={<Rewards />} />} />
          <Route path="/shop" element={<GuardedRoute element={<Shop />} />} />
          <Route path="/inventory" element={<GuardedRoute element={<Inventory />} />} />
          <Route path="/wallet" element={<GuardedRoute element={<Wallet />} />} />
          <Route path="/settings" element={<GuardedRoute element={<Settings />} />} />
          <Route path="/admin" element={<GuardedRoute element={<Admin />} />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
        <Navigation />
      </div>
    </Router>
  )
}

export default App
