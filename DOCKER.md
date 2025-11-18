# 🐋 Docker Setup - Hunt Game

Запустите весь проект **одной командой** на любом компьютере с Docker!

---

## 🚀 Быстрый старт (3 шаги)

### 1️⃣ Установите Docker

**macOS:**
```bash
brew install --cask docker
# Или скачайте: https://www.docker.com/products/docker-desktop
```

**Windows/Linux:**
Скачайте Docker Desktop: https://www.docker.com/products/docker-desktop

### 2️⃣ Настройте переменные окружения

```bash
# Скопируйте шаблон
cp .env.docker .env

# Отредактируйте .env и укажите ваш TELEGRAM_BOT_TOKEN
nano .env  # или любой редактор
```

### 3️⃣ Запустите проект

**Вариант A: Интерактивный скрипт (рекомендуется)**
```bash
./docker-start.sh
```

Скрипт автоматически:
- ⏳ Дождётся полного запуска сервисов
- 📋 Покажет красивую ссылку для открытия: **http://localhost:3000**
- 🚀 Предложит открыть браузер автоматически
- 📚 Покажет все полезные ссылки и команды

**Вариант B: Напрямую через docker-compose**
```bash
docker-compose up -d

# Подождите ~30 секунд, затем откройте:
open http://localhost:3000  # macOS
# или просто перейдите в браузере
```

✅ **Готово!** Доступные ссылки:
- 🌐 **Frontend**: http://localhost:3000 ← **Основное приложение**
- 📡 Backend: http://localhost:8000
- 📋 API Docs: http://localhost:8000/api/v1/docs

---

## 📦 Что включено

Docker Compose запускает 4 сервиса:

| Сервис | Описание | Порт |
|--------|----------|------|
| **frontend** | React + Vite | 3000 |
| **backend** | FastAPI + Python | 8000 |
| **postgres** | PostgreSQL 14 | 5432 |
| **redis** | Redis 7 | 6379 |

### Автоматически выполняется:

1. ✅ Создание базы данных
2. ✅ Миграции (Alembic)
3. ✅ Seeding данных (элементы, виды питомцев, кейсы)
4. ✅ Запуск всех сервисов

---

## 🎮 Команды управления

### Через скрипт (рекомендуется):

```bash
./docker-start.sh
```

Выберите действие:
- **1** - 🔨 Пересборка и запуск (первый раз или после изменений)
- **2** - ▶️  Быстрый запуск (после остановки)
- **3** - 🛑 Остановить
- **4** - 🔄 Перезапустить
- **5** - 📊 Показать логи
- **6** - 🧹 Очистить всё (удалить контейнеры и данные)

**После запуска (опции 1, 2, 4):**
- Скрипт автоматически дождётся готовности сервисов
- Покажет красиво оформленную ссылку: **http://localhost:3000**
- Предложит открыть браузер автоматически (просто нажмите `y`)
- Отобразит все полезные команды для работы с Docker

### Через docker-compose:

```bash
# Запустить в фоне
docker-compose up -d

# Запустить с логами
docker-compose up

# Остановить
docker-compose down

# Перезапустить
docker-compose restart

# Пересобрать
docker-compose build --no-cache

# Логи
docker-compose logs -f

# Логи конкретного сервиса
docker-compose logs -f backend
docker-compose logs -f frontend

# Остановить и удалить данные
docker-compose down -v
```

---

## 🔧 Работа с базой данных

### Подключиться к базе:

```bash
# Через Docker
docker-compose exec postgres psql -U hunt_user -d gatto_game

# Или с локального компьютера
psql -h localhost -U hunt_user -d gatto_game
# Пароль: hunt_password
```

### Запустить миграции:

```bash
docker-compose exec backend alembic upgrade head
```

### Создать новую миграцию:

```bash
docker-compose exec backend alembic revision --autogenerate -m "описание"
```

### Заново засеять базу:

```bash
docker-compose exec backend python seed_db.py
docker-compose exec backend python seed_cases.py
```

---

## 💻 Разработка с Docker

### Горячая перезагрузка (Hot Reload)

Оба сервиса поддерживают горячую перезагрузку:
- **Backend**: Изменения в `backend/` автоматически перезагружают FastAPI
- **Frontend**: Изменения в `frontend/` автоматически обновляют Vite

### Установка новых зависимостей

**Backend:**
```bash
# Добавьте пакет в requirements.txt
echo "new-package==1.0.0" >> backend/requirements.txt

# Пересоберите контейнер
docker-compose build backend
docker-compose up -d backend
```

**Frontend:**
```bash
# Войдите в контейнер
docker-compose exec frontend sh

# Установите пакет
npm install new-package

# Или снаружи:
docker-compose exec frontend npm install new-package
```

### Запуск команд внутри контейнеров

```bash
# Backend команды
docker-compose exec backend python manage.py some-command
docker-compose exec backend pytest

# Frontend команды
docker-compose exec frontend npm run build
docker-compose exec frontend npm test

# Bash/Shell
docker-compose exec backend bash
docker-compose exec frontend sh
```

---

## 🌐 Использование с ngrok (для TON Wallet)

### 1. Запустите ngrok:

