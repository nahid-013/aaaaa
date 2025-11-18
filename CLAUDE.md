# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

"Hunt" - A Telegram Mini App NFT-based pet collection and battling game built with FastAPI (backend) and React (frontend). Players collect, breed, battle, and farm with virtual pets that can be converted to NFTs on the TON blockchain. The game features elements (Water, Fire, Air, Earth, Ether), rarity tiers (Common to Mythic), and multiple game loops including PvE quests, PvP tournaments, breeding mechanics, and passive farming.

**Documentation**:
- `DOCKER.md` - **🐋 DOCKER SETUP** - Run entire project with one command
- `QUICK_START.md` - **START HERE** - Simple guide for localhost and ngrok modes
- `SETUP_TON_WALLET.md` - Detailed TON Wallet configuration and troubleshooting
- `CONFIGURATION_DONE.md` - Summary of configuration setup
- `README.md` - Project overview and quick start guide
- `DOCS_RU.md` - Original Russian game design document (archived)
- `structure.txt` - Project directory structure

## 🐋 Docker Setup (Recommended)

**Easiest way to run the project on any computer:**

```bash
# 1. Copy environment file
cp .env.docker .env

# 2. Edit .env and set your TELEGRAM_BOT_TOKEN

# 3. Start everything with one command
./docker-start.sh           # macOS/Linux
docker-start.bat            # Windows

# Or directly:
docker-compose up -d

# Open:
# - Frontend: http://localhost:3000
# - Backend:  http://localhost:8000
# - API Docs: http://localhost:8000/api/v1/docs
```

**What's included:**
- ✅ PostgreSQL database
- ✅ Redis cache
- ✅ Backend (FastAPI)
- ✅ Frontend (React + Vite)
- ✅ Automatic migrations
- ✅ Database seeding
- ✅ Hot reload for development

See `DOCKER.md` for detailed instructions.

## Development Commands (Without Docker)

### Backend (FastAPI + PostgreSQL)

```bash
# Start backend server
cd backend
python main.py
# Or alternatively: python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Database migrations
alembic upgrade head                    # Apply all migrations
alembic revision --autogenerate -m ""   # Create new migration
alembic downgrade -1                    # Rollback one migration
alembic current                         # Show current migration

# Seed database with test data
cd backend
python3 seed_db.py              # Seeds elements and pet species
python3 seed_cases.py           # Seeds cases/loot boxes

# Run tests
cd backend
pytest                                  # Run all tests
pytest tests/test_battles.py            # Run specific test file
pytest -v                               # Verbose output
pytest --cov=. --cov-report=html        # Run with coverage report
pytest -k "test_battle"                 # Run tests matching pattern
```

### Frontend (React + Vite)

```bash
# Install dependencies (first time only)
cd frontend
npm install

# Start frontend dev server
npm run dev                             # Starts on port 3000 (configured in vite.config.js)

# Build for production
npm run build

# Preview production build
npm run preview
```

### Database Setup

The project uses PostgreSQL. Ensure PostgreSQL is running:
```bash
brew services list                      # Check PostgreSQL status
brew services start postgresql@14       # Start PostgreSQL
```

### Python Environment

```bash
# Create virtual environment (first time only)
cd backend
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate                # On macOS/Linux
# venv\Scripts\activate                 # On Windows

# Install dependencies
pip install -r requirements.txt
```

### Two Development Modes

**Mode 1: Localhost (Default)**
- Use for regular development WITHOUT TON Wallet
- No ngrok required
- `.env` files pre-configured for localhost
- Just run: `python main.py` and `npm run dev`

**Mode 2: Ngrok (For TON Wallet)**
- Required for TON Wallet connection (HTTPS needed)
- Run TWO ngrok tunnels: `ngrok http 8000` and `ngrok http 3000`
- Update `.env` files: comment localhost URLs, uncomment ngrok URLs
- Insert your actual ngrok HTTPS URLs
- Restart both servers
- Open app via frontend ngrok URL

**Quick Configuration Check**:
```bash
./check_ton_config.sh  # Shows current mode and configuration
```

**Switching Modes**:
In both `backend/.env` and `frontend/.env`:
- Comment out one set of URLs (localhost or ngrok)
- Uncomment the other set
- Insert actual ngrok URLs if using ngrok mode
- Restart servers

See `QUICK_START.md` for detailed instructions.

## Architecture

### Backend Structure

**FastAPI Application** (`backend/main.py`):
- CORS configured for local development (ports 3000, 5173) and ngrok
- Telegram bot integration starts on app startup
- TON Connect manifest endpoint at `/tonconnect-manifest.json`
- API docs available at `/api/v1/docs`

