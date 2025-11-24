import React, { useState, useEffect, useRef } from 'react';
import { 
  Home, ShoppingBag, Swords, Backpack, Settings, Wind, Mountain, Zap, Clock,
  Utensils, Shield, ChevronRight, Globe, Send, Gift, Trophy,
  Plus, Sparkles, Gamepad2, Dumbbell, Heart, Box, Languages, Lock, ArrowLeft,
  Flame, Wallet, Circle, MessageCircle, X, Loader2, Layers,
  Play, Activity, Check, AlertCircle, LogOut, ArrowUpCircle, RotateCcw, RefreshCw, FileText, 
  CircleDollarSign, BrainCircuit, Hexagon, Volume2, VolumeX, ChevronUp, Info, PenTool, Droplets
} from 'lucide-react';

// ==========================================
// 1. CONFIGURATION & CONSTANTS
// ==========================================

const apiKey = ""; 

const callGemini = async (prompt) => {
  try {
    const response = await fetch(
      `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key=${apiKey}`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }] })
      }
    );
    const data = await response.json();
    return data.candidates?.[0]?.content?.parts?.[0]?.text || "A mysterious creature from the void.";
  } catch (error) {
    console.error("Gemini API Error:", error);
    return "History lost to time...";
  }
};

const TRANSLATIONS = {
  RU: {
    // UI Elements
    nav_home: "Главная",
    nav_shop: "Магазин",
    nav_inventory: "Инвентарь",
    nav_battle: "Битва",
    nav_settings: "Настр.",
    
    // Elements & Rarities
    elem_Earth: "Земля",
    elem_Air: "Воздух",
    elem_Water: "Вода",
    rarity_Common: "ОБЫЧНЫЙ",
    rarity_Rare: "РЕДКИЙ",
    rarity_Epic: "ЭПИЧЕСКИЙ",
    rarity_Legendary: "ЛЕГЕНДАРНЫЙ",
    rarity_Mythical: "МИФИЧЕСКИЙ",

    // Common
    lvl: "УР",
    gen: "ПОК",
    buy: "КУПИТЬ",
    sold: "ПРОДАНО",
    locked: "ЗАКРЫТО",
    unavailable: "НЕДОСТУПНО",
    cancel: "ОТМЕНА",
    back: "НАЗАД",
    reward: "Награда",
    score: "Счет",
    confirm: "ПОДТВЕРДИТЬ",
    quantity: "Кол-во",
    
    // Naming
    name_your_pet: "Назови питомца",
    default_name: "Порода",
    enter_name: "Введите имя...",
    
    // Home
    active_squad: "АКТИВНЫЙ ОТРЯД",
    buy_slot: "КУПИТЬ СЛОТ",
    slot_empty: "ПУСТО",
    slot_req: "Слот",
    arena_wait: "Арена ждет!",
    arena_wait_desc: "Побеждай в битвах, чтобы открыть новые слоты.",
    
    // Shop
    shop_title: "Магазин",
    tab_cases: "Кейсы",
    tab_boosts: "Бусты",
    tab_currency: "Валюта",
    case_prefix: "Кейс",
    coins: "Монет",
    case_contains: "Содержимое кейса",
    possible_drops: "Возможный дроп:",
    
    // Battle
    arena_title: "Арена",
    arena_subtitle: "Сражайся за славу и награды",
    mode_adventure: "Приключение",
    mode_adventure_desc: "Исследуй мир, побеждай монстров и получай опыт.",
    mode_pvp: "PvP Битва",
    mode_pvp_desc: "Сразись с реальными игроками за рейтинг.",
    btn_play: "ИГРАТЬ",
    btn_duel: "ДУЭЛЬ",
    btn_select: "ВЫБРАТЬ",
    btn_select_pvp: "ВЫБРАТЬ ДЛЯ PVP",
    choose_fighter: "Выбери бойца",
    choose_pet_boost: "Кому дать опыт?", 
    
    // Inventory
    inv_title: "Инвентарь",
    tab_pets: "Питомцы",
    empty_pets: "Нет питомцев в запасе",
    btn_equip: "ДОБАВИТЬ В ОТРЯД",
    btn_unequip: "Убрать в инвентарь",
    btn_use: "ИСПОЛЬЗОВАТЬ",
    btn_open: "ОТКРЫТЬ",
    
    // Pet Detail
    gift_ready: "ЗАБРАТЬ ПОДАРОК",
    gift_wait: "Подарок через",
    stats: "Характеристики",
    feed: "Кормить",
    train: "Тренировка",
    chat: "Чат",
    history: "История",
    create_lore: "Создать легенду",
    writing: "Пишем...",
    lore_default: "История этого существа покрыта тайной... Нажмите кнопку, чтобы раскрыть её.",
    
    // Settings
    settings_title: "Настройки",
    sound: "Звуковые эффекты",
    sound_desc: "Музыка и звуки интерфейса",
    lang_title: "Язык интерфейса",
    lang_desc: "Текущий: Русский",
    tg_title: "Telegram Канал",
    tg_desc: "Новости и обновления",
    
    // Game / PvP
    game_sprint: "СПРИНТ",
    game_run: "БЕЖАТЬ!",
    game_again: "Еще раз",
    game_take: "ЗАБРАТЬ",
    game_finish: "ФИНИШ!",
    pvp_title: "PvP АРЕНА",
    victory: "ПОБЕДА!",
    defeat: "ПОРАЖЕНИЕ",
    attack: "АТАКА",
    defense: "ЗАЩИТА",
    
    // Starter
    starter_title: "ВЫБЕРИ СВОЙ ПУТЬ",
    starter_desc: "Твой первый спутник определит твою судьбу.",
    
    // Modals
    new_slot_title: "Новый Слот",
    new_slot_desc: "Выберите стихию для резонанса",
    daily_title: "Ежедневные Задания",
    btn_claim: "ЗАБРАТЬ",
    btn_process: "В ПРОЦЕССЕ",
    claimed: "ЗАБРАНО",
    progress: "Прогресс",
    master_reward: "Суперприз: Выполнить все",
    
    // Notifications
    msg_feed: "Ням-ням! Настроение улучшилось.",
    msg_train: "Тренировка завершена!",
    msg_slot_buy: "Слот куплен!",
    msg_no_money: "Недостаточно монет",
    msg_equipped: "добавлен в отряд!",
    msg_unequipped: "убран в инвентарь.",
    msg_no_space: "Нет свободного слота этой стихии!",
    msg_purchased: "Куплен",
    msg_all_quests_completed: "Все задания выполнены! +1 TON",
    msg_case_opened: "Кейс открыт! Новый друг:",
    msg_gift_claimed: "Подарок получен:",
    msg_gift_coins: "Монет",
    msg_gift_ton: "TON",
    msg_gift_case: "Кейс",
  },
  EN: {
    // UI Elements
    nav_home: "Home",
    nav_shop: "Shop",
    nav_inventory: "Inventory",
    nav_battle: "Battle",
    nav_settings: "Settings",
    
    // Elements & Rarities
    elem_Earth: "Earth",
    elem_Air: "Air",
    elem_Water: "Water",
    rarity_Common: "COMMON",
    rarity_Rare: "RARE",
    rarity_Epic: "EPIC",
    rarity_Legendary: "LEGENDARY",
    rarity_Mythical: "MYTHICAL",

    // Common
    lvl: "LVL",
    gen: "GEN",
    buy: "BUY",
    sold: "SOLD",
    locked: "LOCKED",
    unavailable: "UNAVAILABLE",
    cancel: "CANCEL",
    back: "BACK",
    reward: "Reward",
    score: "Score",
    confirm: "CONFIRM",
    quantity: "Qty",
    
    // Naming
    name_your_pet: "Name Your Pet",
    default_name: "Breed",
    enter_name: "Enter name...",
    
    // Home
    active_squad: "ACTIVE SQUAD",
    buy_slot: "BUY SLOT",
    slot_empty: "EMPTY",
    slot_req: "Slot",
    arena_wait: "Arena Awaits!",
    arena_wait_desc: "Win battles to unlock new slots.",
    
    // Shop
    shop_title: "Shop",
    tab_cases: "Cases",
    tab_boosts: "Boosts",
    tab_currency: "Currency",
    case_prefix: "Case",
    coins: "Coins",
    case_contains: "Case Contents",
    possible_drops: "Possible Drops:",
    
    // Battle
    arena_title: "Arena",
    arena_subtitle: "Fight for glory and rewards",
    mode_adventure: "Adventure",
    mode_adventure_desc: "Explore the world, defeat monsters, gain XP.",
    mode_pvp: "PvP Battle",
    mode_pvp_desc: "Fight real players for ranking.",
    btn_play: "PLAY",
    btn_duel: "DUEL",
    btn_select: "SELECT PET",
    btn_select_pvp: "SELECT FOR PVP",
    choose_fighter: "Choose Fighter",
    choose_pet_boost: "Select Pet to Boost",
    
    // Inventory
    inv_title: "Inventory",
    tab_pets: "Pets",
    empty_pets: "No pets in reserve",
    btn_equip: "ADD TO SQUAD",
    btn_unequip: "Move to Inventory",
    btn_use: "USE",
    btn_open: "OPEN",
    
    // Pet Detail
    gift_ready: "CLAIM GIFT",
    gift_wait: "Gift in",
    stats: "Stats",
    feed: "Feed",
    train: "Train",
    chat: "Chat",
    history: "Lore",
    create_lore: "Create Lore",
    writing: "Writing...",
    lore_default: "This creature's history is a mystery... Click button to reveal it.",
    
    // Settings
    settings_title: "Settings",
    sound: "Sound Effects",
    sound_desc: "Music and interface sounds",
    lang_title: "Language",
    lang_desc: "Current: English",
    tg_title: "Telegram Channel",
    tg_desc: "News and updates",
    
    // Game / PvP
    game_sprint: "SPRINT",
    game_run: "RUN!",
    game_again: "Play Again",
    game_take: "CLAIM",
    game_finish: "FINISH!",
    pvp_title: "PvP ARENA",
    victory: "VICTORY!",
    defeat: "DEFEAT",
    attack: "ATTACK",
    defense: "DEFEND",
    
    // Starter
    starter_title: "CHOOSE YOUR PATH",
    starter_desc: "Your first companion defines your destiny.",
    
    // Modals
    new_slot_title: "New Slot",
    new_slot_desc: "Choose element resonance",
    daily_title: "Daily Quests",
    btn_claim: "CLAIM",
    btn_process: "IN PROGRESS",
    claimed: "CLAIMED",
    progress: "Progress",
    master_reward: "Grand Prize: Complete All",
    
    // Notifications
    msg_feed: "Yummy! Mood improved.",
    msg_train: "Training complete!",
    msg_slot_buy: "Slot purchased!",
    msg_no_money: "Not enough coins",
    msg_equipped: "added to squad!",
    msg_unequipped: "moved to inventory.",
    msg_no_space: "No free slot for this element!",
    msg_purchased: "Purchased",
    msg_all_quests_completed: "All quests completed! +1 TON",
    msg_case_opened: "Case opened! New friend:",
    msg_gift_claimed: "Gift Claimed:",
    msg_gift_coins: "Coins",
    msg_gift_ton: "TON",
    msg_gift_case: "Case",
  }
};

// --- NEW: PET DATABASE FOR DROPS ---
const PET_TEMPLATES = {
  Earth: {
    Common: [
      { name: 'Обезьяна', image: '🐒', stats: { str: 10, hp: 100, sta: 80, spd: 8 } },
      { name: 'Капибара', image: '🥔', stats: { str: 8, hp: 120, sta: 90, spd: 5 } },
      { name: 'Крот', image: '🐀', stats: { str: 12, hp: 90, sta: 70, spd: 6 } },
      { name: 'Заяц', image: '🐇', stats: { str: 6, hp: 80, sta: 100, spd: 12 } }
    ],
    Rare: [
      { name: 'Лошадь', image: '🐎', stats: { str: 15, hp: 130, sta: 110, spd: 14 } },
      { name: 'Кенгуру', image: '🦘', stats: { str: 18, hp: 110, sta: 100, spd: 12 } },
      { name: 'Буйвол', image: '🐃', stats: { str: 25, hp: 150, sta: 80, spd: 6 } },
      { name: 'Пингвин', image: '🐧', stats: { str: 10, hp: 100, sta: 120, spd: 5 } }
    ],
    Epic: [
      { name: 'Аллигатор', image: '🐊', stats: { str: 30, hp: 160, sta: 90, spd: 7 } },
      { name: 'Оборотень', image: '🐺', stats: { str: 35, hp: 140, sta: 120, spd: 15 } },
      { name: 'Горилла', image: '🦍', stats: { str: 40, hp: 180, sta: 100, spd: 8 } }
    ],
    Legendary: [
      { name: 'Лев', image: '🦁', stats: { str: 50, hp: 200, sta: 130, spd: 12 } },
      { name: 'Белый медведь', image: '🐻‍❄️', stats: { str: 55, hp: 250, sta: 140, spd: 9 } }
    ],
    Mythical: [
      { name: 'Мамонт', image: '🦣', stats: { str: 70, hp: 300, sta: 150, spd: 6 } }
    ]
  },
  Air: {
    Common: [
      { name: 'Голубь', image: '🕊️', stats: { str: 5, hp: 60, sta: 70, spd: 10 } },
      { name: 'Чайка', image: '🐦', stats: { str: 7, hp: 70, sta: 80, spd: 11 } },
      { name: 'Ворона', image: '🐦‍⬛', stats: { str: 8, hp: 75, sta: 85, spd: 9 } },
      { name: 'Синица', image: '🐤', stats: { str: 4, hp: 50, sta: 60, spd: 13 } }
    ],
    Rare: [
      { name: 'Сахарный поссум', image: '🐿️', stats: { str: 10, hp: 80, sta: 90, spd: 14 } },
      { name: 'Летучая мышь', image: '🦇', stats: { str: 12, hp: 85, sta: 80, spd: 15 } },
      { name: 'Утка дикая', image: '🦆', stats: { str: 11, hp: 90, sta: 100, spd: 10 } },
      { name: 'Сова', image: '🦉', stats: { str: 14, hp: 85, sta: 95, spd: 12 } }
    ],
    Epic: [
      { name: 'Фламинго', image: '🦩', stats: { str: 20, hp: 110, sta: 110, spd: 10 } },
      { name: 'Сокол', image: '🦅', stats: { str: 25, hp: 100, sta: 120, spd: 18 } },
      { name: 'Павлин', image: '🦚', stats: { str: 22, hp: 120, sta: 100, spd: 8 } }
    ],
    Legendary: [
      { name: 'Птеродактиль', image: '🦖', stats: { str: 40, hp: 150, sta: 140, spd: 16 } },
      { name: 'Орел', image: '🦅', stats: { str: 45, hp: 160, sta: 150, spd: 17 } }
    ],
    Mythical: [
      { name: 'Грифон', image: '🦁', stats: { str: 60, hp: 220, sta: 180, spd: 15 } }
    ]
  },
  Water: { 
     Common: [{ name: 'Рыба', image: '🐟', stats: { str: 10, hp: 80, sta: 80, spd: 10 } }],
     Rare: [{ name: 'Лягушка', image: '🐸', stats: { str: 20, hp: 100, sta: 100, spd: 10 } }],
     Epic: [{ name: 'Черепаха', image: '🐢', stats: { str: 30, hp: 150, sta: 150, spd: 15 } }],
     Legendary: [{ name: 'Акула', image: '🦈', stats: { str: 50, hp: 250, sta: 200, spd: 12 } }],
     Mythical: [{ name: 'Кракен', image: '🦑', stats: { str: 80, hp: 300, sta: 250, spd: 10 } }]
  }
};

