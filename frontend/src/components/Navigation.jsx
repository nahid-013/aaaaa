import { NavLink, useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import useGameStore from '../store/gameStore'
import './Navigation.css'

const Navigation = () => {
  const { t } = useTranslation()
  const location = useLocation()
  const starterSelectionActive = useGameStore(state => state.starterSelectionActive)

  const hiddenRoutes = ['/solo-run']
  const isHiddenRoute = hiddenRoutes.some(route => location.pathname.startsWith(route))

  if (starterSelectionActive || isHiddenRoute) {
    return null
  }

  return (
    <nav className="navigation">
      <NavLink to="/" className={({ isActive }) => isActive ? 'nav-item active' : 'nav-item'}>
        <span className="nav-icon">🏠</span>
        <span className="nav-label">{t('navigation.home')}</span>
      </NavLink>
      <NavLink to="/pets" className={({ isActive }) => isActive ? 'nav-item active' : 'nav-item'}>
        <span className="nav-icon">🐱</span>
        <span className="nav-label">{t('navigation.pets')}</span>
      </NavLink>
      <NavLink to="/battle" className={({ isActive }) => isActive ? 'nav-item active' : 'nav-item'}>
        <span className="nav-icon">⚔️</span>
        <span className="nav-label">{t('navigation.battle')}</span>
      </NavLink>
      <NavLink to="/breeding" className={({ isActive }) => isActive ? 'nav-item active' : 'nav-item'}>
        <span className="nav-icon">🧬</span>
        <span className="nav-label">{t('navigation.breed')}</span>
      </NavLink>
      <NavLink to="/settings" className={({ isActive }) => isActive ? 'nav-item active' : 'nav-item'}>
        <span className="nav-icon">⚙️</span>
        <span className="nav-label">{t('navigation.settings')}</span>
      </NavLink>
    </nav>
  )
}

export default Navigation
