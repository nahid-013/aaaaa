# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

"Hunt" - A Telegram Mini App NFT-based pet collection and battling game built with FastAPI (backend) and React (frontend). Players collect, breed, battle, and farm with virtual pets that can be converted to NFTs on the TON blockchain.

**Documentation**:
- `DOCKER.md` - Docker setup guide (run entire project with one command)
- `SETUP_TON_WALLET.md` - TON Wallet configuration
- `DOCS_RU.md` - Russian game design document for "Spiriks" redesign (planned future direction)

**Note on DOCS_RU.md**: Describes a planned redesign with different mechanics (new stats, elements, currency). Current codebase uses original Hunt/Gatto design (strength/stamina/speed, Fire/Water/Air/Earth/Ether).

## Quick Start

### Docker (Recommended)

```bash
cp .env.docker .env
# Edit .env and set TELEGRAM_BOT_TOKEN
./docker-start.sh           # or: docker-compose up -d

# Open: http://localhost:3000 (frontend), http://localhost:8000/api/v1/docs (API docs)
```

### Without Docker

```bash
# Backend
cd backend
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python seed_db.py && python seed_cases.py  # First time only
python main.py

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

## Development Commands

### Backend

```bash
cd backend
python main.py                              # Start server on port 8000
alembic upgrade head                        # Apply migrations
alembic revision --autogenerate -m "desc"   # Create migration
alembic downgrade -1                        # Rollback one migration
python seed_db.py && python seed_cases.py   # Seed test data
```

### Frontend

```bash
cd frontend
npm run dev      # Dev server on port 3000
npm run build    # Production build
```

### Database

```bash
brew services start postgresql@14           # Start PostgreSQL
psql gatto_game                             # Connect to database (name is legacy)
```

## Architecture

### Three-Layer Backend Architecture

```
api/v1/route_*.py    → FastAPI route handlers
db/repository/*.py   → Database operations
game_engine/*.py     → Business logic and game mechanics
```

**Key files**:
- `main.py` - FastAPI app with CORS, Telegram bot startup, TON Connect manifest
- `telegram_bot.py` - aiogram-based bot that launches Mini App
- `db/models/` - SQLAlchemy models (User, Pet, Battle, etc.)
- `schemas/` - Pydantic schemas for request/response validation

### Frontend Structure

```
src/App.jsx          → Main routing and layout
src/pages/           → Page components
src/components/      → Reusable UI components
src/store/           → Zustand state management
src/services/api.js  → Axios API client
src/i18n/            → Internationalization
```

**Key integrations**: `@twa-dev/sdk` (Telegram), `@tonconnect/ui-react` (TON wallet), `zustand`, `react-i18next`

### API Endpoints (prefix: `/api/v1/`)

`/users`, `/pets`, `/battles`, `/breeding`, `/rewards`, `/elements`, `/nfts`, `/items`, `/quests`, `/farming`, `/tournaments`, `/achievements`, `/game`, `/solo-runs`, `/admin`

## Configuration

### Two Development Modes

**Localhost (Default)** - No TON Wallet support:
```bash
# backend/.env
PUBLIC_BASE_URL=http://localhost:8000
FRONTEND_BASE_URL=http://localhost:3000

# frontend/.env
VITE_API_BASE=http://localhost:8000/api/v1
```

**Ngrok (For TON Wallet)** - Requires HTTPS:
```bash
ngrok http 8000  # Terminal 1
ngrok http 3000  # Terminal 2
# Update .env files with ngrok URLs, restart servers
```

### Key Environment Variables

- `DATABASE_URL` - PostgreSQL: `postgresql+asyncpg://user:password@localhost/gatto_game`
- `TELEGRAM_BOT_TOKEN` - From @BotFather
- `TON_API_KEY`, `TON_WALLET_ADDRESS` - TON blockchain integration

## Key Game Mechanics

**Pet System**:
- Stats: strength, stamina, speed
- Levels 1-10, generation system (two level 10 pets breed → generation +1)
- Rarity: Common (60%) → Rare (25%) → Epic (10%) → Legendary (4%) → Mythic (1%)

**Element System**:
- Fire > Earth > Air > Water > Fire (cycle), Ether is neutral
- Element advantages affect battle outcomes

**NFT Integration**:
- Generation 10 or Mythic pets can be minted as NFTs
- NFTs tradeable on marketplace, can be unminted back to in-game pets

## Game Formulas

```python
power_level = (strength + stamina + speed) * [1.0 + (generation * 0.1) + (level * 0.05)] * rarity_multiplier
effectiveness = (satiety/100 + mood/100) / 2
```

**Rarity Multipliers**: Common 1.0x, Rare 1.5x, Epic 2.0x, Legendary 2.5x, Mythic 3.0x

## Important Patterns

### Database Sessions
- Use async sessions from `db/session.py` with context managers
- Never commit in repository layer - route handlers manage transactions

### Pet State Management
- Check `pet.can_battle` before battles (requires health >= 50, mood >= 30, satiety >= 30, energy >= 20)
- Call `pet.recalculate_stats()` after upgrades or level changes
- Update timestamps: `last_fed`, `last_played`, `last_farmed_at`

### React useEffect (Prevents Infinite Loops)
```javascript
const [loading, setLoading] = useState(false)
useEffect(() => {
  if (!user || loading) return
  const abortController = new AbortController()
  const loadData = async () => {
    try {
      setLoading(true)
      const response = await api.getData(user.id)
      if (!abortController.signal.aborted) setData(response.data)
    } finally {
      if (!abortController.signal.aborted) setLoading(false)
    }
  }
  loadData()
  return () => abortController.abort()
}, [user?.id])  // Use user?.id, not user
```

## Development Workflow

**Adding New Features**:
1. Create database model in `db/models/`
2. Create schema in `schemas/`
3. Create repository in `db/repository/`
4. Create game engine logic in `game_engine/` (if needed)
5. Create API routes in `api/v1/route_*.py`
6. Import router in `api/base.py`
7. Create migration: `alembic revision --autogenerate -m "desc"`
8. Apply: `alembic upgrade head`

## Troubleshooting

**Port in use**: `lsof -i :8000 | grep LISTEN | awk '{print $2}' | xargs kill -9`

**Database issues**: `brew services start postgresql@14`, verify `DATABASE_URL`

**Migration conflicts**: `alembic current`, `alembic heads`, merge if needed

**TON Wallet not working**: Must use ngrok mode (HTTPS required)

**Infinite API loops**: Check useEffect for missing AbortController, use `user?.id` in deps

**Database reset**:
```bash
psql -c "DROP DATABASE gatto_game;" && psql -c "CREATE DATABASE gatto_game;"
cd backend && alembic upgrade head && python seed_db.py && python seed_cases.py
```

## Seeded Data

Elements: Fire, Water, Air, Earth, Ether (with advantage/disadvantage relationships)

Pet species by element:
- Fire: Phoenix (Legendary), Salamander (Rare), Ember Cat (Common)
- Water: Leviathan (Legendary), Kappa (Common)
- Earth: Golem (Epic), Tortoise (Common)
- Air: Griffin (Epic), Sylph (Rare), Sky Sparrow (Common)
- Ether: Celestial (Mythical)