const ELEMENTS = {
  Earth: { 
    id: 'Earth', icon: <Mountain className="w-full h-full p-0.5" />, 
    color: 'text-emerald-300', bg: 'from-emerald-800/80 to-emerald-950', 
    buttonBg: 'bg-emerald-600/50', border: 'border-emerald-400/30', 
    glow: 'shadow-emerald-500/50', badgeBg: 'bg-emerald-600',
    colors: { base: '#1c1917', highlight: '#44403c', accent: '#10b981', glow: 'rgba(16, 185, 129, 0.6)', rim: '#064e3b' },
    texture: 'url(#pattern-stone)',
    projectile: { speed: 4, radius: 12, mass: 5, cooldown: 1200, color: '#10b981' }
  },
  Air: { 
    id: 'Air', icon: <Wind className="w-full h-full p-0.5" />, 
    color: 'text-cyan-300', bg: 'from-cyan-800/80 to-cyan-950', 
    buttonBg: 'bg-cyan-600/50', border: 'border-cyan-400/30', 
    glow: 'shadow-cyan-500/50', badgeBg: 'bg-cyan-600',
    colors: { base: '#0f172a', highlight: '#334155', accent: '#38bdf8', glow: 'rgba(56, 189, 248, 0.6)', rim: '#0369a1' },
    texture: 'url(#pattern-air)',
    projectile: { speed: 9, radius: 8, mass: 1, cooldown: 400, color: '#38bdf8' }
  },
  Water: { 
    id: 'Water', icon: <Droplets className="w-full h-full p-0.5" />, 
    color: 'text-blue-300', bg: 'from-blue-800/80 to-blue-950', 
    buttonBg: 'bg-blue-600/50', border: 'border-blue-400/30', 
    glow: 'shadow-blue-500/50', badgeBg: 'bg-blue-600',
    colors: { base: '#172554', highlight: '#1e40af', accent: '#60a5fa', glow: 'rgba(96, 165, 250, 0.6)', rim: '#1e3a8a' },
    texture: 'url(#pattern-water)',
    projectile: { speed: 6, radius: 12, mass: 2, cooldown: 800, color: '#3b82f6' },
    locked: true 
  }
};

const RARITY_CARD_STYLES = {
  Common: 'border-slate-500/30 bg-slate-800/40 backdrop-blur-sm',
  Rare: 'border-cyan-400/50 bg-cyan-900/30 shadow-[0_0_15px_-5px_rgba(34,211,238,0.4)] backdrop-blur-sm',
  Epic: 'border-fuchsia-500/50 bg-fuchsia-900/30 shadow-[0_0_20px_-5px_rgba(232,121,249,0.5)] backdrop-blur-sm',
  Legendary: 'border-amber-400/60 bg-amber-900/30 shadow-[0_0_25px_-5px_rgba(251,191,36,0.6)] backdrop-blur-sm',
  Mythical: 'border-rose-500/70 bg-rose-900/30 shadow-[0_0_30px_-5px_rgba(244,63,94,0.7)] animate-pulse-slow backdrop-blur-sm'
};

const RARITY_TEXT_COLORS = {
  Common: 'text-slate-200',
  Rare: 'text-cyan-200',
  Epic: 'text-fuchsia-200',
  Legendary: 'text-amber-200',
  Mythical: 'text-rose-200'
};

const INITIAL_USER_DATA = {
  balance: 1000, gems: 0.000, ton: 0.000, level: 1, exp: 0, maxExp: 100, wallet: "UQ...8F2a",
  slots: [] 
};

const INITIAL_PETS = [];

const STARTER_PETS = [
  { id: 'starter-earth', name: "Заяц", element: "Earth", rarity: "Common", level: 1, gen: 1, stats: { str: 6, hp: 80, sta: 100, spd: 12 }, exp: 0, maxExp: 100, hunger: 100, mood: 100, image: "🐇", isActive: true, giftReady: false, nextGiftTime: Date.now() + 1800000, lore: "Шустрый обитатель полей." },
  { id: 'starter-air', name: "Чайка", element: "Air", rarity: "Common", level: 1, gen: 1, stats: { str: 7, hp: 70, sta: 80, spd: 11 }, exp: 0, maxExp: 100, hunger: 100, mood: 100, image: "🐦", isActive: true, giftReady: false, nextGiftTime: Date.now() + 1800000, lore: "Властелин морских ветров." }
];

const INVENTORY_DATA = [];

// ==========================================
// 2. BASE UI COMPONENTS
// ==========================================

const NavIcon = ({ active, onClick, icon, disabled, center }) => (
  <button 
    onClick={onClick} 
    disabled={disabled}
    className={`${center ? 'w-20 h-20 rounded-full -mt-10 border-[6px] border-[#0f0c29] shadow-[0_0_30px_rgba(168,85,247,0.6)] bg-[#a855f7]' : 'w-12 h-12 rounded-2xl text-slate-400'} flex items-center justify-center transition-all duration-300 
      ${disabled ? 'opacity-50 cursor-not-allowed' : active && !center ? 'text-white scale-110' : 'hover:text-white'}`}
  >
    {React.cloneElement(icon, { size: center ? 32 : 24, strokeWidth: active ? 2.5 : 2, color: center ? 'white' : 'currentColor' })}
  </button>
);

const PillResource = ({ icon, value, button, onClick, isBlue }) => (
  <div className={`relative flex items-center h-10 pl-1 pr-1 rounded-full border border-white/10 ${isBlue ? 'bg-gradient-to-r from-blue-900/80 to-cyan-900/80' : 'bg-gradient-to-r from-[#2e1065]/80 to-purple-900/80'} backdrop-blur-md shadow-lg`}>
    <div className={`w-8 h-8 rounded-full flex items-center justify-center mr-3 shadow-sm shrink-0 ${isBlue ? 'bg-cyan-500' : 'bg-amber-500'}`}>
        {icon}
    </div>
    <span className="text-white font-black text-sm tracking-wide mr-12 min-w-[30px]">{value}</span>
    <button onClick={onClick} className={`absolute right-1 w-8 h-8 rounded-full flex items-center justify-center shadow-lg transition-transform active:scale-95 ${isBlue ? 'bg-[#4f46e5] text-white' : 'bg-[#8b5cf6] text-white'}`}>
        {button}
    </button>
  </div>
);

