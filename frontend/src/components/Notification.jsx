import { useEffect } from 'react'
import useGameStore from '../store/gameStore'
import './Notification.css'

const Notification = () => {
  const { notification, clearNotification } = useGameStore()

  useEffect(() => {
    if (notification) {
      const timer = setTimeout(() => {
        clearNotification()
      }, 3000)
      return () => clearTimeout(timer)
    }
  }, [notification, clearNotification])

  if (!notification) return null

  return (
    <div className={`notification notification-${notification.type}`}>
      {notification.message}
    </div>
  )
}

export default Notification
