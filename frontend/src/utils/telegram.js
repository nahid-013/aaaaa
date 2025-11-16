// Telegram WebApp utilities

export const getTelegramUser = () => {
  if (window.Telegram?.WebApp?.initDataUnsafe?.user) {
    return window.Telegram.WebApp.initDataUnsafe.user
  }
  // Fallback for development
  return {
    id: 123456789,
    first_name: 'Test',
    last_name: 'User',
    username: 'testuser'
  }
}

export const getTelegramWebApp = () => {
  return window.Telegram?.WebApp
}

export const showBackButton = (callback) => {
  const webApp = getTelegramWebApp()
  if (webApp) {
    webApp.BackButton.show()
    webApp.BackButton.onClick(callback)
  }
}

export const hideBackButton = () => {
  const webApp = getTelegramWebApp()
  if (webApp) {
    webApp.BackButton.hide()
  }
}

export const showMainButton = (text, callback) => {
  const webApp = getTelegramWebApp()
  if (webApp) {
    webApp.MainButton.setText(text)
    webApp.MainButton.show()
    webApp.MainButton.onClick(callback)
  }
}

export const hideMainButton = () => {
  const webApp = getTelegramWebApp()
  if (webApp) {
    webApp.MainButton.hide()
  }
}

export const hapticFeedback = (type = 'medium') => {
  const webApp = getTelegramWebApp()
  if (webApp?.HapticFeedback) {
    webApp.HapticFeedback.impactOccurred(type)
  }
}

export const showAlert = (message) => {
  const webApp = getTelegramWebApp()
  if (webApp) {
    webApp.showAlert(message)
  } else {
    alert(message)
  }
}

export const showConfirm = (message, callback) => {
  const webApp = getTelegramWebApp()
  if (webApp) {
    webApp.showConfirm(message, callback)
  } else {
    const result = confirm(message)
    callback(result)
  }
}