const CircularStatus = ({ value, icon: Icon, colorClass, iconColor }) => (
  <div className="flex flex-col items-center gap-1 animate-scale-in group">
       <div className="relative w-12 h-12 rounded-full flex items-center justify-center bg-[#1e1b4b]/80 backdrop-blur-sm shadow-lg hover:bg-[#312e81]/80 transition-colors border border-white/10">
          <Icon size={18} className={`z-10 ${iconColor} drop-shadow-[0_0_8px_rgba(0,0,0,0.8)] transition-transform group-hover:scale-110`} fill="currentColor" />
          <svg className="absolute inset-0 w-full h-full transform -rotate-90 pointer-events-none" viewBox={`0 0 48 48`}>
            <circle cx="24" cy="24" r="21" stroke="#312e81" strokeWidth="3" fill="transparent" />
            <circle cx="24" cy="24" r="21" stroke="currentColor" strokeWidth="3" fill="transparent" className={`${colorClass} drop-shadow-md`} strokeDasharray={131.95} strokeDashoffset={131.95 - (value / 100) * 131.95} strokeLinecap="round" />
          </svg>
          {value < 50 && (<div className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 rounded-full border-2 border-[#1e1b4b] flex items-center justify-center animate-bounce z-20"><span className="text-white text-[10px] font-bold">!</span></div>)}
       </div>
    </div>
);

// --- 3. COMPLEX UI BLOCKS ---

const PetStatsGrid = ({ stats }) => (
  <div className="grid grid-cols-4 gap-2 w-full mb-6">
    <div className="bg-[#2e1065]/30 backdrop-blur-sm border border-white/10 rounded-xl p-2 flex flex-col items-center justify-center shadow-md hover:bg-[#2e1065]/50 transition-colors"><Heart className="w-4 h-4 text-rose-400 mb-1" fill="currentColor" /><span className="text-xs font-bold text-white">{stats.hp}</span></div>
    <div className="bg-[#2e1065]/30 backdrop-blur-sm border border-white/10 rounded-xl p-2 flex flex-col items-center justify-center shadow-md hover:bg-[#2e1065]/50 transition-colors"><Zap className="w-4 h-4 text-amber-400 mb-1" fill="currentColor" /><span className="text-xs font-bold text-white">{stats.sta}</span></div>
    <div className="bg-[#2e1065]/30 backdrop-blur-sm border border-white/10 rounded-xl p-2 flex flex-col items-center justify-center shadow-md hover:bg-[#2e1065]/50 transition-colors"><Swords className="w-4 h-4 text-orange-400 mb-1" /><span className="text-xs font-bold text-white">{stats.str}</span></div>
    <div className="bg-[#2e1065]/30 backdrop-blur-sm border border-white/10 rounded-xl p-2 flex flex-col items-center justify-center shadow-md hover:bg-[#2e1065]/50 transition-colors"><Wind className="w-4 h-4 text-cyan-400 mb-1" /><span className="text-xs font-bold text-white">{stats.spd}</span></div>
  </div>
);

const PetHeaderHUD = ({ level, gen, hunger, mood, lang }) => (
  <div className="absolute top-[-30px] left-0 right-0 flex justify-center z-30 pointer-events-none">
     <div className="relative flex items-center justify-center gap-3">
        <div className="pointer-events-auto transition-transform hover:scale-110 mt-6"><CircularStatus value={mood} icon={Heart} colorClass="text-fuchsia-500" iconColor="text-fuchsia-400" /></div>
        <div className="z-30 flex flex-col items-center relative">
           <div className="w-24 h-24 bg-[#170f28] flex items-center justify-center drop-shadow-2xl rounded-full border-2 border-purple-500/30 shadow-[0_0_20px_rgba(168,85,247,0.3)]" style={{ clipPath: 'polygon(50% 0%, 95% 25%, 95% 75%, 50% 100%, 5% 75%, 5% 25%)' }}><span className="text-4xl font-black text-white leading-none drop-shadow-md mt-[-2px]">{level}</span><span className="text-[10px] font-bold text-amber-100 uppercase tracking-wider opacity-90 mt-1">{TRANSLATIONS[lang].lvl}</span></div>
           <div className="absolute -bottom-3 bg-[#1e1b4b] rounded-full px-3 py-0.5 border border-purple-500/30 flex items-center gap-1.5 shadow-lg z-40"><Activity size={10} className="text-cyan-400" /><span className="text-[10px] font-bold text-white uppercase tracking-wider">{TRANSLATIONS[lang].gen} {gen || 1}</span></div>
        </div>
        <div className="pointer-events-auto transition-transform hover:scale-110 mt-6"><CircularStatus value={hunger} icon={Utensils} colorClass="text-emerald-500" iconColor="text-emerald-400" /></div>
     </div>
  </div>
);

// --- 4. CARDS & CHEST RENDERER ---

const FantasyChest = ({ element, rarity }) => {
  const { colors } = element;
  const isLegendary = rarity === 'Legendary' || rarity === 'Mythical';
  const uid = `${element.id}-${rarity}`; 

  return (
    <div className="relative w-24 h-24 flex items-center justify-center pointer-events-none">
      <svg viewBox="0 0 300 300" className="w-full h-full overflow-visible">
        <defs>
          <linearGradient id={`grad-metal-${uid}`} x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stopColor={colors.highlight} /><stop offset="100%" stopColor={colors.base} /></linearGradient>
          <linearGradient id={`grad-glow-${uid}`} x1="0%" y1="0%" x2="0%" y2="100%"><stop offset="0%" stopColor={colors.accent} stopOpacity="0.8" /><stop offset="100%" stopColor={colors.base} stopOpacity="0.1" /></linearGradient>
          <linearGradient id={`grad-gold-${uid}`} x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stopColor="#fcd34d" /><stop offset="50%" stopColor="#b45309" /><stop offset="100%" stopColor="#78350f" /></linearGradient>
          <pattern id="pattern-stone" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M0,10 L10,0 M2,12 L12,2" stroke="#000" strokeOpacity="0.2" strokeWidth="1"/></pattern>
          <pattern id="pattern-air" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="10" cy="10" r="1" fill="#fff" fillOpacity="0.1"/></pattern>
          <pattern id="pattern-water" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M0,0 Q5,5 10,0 T20,0" stroke="#000" strokeOpacity="0.1" strokeWidth="1" fill="none" /></pattern>
          <filter id={`glow-${uid}`}><feGaussianBlur stdDeviation="4" result="coloredBlur" /><feMerge><feMergeNode in="coloredBlur" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
        </defs>
        <ellipse cx="150" cy="260" rx="80" ry="10" fill="black" opacity="0.5" filter={`url(#glow-${uid})`} />
          
        {/* Main Body */}
        <path d="M70,140 L50,220 L250,220 L230,140 Z" fill={`url(#grad-metal-${uid})`} stroke={isLegendary ? `url(#grad-gold-${uid})` : '#334155'} strokeWidth="2" />
        <path d="M60,210 L75,150 L85,210 Z" fill={colors.accent} opacity="0.3" className="animate-pulse" />
        <path d="M240,210 L225,150 L215,210 Z" fill={colors.accent} opacity="0.3" className="animate-pulse" />
        
        {/* Lid */}
        <g>
           <path d="M70,140 L80,80 L220,80 L230,140 Z" fill={`url(#grad-metal-${uid})`} stroke={isLegendary ? `url(#grad-gold-${uid})` : '#475569'} strokeWidth="2" />
           <path d="M95,90 L205,90 L210,130 L90,130 Z" fill={colors.accent} fillOpacity={isLegendary ? "0.4" : "0.2"} stroke={colors.accent} strokeWidth={isLegendary ? 2 : 0} filter={`url(#glow-${uid})`} />
           <path d="M70,140 L80,80 L95,80 L85,140 Z" fill={colors.rim} />
           <path d="M230,140 L220,80 L205,80 L215,140 Z" fill={colors.rim} />
           
           {/* Lock */}
           <g transform="translate(150, 140)">
             <path d="M-25,-15 L25,-15 L30,15 L0,25 L-30,15 Z" fill="#1e293b" stroke={isLegendary ? `url(#grad-gold-${uid})` : '#94a3b8'} strokeWidth="3" />
             <circle cx="0" cy="0" r="8" fill={colors.accent} filter={`url(#glow-${uid})`} className="animate-pulse" />
           </g>
        </g>
      </svg>
    </div>
  );
};

const ShelfCard = ({ title, subtitle, element, rarity, icon, price, actionLabel, onAction, isLocked, onClick }) => {
  const elStyle = element ? ELEMENTS[element] : null;
  const rarityTextColor = RARITY_TEXT_COLORS[rarity] || 'text-slate-200';
  const isCase = title && (title.includes('Case') || title.includes('Кейс'));
  
  let currencyIcon;
  let displayPrice;
  let currencyType;

  if (typeof price === 'string' && price.includes('TON')) {
      currencyIcon = <Wallet size={12} className="text-cyan-400" />;
      displayPrice = price.replace(' TON', '');
      currencyType = 'TON';
  } else if (typeof price === 'number') {
      currencyIcon = <CircleDollarSign size={12} className="text-amber-400" />;
      displayPrice = price;
      currencyType = 'Coins';
  } else {
      currencyIcon = <Layers size={12} className="text-yellow-200 fill-yellow-200" />;
      displayPrice = price || actionLabel; 
      currencyType = 'Other';
  }
  
  const isPurchase = currencyType === 'TON' || currencyType === 'Coins';
  
  let buttonContent;
  if (isPurchase) {
      buttonContent = (
          <div className="flex items-center gap-1">
              {currencyIcon}
              <span>{displayPrice}</span>
          </div>
      );
  } else {
      buttonContent = actionLabel || displayPrice;
  }

  return (
    <div className={`relative w-full h-auto rounded-2xl p-3 flex flex-col items-center justify-between overflow-hidden shadow-xl bg-gradient-to-br from-slate-900 to-black border border-white/10 group transition-all duration-300 transform hover:scale-105 hover:shadow-2xl ${isLocked ? 'opacity-50 grayscale' : ''}`} onClick={!isLocked ? onClick : undefined}>
      <div className={`absolute inset-0 rounded-full blur-3xl opacity-10 group-hover:opacity-20 transition-opacity`} style={{ background: elStyle ? elStyle.colors.accent : '#64748b' }} />
      <div className="mt-2 flex-grow flex items-center justify-center relative z-10 h-24 w-full">
        {isCase && element && rarity ? (<FantasyChest element={elStyle} rarity={rarity} />) : (<div className="text-5xl filter drop-shadow-lg transform group-hover:scale-110 transition-transform duration-300">{icon}</div>)}
        {isLocked && subtitle === 'SOLD' && (<div className="absolute inset-0 flex items-center justify-center z-30"><div className="bg-red-600 text-white font-black text-lg px-2 py-0.5 border-4 border-white/20 transform -rotate-12 shadow-xl">SOLD</div></div>)}
        {isCase && !isLocked && (
           <div className="absolute top-0 right-0 opacity-0 group-hover:opacity-100 transition-opacity">
              <Info size={14} className="text-white/50" />
           </div>
        )}
      </div>
      <div className="text-center mb-2 z-10 w-full">
        <h3 className={`text-[10px] font-bold leading-tight uppercase truncate w-full ${rarityTextColor}`}>{title}</h3>
        <p className="text-[9px] text-slate-500 font-mono uppercase tracking-widest mt-0.5">{subtitle}</p>
      </div>
      {(price || actionLabel) && (
        <button onClick={(e) => { e.stopPropagation(); onAction && onAction(title, price, currencyType, rarity, element); }} disabled={isLocked} className={`relative w-full py-2 rounded-lg font-extrabold text-[10px] uppercase tracking-wider transition-all duration-300 transform ${!isLocked ? 'bg-gradient-to-r from-amber-500 to-orange-600 text-white shadow-lg hover:scale-[1.02] hover:shadow-amber-500/50 active:scale-[0.98]' : 'bg-gray-700 text-gray-400 cursor-not-allowed border border-gray-600'} flex items-center justify-center gap-1`}>
          {buttonContent}
        </button>
      )}
    </div>
  );
};

const PetDetailModal = ({ pet, onClose, onUnequip, onEquip, onUpdatePet, showToast, lang, type = 'active' }) => {
  const [showChat, setShowChat] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false); 
  const [generatingLore, setGeneratingLore] = useState(false);
  const elStyle = ELEMENTS[pet.element];
  const isInventory = type === 'inventory';

  const handleGenerateLore = async () => {
    setGeneratingLore(true);
    const prompt = `Write a very short (2 sentences) mythical origin story for a ${pet.rarity} ${pet.element} creature named ${pet.name} in ${lang === 'RU' ? 'Russian' : 'English'}. It lives in the world of HUNT.`;
    const story = await callGemini(prompt);
    if(onUpdatePet) onUpdatePet({ ...pet, lore: story });
    setGeneratingLore(false);
  };

  const handleTrain = () => {
    const xpGain = 20;
    let newExp = (pet.exp || 0) + xpGain;
    let newLevel = pet.level;
    let newMaxExp = pet.maxExp || (100 + (pet.level - 1) * 50);
    let msg = `${TRANSLATIONS[lang].msg_train} (+${xpGain} XP)`;

    if (newExp >= newMaxExp) {
        newExp -= newMaxExp;
        newLevel += 1;
        newMaxExp = 100 + (newLevel - 1) * 50;
        
        const updatedStats = {
            str: pet.stats.str + 2,
            hp: pet.stats.hp + 5,
            sta: pet.stats.sta + 2,
            spd: pet.stats.spd + 1
        };
        
        onUpdatePet({ 
            ...pet, 
            level: newLevel, 
            exp: newExp, 
            maxExp: newMaxExp,
            stats: updatedStats 
        });
        showToast(`🎉 LEVEL UP! ${newLevel}`, 'success');
    } else {
        onUpdatePet({ 
            ...pet, 
            exp: newExp, 
            maxExp: newMaxExp 
        });
        showToast(msg);
    }
  };

  return (
    <div className="fixed inset-0 z-[100] bg-slate-950 flex flex-col animate-fade-in overflow-hidden">
      <div className="absolute top-0 w-full p-4 z-40 flex justify-between items-start">
        <button onClick={onClose} className="bg-black/40 backdrop-blur p-2 rounded-full text-white border border-white/10 hover:bg-white/10 transition-colors"><ArrowLeft size={24} /></button>
        <div className={`px-3 py-1 rounded-full border border-white/10 bg-black/40 backdrop-blur text-xs font-bold text-white uppercase tracking-wider flex items-center gap-2`}>
           {elStyle.icon} {TRANSLATIONS[lang][`rarity_${pet.rarity}`]}
        </div>
      </div>
      <div className="relative w-full h-full flex flex-col items-center pt-20">
          <div className={`absolute inset-0 bg-gradient-to-b ${elStyle.bg} opacity-50 rounded-b-[3rem] blur-3xl -z-10`} />
          <div className="relative z-30 mb-8">
             <PetHeaderHUD level={pet.level} gen={pet.gen} hunger={pet.hunger} mood={pet.mood} lang={lang} />
          </div>
          <div className={`text-[200px] drop-shadow-2xl animate-float relative z-10 transition-all duration-500 ${isExpanded ? 'scale-75 -translate-y-10 opacity-50 blur-sm' : 'scale-100'}`}>
            {pet.image}
          </div>
      </div>
      <div className={`absolute bottom-0 w-full bg-gradient-to-b from-slate-900 to-black rounded-t-[2.5rem] border-t border-white/10 shadow-[0_-10px_50px_rgba(0,0,0,0.7)] z-50 transition-all duration-500 cubic-bezier(0.32, 0.72, 0, 1) flex flex-col ${isExpanded ? 'h-[85%]' : 'h-[45%]'}`}>
          <div className="w-full flex flex-col items-center justify-center pt-3 pb-1 cursor-pointer active:opacity-70" onClick={() => setIsExpanded(!isExpanded)}>
             <div className="w-12 h-1.5 bg-slate-700 rounded-full opacity-40 mb-1" />
             {!isExpanded && <ChevronUp size={16} className="text-slate-500 animate-bounce" />}
          </div>
          <div className="flex-1 overflow-y-auto p-6 pb-12 custom-scrollbar">
             <div className="text-center mb-6">
                <h2 className="text-3xl font-black text-white tracking-wide flex items-center justify-center gap-2">{pet.name}</h2>
                <p className="text-slate-400 text-xs uppercase tracking-widest">{isInventory ? TRANSLATIONS[lang].inv_title : TRANSLATIONS[lang].active_squad}</p>
             </div>

             <div className="mb-6 px-2">
                <div className="flex justify-between text-[10px] font-bold uppercase text-slate-400 mb-1">
                   <span>XP Progress</span>
                   <span>{Math.floor(pet.exp || 0)} / {pet.maxExp || 100} XP</span>
                </div>
                <div className="w-full h-3 bg-slate-800 rounded-full border border-white/10 overflow-hidden relative">
                   <div 
                      className="h-full bg-gradient-to-r from-fuchsia-600 to-purple-500 transition-all duration-500 ease-out shadow-[0_0_10px_rgba(192,38,211,0.5)]" 
                      style={{ width: `${Math.min(100, ((pet.exp || 0) / (pet.maxExp || 100)) * 100)}%` }} 
                   />
                </div>
             </div>

             {isInventory ? (
                <div className="mb-6">
                   <button onClick={() => { onEquip(pet); onClose(); }} className="w-full bg-emerald-600 hover:bg-emerald-500 text-white font-bold py-4 rounded-xl mb-2 shadow-lg shadow-emerald-500/20">{TRANSLATIONS[lang].btn_equip}</button>
                </div>
             ) : (
                <div className="mb-6 grid grid-cols-2 gap-3">
                   <button onClick={handleTrain} className="bg-slate-800 border border-white/10 hover:bg-slate-700 text-white font-bold py-3 rounded-xl flex flex-col items-center justify-center gap-1"><Dumbbell size={20} className="text-amber-400" /> <span className="text-xs">{TRANSLATIONS[lang].train}</span></button>
                   <button onClick={() => { onUnequip(pet); onClose(); }} className="bg-slate-800 border border-white/10 hover:bg-slate-700 text-white font-bold py-3 rounded-xl flex flex-col items-center justify-center gap-1"><LogOut size={20} className="text-rose-400" /> <span className="text-xs">{TRANSLATIONS[lang].btn_unequip}</span></button>
                </div>
             )}

             <h3 className="text-sm font-bold text-white uppercase tracking-widest mb-3 flex items-center gap-2"><Activity size={16} className="text-cyan-400"/> {TRANSLATIONS[lang].stats}</h3>
             <PetStatsGrid stats={pet.stats} />

             <h3 className="text-sm font-bold text-white uppercase tracking-widest mb-3 flex items-center gap-2"><FileText size={16} className="text-purple-400"/> {TRANSLATIONS[lang].history}</h3>
             <div className="bg-slate-800/50 p-4 rounded-xl border border-white/5 text-sm text-slate-300 leading-relaxed mb-6">
               {pet.lore || TRANSLATIONS[lang].lore_default}
               {!pet.lore && (
                 <button onClick={handleGenerateLore} disabled={generatingLore} className="mt-3 w-full py-2 bg-white/5 hover:bg-white/10 rounded-lg text-xs font-bold flex items-center justify-center gap-2 text-cyan-300 transition-colors">
                    {generatingLore ? <Loader2 className="animate-spin" size={14} /> : <Sparkles size={14} />}
                    {generatingLore ? TRANSLATIONS[lang].writing : TRANSLATIONS[lang].create_lore}
                 </button>
               )}
             </div>
          </div>
      </div>
    </div>
  );
};

const PetNamingModal = ({ pet, onConfirm, lang }) => {
  const [name, setName] = useState(pet.name);
  
  return (
    <div className="absolute inset-0 z-[200] bg-slate-900/95 flex items-center justify-center p-6 animate-fade-in">
        <div className="w-full max-w-sm bg-[#1e1b4b] rounded-3xl border border-white/10 p-6 shadow-2xl flex flex-col items-center relative overflow-hidden">
            <div className={`absolute inset-0 bg-gradient-to-b ${ELEMENTS[pet.element].bg} opacity-20 pointer-events-none`} />
            
            <h2 className="text-2xl font-black text-white mb-1 text-center relative z-10 flex items-center gap-2">
                <PenTool className="text-amber-400" size={20} />
                {TRANSLATIONS[lang].name_your_pet}
            </h2>
            <p className="text-slate-400 text-xs mb-6 relative z-10">{TRANSLATIONS[lang].default_name}: {pet.name}</p>
            
            <div className="text-8xl mb-6 animate-bounce-slow relative z-10 drop-shadow-2xl">{pet.image}</div>
            
            <div className="w-full relative z-10 mb-6">
                <input 
                    autoFocus
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    className="w-full bg-black/40 border border-white/20 rounded-xl px-4 py-4 text-white text-center font-bold text-xl focus:outline-none focus:border-amber-500 focus:ring-2 focus:ring-amber-500/50 transition-all placeholder-white/20"
                    placeholder={TRANSLATIONS[lang].enter_name}
                    maxLength={12}
                />
            </div>
            
            <button 
                onClick={() => onConfirm(name || pet.name)}
                className="w-full bg-gradient-to-r from-amber-500 to-orange-600 text-white font-black text-lg py-4 rounded-2xl shadow-lg hover:scale-[1.02] active:scale-[0.98] transition-all relative z-10 flex items-center justify-center gap-2"
            >
                {TRANSLATIONS[lang].confirm} <Check size={20} strokeWidth={3} />
            </button>
        </div>
    </div>
  )
}

const ActivePetCard = ({ pet, onClick, lang, onClaimGift }) => (
  <button onClick={() => onClick(pet)} className={`relative w-full aspect-square rounded-2xl border-2 border-[#2e2f45] overflow-hidden group hover:scale-[1.02] transition-all bg-[#1a1b2e] shadow-lg`}>
    <div className={`absolute top-2 left-2 z-10 bg-emerald-600 p-1 rounded-md shadow-sm border border-white/20`}><Mountain size={12} className="text-white" /></div>
    
    <div className="absolute inset-0 flex items-center justify-center text-5xl transform group-hover:scale-110 transition-transform duration-300 animate-float z-0">{pet.image}</div>
    {pet.giftReady && (
        <button 
          onClick={(e) => onClaimGift(e, pet)} 
          className="absolute top-2 right-2 z-20 animate-bounce hover:scale-110 transition-transform"
        >
            <div className="bg-amber-500 text-black p-1.5 rounded-full shadow-lg border-2 border-white/50">
                <Gift size={14} strokeWidth={3} />
            </div>
        </button>
    )}
    
    <div className="absolute bottom-0 w-full p-2 flex justify-between items-end">
        <span className="text-xs font-black text-white leading-none drop-shadow-md">{pet.name}</span>
        <span className="text-[10px] font-bold text-slate-400 bg-[#2e2f45] px-1.5 py-0.5 rounded text-white">{TRANSLATIONS[lang].lvl}{pet.level}</span>
    </div>
  </button>
);

const EmptySlotCard = ({ requiredElement, lang }) => (
  <div className={`w-full aspect-square bg-[#1e1b4b]/30 rounded-xl border-2 border-dashed ${ELEMENTS[requiredElement] ? ELEMENTS[requiredElement].border : 'border-white/10'} flex flex-col items-center justify-center gap-1 text-slate-500 transition-all cursor-default relative`}>
     {ELEMENTS[requiredElement] ? (<><div className={`opacity-40 text-2xl ${ELEMENTS[requiredElement].color}`}>{ELEMENTS[requiredElement].icon}</div><span className={`text-[8px] font-bold uppercase tracking-wide opacity-50 ${ELEMENTS[requiredElement].color}`}>{TRANSLATIONS[lang].slot_req} {TRANSLATIONS[lang][`elem_${requiredElement}`]}</span></>) : (<><div className="w-2 h-2 rounded-full bg-white/10" /><span className="text-[10px] font-bold uppercase tracking-wide opacity-50">{TRANSLATIONS[lang].slot_empty}</span></>)}
  </div>
);

const BuyNewSlotCard = ({ onClick, lang }) => (
  <button onClick={onClick} className="w-full aspect-square rounded-2xl border-2 border-dashed border-[#4b4669] flex flex-col items-center justify-center gap-2 hover:bg-[#2d2845] transition-all cursor-pointer group bg-transparent">
    <div className="bg-[#4b4669] w-10 h-10 rounded-full flex items-center justify-center group-hover:scale-110 transition-transform shadow-lg">
        <Plus size={20} className="text-amber-500" strokeWidth={3} />
    </div>
    <span className="text-[9px] font-black uppercase tracking-wide text-amber-500">{TRANSLATIONS[lang].buy_slot}</span>
  </button>
);

// --- 5. GAME & PVP COMPONENTS ---

const PetSprintGame = ({ pet, onClose, onReward, onReselect, lang }) => {
  const canvasRef = useRef(null);
  const [gameOver, setGameOver] = useState(false);
  const [score, setScore] = useState(0);
  const [started, setStarted] = useState(false);
  const GRAVITY = 0.5; const JUMP_FORCE = -10; const GROUND_HEIGHT = 120;
  const gameState = useRef({ player: { x: 50, y: 0, w: 50, h: 50, dy: 0, grounded: false, jumpCount: 0, rotation: 0, bob: 0, isDashing: false, dashTimer: 0 }, obstacles: [], particles: [], backgroundOffset: 0, groundOffset: 0, frame: 0, score: 0, speed: 6, running: false, shake: 0 });

  const createExplosion = (x, y, color, count = 10) => { for (let i = 0; i < count; i++) { gameState.current.particles.push({ x, y, vx: (Math.random() - 0.5) * 10, vy: (Math.random() - 0.5) * 10, life: 1.0, decay: 0.02 + Math.random() * 0.03, color, size: 2 + Math.random() * 3 }); } };
  const drawParticle = (ctx, p) => { ctx.globalAlpha = p.life; ctx.fillStyle = p.color; ctx.beginPath(); ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2); ctx.fill(); ctx.globalAlpha = 1; };

  useEffect(() => {
    const state = gameState.current;
    if (pet.element === 'Air') state.maxJumps = 2; else state.maxJumps = 1;
    if (pet.element === 'Earth' || pet.element === 'Water') state.player.hasShield = true; 
  }, [pet]);

  useEffect(() => {
    const canvas = canvasRef.current; const ctx = canvas.getContext('2d'); let animationId;
    const resize = () => { canvas.width = window.innerWidth; canvas.height = window.innerHeight; gameState.current.groundY = canvas.height - GROUND_HEIGHT; if(!gameState.current.running) gameState.current.player.y = canvas.height - GROUND_HEIGHT - 50; };
    window.addEventListener('resize', resize); resize();

    const update = () => {
      const state = gameState.current; if (!state.running) return;
      state.frame++;
      const currentSpeed = state.player.isDashing ? state.speed * 2 : state.speed;
      state.speed += 0.0005; state.score += 1; setScore(Math.floor(state.score / 10));
      state.backgroundOffset = (state.backgroundOffset + currentSpeed * 0.2) % canvas.width;
      state.groundOffset = (state.groundOffset + currentSpeed) % canvas.width;

      if (!state.player.isDashing) {
        state.player.dy += GRAVITY;
        if (pet.element === 'Air' && state.player.dy > 0) state.player.dy *= 0.92;
      } else {
        state.player.dy = 0; state.player.dashTimer--;
        if (state.player.dashTimer <= 0) state.player.isDashing = false;
        if (state.frame % 2 === 0) createExplosion(state.player.x, state.player.y + 25, '#f97316', 3);
      }
      state.player.y += state.player.dy;

      if (state.player.grounded) {
        state.player.bob = Math.sin(state.frame * 0.2) * 3; state.player.rotation = 0; 
        if (state.frame % 5 === 0 && !state.player.isDashing) createExplosion(state.player.x + 10, state.player.y + state.player.h, '#cbd5e1', 1);
      } else { state.player.bob = 0; state.player.rotation += 0.15; }

      if (state.player.y + state.player.h > state.groundY) {
        const overPit = state.obstacles.some(obs => obs.type === 'pit' && state.player.x + state.player.w > obs.x && state.player.x < obs.x + obs.width);
        if (!overPit) {
           state.player.y = state.groundY - state.player.h; state.player.dy = 0;
           if (!state.player.grounded) createExplosion(state.player.x + 25, state.player.y + 50, '#94a3b8', 5);
           state.player.grounded = true; state.player.jumpCount = 0;
        } else { state.player.grounded = false; }
      } else { state.player.grounded = false; }

      if (state.player.y > canvas.height) { setGameOver(true); state.running = false; }

      if (state.frame % Math.floor(120 / (state.speed / 5)) === 0) {
         const rand = Math.random(); let type = 'rock';
         if (rand > 0.9) type = 'sky_coin'; else if (rand > 0.8) type = 'coin'; else if (rand > 0.7) type = 'iron'; else if (rand > 0.6) type = 'pit';
         const spawnY = type === 'sky_coin' ? state.groundY - 180 : type === 'coin' ? state.groundY - 100 - Math.random()*50 : (type === 'pit' ? state.groundY : state.groundY - 50);
         state.obstacles.push({ type, x: canvas.width, y: spawnY, w: type === 'pit' ? 100 : (type.includes('coin') ? 30 : 50), h: type === 'pit' ? GROUND_HEIGHT : (type.includes('coin') ? 30 : 50), active: true });
      }

      state.obstacles.forEach(obs => {
         obs.x -= currentSpeed;
         if (obs.active && state.player.x < obs.x + obs.w - 10 && state.player.x + state.player.w > obs.x + 10 && state.player.y < obs.y + obs.h - 10 && state.player.y + state.player.h > obs.y + 10) {
            if (obs.type === 'coin' || obs.type === 'sky_coin') {
               obs.active = false; state.score += obs.type === 'sky_coin' ? 1000 : 500; createExplosion(obs.x + 15, obs.y + 15, '#facc15', 10);
            } else if (obs.type === 'rock') {
               if (state.player.isDashing) { obs.active = false; state.score += 200; state.shake = 5; createExplosion(obs.x, obs.y, '#ef4444', 15); } 
               else if (pet.element === 'Earth') { obs.active = false; state.score += 100; state.shake = 10; createExplosion(obs.x, obs.y, '#10b981', 15); } 
               else { state.running = false; state.shake = 20; setGameOver(true); createExplosion(state.player.x, state.player.y, '#ef4444', 20); }
            } else if (obs.type === 'iron') {
                if (state.player.isDashing && pet.element === 'Water') { obs.active = false; state.score += 500; state.shake = 15; createExplosion(obs.x, obs.y, '#f97316', 20); } 
                else { state.running = false; state.shake = 20; setGameOver(true); createExplosion(state.player.x, state.player.y, '#94a3b8', 20); }
            }
         }
      });

      state.particles.forEach((p, i) => { p.x += p.vx; p.y += p.vy; p.life -= p.decay; if (p.life <= 0) state.particles.splice(i, 1); });
      if (state.shake > 0) state.shake *= 0.9; if (state.shake < 0.5) state.shake = 0;
      state.obstacles = state.obstacles.filter(obs => obs.x + obs.w > -100);
    };

    const draw = () => {
      const state = gameState.current; ctx.save();
      if (state.shake > 0) ctx.translate((Math.random() - 0.5) * state.shake, (Math.random() - 0.5) * state.shake);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const grad = ctx.createLinearGradient(0, 0, 0, canvas.height); grad.addColorStop(0, '#0f0c29'); grad.addColorStop(0.5, '#302b63'); grad.addColorStop(1, '#24243e'); ctx.fillStyle = grad; ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = '#1e293b'; ctx.beginPath(); ctx.moveTo(0, canvas.height); for(let i=0; i<=canvas.width; i+=100) { const h = 150 + Math.sin(i * 0.01 + state.backgroundOffset * 0.005) * 50; ctx.lineTo(i, canvas.height - h); } ctx.lineTo(canvas.width, canvas.height); ctx.fill();
      const offset = state.groundOffset % 100; ctx.fillStyle = '#02010a'; ctx.fillRect(0, state.groundY, canvas.width, GROUND_HEIGHT); ctx.fillStyle = '#1e293b'; for (let i = -offset; i < canvas.width; i += 100) { ctx.fillRect(i, state.groundY, 20, 10); ctx.fillRect(i + 40, state.groundY + 15, 10, 5); }
      state.obstacles.forEach(obs => {
          if (obs.type === 'pit') { ctx.fillStyle = '#0f0c29'; ctx.fillRect(obs.x, state.groundY, obs.w, GROUND_HEIGHT); }
          else if (obs.active) {
            if (obs.type === 'rock') { ctx.fillStyle = '#64748b'; ctx.beginPath(); ctx.roundRect(obs.x, obs.y, obs.w, obs.h, 8); ctx.fill(); } 
            else if (obs.type === 'iron') { ctx.fillStyle = '#334155'; ctx.fillRect(obs.x, obs.y, obs.w, obs.h); ctx.strokeStyle = '#020617'; ctx.strokeRect(obs.x, obs.y, obs.w, obs.h); } 
            else if (obs.type.includes('coin')) { ctx.fillStyle = obs.type === 'sky_coin' ? '#22d3ee' : '#fbbf24'; ctx.beginPath(); ctx.arc(obs.x + 15, obs.y + 15, 12, 0, Math.PI*2); ctx.fill(); }
          }
      });
      ctx.save(); ctx.translate(state.player.x + 25, state.player.y + 25 + state.player.bob); ctx.scale(-1, 1); ctx.rotate(state.player.rotation);
      ctx.font = '40px serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(pet.image, 0, 0);
      if (state.player.isDashing) { ctx.globalCompositeOperation = 'screen'; ctx.fillStyle = 'rgba(249, 115, 22, 0.5)'; ctx.beginPath(); ctx.arc(0, 0, 35, 0, Math.PI*2); ctx.fill(); }
      ctx.restore();
      state.particles.forEach(p => drawParticle(ctx, p)); ctx.restore();
      if (state.running) requestAnimationFrame(() => { update(); draw(); }); else if (gameOver) draw();
    };

    if (started && !gameOver) { gameState.current.running = true; draw(); }
    return () => window.removeEventListener('resize', resize);
  }, [started, gameOver, pet]);

  const handleJump = () => {
    const state = gameState.current; if (!state.running) return;
    if (state.player.grounded) { state.player.dy = JUMP_FORCE; state.player.grounded = false; state.player.jumpCount = 1; createExplosion(state.player.x + 25, state.player.y + 50, '#cbd5e1', 5); } 
    else if (state.player.jumpCount < (pet.element === 'Air' ? 2 : 1)) {
        if (pet.element === 'Water') { state.player.isDashing = true; state.player.dashTimer = 20; state.player.jumpCount++; createExplosion(state.player.x, state.player.y + 25, '#f97316', 8); } 
        else if (pet.element === 'Air') { state.player.dy = JUMP_FORCE * 0.9; state.player.jumpCount++; createExplosion(state.player.x + 25, state.player.y + 50, 'white', 5); }
    }
  };

  const startGame = () => {
      setStarted(true); setGameOver(false); setScore(0);
      gameState.current = { player: { x: 50, y: 0, w: 50, h: 50, dy: 0, grounded: false, jumpCount: 0, rotation: 0, bob: 0, isDashing: false, dashTimer: 0 }, obstacles: [], particles: [], backgroundOffset: 0, groundOffset: 0, frame: 0, score: 0, speed: 6, running: true, shake: 0, groundY: window.innerHeight - GROUND_HEIGHT };
  };

  return (
    <div className="fixed inset-0 z-[200] bg-gradient-to-b from-[#0f0c29] via-[#302b63] to-[#24243e] flex flex-col font-sans">
       <canvas ref={canvasRef} className="w-full h-full block touch-none" onMouseDown={handleJump} onTouchStart={(e) => { e.preventDefault(); handleJump(); }} />
       <div className="absolute top-0 left-0 w-full p-6 flex justify-between items-start pointer-events-none">
          <div className="bg-black/50 px-4 py-2 rounded-xl backdrop-blur-md border border-white/10 shadow-lg flex flex-col"><span className="text-[10px] text-gray-400 uppercase font-bold">{TRANSLATIONS[lang].score}</span><span className="text-white font-black text-2xl leading-none">{score}</span></div>
          <button onClick={onClose} className="pointer-events-auto bg-white/10 p-2 rounded-full text-white hover:bg-white/20 backdrop-blur-md border border-white/10"><X size={24} /></button>
       </div>
       {!started && !gameOver && (
         <div className="absolute inset-0 flex flex-col items-center justify-center bg-slate-900/80 backdrop-blur-md p-6 text-center animate-fade-in">
            <div className="relative mb-6"><div className="absolute inset-0 bg-indigo-500 blur-3xl opacity-30 rounded-full" /><div className="text-8xl animate-bounce relative z-10 scale-x-[-1]">{pet.image}</div></div>
            <h2 className="text-4xl font-black text-white mb-2 tracking-tight">{TRANSLATIONS[lang].game_sprint}</h2>
            <div className="text-gray-300 mb-8 text-sm max-w-[280px] bg-white/5 p-4 rounded-xl border border-white/10 text-left"><div className="flex items-center gap-2 mb-2 font-bold text-amber-400">{ELEMENTS[pet.element].icon} {TRANSLATIONS[lang][`elem_${pet.element}`]}</div><ul className="list-disc pl-4 space-y-1 text-xs opacity-80">{pet.element === 'Air' && (<><li>Double Jump 🪶</li><li>Slow Fall</li></>)}{pet.element === 'Earth' && (<><li>Smash rocks 🪨</li><li>Weak vs Metal/Pits</li></>)}{pet.element === 'Water' && (<><li>Dash destroy 🔥</li><li>Invincible dash</li></>)}</ul></div>
            <div className="flex gap-2">
              <button onClick={startGame} className="bg-gradient-to-r from-indigo-500 to-purple-600 text-white font-black text-xl py-4 px-16 rounded-2xl shadow-lg hover:scale-105 transition-transform border-b-4 border-indigo-800 active:border-b-0 active:translate-y-1">{TRANSLATIONS[lang].game_run}</button>
              <button onClick={onReselect} className="bg-slate-700 text-white p-4 rounded-2xl shadow-lg hover:bg-slate-600 transition-transform border-b-4 border-slate-900 active:border-b-0 active:translate-y-1"><RotateCcw size={24} /></button>
            </div>
         </div>
       )}
       {gameOver && (
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-slate-900/90 backdrop-blur-md p-6 text-center animate-fade-in z-50">
             <div className="text-6xl mb-4">💥</div><h2 className="text-4xl font-black text-white mb-1">{TRANSLATIONS[lang].game_finish}</h2>
             <div className="bg-white/5 rounded-2xl p-4 mb-8 border border-white/10 w-full max-w-xs"><div className="flex justify-between text-gray-400 text-xs uppercase font-bold mb-1"><span>{TRANSLATIONS[lang].score}</span><span>{TRANSLATIONS[lang].reward}</span></div><div className="flex justify-between items-end"><span className="text-3xl font-black text-white">{score}</span><span className="text-xl font-bold text-amber-400 flex items-center gap-1">+{Math.floor(score / 10)} <CircleDollarSign size={18} className="text-amber-400" /></span></div></div>
             <div className="flex gap-3 w-full max-w-xs">
                <button onClick={startGame} className="flex-1 bg-white text-black font-bold p-4 rounded-xl shadow-lg hover:bg-gray-200 transition-colors flex items-center justify-center gap-2"><RotateCcw size={20} /> {TRANSLATIONS[lang].game_again}</button>
                <button onClick={() => { onReward(Math.floor(score / 10)); onClose(); }} className="flex-[2] bg-amber-500 text-black font-bold py-4 px-6 rounded-xl shadow-lg hover:bg-amber-400 transition-colors flex items-center justify-center gap-2">{TRANSLATIONS[lang].game_take} <ArrowUpCircle size={20} /></button>
             </div>
          </div>
       )}
    </div>
  );
};

const PetPvPGame = ({ pet1, pet2, onClose, onReward, lang }) => {
  // Handle potential undefined pets safely
  if (!pet1 || !pet2) return null;

  const [p1Health, setP1Health] = useState(pet1.stats.hp);
  const [p2Health, setP2Health] = useState(pet2.stats.hp);
  const [log, setLog] = useState([`Battle Start! ${pet1.name} VS ${pet2.name}`]);
  const [turn, setTurn] = useState(1);
  const [isPlayerTurn, setIsPlayerTurn] = useState(true);
  const [gameOver, setGameOver] = useState(false);
  const [winner, setWinner] = useState(null);
  const [animating, setAnimating] = useState(false);
  
  const p1MaxHp = pet1.stats.hp;
  const p2MaxHp = pet2.stats.hp;

  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
  }, [log]);

  const addLog = (msg) => setLog(prev => [...prev, msg]);

  const attack = (attacker, defender, setDefenderHp, isPlayer) => {
    setAnimating(true);
    
    const crit = Math.random() > 0.8;
    let dmg = Math.floor(attacker.stats.str * (crit ? 1.5 : 1.0) - (defender.stats.sta * 0.1));
    dmg = Math.max(5, dmg);
    
    setTimeout(() => {
        setDefenderHp(prev => Math.max(0, prev - dmg));
        addLog(`${attacker.name} attacks! ${crit ? 'CRIT! ' : ''}DMG: ${dmg}`);
        setAnimating(false);
    }, 500); // Delay for animation
  };

  // Check for win/loss
  useEffect(() => {
    if (p1Health <= 0 && !gameOver) {
      setGameOver(true);
      setWinner('enemy');
      addLog(`${pet1.name} fainted!`);
    } else if (p2Health <= 0 && !gameOver) {
      setGameOver(true);
      setWinner('player');
      addLog(`${pet2.name} defeated!`);
    }
  }, [p1Health, p2Health, gameOver]);

  // AI Turn
  useEffect(() => {
    if (!isPlayerTurn && !gameOver && !animating) {
      const timer = setTimeout(() => {
         attack(pet2, pet1, setP1Health, false);
         setIsPlayerTurn(true);
         setTurn(t => t + 1);
      }, 1500);
      return () => clearTimeout(timer);
    }
  }, [isPlayerTurn, gameOver, animating]);

  const handlePlayerAction = () => {
    if (!isPlayerTurn || gameOver || animating) return;
    attack(pet1, pet2, setP2Health, true);
    setIsPlayerTurn(false);
  };
  
  const handleFinish = () => {
      if (winner === 'player') onReward(300);
      else onClose();
  };

  return (
    <div className="fixed inset-0 z-[200] bg-slate-950 flex flex-col font-sans animate-fade-in">
       {/* Top Bar */}
       <div className="p-4 flex justify-between items-start bg-slate-900/50 border-b border-white/10">
           <div className="flex gap-2 items-center">
               <Swords className="text-rose-500" />
               <span className="font-black text-xl italic text-white">{TRANSLATIONS[lang].pvp_title}</span>
           </div>
           <button onClick={onClose} className="bg-white/10 p-2 rounded-full text-white hover:bg-white/20 backdrop-blur-md border border-white/10"><X size={20} /></button>
       </div>
       
       {/* Battle Area */}
       <div className="flex-1 relative flex flex-col items-center justify-center p-4 bg-[url('https://images.unsplash.com/photo-1513151233558-d860c5398176?q=80&w=2070&auto=format&fit=crop')] bg-cover bg-center">
           <div className="absolute inset-0 bg-slate-950/80 backdrop-blur-sm" />
           
           {/* Enemy */}
           <div className={`relative z-10 flex flex-col items-center mb-8 transition-all duration-500 ${animating && !isPlayerTurn ? 'scale-110 translate-y-10' : ''} ${p2Health <= 0 ? 'opacity-50 grayscale blur-sm' : ''}`}>
               <div className="text-6xl mb-2 filter drop-shadow-lg animate-bounce-slow">{pet2.image}</div>
               <div className="bg-slate-900/80 p-2 rounded-xl border border-white/10 w-40">
                   <div className="flex justify-between text-xs font-bold text-slate-300 mb-1"><span>{pet2.name}</span><span>{p2Health}/{p2MaxHp}</span></div>
                   <div className="h-2 bg-slate-700 rounded-full overflow-hidden"><div className="h-full bg-rose-500 transition-all duration-500" style={{ width: `${(p2Health / p2MaxHp) * 100}%` }} /></div>
               </div>
           </div>
           
           {/* VS */}
           <div className="z-10 text-4xl font-black text-white/20 italic my-4">VS</div>
           
           {/* Player */}
           <div className={`relative z-10 flex flex-col items-center mt-4 transition-all duration-500 ${animating && isPlayerTurn ? 'scale-110 -translate-y-10' : ''} ${p1Health <= 0 ? 'opacity-50 grayscale blur-sm' : ''}`}>
               <div className="bg-slate-900/80 p-2 rounded-xl border border-white/10 w-40 mb-2">
                   <div className="flex justify-between text-xs font-bold text-slate-300 mb-1"><span>{pet1.name}</span><span>{p1Health}/{p1MaxHp}</span></div>
                   <div className="h-2 bg-slate-700 rounded-full overflow-hidden"><div className="h-full bg-emerald-500 transition-all duration-500" style={{ width: `${(p1Health / p1MaxHp) * 100}%` }} /></div>
               </div>
               <div className="text-6xl filter drop-shadow-lg">{pet1.image}</div>
           </div>
       </div>

       {/* Controls & Log */}
       <div className="h-1/3 bg-slate-900 border-t border-white/10 p-4 flex flex-col gap-4">
           {gameOver ? (
               <div className="flex flex-col items-center justify-center h-full gap-4 animate-scale-in">
                   <div className="text-2xl font-black text-white">{winner === 'player' ? TRANSLATIONS[lang].victory : TRANSLATIONS[lang].defeat}</div>
                   <button onClick={handleFinish} className={`px-8 py-3 rounded-xl font-bold text-black shadow-lg ${winner === 'player' ? 'bg-amber-500 hover:bg-amber-400' : 'bg-slate-500 hover:bg-slate-400'}`}>
                       {winner === 'player' ? TRANSLATIONS[lang].game_take : TRANSLATIONS[lang].back}
                   </button>
               </div>
           ) : (
               <>
                   <div className="flex-1 bg-black/30 rounded-xl p-2 overflow-y-auto text-xs font-mono text-slate-400 space-y-1 border border-white/5" ref={scrollRef}>
                       {log.map((l, i) => <div key={i} className="border-b border-white/5 pb-1 last:border-0">{l}</div>)}
                   </div>
                   <div className="grid grid-cols-2 gap-2">
                       <button 
                           onClick={handlePlayerAction} 
                           disabled={!isPlayerTurn || animating}
                           className={`py-4 rounded-xl font-black text-lg transition-all shadow-lg border-b-4 active:border-b-0 active:translate-y-1 flex items-center justify-center gap-2 ${!isPlayerTurn ? 'bg-slate-800 text-slate-600 border-slate-900 cursor-not-allowed' : 'bg-rose-600 text-white border-rose-800 hover:bg-rose-500'}`}
                       >
                           <Swords size={20} /> {TRANSLATIONS[lang].attack}
                       </button>
                       <button disabled className="bg-slate-800 text-slate-600 border-slate-900 border-b-4 rounded-xl font-bold py-4 flex items-center justify-center gap-2 opacity-50 cursor-not-allowed">
                           <Shield size={20} /> {TRANSLATIONS[lang].defense}
                       </button>
                   </div>
               </>
           )}
       </div>
    </div>
  );
};