**Three-Layer Architecture**:
1. **API Layer** (`api/v1/route_*.py`): FastAPI route handlers
2. **Repository Layer** (`db/repository/*.py`): Database operations
3. **Game Engine Layer** (`game_engine/*.py`): Business logic and game mechanics

**Core Game Engines** (`game_engine/`):
- `battle_engine.py` - PvP combat calculation (strength, speed, stamina)
- `breeding_engine.py` - Pet breeding logic (generation advancement, stat inheritance)
- `farming_engine.py` - Passive income mechanics
- `farming_logic.py` - Additional farming logic
- `case_opening_engine.py` - Case/loot box opening mechanics
- `economy_manager.py` - Currency system (coins, premium currency, TON)
- `energy_manager.py` - Energy regeneration and consumption
- `quest_manager.py` - Quest generation and completion
- `season_manager.py` - Seasonal events and leaderboards
- `referral_manager.py` - Referral system rewards

**Database Models** (`db/models/`):
- `user.py` - User model with telegram_id, coins, TON wallet, referral system
- `pet.py` - Pet model with attributes (strength, stamina, speed), generation, breeding, NFT status
- `pet_species.py` - Pet species definitions (cat, dog, etc.) with base stats
- `pet_skill.py` - Pet special abilities unlocked at generation 3+
- `element.py` - Element types (Water, Fire, Air, Earth, Ether) with advantages
- `battle.py` - Battle records and participant stats
- `breeding.py` - Breeding history tracking
- `case.py` - Loot boxes/cases with opening timers and rarity chances
- `collection.py` - Player's pet collections and milestones
- `nft.py` - NFT minting records and marketplace listings
- `item.py` - In-game items and inventory
- `quest.py` - Quest definitions and player progress
- `farming.py` - Passive farming sessions
- `tournament.py` - Tournament structure and leaderboards
- `achievement.py` - Achievement tracking system
- `reward.py` - Daily rewards and claim history
- `solo_run.py` - PvE challenge runs
- `transaction.py` - Economy transaction logs (coins, TON)

**Key Model Properties**:
- Pet.power_level: Calculated from stats + generation + rarity
- Pet.can_battle: Requires health >= 50, mood >= 30, satiety >= 30, energy >= 20
- User/Pet experience system: level^2 * multiplier formula

**Telegram Bot** (`telegram_bot.py`):
- Built with aiogram (async Telegram bot framework)
- Launches Mini App via inline keyboard button
- Runs concurrently with FastAPI using asyncio.create_task()

### Frontend Structure

**React + Vite Application**:
- `src/App.jsx` - Main routing and layout
- `src/pages/` - Page components (Home, Battle, Breeding, Shop, Profile, etc.)
- `src/components/` - Reusable UI components
- `src/store/` - Zustand state management
- `src/services/` - API client and service layer
- `src/utils/` - Helper functions

**Key Integrations**:
- `@twa-dev/sdk` - Telegram Web App SDK for Mini App features
- `@tonconnect/ui-react` - TON Connect for wallet integration
- `react-router-dom` - Client-side routing
- `axios` - HTTP client for API calls
- `zustand` - Lightweight state management
- `i18next` / `react-i18next` / `i18next-browser-languagedetector` - Internationalization (i18n) support with automatic language detection

### API Structure

All API endpoints are prefixed with `/api/v1/`:
- `/users` - User management, profile, stats, referral system
- `/pets` - Pet CRUD, feeding, playing, stats, leveling
- `/battles` - Battle creation, matchmaking, history
- `/breeding` - Pet breeding operations
- `/rewards` - Daily rewards, claim endpoints
- `/elements` - Element types and advantages
- `/nfts` - NFT minting, unminting, marketplace
- `/items` - Item inventory and usage
- `/quests` - Quest list and completion
- `/farming` - Start/collect farming sessions
- `/tournaments` - Tournament registration and results
- `/achievements` - Achievement tracking
- `/game` - General game mechanics (energy, economy)
- `/solo-runs` - PvE solo challenge runs
- `/admin` - Administrative endpoints (user management, game configuration)

## Configuration

**Backend Environment Variables** (`.env` in backend/):

Two mode configuration (comment/uncomment as needed):

**Localhost Mode (Default):**
```bash
PUBLIC_BASE_URL=http://localhost:8000
FRONTEND_BASE_URL=http://localhost:3000
TELEGRAM_MINI_APP_URL=http://localhost:3000
```

**Ngrok Mode (For TON Wallet):**
```bash
PUBLIC_BASE_URL=https://your-backend.ngrok-free.app
FRONTEND_BASE_URL=https://your-frontend.ngrok-free.app
TELEGRAM_MINI_APP_URL=https://your-frontend.ngrok-free.app
```

