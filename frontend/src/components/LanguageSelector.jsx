import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import './LanguageSelector.css'

export default function LanguageSelector({ onLanguageSelected, isModal = false }) {
  const { i18n, t } = useTranslation()
  const [selectedLang, setSelectedLang] = useState(i18n.language || 'en')

  const languages = [
    { code: 'en', name: 'English', flag: '🇬🇧', nativeName: 'English' },
    { code: 'ru', name: 'Русский', flag: '🇷🇺', nativeName: 'Русский' }
  ]

  const handleSelectLanguage = async (langCode) => {
    try {
      setSelectedLang(langCode)

      // Change language in i18next
      await i18n.changeLanguage(langCode)

      // Save to localStorage (i18next detector will also read from this key now)
      localStorage.setItem('selectedLanguage', langCode)

      // Force a small delay to ensure translation is applied
      await new Promise(resolve => setTimeout(resolve, 100))

      // Notify parent component
      if (onLanguageSelected) {
        onLanguageSelected(langCode)
      }

      console.log(`Language changed to: ${langCode}`)
    } catch (error) {
      console.error('Failed to change language:', error)
    }
  }

  if (isModal) {
    return (
      <div className="language-modal-overlay" key={`lang-modal-${i18n.language}`}>
        <div className="language-modal">
          <h2 className="language-modal-title">Select Language / Выберите язык</h2>
          <p className="language-modal-subtitle">Choose your preferred language</p>

          <div className="language-options">
            {languages.map((lang) => (
              <button
                key={lang.code}
                className={`language-option ${selectedLang === lang.code ? 'selected' : ''}`}
                onClick={() => handleSelectLanguage(lang.code)}
              >
                <span className="language-flag">{lang.flag}</span>
                <div className="language-info">
                  <span className="language-name">{lang.nativeName}</span>
                  <span className="language-code">{lang.name}</span>
                </div>
                {selectedLang === lang.code && (
                  <span className="language-check">✓</span>
                )}
              </button>
            ))}
          </div>
        </div>
      </div>
    )
  }

  // Regular selector for settings page
  return (
    <div className="language-selector">
      {languages.map((lang) => (
        <button
          key={lang.code}
          className={`language-btn ${i18n.language === lang.code ? 'active' : ''}`}
          onClick={() => handleSelectLanguage(lang.code)}
        >
          <span className="language-flag">{lang.flag}</span>
          <span className="language-name">{lang.nativeName}</span>
        </button>
      ))}
    </div>
  )
}