// --- START SCREEN & MODALS ---

const CasePreviewModal = ({ caseItem, onClose, onBuy, lang }) => {
  const { elementId, rarity, price, currencyType } = caseItem;
  const elStyle = ELEMENTS[elementId];
  
  // Deterministic pool:
  const possiblePets = PET_TEMPLATES[elementId][rarity] || [];
  
  const isPurchase = currencyType === 'TON' || currencyType === 'Coins';
  
  return (
    <div className="fixed inset-0 z-[200] bg-slate-900/95 flex flex-col items-center justify-center p-6 animate-fade-in backdrop-blur-sm">
       <div className="w-full max-w-sm bg-[#1e1b4b] rounded-3xl border border-white/10 p-6 shadow-2xl flex flex-col items-center relative overflow-hidden">
           <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-white bg-black/20 p-2 rounded-full"><X size={20}/></button>
           
           <div className={`absolute inset-0 bg-gradient-to-b ${elStyle.bg} opacity-20 pointer-events-none`} />
           
           <h2 className="text-xl font-black text-white mb-2 relative z-10 text-center uppercase tracking-wider">{TRANSLATIONS[lang].case_contains}</h2>
           
           <div className="my-8 relative z-10 transform scale-150">
               <FantasyChest element={elStyle} rarity={rarity} />
           </div>
           
           <div className="w-full relative z-10 bg-black/20 rounded-xl p-4 mb-6 border border-white/5">
              <h3 className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-3 text-center">{TRANSLATIONS[lang].possible_drops}</h3>
              <div className="flex flex-wrap justify-center gap-3">
                 {possiblePets.map((pet, idx) => (
                    <div key={idx} className="flex flex-col items-center">
                        <div className="w-10 h-10 bg-slate-800 rounded-lg flex items-center justify-center text-2xl shadow-md border border-white/10">{pet.image}</div>
                        <span className="text-[8px] text-slate-300 mt-1 font-bold max-w-[50px] truncate">{pet.name}</span>
                    </div>
                 ))}
                 {possiblePets.length === 0 && <span className="text-xs text-slate-500">???</span>}
              </div>
           </div>

           <button 
                onClick={onBuy}
                className="w-full bg-gradient-to-r from-amber-500 to-orange-600 text-white font-black text-lg py-4 rounded-2xl shadow-lg hover:scale-[1.02] active:scale-[0.98] transition-all relative z-10 flex items-center justify-center gap-2"
           >
               {isPurchase ? (
                   <>
                       {TRANSLATIONS[lang].buy}
                       <span className="bg-black/20 px-2 py-0.5 rounded text-sm flex items-center gap-1">
                           {price} {currencyType === 'TON' ? 'TON' : <CircleDollarSign size={14} />}
                       </span>
                   </>
               ) : (
                   TRANSLATIONS[lang].btn_open
               )}
           </button>
       </div>
    </div>
  );
};