Other important variables:
- `DATABASE_URL` - PostgreSQL: `postgresql+asyncpg://user:password@localhost/gatto_game`
  - **Note**: Database name is `gatto_game` but project name is "Hunt" (legacy naming)
- `TELEGRAM_BOT_TOKEN` - From @BotFather
- `TON_API_KEY`, `TON_WALLET_ADDRESS` - TON blockchain integration
- `ENVIRONMENT` - `development` or `production`

**Frontend Environment Variables** (`.env` in frontend/):

**Localhost Mode (Default):**
```bash
VITE_API_BASE=http://localhost:8000/api/v1
VITE_MANIFEST_URL=http://localhost:8000/tonconnect-manifest.json
```

**Ngrok Mode (For TON Wallet):**
```bash
VITE_API_BASE=https://your-backend.ngrok-free.app/api/v1
VITE_MANIFEST_URL=https://your-backend.ngrok-free.app/tonconnect-manifest.json
```

**Configuration Files**:
Both `.env` files have inline comments explaining each mode. The backend shows startup warnings if localhost is used (TON Wallet requires HTTPS).

## Key Game Mechanics

**Pet Progression**:
- Pets start at level 1, generation 1
- Level up through experience (from battles, quests, farming)
- Two identical level 10 pets (same species, element, generation) can breed → both parents deleted, get 1 pet with generation +1
- Breeding cost: 500 coins × generation
- Higher generations indicate lineage, not necessarily better stats

**Rarity System**:
- Common (60%) → Rare (25%) → Epic (10%) → Legendary (4%) → Mythic (1%)
- Rarity multipliers affect base stats
- Higher rarity = better farming rewards and battle performance

**Element System**:
- Five elements: Water, Fire, Air, Earth, Ether
- Element advantages in battles: Fire > Earth > Air > Water > Fire (cycle)
  - Fire strong against Earth, weak against Water
  - Water strong against Fire, weak against Air
  - Earth strong against Air, weak against Fire
  - Air strong against Water, weak against Earth
- Element synergy bonuses when using same-element teams
- Ether is neutral/special element with no advantages/disadvantages

**Economy**:
- Coins (internal currency) - earned through all activities
- Premium Currency - purchased or rare rewards
- TON tokens - earned by top players, legendary/mythic pets, tournaments

**Energy System**:
- User and Pet both have energy pools
- Energy regenerates over time (managed by energy_manager.py)
- Required for battles, quests, farming
- Max energy increases with level

**NFT Integration**:
- Generation 10 or Mythic rarity pets can be minted as NFTs
- NFTs can be traded on marketplace
- "Unmint" feature converts NFT back to in-game pet
- NFT pets receive special bonuses (max_energy_boost, etc.)

## Important Patterns

**Database Sessions**:
- Use async sessions from `db/session.py`
- Always use context managers or dependency injection
- Never commit directly in repository layer - let route handlers manage transactions

**Game Engine Usage**:
- Import game engines in route handlers, not in repository layer
- Pass database session to engine functions
- Engines return calculation results, routes handle persistence

**Pet State Management**:
- Always check `pet.can_battle` before battles
- Update `last_fed`, `last_played`, `last_farmed_at` timestamps
- Call `pet.recalculate_stats()` after upgrades or level changes
- Use `pet.consume_energy()` before energy-consuming actions

**Error Handling**:
- Use FastAPI HTTPException for API errors
- Return descriptive error messages for game state violations
- Check preconditions (energy, cooldowns, ownership) before operations

