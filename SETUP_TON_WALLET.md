# 🔗 Настройка TON Wallet для Hunt Game

## Проблема

TON Connect требует **HTTPS URL** для манифеста. Локальный `http://localhost` не работает по соображениям безопасности.

## Решение

Используйте **ngrok** для создания HTTPS туннелей к вашим локальным серверам.

---

## 📋 Быстрая настройка (5 минут)

### 1️⃣ Установите ngrok (если еще не установлен)

```bash
# macOS
brew install ngrok

# Или скачайте с https://ngrok.com/download
```

### 2️⃣ Запустите серверы

```bash
# Терминал 1: Backend
cd backend && python main.py

# Терминал 2: Frontend
cd frontend && npm run dev
```

### 3️⃣ Запустите ngrok туннели

```bash
# Терминал 3: Backend ngrok
ngrok http 8000

# Терминал 4: Frontend ngrok
ngrok http 3000
```

### 4️⃣ Скопируйте HTTPS URLs

После запуска ngrok вы увидите:

```
Forwarding   https://abc-123-xyz.ngrok-free.app -> http://localhost:8000
```

**Скопируйте эти HTTPS URLs!** Они понадобятся на следующем шаге.

Пример:
- Backend: `https://abc-123-backend.ngrok-free.app`
- Frontend: `https://xyz-789-frontend.ngrok-free.app`

### 5️⃣ Обновите файлы конфигурации

#### Файл `backend/.env`:

```bash
# Замените YOUR-BACKEND-URL и YOUR-FRONTEND-URL на ваши ngrok URLs
PUBLIC_BASE_URL=https://YOUR-BACKEND-URL.ngrok-free.app
FRONTEND_BASE_URL=https://YOUR-FRONTEND-URL.ngrok-free.app
TELEGRAM_MINI_APP_URL=https://YOUR-FRONTEND-URL.ngrok-free.app
```

#### Файл `frontend/.env`:

```bash
# Замените YOUR-BACKEND-URL на ваш backend ngrok URL
VITE_API_BASE=https://YOUR-BACKEND-URL.ngrok-free.app/api/v1
VITE_MANIFEST_URL=https://YOUR-BACKEND-URL.ngrok-free.app/tonconnect-manifest.json
```

### 6️⃣ Перезапустите серверы

```bash
# Остановите (Ctrl+C) и запустите снова:
# Терминал 1:
cd backend && python main.py

# Терминал 2:
cd frontend && npm run dev
```

### 7️⃣ Откройте приложение

Откройте в браузере **frontend ngrok URL** (из шага 4):
```
https://xyz-789-frontend.ngrok-free.app
```

### 8️⃣ Подключите кошелёк

1. Нажмите кнопку **"Connect Wallet"** на главной странице
2. Выберите ваш TON кошелёк (Tonkeeper, MyTonWallet и т.д.)
3. Подтвердите подключение в кошельке

✅ **Готово!** Кошелёк должен подключиться.

---

## 🔍 Проверка настройки

Запустите скрипт проверки:

```bash
cd /Users/nahidgabibov/hunt
./check_ton_config.sh
```

Или проверьте манифест вручную:

```bash
# Откройте в браузере (замените URL на ваш backend ngrok URL):
https://YOUR-BACKEND-URL.ngrok-free.app/tonconnect-manifest.json
```

Вы должны увидеть JSON:

```json
{
  "url": "https://your-frontend-url.ngrok-free.app",
  "name": "Hunt Game",
  "iconUrl": "https://ton.org/download/ton_symbol.png",
  "termsOfUseUrl": "https://your-frontend-url.ngrok-free.app",
  "privacyPolicyUrl": "https://your-frontend-url.ngrok-free.app"
}
```

---

## ⚠️ Важные замечания

### ngrok URLs меняются при перезапуске

При каждом перезапуске ngrok (бесплатная версия) генерирует новые URLs. Вам нужно будет:

1. Обновить `backend/.env` и `frontend/.env` с новыми URLs
2. Перезапустить оба сервера

### Платная версия ngrok

С платной версией ngrok ($8/месяц) вы получите:
- Постоянные URLs (не меняются)
- Кастомные домены
- Больше подключений

Регистрация: https://ngrok.com/pricing

### Альтернативы ngrok

Вместо ngrok можно использовать:
- **localtunnel**: `npx localtunnel --port 8000`
- **cloudflared**: `cloudflared tunnel --url http://localhost:8000`
- **serveo.net**: `ssh -R 80:localhost:8000 serveo.net`

---

## 🐛 Решение проблем

### "Ошибка манифеста"

1. Проверьте, что ngrok запущен для backend
2. Убедитесь, что URLs в .env файлах начинаются с `https://`
3. Проверьте, что backend сервер запущен
4. Откройте манифест в браузере и убедитесь, что он доступен

### "Network Error" в frontend

1. Проверьте CORS настройки в `backend/main.py`
2. Убедитесь, что `VITE_API_BASE` правильно настроен
3. Проверьте логи backend сервера на ошибки

### Кошелёк не подключается

1. Убедитесь, что используете HTTPS URLs (не HTTP)
2. Проверьте, что манифест доступен публично
3. Попробуйте другой кошелёк (Tonkeeper, MyTonWallet)
4. Очистите кеш браузера и попробуйте снова

---

## 📞 Получить помощь

Если проблемы остаются:

1. Запустите скрипт проверки: `./check_ton_config.sh`
2. Проверьте логи backend сервера (Terminal 1)
3. Проверьте консоль браузера (F12 -> Console)
4. Убедитесь, что все 4 терминала запущены (backend, frontend, 2x ngrok)

---

## ✅ Checklist

- [ ] ngrok установлен
- [ ] Backend сервер запущен (Terminal 1)
- [ ] Frontend сервер запущен (Terminal 2)
- [ ] Backend ngrok запущен (Terminal 3)
- [ ] Frontend ngrok запущен (Terminal 4)
- [ ] `backend/.env` обновлён с ngrok URLs
- [ ] `frontend/.env` обновлён с ngrok URLs
- [ ] Серверы перезапущены после обновления .env
- [ ] Манифест доступен через браузер
- [ ] Открыл приложение через frontend ngrok URL

Если все пункты выполнены, кошелёк должен подключиться без ошибок! 🎉