const StarterSelectionScreen = ({ onSelect, lang }) => {
  return (
    <div className="absolute inset-0 z-50 bg-slate-900 flex flex-col items-center justify-center p-6 text-center animate-fade-in">
      <h1 className="text-3xl font-black text-transparent bg-clip-text bg-gradient-to-r from-amber-400 to-orange-500 mb-2">{TRANSLATIONS[lang].starter_title}</h1>
      <p className="text-slate-400 mb-12 text-sm">{TRANSLATIONS[lang].starter_desc}</p>
      <div className="grid grid-cols-2 gap-6 w-full max-w-md">
        {STARTER_PETS.map(pet => (
          <button key={pet.id} onClick={() => onSelect(pet)} className="relative group bg-slate-800/50 border-2 border-slate-700 rounded-2xl p-4 flex flex-col items-center transition-all hover:border-amber-500 hover:bg-slate-800 hover:-translate-y-2">
            <div className="text-6xl mb-4 transform transition-transform group-hover:scale-110">{pet.image}</div>
            <div className="font-bold text-white text-lg mb-1">{pet.name}</div>
            <div className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded-full mb-3 ${pet.element === 'Earth' ? 'bg-emerald-900 text-emerald-400' : 'bg-cyan-900 text-cyan-400'}`}>{TRANSLATIONS[lang][`elem_${pet.element}`]}</div>
            <p className="text-[10px] text-slate-400 leading-relaxed">{pet.lore}</p>
          </button>
        ))}
      </div>
    </div>
  );
};

const DailyTasksModal = ({ tasks, progress, onClaim, onClose, lang }) => {
  return (
    <div className="absolute inset-0 bg-slate-900/95 backdrop-blur-sm z-[150] flex flex-col items-center justify-center p-4 animate-fade-in">
      <div className="w-full max-w-sm bg-[#1e1b4b] rounded-3xl border border-slate-700 p-6 shadow-2xl relative mb-24">
        <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-white"><X size={20}/></button>
        <h2 className="text-2xl font-black text-white mb-6 text-center uppercase tracking-widest flex items-center justify-center gap-2"><FileText className="text-amber-400" /> {TRANSLATIONS[lang].daily_title}</h2>
        <div className="space-y-4">
          {tasks.map((task) => {
            const isCompleted = progress[task.id] >= task.target; const isClaimed = task.claimed; 
            return (
              <div key={task.id} className="bg-slate-800/50 p-4 rounded-xl border border-white/5 flex items-center justify-between">
                <div><div className="text-sm font-bold text-white mb-1">{task.title}</div><div className="text-xs text-slate-400">{TRANSLATIONS[lang].progress}: <span className={isCompleted ? "text-green-400" : "text-amber-400"}>{progress[task.id] || 0}/{task.target}</span></div></div>
                {isClaimed ? (<div className="bg-green-500/20 text-green-400 px-3 py-1 rounded-lg text-xs font-bold flex items-center gap-1 border border-green-500/30"><Check size={12} /> {TRANSLATIONS[lang].claimed}</div>) : (<button onClick={() => onClaim(task.id)} disabled={!isCompleted} className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${isCompleted ? 'bg-amber-500 hover:bg-amber-400 text-black shadow-lg shadow-amber-500/20' : 'bg-slate-700 text-slate-500 cursor-not-allowed'}`}>{isCompleted ? TRANSLATIONS[lang].btn_claim : TRANSLATIONS[lang].btn_process}</button>)}
              </div>
            );
          })}
        </div>
        
        {/* Master Reward Banner */}
        <div className="mt-4 p-3 bg-gradient-to-r from-blue-600 to-cyan-600 rounded-xl border border-white/20 flex items-center justify-between shadow-lg">
          <span className="text-xs font-bold text-white uppercase tracking-wide">{TRANSLATIONS[lang].master_reward}</span>
          <div className="flex items-center gap-1 bg-black/20 px-2 py-1 rounded-lg border border-white/10">
             <span className="text-white font-black text-sm tracking-wider">+1</span>
             <Wallet size={16} className="text-cyan-300" />
          </div>
        </div>
      </div>
    </div>
  );
};