**CORS Configuration**:
- CORS in `main.py` automatically includes localhost and configured frontend URLs
- Development mode allows all ngrok domains via regex: `r"https://.*\.ngrok-free\.app|https://.*\.ngrok\.io"`
- Backend shows startup warnings if using localhost (TON Wallet won't work)
- Manifest endpoint (`/tonconnect-manifest.json`) includes explicit CORS headers with `Access-Control-Allow-Origin: *`

**React useEffect Patterns** (IMPORTANT - prevents infinite loops):
When fetching data in useEffect:
- Always use AbortController to cancel requests on unmount
- Add loading state guard to prevent concurrent requests
- Use `user?.id` instead of `user` in dependencies to avoid re-renders
- Example pattern:
```javascript
const [loading, setLoading] = useState(false)

useEffect(() => {
  if (!user || loading) return

  const abortController = new AbortController()

  const loadData = async () => {
    try {
      setLoading(true)
      const response = await api.getData(user.id)
      if (!abortController.signal.aborted) {
        setData(response.data)
      }
    } finally {
      if (!abortController.signal.aborted) {
        setLoading(false)
      }
    }
  }

  loadData()
  return () => abortController.abort()
}, [user?.id])
```

## Development Workflow

1. **Adding New Features**:
   - Create database model in `db/models/`
   - Create schema in `schemas/`
   - Create repository in `db/repository/`
   - Create game engine logic in `game_engine/` (if needed)
   - Create API routes in `api/v1/route_*.py`
   - Import and include router in `api/base.py`
   - Create Alembic migration: `cd backend && alembic revision --autogenerate -m "description"`
   - Apply migration: `alembic upgrade head`

2. **Testing Changes**:
   - Start backend: `cd backend && python main.py`
   - Start frontend: `cd frontend && npm run dev`
   - Seed test data: `cd backend && python seed_db.py && python seed_cases.py`
   - Test via frontend UI at `http://localhost:3000`
   - Test API via Swagger docs at `http://localhost:8000/api/v1/docs`
   - Verify database state: `psql gatto_game`

3. **Database Changes**:
   - Modify model in `db/models/`
   - Generate migration: `cd backend && alembic revision --autogenerate -m "description"`
   - Review generated migration in `alembic/versions/`
   - Apply: `alembic upgrade head`
   - Rollback if needed: `alembic downgrade -1`
   - Check status: `alembic current` and `alembic heads`

## Troubleshooting

**Port Already in Use**:
```bash
# Kill process on port 8000
lsof -i :8000 | grep LISTEN | awk '{print $2}' | xargs kill -9

# Or kill all uvicorn processes
pkill -f uvicorn
```

**Server Health Check**:
```bash
# Check if backend is running
curl http://localhost:8000/health
# Should return: {"status": "healthy"}

# Check API root
curl http://localhost:8000/
# Returns version, docs URL, and frontend URL
```

**Database Connection Issues**:
- Ensure PostgreSQL is running: `brew services list`
- Check DATABASE_URL in .env
- Verify database exists: `psql -l`

**Migration Conflicts**:
- Check current migration: `alembic current`
- Check heads: `alembic heads`
- If multiple heads, merge: `alembic merge -m "merge heads" head1 head2`

**Telegram Bot Not Starting**:
- Verify TELEGRAM_BOT_TOKEN is valid in backend/.env
- Check TELEGRAM_MINI_APP_URL is accessible
- Bot starts asynchronously with FastAPI - check logs for errors
- Bot uses aiogram library for async Telegram API calls

**Frontend Build Errors**:
- Clear node_modules and reinstall: `rm -rf node_modules package-lock.json && npm install`
- Check Node.js version compatibility (requires Node 16+)
- Verify all environment variables in frontend/.env

**CORS Issues**:
- Ensure frontend origin is listed in main.py CORS middleware
- For ngrok, add your ngrok URL to allowed origins in main.py
- Clear browser cache and cookies

**TON Wallet Connection Issues**:
TON Connect requires HTTPS - localhost will NOT work. If getting "Manifest Error":
1. Verify you're using ngrok mode (check with `./check_ton_config.sh`)
2. Ensure both ngrok tunnels are running
3. Verify `.env` files have HTTPS URLs (not localhost)
4. Check manifest is accessible: `curl https://your-backend.ngrok-free.app/tonconnect-manifest.json`
5. Restart servers after changing `.env` files
6. Open app via ngrok frontend URL (not localhost)

**Infinite API Request Loops**:
If you see `ERR_INSUFFICIENT_RESOURCES` or thousands of API calls:
- Check useEffect hooks for missing AbortController
- Ensure loading guards prevent concurrent requests
- Use `user?.id` not `user` in dependency arrays
- See "React useEffect Patterns" in Important Patterns section

**Database Reset** (careful - deletes all data):
```bash
# Drop and recreate database
psql -c "DROP DATABASE gatto_game;"
psql -c "CREATE DATABASE gatto_game;"

# Run all migrations from scratch
cd backend
alembic upgrade head

# Seed with test data
python seed_db.py
python seed_cases.py
```

## Important Notes

**Seeded Data** (`seed_db.py`):
- Creates 5 elements with proper advantage/disadvantage relationships
- Seeds 11 pet species across all rarities (Common to Mythical)
- Element cycle: Fire > Earth > Air > Water > Fire
- Pet species by element:
  - Fire: Phoenix (Legendary), Salamander (Rare), Ember Cat (Common)
  - Water: Leviathan (Legendary), Kappa (Common)
  - Earth: Golem (Epic), Tortoise (Common)
  - Air: Griffin (Epic), Sylph (Rare), Sky Sparrow (Common)
  - Ether: Celestial (Mythical)

**Project Name Legacy**:
- Project is named "Hunt" in code (`core/config.py`)
- Database is named "gatto_game" (legacy from original design)
- README and some docs still reference "Gatto Game"
- Consider unifying naming in future refactor
