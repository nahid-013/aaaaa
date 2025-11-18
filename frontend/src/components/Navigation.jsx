import { NavLink, useLocation } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Home, ShoppingBag, Package, Swords, Settings } from 'lucide-react'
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

  const navItems = [
    { to: '/', icon: Home, label: t('navigation.home') },
    { to: '/shop', icon: ShoppingBag, label: t('navigation.shop') },
    { to: '/inventory', icon: Package, label: t('navigation.inventory') },
    { to: '/battle', icon: Swords, label: t('navigation.battle') },
    { to: '/settings', icon: Settings, label: t('navigation.settings') },
  ]

  return (
    <nav className="navigation">
      {navItems.map(({ to, icon: Icon, label }) => (
        <NavLink
          key={to}
          to={to}
          className={({ isActive }) => isActive ? 'nav-item active' : 'nav-item'}
        >
          <Icon className="nav-icon" size={20} strokeWidth={2} />
          <span className="nav-label">{label}</span>
        </NavLink>
      ))}
    </nav>
  )
}

export default Navigation