const GamePetSelectionModal = ({ pets, onClose, onSelect, lang, title }) => {
  return (
    <div className="absolute inset-0 bg-slate-900/95 backdrop-blur-sm z-[150] flex flex-col items-center justify-center p-4 animate-fade-in">
       <h2 className="text-2xl font-black text-white mb-4 uppercase tracking-widest">{title || TRANSLATIONS[lang].choose_fighter}</h2>
       <div className="grid grid-cols-3 gap-3 mb-8 w-full max-w-md">
          {pets.filter(p => p.isActive).map(pet => (
             <button key={pet.id} onClick={() => onSelect(pet)} className="relative aspect-square bg-slate-800 rounded-xl border-2 border-slate-700 hover:border-indigo-500 hover:bg-indigo-900/30 transition-all flex flex-col items-center justify-center group">
                <div className="text-5xl filter drop-shadow-lg group-hover:scale-110 transition-transform">{pet.image}</div>
                <div className="absolute bottom-2 text-[10px] font-bold text-white bg-black/50 px-2 py-0.5 rounded-full">{pet.name}</div>
                <div className="absolute top-2 right-2 bg-black/60 p-1 rounded-full border border-white/10"><div className="w-3 h-3 text-white">{ELEMENTS[pet.element].icon}</div></div>
             </button>
          ))}
          {pets.filter(p => p.isActive).length === 0 && (
              <div className="col-span-3 text-center text-slate-500 text-sm">
                  {TRANSLATIONS[lang].empty_pets}
              </div>
          )}
       </div>
       <button onClick={onClose} className="text-slate-500 text-sm font-bold hover:text-white transition-colors">{TRANSLATIONS[lang].cancel}</button>
    </div>
  );
};

const BuySlotModal = ({ isOpen, onClose, onBuy, lang }) => {
  if (!isOpen) return null;
  return (
      <div className="absolute inset-0 bg-slate-900/95 backdrop-blur-sm z-[150] flex flex-col items-center justify-center p-4 animate-fade-in">
          <div className="w-full max-w-sm bg-[#1e1b4b] rounded-3xl border border-slate-700 p-6 shadow-2xl relative">
              <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-white"><X size={20}/></button>
              <h2 className="text-xl font-black text-white mb-2 text-center uppercase">{TRANSLATIONS[lang].new_slot_title}</h2>
              <p className="text-slate-400 text-xs text-center mb-6">{TRANSLATIONS[lang].new_slot_desc}</p>
              
              <div className="grid grid-cols-3 gap-3">
                  {['Earth', 'Air', 'Water'].map(el => (
                      <button 
                        key={el}
                        onClick={() => onBuy(el)}
                        disabled={ELEMENTS[el].locked}
                        className={`p-4 rounded-xl border border-white/10 flex flex-col items-center gap-2 transition-all hover:bg-white/5 hover:border-white/30 ${ELEMENTS[el].locked ? 'opacity-50 grayscale cursor-not-allowed' : ''}`}
                      >
                          <div className={`text-3xl ${ELEMENTS[el].color}`}>{ELEMENTS[el].icon}</div>
                          <span className="text-[10px] font-bold uppercase text-white">{TRANSLATIONS[lang][`elem_${el}`]}</span>
                      </button>
                  ))}
              </div>
              
              <div className="mt-6 flex justify-center">
                 <div className="bg-black/30 px-4 py-2 rounded-lg border border-amber-500/30 flex items-center gap-2">
                     <span className="text-amber-400 text-sm font-bold">1000</span>
                     <CircleDollarSign size={16} className="text-amber-500" />
                 </div>
              </div>
          </div>
      </div>
  );
};

const InventoryScreen = ({ pets, inventoryItems, slots, onEquip, onUpdatePet, showToast, lang, onOpenCase, onCardClick, onUseBoost }) => {
  const [activeTab, setActiveTab] = useState('pets'); 
  const [selectedPet, setSelectedPet] = useState(null); 
  const inventoryPets = pets.filter(p => !p.isActive); 
  const filteredItems = inventoryItems.filter(item => { 
      if (activeTab === 'cases') return item.type === 'case'; 
      if (activeTab === 'boosts') return item.type === 'boost'; 
      return true; 
  });
  
  return (
    <div className="flex flex-col h-full">
       {selectedPet && <PetDetailModal pet={selectedPet} type="inventory" onClose={() => setSelectedPet(null)} onEquip={onEquip} onUpdatePet={onUpdatePet} showToast={showToast} lang={lang} />}
       <div className="px-4 pt-4 pb-2 bg-[#0f0c29]/90 backdrop-blur-xl z-20 sticky top-0 border-b border-white/5"><h1 className="text-2xl font-black text-white mb-4 flex items-center gap-2"><Backpack className="text-cyan-400" /> {TRANSLATIONS[lang].inv_title}</h1><div className="flex gap-2 bg-slate-950 p-1 rounded-xl border border-white/10"><button onClick={() => setActiveTab('pets')} className={`flex-1 py-2 rounded-lg text-xs font-bold ${activeTab === 'pets' ? 'bg-cyan-600 text-white' : 'text-slate-400'}`}>{TRANSLATIONS[lang].tab_pets}</button><button onClick={() => setActiveTab('cases')} className={`flex-1 py-2 rounded-lg text-xs font-bold ${activeTab === 'cases' ? 'bg-cyan-600 text-white' : 'text-slate-400'}`}>{TRANSLATIONS[lang].tab_cases}</button><button onClick={() => setActiveTab('boosts')} className={`flex-1 py-2 rounded-lg text-xs font-bold ${activeTab === 'boosts' ? 'bg-cyan-600 text-white' : 'text-slate-400'}`}>{TRANSLATIONS[lang].tab_boosts}</button></div></div>
       <div className="flex-1 overflow-y-auto custom-scrollbar p-4 pb-4"><div className="grid grid-cols-3 gap-x-2 gap-y-6 mt-2">
         {activeTab === 'pets' && inventoryPets.map((pet) => (<ShelfCard key={pet.id} title={pet.name} subtitle={`Lvl ${pet.level}`} rarity={pet.rarity} element={pet.element} icon={pet.image} onClick={() => setSelectedPet(pet)} />))}
         
         {(activeTab === 'cases') && filteredItems.map((item) => (
            <ShelfCard 
                key={item.id} 
                title={item.name} 
                subtitle={`${TRANSLATIONS[lang].quantity}: ${item.count}`} 
                rarity={item.rarity} 
                element={item.elementId} 
                icon={item.icon} 
                actionLabel={TRANSLATIONS[lang].btn_open} 
                onAction={() => onOpenCase(item)} 
                onClick={() => onCardClick({...item, element: item.elementId, mode: 'inventory'})}
            />
         ))}

         {(activeTab === 'boosts') && filteredItems.map((item) => (
             <ShelfCard 
                 key={item.id} 
                 title={item.name} 
                 subtitle={item.desc} 
                 rarity="Common" 
                 icon={item.icon} 
                 actionLabel={TRANSLATIONS[lang].btn_use} 
                 onAction={() => onUseBoost(item)}
             />
         ))}
         
         {activeTab === 'pets' && inventoryPets.length === 0 && <div className="col-span-3 text-center text-slate-500 text-xs">{TRANSLATIONS[lang].empty_pets}</div>}
       </div></div>
    </div>
  );
};

const HomeScreen = ({ viewPet, setViewPet, userData, onBuySlot, pets, onUnequip, onUpdatePet, showToast, onCurrencyClick, lang, onOpenQuests, hasUnclaimedQuests, onClaimGift }) => { 
  const [showBuyModal, setShowBuyModal] = useState(false); 
  const slots = userData.slots;
  const renderSlots = () => { const availablePets = [...pets.filter(p => p.isActive)]; return slots.map(slot => { const petIndex = availablePets.findIndex(p => p.element === slot.element); if (petIndex !== -1) { const pet = availablePets[petIndex]; availablePets.splice(petIndex, 1); return <ActivePetCard key={`slot-${slot.id}`} pet={pet} onClick={setViewPet} lang={lang} onClaimGift={onClaimGift} />; } else { return <EmptySlotCard key={`slot-${slot.id}`} requiredElement={slot.element} lang={lang} />; } }); };
  const handleBuyConfirm = (element) => { onBuySlot(element); setShowBuyModal(false); };
  return (
    <div className="flex flex-col h-full relative overflow-hidden bg-[#120f26]"> 
      {viewPet && <PetDetailModal pet={viewPet} type="active" onClose={() => setViewPet(null)} onUnequip={onUnequip} onUpdatePet={onUpdatePet} showToast={showToast} lang={lang} />}
      {showBuyModal && <BuySlotModal isOpen={showBuyModal} onClose={() => setShowBuyModal(false)} onBuy={handleBuyConfirm} lang={lang} />}
      <div className="absolute top-0 left-0 w-full h-2/3 bg-gradient-to-b from-indigo-900/10 to-transparent opacity-60 rounded-b-[3rem] blur-3xl -z-10" />
      
      {/* Top Bar */}
      <div className="px-4 pt-6 z-10 flex justify-between items-center mb-6 relative">
          <div className="flex items-center gap-2">
            <PillResource 
                icon={<div className="w-5 h-5 rounded-full bg-amber-200 border-2 border-amber-500" />} 
                value={userData.balance} 
                button={<Plus size={16} strokeWidth={4}/>}
                onClick={() => onCurrencyClick('Coins')}
            />
          </div>
          
          <div className="flex items-center gap-2">
            <PillResource 
                icon={<div className="w-5 h-5 rounded-full bg-cyan-200 border-2 border-cyan-500" />} 
                value={userData.ton.toFixed(3)} 
                button={<Wallet size={16}/>} 
                isBlue={true}
                onClick={() => onCurrencyClick('TON')}
            />
          </div>

          <div className="absolute right-4 top-20">
             <button onClick={onOpenQuests} className="w-12 h-12 bg-transparent border-2 border-[#3b3561] rounded-full flex items-center justify-center text-amber-500 hover:text-white transition-colors relative">
                <FileText size={24} fill="currentColor" className="opacity-80"/>
                {hasUnclaimedQuests && <div className="absolute top-0 right-0 w-3 h-3 bg-red-500 rounded-full border border-[#1e1b4b] animate-pulse" />}
             </button>
          </div>
      </div>

      <div className="flex-1 px-4 overflow-y-auto pb-4 pt-4 mt-2">
          {/* Active Squad Header */}
          <div className="flex items-center gap-2 mb-4">
              <Swords className="text-amber-500" size={20} fill="currentColor" />
              <h2 className="text-xl font-black text-white uppercase tracking-wide">{TRANSLATIONS[lang].active_squad}</h2>
          </div>
          
          {/* Slots Grid */}
          <div className="grid grid-cols-3 gap-4">
              {renderSlots()}
              {slots.length < 9 && (<BuyNewSlotCard onClick={() => setShowBuyModal(true)} lang={lang} />)}
          </div>
          
          {/* Arena Banner */}
          <div className="mt-8 relative overflow-hidden bg-gradient-to-r from-[#2c2069] to-[#4c2e8a] rounded-2xl p-6 flex items-center justify-between border border-white/5 shadow-xl">
             <div className="z-10 relative">
                 <div className="text-white font-black text-xl mb-1">{TRANSLATIONS[lang].arena_wait}</div>
                 <div className="text-indigo-200 text-xs max-w-[150px] leading-relaxed opacity-80">{TRANSLATIONS[lang].arena_wait_desc}</div>
             </div>
             <Trophy size={64} className="text-amber-400 drop-shadow-lg transform rotate-12" strokeWidth={1.5} />
             <div className="absolute top-0 right-0 w-32 h-32 bg-purple-500/20 rounded-full blur-2xl -mr-10 -mt-10 pointer-events-none" />
          </div>
      </div>
    </div>
  );
};

const ShopScreen = ({ userData, onBuyCurrency, onBuyCase, onBuyBoost, initialSubTab, lang, onCurrencyClick }) => {
  const [activeTab, setActiveTab] = useState(initialSubTab || 'cases'); 
  const [activeElement, setActiveElement] = useState('Earth');
  const [selectedCase, setSelectedCase] = useState(null); 
  
  useEffect(() => {
    if (initialSubTab) setActiveTab(initialSubTab);
  }, [initialSubTab]);
  
  const CASES_CONFIG = [ 
    { rarity: 'Common', name: 'Beginner', price: 100, currencyType: 'Coins' }, 
    { rarity: 'Rare', name: 'Seeker', price: 5, currencyType: 'TON' }, 
    { rarity: 'Epic', name: 'Master', price: 15, currencyType: 'TON' }, 
    { rarity: 'Legendary', name: 'Legend', price: 5000, currencyType: 'Coins', locked: true }, 
    { rarity: 'Mythical', name: 'Deity', price: 10000, currencyType: 'Coins', locked: true } 
  ];
  
  const CURRENCY_CONFIG = [
      { id: 'pack1', name: 'Small Sack', amount: 500, price: 0.5, icon: '🪙', type: 'Coins', color: 'from-amber-600 to-amber-900' },
      { id: 'pack2', name: 'Medium Sack', amount: 2500, price: 2.0, icon: '🪙', type: 'Coins', color: 'from-amber-600 to-orange-900' },
      { id: 'pack3', name: 'Large Chest', amount: 10000, price: 7.5, icon: '🪙', type: 'Coins', color: 'from-red-600 to-amber-600' },
  ];

  const BOOSTS_CONFIG = [ 
      { id: 101, type: 'boost', name: 'Small XP', xp: '+100 XP', value: 100, price: 50, icon: '🧪' }, 
      { id: 102, type: 'boost', name: 'Medium XP', xp: '+200 XP', value: 200, price: 100, icon: '⚗️' }, 
      { id: 103, type: 'boost', name: 'Large XP', xp: '+500 XP', value: 500, price: 250, icon: '🔮' }, 
      { id: 104, type: 'boost', name: 'Mega XP', xp: '+1000 XP', value: 1000, price: 500, icon: '📖' } 
  ];
  
  const handleCaseAction = (title, price, currencyType, rarity, element) => {
      onBuyCase({ name: title, price, currencyType, rarity, elementId: element });
  };

  const renderIcon = (type) => {
      return type === 'TON' ? <Wallet size={12} className="text-cyan-400" /> : <CircleDollarSign size={12} className="text-amber-400" />;
  };

  const renderPrice = (price, type) => {
      return type === 'TON' ? `${price} TON` : price;
  };

  const handleCardClick = (item, rarity) => {
      if (item.locked) return;
      setSelectedCase({ ...item, rarity, elementId: activeElement, price: item.price, currencyType: item.currencyType });
  };

  return (
    <div className="flex flex-col h-full">
      {selectedCase && <CasePreviewModal caseItem={selectedCase} onClose={() => setSelectedCase(null)} onBuy={() => { handleCaseAction(selectedCase.name, selectedCase.price, selectedCase.currencyType, selectedCase.rarity, selectedCase.element); setSelectedCase(null); }} lang={lang} />}
      <div className="px-4 pt-4 pb-2 bg-[#0f0c29]/90 backdrop-blur-xl z-20 sticky top-0 border-b border-white/5">
        
        {/* ADDED: Resource Bar in Shop */}
        <div className="flex justify-between items-center mb-4 pt-2">
            <div className="flex items-center gap-2">
              <PillResource 
                  icon={<div className="w-5 h-5 rounded-full bg-amber-200 border-2 border-amber-500" />} 
                  value={userData.balance} 
                  button={<Plus size={16} strokeWidth={4}/>}
                  onClick={() => onCurrencyClick && onCurrencyClick('Coins')}
              />
            </div>
            <div className="flex items-center gap-2">
              <PillResource 
                  icon={<div className="w-5 h-5 rounded-full bg-cyan-200 border-2 border-cyan-500" />} 
                  value={userData.ton.toFixed(3)} 
                  button={<Wallet size={16}/>} 
                  isBlue={true}
                  onClick={() => onCurrencyClick && onCurrencyClick('TON')}
              />
            </div>
        </div>

        <h1 className="text-2xl font-black text-white mb-4 flex items-center gap-2"><ShoppingBag className="text-amber-400" /> {TRANSLATIONS[lang].shop_title}</h1>
        
        <div className="flex gap-2 bg-slate-950 p-1 rounded-xl border border-white/10">
            <button onClick={() => setActiveTab('cases')} className={`flex-1 py-2 rounded-lg text-sm font-bold transition-all ${activeTab === 'cases' ? 'bg-amber-500 text-black shadow-lg' : 'text-slate-400 hover:text-white'}`}>{TRANSLATIONS[lang].tab_cases}</button>
            <button onClick={() => setActiveTab('boosts')} className={`flex-1 py-2 rounded-lg text-sm font-bold transition-all ${activeTab === 'boosts' ? 'bg-fuchsia-500 text-white shadow-lg' : 'text-slate-400 hover:text-white'}`}>{TRANSLATIONS[lang].tab_boosts}</button>
            <button onClick={() => setActiveTab('currency')} className={`flex-1 py-2 rounded-lg text-sm font-bold transition-all ${activeTab === 'currency' ? 'bg-emerald-500 text-white shadow-lg' : 'text-slate-400 hover:text-white'}`}>{TRANSLATIONS[lang].tab_currency}</button>
        </div>
        
        {activeTab === 'cases' && (
            <div className="flex gap-2 mt-3 pb-1 w-full">
                {Object.values(ELEMENTS).map((el) => (
                    <button 
                        key={el.id} 
                        onClick={() => !el.locked && setActiveElement(el.id)} 
                        className={`flex-1 flex items-center justify-center gap-2 px-2 py-2 rounded-lg border transition-all duration-300 text-xs font-bold uppercase tracking-wider
                            ${activeElement === el.id ? `${el.buttonBg} ${el.border} text-white shadow-lg` : 'bg-slate-800/50 border-transparent text-slate-500 hover:bg-slate-800'}
                            ${el.locked ? 'opacity-50 cursor-not-allowed grayscale' : ''}
                        `}
                    >
                        <div className="w-3.5 h-3.5">{el.icon}</div>
                        <span>{TRANSLATIONS[lang][`elem_${el.id}`]}</span>
                    </button>
                ))}
            </div>
        )}
      </div>
      
      <div className="flex-1 overflow-y-auto custom-scrollbar p-4 pb-4">
        <div className="grid grid-cols-3 gap-x-2 gap-y-6 mt-2">
          
          {activeTab === 'cases' && CASES_CONFIG.map((item, i) => {
              const rarityKey = item.rarity;
              return (
                <ShelfCard 
                    key={i} 
                    title={`${TRANSLATIONS[lang].case_prefix} ${TRANSLATIONS[lang][`elem_${activeElement}`]}`} 
                    subtitle={item.rarity} 
                    rarity={rarityKey} 
                    element={activeElement} 
                    price={renderPrice(item.price, item.currencyType)} 
                    actionLabel={item.locked ? TRANSLATIONS[lang].unavailable : null}
                    currencyIcon={renderIcon(item.currencyType)}
                    isLocked={item.locked} 
                    onAction={() => handleCaseAction(item.name, item.price, item.currencyType, rarityKey, activeElement)}
                    onClick={() => handleCardClick(item, rarityKey)}
                />
              );
          })}
          
          {activeTab === 'boosts' && BOOSTS_CONFIG.map((item, i) => (
              <ShelfCard 
                  key={i} 
                  title={item.name} 
                  subtitle={item.xp} 
                  rarity="Common" 
                  icon={item.icon} 
                  price={item.price} 
                  currencyIcon={<CircleDollarSign size={12} className="text-amber-400" />}
                  isLocked={false} 
                  onAction={() => onBuyBoost && onBuyBoost(item)} 
              />
          ))}
          
          {activeTab === 'currency' && CURRENCY_CONFIG.map((item, i) => (
              <div key={i} className={`relative w-full h-auto rounded-2xl p-3 flex flex-col items-center justify-between overflow-hidden shadow-xl bg-gradient-to-br ${item.color} border border-white/10 group`}>
                  <div className="text-4xl mb-2">{item.icon}</div>
                  <div className="text-center mb-2">
                      <h3 className="text-[10px] font-bold leading-tight uppercase text-white">{item.name}</h3>
                      <p className="text-[9px] text-white/70 font-mono mt-0.5">+{item.amount}</p>
                  </div>
                  <button onClick={() => onBuyCurrency(item.amount)} className="w-full py-1.5 rounded-lg bg-white/20 hover:bg-white/30 text-[10px] font-bold text-white flex items-center justify-center gap-1 transition-colors">
                     {item.price} TON <Wallet size={10}/>
                  </button>
              </div>
          ))}
        </div>
      </div>
    </div>
  );
};

