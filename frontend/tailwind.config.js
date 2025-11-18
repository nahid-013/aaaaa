/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: 'var(--tg-theme-button-color, #3390ec)',
          foreground: 'var(--tg-theme-button-text-color, #ffffff)',
        },
        background: 'var(--tg-theme-bg-color, #ffffff)',
        foreground: 'var(--tg-theme-text-color, #000000)',
        secondary: {
          DEFAULT: 'var(--tg-theme-secondary-bg-color, #f4f4f5)',
          foreground: 'var(--tg-theme-text-color, #000000)',
        },
        muted: {
          DEFAULT: 'var(--tg-theme-hint-color, #999999)',
          foreground: 'var(--tg-theme-hint-color, #999999)',
        },
        accent: {
          DEFAULT: 'var(--tg-theme-link-color, #3390ec)',
          foreground: 'var(--tg-theme-button-text-color, #ffffff)',
        },
        destructive: {
          DEFAULT: 'var(--tg-theme-destructive-text-color, #ef4444)',
          foreground: '#ffffff',
        },
        border: 'rgba(0, 0, 0, 0.1)',
        card: {
          DEFAULT: 'var(--tg-theme-bg-color, #ffffff)',
          foreground: 'var(--tg-theme-text-color, #000000)',
        },
      },
      borderRadius: {
        lg: '12px',
        md: '8px',
        sm: '6px',
      },
    },
  },
  plugins: [],
}