```bash
# Terminal 1: Backend ngrok
ngrok http 8000

# Terminal 2: Frontend ngrok
ngrok http 3000
```

### 2. Обновите .env:

```bash
# Закомментируйте localhost URLs
# PUBLIC_BASE_URL=http://localhost:8000
# FRONTEND_BASE_URL=http://localhost:3000
# ...

# Раскомментируйте и вставьте ваши ngrok URLs
PUBLIC_BASE_URL=https://your-backend.ngrok-free.app
FRONTEND_BASE_URL=https://your-frontend.ngrok-free.app
TELEGRAM_MINI_APP_URL=https://your-frontend.ngrok-free.app
VITE_API_BASE=https://your-backend.ngrok-free.app/api/v1
VITE_MANIFEST_URL=https://your-backend.ngrok-free.app/tonconnect-manifest.json
```

### 3. Перезапустите:

```bash
docker-compose restart
```

---

## 🐛 Решение проблем

### Порты заняты

Если порты 3000, 8000, 5432 уже используются:

```bash
# Проверить, что использует порт
lsof -i :8000
lsof -i :3000
lsof -i :5432

# Остановить процесс
kill -9 <PID>

# Или измените порты в docker-compose.yml:
# ports:
#   - "8001:8000"  # вместо 8000:8000
```

### Контейнеры не запускаются

```bash
# Посмотреть логи
docker-compose logs

# Пересобрать всё
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### База данных не инициализируется

```bash
# Удалить volumes и пересоздать
docker-compose down -v
docker-compose up -d

# Подождите 30 секунд для инициализации
```

### Ошибки миграций

```bash
# Войти в контейнер
docker-compose exec backend bash

# Проверить статус
alembic current
alembic heads

# Применить миграции вручную
alembic upgrade head
```

### Frontend не обновляется

```bash
# Очистить node_modules
docker-compose down
docker volume rm hunt_frontend_node_modules || true
docker-compose build --no-cache frontend
docker-compose up -d
```

### Полная очистка и пересборка

```bash
# Остановить всё
docker-compose down -v

# Удалить образы
docker-compose rm -f

# Очистить Docker
docker system prune -a -f

# Пересобрать
docker-compose build --no-cache
docker-compose up -d
```

---

## 📊 Мониторинг

### Проверка здоровья сервисов:

```bash
# Статус всех контейнеров
docker-compose ps

# Использование ресурсов
docker stats

# Проверка health checks
docker ps
# Смотрите колонку STATUS
```

### Health Check URLs:

- Backend: http://localhost:8000/health
- Postgres: `docker-compose exec postgres pg_isready`
- Redis: `docker-compose exec redis redis-cli ping`

---

## 🚢 Production Deployment

Для production используйте:

1. **Переменные окружения:**
   - Измените `SECRET_KEY`
   - Укажите настоящие `TON_API_KEY` и `TON_WALLET_ADDRESS`
   - Установите `ENVIRONMENT=production`

2. **SSL сертификаты:**
   - Используйте nginx или Traefik для SSL
   - Или настройте Let's Encrypt

3. **Volumes для данных:**
   - Postgres data: `postgres_data:/var/lib/postgresql/data`
   - Redis data: `redis_data:/data`

4. **Backup базы данных:**
```bash
# Создать backup
docker-compose exec postgres pg_dump -U hunt_user gatto_game > backup.sql

# Восстановить
docker-compose exec -T postgres psql -U hunt_user gatto_game < backup.sql
```

---

## 📁 Структура проекта Docker

```
hunt/
├── docker-compose.yml          # Главный файл оркестрации
├── .env                        # Переменные окружения (создайте из .env.docker)
├── .env.docker                 # Шаблон переменных
├── docker-start.sh            # Скрипт быстрого запуска
│
├── backend/
│   ├── Dockerfile             # Backend образ
│   └── .dockerignore          # Исключения для backend
│
└── frontend/
    ├── Dockerfile             # Frontend образ
    └── .dockerignore          # Исключения для frontend
```

---

## ✅ Checklist первого запуска

- [ ] Docker Desktop установлен и запущен
- [ ] Скопирован `.env` файл (`cp .env.docker .env`)
- [ ] Указан `TELEGRAM_BOT_TOKEN` в `.env`
- [ ] Запущен `./docker-start.sh` или `docker-compose up -d`
- [ ] Подождали 1-2 минуты для инициализации
- [ ] Открыли http://localhost:3000
- [ ] Проверили http://localhost:8000/health

---

## 🎉 Готово!

Теперь весь проект запускается **одной командой** на любом компьютере!

**Для разработки:**
```bash
./docker-start.sh  # выберите опцию 2
```

**Для остановки:**
```bash
./docker-start.sh  # выберите опцию 3
```

**Для логов:**
```bash
docker-compose logs -f
```

---

## 💡 Советы

1. **Используйте volumes**: Ваш код монтируется в контейнеры, изменения сразу видны
2. **Логи важны**: `docker-compose logs -f` покажет все ошибки
3. **Health checks**: Docker автоматически проверяет здоровье сервисов
4. **Перезапуск**: При проблемах - `docker-compose restart`
5. **Чистый старт**: `docker-compose down -v && docker-compose up -d`

**Удачной разработки!** 🚀