const SettingsScreen = ({ lang, setLang }) => {
  return (
    <div className="p-6 pt-10">
       <h2 className="text-3xl font-black text-white mb-8 flex items-center gap-3"><Settings className="text-slate-400"/> {TRANSLATIONS[lang].settings_title}</h2>
       
       <div className="space-y-4">
           <div className="bg-slate-800/50 p-4 rounded-2xl border border-white/5 flex items-center justify-between">
               <div className="flex items-center gap-4">
                   <div className="p-3 bg-indigo-500/20 rounded-xl text-indigo-400"><Volume2 size={24} /></div>
                   <div><div className="font-bold text-white">{TRANSLATIONS[lang].sound}</div><div className="text-xs text-slate-400">{TRANSLATIONS[lang].sound_desc}</div></div>
               </div>
               <div className="w-12 h-6 bg-slate-700 rounded-full relative"><div className="absolute right-1 top-1 w-4 h-4 bg-white rounded-full shadow-sm" /></div>
           </div>

           <div className="bg-slate-800/50 p-4 rounded-2xl border border-white/5 flex items-center justify-between">
               <div className="flex items-center gap-4">
                   <div className="p-3 bg-emerald-500/20 rounded-xl text-emerald-400"><Languages size={24} /></div>
                   <div><div className="font-bold text-white">{TRANSLATIONS[lang].lang_title}</div><div className="text-xs text-slate-400">{TRANSLATIONS[lang].lang_desc}</div></div>
               </div>
               <button onClick={() => setLang(prev => prev === 'RU' ? 'EN' : 'RU')} className="px-4 py-2 bg-white/10 rounded-lg font-bold text-xs hover:bg-white/20 transition-colors">{lang}</button>
           </div>
           
           <div className="bg-slate-800/50 p-4 rounded-2xl border border-white/5 flex items-center justify-between">
               <div className="flex items-center gap-4">
                   <div className="p-3 bg-cyan-500/20 rounded-xl text-cyan-400"><Send size={24} /></div>
                   <div><div className="font-bold text-white">{TRANSLATIONS[lang].tg_title}</div><div className="text-xs text-slate-400">{TRANSLATIONS[lang].tg_desc}</div></div>
               </div>
               <button className="w-8 h-8 flex items-center justify-center bg-cyan-500 rounded-full text-white"><ChevronRight size={16} /></button>
           </div>
       </div>
       
       <div className="mt-12 text-center text-slate-600 text-xs font-mono">v1.2.4 Beta Build • HuntApp</div>
    </div>
  );
};

// --- 8. MAIN APP ---

export default function HuntApp() {
  const [activeTab, setActiveTab] = useState('home');
  const [lang, setLang] = useState('RU');
  const [pets, setPets] = useState(INITIAL_PETS);
  const [userData, setUserData] = useState(INITIAL_USER_DATA);
  const [inventoryItems, setInventoryItems] = useState(INVENTORY_DATA);
  const [gameActive, setGameActive] = useState(false);
  const [pvpActive, setPvpActive] = useState(false);
  const [selectedGamePetId, setSelectedGamePetId] = useState(null); 
  const [showGameSelection, setShowGameSelection] = useState(false);
  const [selectionMode, setSelectionMode] = useState(null);
  const [shopSubTab, setShopSubTab] = useState('cases'); 
  const [showDailyTasks, setShowDailyTasks] = useState(false);
  const [dailyProgress, setDailyProgress] = useState({ levelUp: 0, adventure: 0, pvp: 0 });
  const [claimedTasks, setClaimedTasks] = useState({});
  const [showStarterSelection, setShowStarterSelection] = useState(true);
  const [namingPet, setNamingPet] = useState(null);
  const [homeViewPet, setHomeViewPet] = useState(null);
  const [selectedCase, setSelectedCase] = useState(null); 
  const [selectedBoostItem, setSelectedBoostItem] = useState(null);

  const DAILY_TASKS = [
      { id: 'levelUp', title: 'Level Up a Pet', target: 1, claimed: claimedTasks['levelUp'] },
      { id: 'adventure', title: 'Play Adventure', target: 1, claimed: claimedTasks['adventure'] },
      { id: 'pvp', title: 'Win a PvP Battle', target: 1, claimed: claimedTasks['pvp'] }
  ];

  // Gift Timer Logic
  useEffect(() => {
    const interval = setInterval(() => {
        const now = Date.now();
        setPets(prevPets => prevPets.map(pet => {
            // Check if pet is active and gift is not ready, and time has passed
            // If nextGiftTime is undefined, set it to now + 30 mins
            const nextTime = pet.nextGiftTime || (now + 1800000);
            
            if (pet.isActive && !pet.giftReady && now >= nextTime) {
                return { ...pet, giftReady: true, nextGiftTime: nextTime };
            }
            if (!pet.nextGiftTime) {
                return { ...pet, nextGiftTime: nextTime };
            }
            return pet;
        }));
    }, 1000); // Check every second

    return () => clearInterval(interval);
  }, []);

  const handleClaimGift = (e, pet) => {
    e.stopPropagation(); // Prevent opening pet detail
    
    // RNG for reward
    const rand = Math.random();
    let rewardType = 'coins';
    let rewardAmount = 0;
    
    if (rand < 0.7) {
        // 70% Coins
        rewardType = 'coins';
        rewardAmount = Math.floor(Math.random() * 150) + 50; // 50-200 coins
        setUserData(prev => ({ ...prev, balance: prev.balance + rewardAmount }));
        showToast(`${TRANSLATIONS[lang].msg_gift_claimed} ${rewardAmount} ${TRANSLATIONS[lang].msg_gift_coins}`, 'success');
    } else if (rand < 0.95) {
        // 25% TON
        rewardType = 'ton';
        rewardAmount = (Math.random() * 0.005 + 0.001).toFixed(4); // 0.001 - 0.006 TON
        setUserData(prev => ({ ...prev, ton: prev.ton + parseFloat(rewardAmount) }));
        showToast(`${TRANSLATIONS[lang].msg_gift_claimed} ${rewardAmount} ${TRANSLATIONS[lang].msg_gift_ton}`, 'success');
    } else {
        // 5% Case
        rewardType = 'case';
        const elements = ['Earth', 'Air', 'Water'];
        const randomElement = elements[Math.floor(Math.random() * elements.length)];
        const newCase = {
            id: Date.now(),
            type: 'case',
            name: `${TRANSLATIONS[lang].case_prefix} ${TRANSLATIONS[lang][`elem_${randomElement}`]}`,
            rarity: 'Common',
            count: 1,
            icon: <Box className={ELEMENTS[randomElement].color} />,
            desc: 'Gift Drop',
            elementId: randomElement
        };
        
        // Add to inventory
        const existingIndex = inventoryItems.findIndex(item => item.type === 'case' && item.rarity === 'Common' && item.elementId === randomElement);
        if (existingIndex !== -1) {
            setInventoryItems(prev => prev.map((item, index) => 
                index === existingIndex ? { ...item, count: item.count + 1 } : item
            ));
        } else {
            setInventoryItems(prev => [...prev, newCase]);
        }
        showToast(`${TRANSLATIONS[lang].msg_gift_claimed} ${TRANSLATIONS[lang].msg_gift_case}`, 'success');
    }

    // Reset Gift Timer (30 minutes)
    setPets(prev => prev.map(p => 
        p.id === pet.id ? { ...p, giftReady: false, nextGiftTime: Date.now() + 1800000 } : p
    ));
  };

  const handleClaimTask = (taskId) => {
      if (dailyProgress[taskId] >= 1 && !claimedTasks[taskId]) {
          setUserData(prev => ({ ...prev, balance: prev.balance + 500 }));
          setClaimedTasks(prev => ({ ...prev, [taskId]: true }));
          showToast(`${TRANSLATIONS[lang].reward}: 500 Coins!`);
          
          const allClaimed = DAILY_TASKS.every(t => t.id === taskId || claimedTasks[t.id]);
          if (allClaimed) {
              setTimeout(() => {
                  setUserData(prev => ({ ...prev, ton: prev.ton + 1 }));
                  showToast(TRANSLATIONS[lang].msg_all_quests_completed, 'success');
              }, 500);
          }
      }
  };

  const showToast = (msg, type='info') => {
     const toast = document.createElement('div');
     toast.className = `fixed top-4 left-1/2 transform -translate-x-1/2 px-6 py-3 rounded-2xl shadow-2xl z-[250] font-bold text-sm animate-bounce-in flex items-center gap-2 ${type === 'error' ? 'bg-red-500 text-white' : (type === 'success' ? 'bg-green-500 text-white' : 'bg-white text-black')}`;
     toast.innerHTML = `<span>${type === 'success' ? '🎉' : (type === 'error' ? '⚠️' : 'ℹ️')}</span> ${msg}`;
     document.body.appendChild(toast);
     setTimeout(() => { toast.classList.add('opacity-0', 'translate-y-[-20px]'); setTimeout(() => toast.remove(), 300); }, 3000);
  };

  const handleUseBoost = (item) => {
      if (item.count <= 0) return;
      if (pets.filter(p => p.isActive).length === 0) {
          showToast("No active pets to boost!", "error");
          return;
      }
      setSelectedBoostItem(item);
  };

  const handleBoostConfirm = (pet) => {
      if (!selectedBoostItem) return;
      
      const xpGain = selectedBoostItem.xpValue || 100;
      
      let newExp = (pet.exp || 0) + xpGain;
      let newLevel = pet.level;
      let newMaxExp = pet.maxExp || (100 + (pet.level - 1) * 50);
      let levelsGained = 0;

      while (newExp >= newMaxExp) {
          newExp -= newMaxExp;
          newLevel++;
          levelsGained++;
          newMaxExp = 100 + (newLevel - 1) * 50;
      }
      
      const updatedStats = { ...pet.stats };
      if (levelsGained > 0) {
          updatedStats.str += 2 * levelsGained;
          updatedStats.hp += 5 * levelsGained;
          updatedStats.sta += 2 * levelsGained;
          updatedStats.spd += 1 * levelsGained;
      }

      const updatedPet = { 
          ...pet, 
          level: newLevel, 
          exp: newExp, 
          maxExp: newMaxExp,
          stats: updatedStats 
      };

      setPets(prev => prev.map(p => p.id === pet.id ? updatedPet : p));

      setInventoryItems(prev => prev.map(i => 
          i.id === selectedBoostItem.id ? { ...i, count: i.count - 1 } : i
      ).filter(i => i.count > 0));

      showToast(`${pet.name} +${xpGain} XP!`);
      if (levelsGained > 0) {
          showToast(`LEVEL UP! ${newLevel} 🚀`, 'success');
          if (newLevel >= 2) setDailyProgress(prev => ({ ...prev, levelUp: 1 }));
      }

      setSelectedBoostItem(null);
  };

  const handleUpdatePet = (updatedPet) => { setPets(prev => prev.map(p => p.id === updatedPet.id ? updatedPet : p)); };
  const handleBuySlot = (elementId) => { if (userData.balance >= 1000) { setUserData(prev => ({ ...prev, balance: prev.balance - 1000, slots: [...prev.slots, { id: Date.now(), element: elementId }] })); showToast(TRANSLATIONS[lang].msg_slot_buy); } else { showToast(TRANSLATIONS[lang].msg_no_money, "error"); } };
  const handleEquipPet = (petToEquip) => { const availableSlots = userData.slots.filter(s => s.element === petToEquip.element); const activePetsOfSameType = pets.filter(p => p.isActive && p.element === petToEquip.element); if (activePetsOfSameType.length < availableSlots.length) { setPets(prev => prev.map(p => p.id === petToEquip.id ? { ...p, isActive: true } : p)); showToast(`${petToEquip.name} ${TRANSLATIONS[lang].msg_equipped}`); } else { showToast(TRANSLATIONS[lang].msg_no_space, "error"); } };
  const handleUnequipPet = (petToUnequip) => { setPets(prev => prev.map(p => p.id === petToUnequip.id ? { ...p, isActive: false } : p)); if (selectedGamePetId === petToUnequip.id) { setSelectedGamePetId(null); } showToast(`${petToUnequip.name} ${TRANSLATIONS[lang].msg_unequipped}`); };
  const handlePetSelectForGame = (pet) => { setSelectedGamePetId(pet.id); setShowGameSelection(false); if (selectionMode === 'sprint') { setGameActive(true); } else if (selectionMode === 'pvp') { setPvpActive(true); } setSelectionMode(null); };
  const handleBattleStartClick = () => { const activeGamePet = pets.find(p => p.id === selectedGamePetId && p.isActive); if (activeGamePet) { setGameActive(true); } else { setSelectionMode('sprint'); setShowGameSelection(true); } };
  const handlePvPStartClick = () => { const activeGamePet = pets.find(p => p.id === selectedGamePetId && p.isActive); if (activeGamePet) { setPvpActive(true); } else { setSelectionMode('pvp'); setShowGameSelection(true); } };
  const handleChangeFighter = () => { setShowGameSelection(true); };
  const handleGameReward = (reward, source) => { setUserData(prev => ({ ...prev, balance: prev.balance + reward })); showToast(`${TRANSLATIONS[lang].reward}: ${reward}!`); setGameActive(false); setPvpActive(false); if (source === 'sprint') { setDailyProgress(prev => ({ ...prev, adventure: 1 })); } if (source === 'pvp' && reward > 0) { setDailyProgress(prev => ({ ...prev, pvp: 1 })); } };
  const currentSelectedPet = pets.find(p => p.id === selectedGamePetId);

  const handleBuyCase = (caseItem) => {
      const price = caseItem.price;
      const currency = caseItem.currencyType;
      let enoughFunds = false;
      if (currency === 'Coins' && userData.balance >= price) {
          setUserData(prev => ({ ...prev, balance: prev.balance - price }));
          enoughFunds = true;
      } else if (currency === 'TON' && userData.ton >= price) {
          setUserData(prev => ({ ...prev, ton: prev.ton - price }));
          enoughFunds = true;
      }

      if (enoughFunds) {
          const existingIndex = inventoryItems.findIndex(item => item.type === 'case' && item.rarity === caseItem.rarity && item.elementId === caseItem.elementId);
          
          if (existingIndex !== -1) {
              setInventoryItems(prev => prev.map((item, index) => 
                  index === existingIndex ? { ...item, count: item.count + 1 } : item
              ));
          } else {
              const newCase = {
                  id: Date.now(),
                  type: 'case',
                  name: `${TRANSLATIONS[lang].case_prefix} ${TRANSLATIONS[lang][`elem_${caseItem.elementId}`]}`,
                  rarity: caseItem.rarity,
                  count: 1,
                  icon: <Box className={ELEMENTS[caseItem.elementId].color} />,
                  desc: caseItem.name,
                  elementId: caseItem.elementId
              };
              setInventoryItems(prev => [...prev, newCase]);
          }
          showToast(`${TRANSLATIONS[lang].msg_purchased}: ${caseItem.rarity} ${TRANSLATIONS[lang].case_prefix}`);
      } else {
          showToast(TRANSLATIONS[lang].msg_no_money, 'error');
      }
  };

  const handleBuyBoost = (boostItem) => {
    if (userData.balance >= boostItem.price) {
        setUserData(prev => ({ ...prev, balance: prev.balance - boostItem.price }));
        
        const existingIndex = inventoryItems.findIndex(item => item.name === boostItem.name);
        if (existingIndex !== -1) {
             setInventoryItems(prev => prev.map((item, idx) => idx === existingIndex ? {...item, count: item.count + 1} : item));
        } else {
             setInventoryItems(prev => [...prev, {
                 id: Date.now(),
                 type: 'boost',
                 name: boostItem.name,
                 rarity: 'Common',
                 count: 1,
                 icon: boostItem.icon,
                 desc: boostItem.xp,
                 xpValue: boostItem.value
             }]);
        }
        showToast(`${TRANSLATIONS[lang].msg_purchased} ${boostItem.name}!`);
    } else {
        showToast(TRANSLATIONS[lang].msg_no_money, 'error');
    }
  };

  const handleOpenInventoryCase = (item) => {
      if (item.count <= 0) return;
      setSelectedCase(null);

      setInventoryItems(prev => prev.map(i => 
          i.id === item.id ? { ...i, count: i.count - 1 } : i
      ).filter(i => i.count > 0));

      const petsPool = PET_TEMPLATES[item.elementId][item.rarity];
      const randomPetTemplate = petsPool[Math.floor(Math.random() * petsPool.length)];
      
      const newPet = {
          id: Date.now().toString(),
          name: randomPetTemplate.name,
          element: item.elementId,
          rarity: item.rarity,
          level: 1,
          gen: 1,
          stats: randomPetTemplate.stats || { str: 10, hp: 100, sta: 100, spd: 10 }, 
          exp: 0,
          maxExp: 100,
          hunger: 100,
          mood: 100,
          image: randomPetTemplate.image,
          isActive: false,
          giftReady: false,
          nextGiftTime: "04:00",
          lore: ""
      };

      setNamingPet(newPet);
      showToast(`${TRANSLATIONS[lang].msg_case_opened} ${newPet.name}!`);
  };

  const handleSelectStarter = (pet) => {
    setNamingPet(pet);
  };

  const handleNameConfirm = (name) => {
      if (!namingPet) return;
      const finalPet = { ...namingPet, name };
      const isStarter = pets.length === 0;
      setPets(prev => [...prev, finalPet]);
      
      if (isStarter) {
          setUserData(prev => ({
            ...prev,
            slots: [{ id: Date.now(), element: finalPet.element }]
          }));
          setShowStarterSelection(false);
          showToast(`${name} selected!`);
      } else {
          showToast(`${TRANSLATIONS[lang].msg_purchased}. Welcome, ${name}!`);
      }
      setNamingPet(null);
  };

  const handleCurrencyPurchase = (amount) => { setUserData(prev => ({ ...prev, balance: prev.balance + amount })); showToast(`${TRANSLATIONS[lang].msg_purchased} ${amount} coins!`); };
  
  const handleCurrencyClickFromHome = () => {
      setActiveTab('shop');
      setShopSubTab('currency');
  };

  const handleNavClick = (tab) => {
      if (showDailyTasks) setShowDailyTasks(false);
      if (tab === 'home' && activeTab === 'home' && homeViewPet) {
          setHomeViewPet(null); 
      } else {
          setActiveTab(tab);
      }
  };
  
  const hasUnclaimedQuests = Object.values(claimedTasks).filter(Boolean).length < DAILY_TASKS.length;

  return (
    <div className="min-h-screen bg-[conic-gradient(at_top_left,_var(--tw-gradient-stops))] from-slate-900 via-[#240b36] to-slate-900 font-sans select-none flex justify-center text-white">
      <div className="w-full max-w-md bg-transparent shadow-2xl h-[100dvh] relative flex flex-col overflow-hidden">
        
        {/* --- MODALS LAYER --- */}
        {gameActive && currentSelectedPet && (
          <PetSprintGame 
            pet={currentSelectedPet} 
            onClose={() => setGameActive(false)} 
            onReward={(r) => handleGameReward(r, 'sprint')} 
            onReselect={handleChangeFighter} 
            lang={lang} 
          />
        )}

        {pvpActive && currentSelectedPet && (
           <PetPvPGame
              pet1={currentSelectedPet}
              pet2={PET_TEMPLATES[currentSelectedPet.element][currentSelectedPet.rarity][0] || STARTER_PETS[0]} 
              onClose={() => setPvpActive(false)}
              onReward={(r) => handleGameReward(r, 'pvp')}
              lang={lang}
           />
        )}

        {showDailyTasks && <DailyTasksModal tasks={DAILY_TASKS} progress={dailyProgress} onClaim={handleClaimTask} onClose={() => setShowDailyTasks(false)} lang={lang} />}

        {namingPet && <PetNamingModal pet={namingPet} onConfirm={handleNameConfirm} lang={lang} />}

        {pets.length === 0 && showStarterSelection && !namingPet && (
           <StarterSelectionScreen onSelect={handleSelectStarter} lang={lang} />
        )}

        {showGameSelection && (
           <GamePetSelectionModal pets={pets} onClose={() => setShowGameSelection(false)} onSelect={handlePetSelectForGame} lang={lang} />
        )}

        {selectedBoostItem && (
           <GamePetSelectionModal 
                pets={pets} 
                onClose={() => setSelectedBoostItem(null)} 
                onSelect={handleBoostConfirm} 
                lang={lang} 
                title={TRANSLATIONS[lang].choose_pet_boost}
           />
        )}

        {/* --- MAIN CONTENT --- */}
        <div className="flex-1 relative z-0 h-full overflow-hidden">
          {activeTab === 'home' && (
            <HomeScreen 
              viewPet={homeViewPet} 
              setViewPet={setHomeViewPet} 
              userData={userData} 
              onBuySlot={handleBuySlot} 
              pets={pets} 
              onUnequip={handleUnequipPet} 
              onUpdatePet={handleUpdatePet} 
              showToast={showToast} 
              onCurrencyClick={handleCurrencyClickFromHome} 
              lang={lang} 
              onOpenQuests={() => setShowDailyTasks(true)}
              hasUnclaimedQuests={hasUnclaimedQuests}
              onClaimGift={handleClaimGift}
            />
          )}
          {activeTab === 'shop' && (
            <ShopScreen 
              userData={userData} 
              onBuyCurrency={handleCurrencyPurchase} 
              onBuyCase={handleBuyCase} 
              onBuyBoost={handleBuyBoost}
              initialSubTab={shopSubTab} 
              lang={lang} 
              onCurrencyClick={handleCurrencyClickFromHome}
            />
          )}
          {activeTab === 'battle' && (
            <div className="p-6 flex flex-col items-center h-full pt-20 relative overflow-hidden">
              <div className="absolute top-0 left-0 w-full h-1/2 bg-gradient-to-b from-rose-900/20 to-transparent blur-3xl -z-10" />
              <Swords size={64} className="text-rose-500 mb-4 drop-shadow-[0_0_15px_rgba(244,63,94,0.5)] animate-pulse-slow" />
              <h1 className="text-4xl font-black italic text-white mb-2 tracking-tight uppercase">{TRANSLATIONS[lang].arena_title}</h1>
              <p className="text-rose-200/70 mb-12 text-center max-w-xs text-sm font-medium">{TRANSLATIONS[lang].arena_subtitle}</p>
              
              <div className="w-full grid gap-4">
                <button onClick={handleBattleStartClick} className="group relative w-full h-24 bg-gradient-to-r from-indigo-600 to-blue-600 rounded-2xl overflow-hidden shadow-lg hover:scale-[1.02] transition-all border border-white/10">
                    <div className="absolute inset-0 bg-[url('https://images.unsplash.com/photo-1518709268805-4e9042af9f23?q=80&w=2068&auto=format&fit=crop')] bg-cover opacity-40 group-hover:scale-110 transition-transform duration-700" />
                    <div className="relative z-10 flex items-center h-full px-6 justify-between">
                        <div className="text-left">
                            <h3 className="font-black text-2xl italic text-white">{TRANSLATIONS[lang].mode_adventure}</h3>
                            <p className="text-xs text-indigo-100 font-medium">{TRANSLATIONS[lang].mode_adventure_desc}</p>
                        </div>
                        <Play size={32} className="text-white drop-shadow-md" fill="white" />
                    </div>
                </button>

                <button onClick={handlePvPStartClick} className="group relative w-full h-24 bg-gradient-to-r from-rose-600 to-orange-600 rounded-2xl overflow-hidden shadow-lg hover:scale-[1.02] transition-all border border-white/10">
                    <div className="absolute inset-0 bg-[url('https://images.unsplash.com/photo-1542751371-adc38448a05e?q=80&w=2070&auto=format&fit=crop')] bg-cover opacity-40 group-hover:scale-110 transition-transform duration-700" />
                    <div className="relative z-10 flex items-center h-full px-6 justify-between">
                        <div className="text-left">
                            <h3 className="font-black text-2xl italic text-white">{TRANSLATIONS[lang].mode_pvp}</h3>
                            <p className="text-xs text-rose-100 font-medium">{TRANSLATIONS[lang].mode_pvp_desc}</p>
                        </div>
                        <Swords size={32} className="text-white drop-shadow-md" />
                    </div>
                </button>
              </div>
              
              {currentSelectedPet && (
                  <div className="mt-8 flex items-center gap-3 bg-slate-800/50 px-4 py-2 rounded-full border border-white/10 backdrop-blur-md animate-fade-in">
                      <span className="text-slate-400 text-xs font-bold uppercase">{TRANSLATIONS[lang].choose_fighter}:</span>
                      <span className="text-white font-bold flex items-center gap-1">{currentSelectedPet.image} {currentSelectedPet.name}</span>
                      <button onClick={handleChangeFighter} className="bg-white/10 p-1 rounded-full hover:bg-white/20"><RefreshCw size={12}/></button>
                  </div>
              )}
            </div>
          )}
          {activeTab === 'inventory' && (
            <InventoryScreen 
                pets={pets} 
                inventoryItems={inventoryItems} 
                slots={userData.slots} 
                onEquip={handleEquipPet} 
                onUpdatePet={handleUpdatePet} 
                showToast={showToast} 
                lang={lang} 
                onOpenCase={handleOpenInventoryCase}
                onCardClick={setSelectedCase}
                onUseBoost={handleUseBoost}
            />
          )}
          {activeTab === 'settings' && <SettingsScreen lang={lang} setLang={setLang} />}
        </div>

        {/* --- BOTTOM NAVIGATION --- */}
        <div className="bg-[#1a1b2e] rounded-t-[2.5rem] p-4 flex justify-around items-center z-50 shadow-[0_-5px_30px_rgba(0,0,0,0.6)] border-t border-white/5 pb-8 relative mt-auto">
           <NavIcon active={activeTab === 'shop'} onClick={() => handleNavClick('shop')} icon={<ShoppingBag />} />
           <NavIcon active={activeTab === 'inventory'} onClick={() => handleNavClick('inventory')} icon={<Backpack />} />
           
           <div className="relative -top-8">
              <NavIcon center active={activeTab === 'home'} onClick={() => handleNavClick('home')} icon={<Home />} />
           </div>

           <NavIcon active={activeTab === 'battle'} onClick={() => handleNavClick('battle')} icon={<Swords />} />
           <NavIcon active={activeTab === 'settings'} onClick={() => handleNavClick('settings')} icon={<Settings />} />
        </div>
      </div>
    </div>
  );
}