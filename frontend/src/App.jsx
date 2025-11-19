import React, { useState, useEffect, useRef } from 'react';
import { TonConnectButton, useTonAddress, useTonConnectUI } from '@tonconnect/ui-react';
import {
  Home, ShoppingBag, Swords, Backpack, Settings, Wind, Mountain, Zap, Clock,
  Utensils, Shield, ChevronRight, Volume2, VolumeX, Globe, Send, Gift, Trophy,
  Plus, Sparkles, Gamepad2, Dumbbell, Heart, Box, Languages, Lock, ArrowLeft,
  Flame, Wallet, Diamond, Coins, MessageCircle, BrainCircuit, X, Loader2, Layers,
  PackageOpen, Play, Activity, BicepsFlexed, Dna, PawPrint, ChevronUp, Check,
  AlertCircle, LogOut, ArrowUpCircle, BookOpen, RotateCcw, RefreshCw, Gem,
  ClipboardList, Target, Crosshair, Undo2
} from 'lucide-react';
import { getTelegramUser } from './utils/telegram';
import { userAPI, petAPI, battleAPI, soloRunAPI, caseAPI } from './services/api';

// ==========================================
// 1. CONFIGURATION & CONSTANTS
// ==========================================

const ELEMENTS = {
  Earth: {
    id: 'Earth', name: 'Земля', icon: <Mountain className="w-full h-full p-0.5" />,
    color: 'text-emerald-300', bg: 'from-emerald-800/80 to-emerald-950',
    buttonBg: 'bg-emerald-600/50', border: 'border-emerald-400/30',
    glow: 'shadow-emerald-500/50', badgeBg: 'bg-emerald-700',
    colors: { base: '#1c1917', highlight: '#44403c', accent: '#10b981', glow: 'rgba(16, 185, 129, 0.6)', rim: '#064e3b' },
    texture: 'url(#pattern-stone)',
    projectile: { speed: 4, radius: 12, mass: 5, cooldown: 1200, color: '#10b981' }
  },
  Air: {
    id: 'Air', name: 'Воздух', icon: <Wind className="w-full h-full p-0.5" />,
    color: 'text-cyan-300', bg: 'from-cyan-800/80 to-cyan-950',
    buttonBg: 'bg-cyan-600/50', border: 'border-cyan-400/30',
    glow: 'shadow-cyan-500/50', badgeBg: 'bg-cyan-700',
    colors: { base: '#0f172a', highlight: '#334155', accent: '#38bdf8', glow: 'rgba(56, 189, 248, 0.6)', rim: '#0369a1' },
    texture: 'url(#pattern-air)',
    projectile: { speed: 9, radius: 8, mass: 1, cooldown: 400, color: '#38bdf8' }
  },
  Fire: {
    id: 'Fire', name: 'Огонь', icon: <Zap className="w-full h-full p-0.5" />,
    color: 'text-orange-300', bg: 'from-orange-800/80 to-orange-950',
    buttonBg: 'bg-orange-600/50', border: 'border-orange-400/30',
    glow: 'shadow-orange-500/50', badgeBg: 'bg-orange-700',
    colors: { base: '#2a0a0a', highlight: '#7f1d1d', accent: '#f59e0b', glow: 'rgba(245, 158, 11, 0.6)', rim: '#7c2d12' },
    texture: 'url(#pattern-fire)',
    projectile: { speed: 6, radius: 12, mass: 2, cooldown: 800, color: '#f97316' }
  },
  Water: {
    id: 'Water', name: 'Вода', icon: <Heart className="w-full h-full p-0.5" />,
    color: 'text-blue-300', bg: 'from-blue-800/80 to-blue-950',
    buttonBg: 'bg-blue-600/50', border: 'border-blue-400/30',
    glow: 'shadow-blue-500/50', badgeBg: 'bg-blue-700',
    colors: { base: '#0c1445', highlight: '#1e3a8a', accent: '#3b82f6', glow: 'rgba(59, 130, 246, 0.6)', rim: '#1e40af' },
    texture: 'url(#pattern-water)',
    projectile: { speed: 5, radius: 10, mass: 3, cooldown: 1000, color: '#3b82f6' }
  },
  Ether: {
    id: 'Ether', name: 'Эфир', icon: <Sparkles className="w-full h-full p-0.5" />,
    color: 'text-purple-300', bg: 'from-purple-800/80 to-purple-950',
    buttonBg: 'bg-purple-600/50', border: 'border-purple-400/30',
    glow: 'shadow-purple-500/50', badgeBg: 'bg-purple-700',
    colors: { base: '#1e1b4b', highlight: '#4c1d95', accent: '#a855f7', glow: 'rgba(168, 85, 247, 0.6)', rim: '#581c87' },
    texture: 'url(#pattern-ether)',
    projectile: { speed: 7, radius: 10, mass: 2, cooldown: 900, color: '#a855f7' }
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

const PET_EMOJI_MAP = {
  'Phoenix': '🔥',
  'Salamander': '🦎',
  'Ember Cat': '🐈',
  'Leviathan': '🐋',
  'Kappa': '🐸',
  'Golem': '🗿',
  'Tortoise': '🐢',
  'Griffin': '🦅',
  'Sylph': '🕊️',
  'Sky Sparrow': '🐦',
  'Celestial': '✨'
};

// Gemini API helper
async function callGemini(prompt) {
  const apiKey = ""; // Gemini API key (optional)
  if (!apiKey) return "Используй преимущества элементов в битве!";
  try {
    const response = await fetch(
      `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key=${apiKey}`,
      { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }] }) }
    );
    const data = await response.json();
    return data.candidates?.[0]?.content?.parts?.[0]?.text || "...";
  } catch (e) { return "Связь с эфиром потеряна."; }
}

// ==========================================
// 2. BASE UI COMPONENTS
// ==========================================

const ArrowRightCircleIcon = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="12" cy="12" r="10" />
    <path d="M8 12h8" />
    <path d="M12 16l4-4-4-4" />
  </svg>
);

const ActionButton = ({ icon, color, onClick, label }) => (
  <div className="flex flex-col items-center gap-2">
    <button onClick={onClick} className={`w-14 h-14 rounded-2xl ${color} shadow-lg shadow-black/30 flex items-center justify-center text-white transform active:scale-90 transition-all border-b-4 border-black/20 hover:brightness-110`}>{icon}</button>
    <span className="text-[10px] font-bold text-gray-300 uppercase tracking-wider">{label}</span>
  </div>
);

const PetStatsGrid = ({ stats }) => (
  <div className="grid grid-cols-4 gap-2 w-full mb-6">
    <div className="bg-[#2e1065]/30 backdrop-blur-sm border border-white/10 rounded-xl p-2 flex flex-col items-center justify-center shadow-md hover:bg-[#2e1065]/50 transition-colors"><Heart className="w-4 h-4 text-rose-400 mb-1" fill="currentColor" /><span className="text-xs font-bold text-white">{stats.hp || stats.health}</span></div>
    <div className="bg-[#2e1065]/30 backdrop-blur-sm border border-white/10 rounded-xl p-2 flex flex-col items-center justify-center shadow-md hover:bg-[#2e1065]/50 transition-colors"><Zap className="w-4 h-4 text-amber-400 mb-1" fill="currentColor" /><span className="text-xs font-bold text-white">{stats.sta || stats.stamina}</span></div>
    <div className="bg-[#2e1065]/30 backdrop-blur-sm border border-white/10 rounded-xl p-2 flex flex-col items-center justify-center shadow-md hover:bg-[#2e1065]/50 transition-colors"><Swords className="w-4 h-4 text-orange-400 mb-1" /><span className="text-xs font-bold text-white">{stats.str || stats.strength}</span></div>
    <div className="bg-[#2e1065]/30 backdrop-blur-sm border border-white/10 rounded-xl p-2 flex flex-col items-center justify-center shadow-md hover:bg-[#2e1065]/50 transition-colors"><Wind className="w-4 h-4 text-cyan-400 mb-1" /><span className="text-xs font-bold text-white">{stats.spd || stats.speed}</span></div>
  </div>
);

const PetHeaderHUD = ({ level, gen, hunger, mood }) => (
  <div className="absolute top-[-30px] left-0 right-0 flex justify-center z-30 pointer-events-none">
     <div className="relative flex items-center justify-center gap-3">
        <div className="pointer-events-auto transition-transform hover:scale-110 mt-6"><CircularStatus value={mood} icon={Heart} colorClass="text-fuchsia-500" iconColor="text-fuchsia-400" /></div>
        <div className="z-30 flex flex-col items-center relative">
           <div className="w-24 h-24 bg-[#170f28] flex items-center justify-center drop-shadow-2xl rounded-full border-2 border-purple-500/30 shadow-[0_0_20px_rgba(168,85,247,0.3)]" style={{ clipPath: 'polygon(50% 0%, 95% 25%, 95% 75%, 50% 100%, 5% 75%, 5% 25%)' }}><span className="text-4xl font-black text-white leading-none drop-shadow-md mt-[-2px]">{level}</span><span className="text-[10px] font-bold text-amber-100 uppercase tracking-wider opacity-90 mt-1">LVL</span></div>
           <div className="absolute -bottom-3 bg-[#1e1b4b] rounded-full px-3 py-0.5 border border-purple-500/30 flex items-center gap-1.5 shadow-lg z-40"><Dna size={10} className="text-cyan-400" /><span className="text-[10px] font-bold text-white uppercase tracking-wider">Gen {gen || 1}</span></div>
        </div>
        <div className="pointer-events-auto transition-transform hover:scale-110 mt-6"><CircularStatus value={hunger} icon={Utensils} colorClass="text-emerald-500" iconColor="text-emerald-400" /></div>
     </div>
  </div>
);

const Toast = ({ message, type, onClose }) => {
  useEffect(() => { const timer = setTimeout(onClose, 3000); return () => clearTimeout(timer); }, [onClose]);
  return (
    <div className="fixed top-20 left-1/2 transform -translate-x-1/2 z-[200] animate-fade-in w-[90%] max-w-xs">
       <div className={`bg-[#2e1065]/90 backdrop-blur-md border-l-4 ${type === 'error' ? 'border-red-500' : 'border-green-500'} text-white px-4 py-3 rounded-lg shadow-2xl flex items-center gap-3 border border-white/10`}>
          <span className="text-sm font-medium leading-tight">{message}</span>
       </div>
    </div>
  );
};

const NavIcon = ({ active, onClick, icon }) => (
  <button onClick={onClick} className={`w-12 h-12 rounded-2xl flex items-center justify-center transition-all duration-300 ${active ? 'bg-gradient-to-br from-fuchsia-600 to-purple-700 text-white scale-110 shadow-lg shadow-purple-500/30 border border-white/20' : 'text-slate-400 hover:text-white hover:bg-white/5'}`}>
    {React.cloneElement(icon, { size: 24, strokeWidth: active ? 2.5 : 2 })}
  </button>
);

const StatBar = ({ icon: Icon, value, max = 100, colorClass, label }) => (
  <div className="flex items-center gap-2 w-full">
    {Icon && <Icon className={`w-4 h-4 ${colorClass.replace('bg-', 'text-')}`} />}
    <div className="flex-1">
      <div className="flex justify-between text-[10px] font-bold uppercase tracking-wider mb-0.5 text-slate-300">
        <span>{label}</span>
        <span>{value}/{max}</span>
      </div>
      <div className="h-2 bg-black/40 rounded-full overflow-hidden border border-white/5">
        <div
          className={`h-full rounded-full ${colorClass} transition-all duration-500`}
          style={{ width: `${(value / max) * 100}%` }}
        />
      </div>
    </div>
  </div>
);

const TopResourceBar = ({ icon, value, icon2, value2, buttonIcon, onButtonClick, isWallet }) => (
  <div className="relative flex items-center h-10">
    <div className={`bg-[#2e1065]/60 backdrop-blur-md border border-white/15 rounded-xl flex items-center px-4 gap-4 h-full shadow-lg ${isWallet ? 'pr-10' : 'pr-8'}`}>
      <div className="flex items-center gap-2">
        <div className="drop-shadow-md shrink-0">{icon}</div>
        <span className="text-white font-bold text-sm tracking-wide drop-shadow-sm">{value}</span>
      </div>
      {icon2 && (
        <div className="flex items-center gap-2 pl-3 border-l border-white/20">
          <div className="drop-shadow-md shrink-0">{icon2}</div>
          <span className="text-white font-bold text-sm tracking-wide drop-shadow-sm">{value2}</span>
        </div>
      )}
    </div>
    <button onClick={onButtonClick} className="absolute -right-3 top-1/2 transform -translate-y-1/2 w-10 h-10 bg-gradient-to-br from-indigo-500 to-violet-600 hover:from-indigo-400 hover:to-violet-500 rounded-[12px] flex items-center justify-center shadow-lg shadow-indigo-500/30 border-t border-white/20 active:scale-95 transition-all z-10">
      {buttonIcon}
    </button>
  </div>
);

const CircularStatus = ({ value, icon: Icon, colorClass, iconColor }) => {
  const size = 48, strokeWidth = 3, radius = (size - strokeWidth) / 2 - 2, center = size / 2, circumference = 2 * Math.PI * radius, offset = circumference - (value / 100) * circumference;
  return (
    <div className="flex flex-col items-center gap-1 animate-scale-in group">
       <div className="relative w-12 h-12 rounded-full flex items-center justify-center bg-[#1e1b4b]/80 backdrop-blur-sm shadow-lg hover:bg-[#312e81]/80 transition-colors border border-white/10">
          <Icon size={18} className={`z-10 ${iconColor} drop-shadow-[0_0_8px_rgba(0,0,0,0.8)] transition-transform group-hover:scale-110`} fill="currentColor" />
          <svg className="absolute inset-0 w-full h-full transform -rotate-90 pointer-events-none" viewBox={`0 0 ${size} ${size}`}>
            <circle cx={center} cy={center} r={radius} stroke="#312e81" strokeWidth={strokeWidth} fill="transparent" />
            <circle cx={center} cy={center} r={radius} stroke="currentColor" strokeWidth={strokeWidth} fill="transparent" className={`${colorClass} drop-shadow-md`} strokeDasharray={circumference} strokeDashoffset={offset} strokeLinecap="round" />
          </svg>
          {value < 50 && (<div className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 rounded-full border-2 border-[#1e1b4b] flex items-center justify-center animate-bounce z-20"><span className="text-white text-[10px] font-bold">!</span></div>)}
       </div>
    </div>
  );
};

const ActivePetCard = ({ pet, onClick }) => {
  const elStyle = ELEMENTS[pet.element?.name || 'Earth'];
  const rarityStyle = RARITY_CARD_STYLES[pet.rarity] || RARITY_CARD_STYLES.Common;
  const rarityTextColor = RARITY_TEXT_COLORS[pet.rarity] || RARITY_TEXT_COLORS.Common;
  const emoji = PET_EMOJI_MAP[pet.species?.name] || '🐾';

  return (
    <button onClick={() => onClick(pet)} className={`relative w-full aspect-square rounded-xl border shadow-lg overflow-hidden group hover:scale-[1.02] transition-all ${rarityStyle} backdrop-blur-sm`}>
      <div className={`absolute top-1 left-1 z-10 ${elStyle.badgeBg} p-1 rounded-md shadow-sm border border-white/20`}><div className="w-3 h-3 text-white">{elStyle.icon}</div></div>
      <div className={`absolute inset-0 bg-gradient-to-b ${elStyle.bg} opacity-30 group-hover:opacity-50 transition-opacity`} />
      <div className="absolute inset-0 flex items-center justify-center text-4xl transform group-hover:scale-110 transition-transform duration-300 animate-float z-0">{emoji}</div>
      <div className="absolute bottom-0 w-full bg-slate-950/80 backdrop-blur-md p-1.5 flex justify-between items-center border-t border-white/5"><span className={`text-[10px] font-bold truncate max-w-[60px] ${rarityTextColor}`}>{pet.name}</span><span className="text-[9px] font-mono text-slate-300 bg-white/5 px-1 rounded">Lvl{pet.level}</span></div>
    </button>
  );
};

const EmptySlotCard = ({ requiredElement }) => {
  const elStyle = ELEMENTS[requiredElement];
  return (
    <div className={`w-full aspect-square bg-[#1e1b4b]/30 rounded-xl border-2 border-dashed ${elStyle ? elStyle.border : 'border-white/10'} flex flex-col items-center justify-center gap-1 text-slate-500 transition-all cursor-default relative`}>
       {elStyle ? (<><div className={`opacity-40 text-2xl ${elStyle.color}`}>{elStyle.icon}</div><span className={`text-[8px] font-bold uppercase tracking-wide opacity-50 ${elStyle.color}`}>Слот {elStyle.name}</span></>) : (<><div className="w-2 h-2 rounded-full bg-white/10" /><span className="text-[10px] font-bold uppercase tracking-wide opacity-50">Пусто</span></>)}
    </div>
  );
};

const PetDetailModal = ({ pet, type, onClose, onEquip, onUnequip, onUpdatePet, showToast }) => {
  const elStyle = ELEMENTS[pet.element?.name || 'Earth'];
  const rarityStyle = RARITY_CARD_STYLES[pet.rarity] || RARITY_CARD_STYLES.Common;
  const rarityTextColor = RARITY_TEXT_COLORS[pet.rarity] || RARITY_TEXT_COLORS.Common;
  const emoji = PET_EMOJI_MAP[pet.species?.name] || '🐾';

  const handleFeed = async () => {
    try {
      await petAPI.care(pet.id, 'feed');
      showToast('Питомец накормлен!');
      onClose();
    } catch (error) {
      showToast('Ошибка кормления', 'error');
    }
  };

  const handlePlay = async () => {
    try {
      await petAPI.care(pet.id, 'play');
      showToast('Вы поиграли с питомцем!');
      onClose();
    } catch (error) {
      showToast('Ошибка игры', 'error');
    }
  };

  return (
    <div className="absolute inset-0 z-[100] bg-black/60 backdrop-blur-md flex items-end justify-center animate-fade-in" onClick={onClose}>
      <div onClick={(e) => e.stopPropagation()} className={`w-full max-w-md bg-gradient-to-b ${elStyle.bg} rounded-t-3xl p-6 pb-32 shadow-2xl border-t ${elStyle.border} transform transition-all duration-300 slide-up max-h-[90vh] overflow-y-auto`}>
        <button onClick={onClose} className="absolute top-4 right-4 text-white/50 hover:text-white"><X size={24} /></button>
        <div className="relative mb-20"><div className="absolute top-0 left-1/2 transform -translate-x-1/2 -translate-y-1/2 text-8xl animate-float">{emoji}</div></div>
        <div className="text-center mb-6"><h2 className={`text-2xl font-black ${rarityTextColor} mb-1`}>{pet.name}</h2><div className="flex items-center justify-center gap-2 text-sm text-slate-300"><span>{pet.species?.name}</span><span>•</span><span className={elStyle.color}>{elStyle.name}</span></div><div className={`inline-block mt-2 px-3 py-1 rounded-full text-[10px] font-bold ${rarityStyle}`}>{pet.rarity}</div></div>
        <div className="space-y-3 mb-6">
          <StatBar icon={Heart} value={pet.hunger} max={100} colorClass="bg-emerald-500" label="ГОЛОД" />
          <StatBar icon={Heart} value={pet.mood} max={100} colorClass="bg-fuchsia-500" label="НАСТР" />
        </div>
        <div className="grid grid-cols-2 gap-3">
          <button onClick={handleFeed} className="bg-emerald-600 hover:bg-emerald-500 text-white font-bold py-3 rounded-xl flex items-center justify-center gap-2"><Utensils size={18} /> Покормить</button>
          <button onClick={handlePlay} className="bg-fuchsia-600 hover:bg-fuchsia-500 text-white font-bold py-3 rounded-xl flex items-center justify-center gap-2"><Gamepad2 size={18} /> Играть</button>
        </div>
        {type === 'active' && onUnequip && (
          <button onClick={() => { onUnequip(pet); onClose(); }} className="w-full mt-3 bg-slate-700 hover:bg-slate-600 text-white font-bold py-3 rounded-xl">Убрать из отряда</button>
        )}
        {type === 'inventory' && onEquip && (
          <button onClick={() => { onEquip(pet); onClose(); }} className="w-full mt-3 bg-amber-600 hover:bg-amber-500 text-white font-bold py-3 rounded-xl">Добавить в отряд</button>
        )}
      </div>
    </div>
  );
};

const GamePetSelectionModal = ({ pets, onClose, onSelect }) => {
  return (
    <div className="absolute inset-0 z-[150] bg-slate-900/95 backdrop-blur-sm flex flex-col items-center justify-center p-4 animate-fade-in">
      <div className="w-full max-w-sm bg-[#1e1b4b] rounded-3xl border border-slate-700 p-6 shadow-2xl relative">
        <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-white"><X size={20}/></button>
        <h2 className="text-2xl font-black text-white mb-6 text-center uppercase tracking-widest">Выбери бойца</h2>
        <div className="grid grid-cols-3 gap-3 max-h-[50vh] overflow-y-auto custom-scrollbar">
          {pets.filter(p => p.is_active).map(pet => (
            <ActivePetCard key={pet.id} pet={pet} onClick={onSelect} />
          ))}
        </div>
      </div>
    </div>
  );
};

const StarterSelectionScreen = ({ onSelect, starterPets }) => {
  return (
    <div className="absolute inset-0 z-50 bg-slate-900 flex flex-col items-center justify-center p-6 text-center animate-fade-in">
      <h1 className="text-3xl font-black text-transparent bg-clip-text bg-gradient-to-r from-amber-400 to-orange-500 mb-2">ВЫБЕРИ СВОЙ ПУТЬ</h1>
      <p className="text-slate-400 mb-12 text-sm">Твой первый спутник определит твою судьбу.</p>
      <div className="grid grid-cols-2 gap-6 w-full max-w-md">
        {starterPets.map(pet => {
          const emoji = PET_EMOJI_MAP[pet.species?.name] || '🐾';
          const element = ELEMENTS[pet.element?.name || 'Earth'];
          return (
            <button key={pet.species.id} onClick={() => onSelect(pet)} className="relative group bg-slate-800/50 border-2 border-slate-700 rounded-2xl p-4 flex flex-col items-center transition-all hover:border-amber-500 hover:bg-slate-800 hover:-translate-y-2">
              <div className="text-6xl mb-4 transform transition-transform group-hover:scale-110">{emoji}</div>
              <div className="font-bold text-white text-lg mb-1">{pet.species.name}</div>
              <div className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded-full mb-3 ${element.badgeBg} ${element.color}`}>{element.name}</div>
              <p className="text-[10px] text-slate-400 leading-relaxed">{pet.species.description || 'Верный спутник'}</p>
            </button>
          );
        })}
      </div>
    </div>
  );
};

const BuySlotModal = ({ isOpen, onClose, onBuy }) => {
  if (!isOpen) return null;

  return (
    <div className="absolute inset-0 z-[150] bg-slate-900/95 backdrop-blur-sm flex flex-col items-center justify-center p-4 animate-fade-in">
      <div className="w-full max-w-sm bg-[#1e1b4b] rounded-3xl border border-slate-700 p-6 shadow-2xl relative">
        <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-white"><X size={20}/></button>
        <h2 className="text-2xl font-black text-white mb-6 text-center uppercase tracking-widest">Купить слот</h2>
        <p className="text-slate-400 text-sm mb-6 text-center">Выберите стихию для нового слота</p>
        <div className="grid grid-cols-3 gap-3">
          {Object.values(ELEMENTS).map((el) => (
            <button
              key={el.id}
              onClick={() => onBuy(el.id)}
              className={`p-4 rounded-xl border-2 ${el.border} ${el.buttonBg} hover:scale-105 transition-transform flex flex-col items-center gap-2`}
            >
              <div className="w-8 h-8">{el.icon}</div>
              <span className="text-xs font-bold text-white">{el.name}</span>
            </button>
          ))}
        </div>
        <div className="mt-6 text-center text-slate-400 text-sm">
          <p>Стоимость: <span className="text-amber-400 font-bold">1000 монет</span></p>
        </div>
      </div>
    </div>
  );
};

// ==========================================
// 3. GAME COMPONENT
// ==========================================

const PetSprintGame = ({ pet, onClose, onReward, onReselect }) => {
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
    const elementName = pet.element?.name || 'Earth';
    if (elementName === 'Air') state.maxJumps = 2; else state.maxJumps = 1;
    if (elementName === 'Earth' || elementName === 'Water') state.player.hasShield = true;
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
        if ((pet.element?.name || 'Earth') === 'Air' && state.player.dy > 0) state.player.dy *= 0.92;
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
               else if ((pet.element?.name || 'Earth') === 'Earth') { obs.active = false; state.score += 100; state.shake = 10; createExplosion(obs.x, obs.y, '#10b981', 15); }
               else { state.running = false; state.shake = 20; setGameOver(true); createExplosion(state.player.x, state.player.y, '#ef4444', 20); }
            } else if (obs.type === 'iron') {
                if (state.player.isDashing && (pet.element?.name || 'Earth') === 'Fire') { obs.active = false; state.score += 500; state.shake = 15; createExplosion(obs.x, obs.y, '#f97316', 20); }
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
      ctx.font = '40px serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      const emoji = PET_EMOJI_MAP[pet.species?.name] || '🐾';
      ctx.fillText(emoji, 0, 0);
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
    const elementName = pet.element?.name || 'Earth';
    if (state.player.grounded) { state.player.dy = JUMP_FORCE; state.player.grounded = false; state.player.jumpCount = 1; createExplosion(state.player.x + 25, state.player.y + 50, '#cbd5e1', 5); }
    else if (state.player.jumpCount < (elementName === 'Air' ? 2 : 1)) {
        if (elementName === 'Fire') { state.player.isDashing = true; state.player.dashTimer = 20; state.player.jumpCount++; createExplosion(state.player.x, state.player.y + 25, '#f97316', 8); }
        else if (elementName === 'Air') { state.player.dy = JUMP_FORCE * 0.9; state.player.jumpCount++; createExplosion(state.player.x + 25, state.player.y + 50, 'white', 5); }
    }
  };

  const startGame = () => {
      setStarted(true); setGameOver(false); setScore(0);
      gameState.current = { player: { x: 50, y: 0, w: 50, h: 50, dy: 0, grounded: false, jumpCount: 0, rotation: 0, bob: 0, isDashing: false, dashTimer: 0 }, obstacles: [], particles: [], backgroundOffset: 0, groundOffset: 0, frame: 0, score: 0, speed: 6, running: true, shake: 0, groundY: window.innerHeight - GROUND_HEIGHT };
  };

  const elementName = pet.element?.name || 'Earth';

  return (
    <div className="fixed inset-0 z-[200] bg-gradient-to-b from-[#0f0c29] via-[#302b63] to-[#24243e] flex flex-col font-sans">
       <canvas ref={canvasRef} className="w-full h-full block touch-none" onMouseDown={handleJump} onTouchStart={(e) => { e.preventDefault(); handleJump(); }} />
       <div className="absolute top-0 left-0 w-full p-6 flex justify-between items-start pointer-events-none">
          <div className="bg-black/50 px-4 py-2 rounded-xl backdrop-blur-md border border-white/10 shadow-lg flex flex-col"><span className="text-[10px] text-gray-400 uppercase font-bold">Счет</span><span className="text-white font-black text-2xl leading-none">{score}</span></div>
          <button onClick={onClose} className="pointer-events-auto bg-white/10 p-2 rounded-full text-white hover:bg-white/20 backdrop-blur-md border border-white/10"><X size={24} /></button>
       </div>
       {!started && !gameOver && (
         <div className="absolute inset-0 flex flex-col items-center justify-center bg-slate-900/80 backdrop-blur-md p-6 text-center animate-fade-in">
            <div className="relative mb-6"><div className="absolute inset-0 bg-indigo-500 blur-3xl opacity-30 rounded-full" /><div className="text-8xl animate-bounce relative z-10 scale-x-[-1]">{PET_EMOJI_MAP[pet.species?.name] || '🐾'}</div></div>
            <h2 className="text-4xl font-black text-white mb-2 tracking-tight">СПРИНТ</h2>
            <div className="text-gray-300 mb-8 text-sm max-w-[280px] bg-white/5 p-4 rounded-xl border border-white/10 text-left"><div className="flex items-center gap-2 mb-2 font-bold text-amber-400">{ELEMENTS[elementName].icon} {ELEMENTS[elementName].name}</div><ul className="list-disc pl-4 space-y-1 text-xs opacity-80">{elementName === 'Air' && (<><li>Двойной прыжок 🪶</li><li>Плавное падение</li></>)}{elementName === 'Earth' && (<><li>Ломает камни касанием 🪨</li><li>Уязвим к Металлу и Ямам!</li></>)}{elementName === 'Fire' && (<><li>Огненный рывок 🔥</li><li>Уничтожает всё во время рывка</li></>)}</ul></div>
            <div className="flex gap-2">
              <button onClick={startGame} className="bg-gradient-to-r from-indigo-500 to-purple-600 text-white font-black text-xl py-4 px-16 rounded-2xl shadow-lg hover:scale-105 transition-transform border-b-4 border-indigo-800 active:border-b-0 active:translate-y-1">БЕЖАТЬ!</button>
              <button onClick={onReselect} className="bg-slate-700 text-white p-4 rounded-2xl shadow-lg hover:bg-slate-600 transition-transform border-b-4 border-slate-900 active:border-b-0 active:translate-y-1"><RotateCcw size={24} /></button>
            </div>
         </div>
       )}
       {gameOver && (
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-slate-900/90 backdrop-blur-md p-6 text-center animate-fade-in z-50">
             <div className="text-6xl mb-4">💥</div><h2 className="text-4xl font-black text-white mb-1">ФИНИШ!</h2>
             <div className="bg-white/5 rounded-2xl p-4 mb-8 border border-white/10 w-full max-w-xs"><div className="flex justify-between text-gray-400 text-xs uppercase font-bold mb-1"><span>Счет</span><span>Награда</span></div><div className="flex justify-between items-end"><span className="text-3xl font-black text-white">{score}</span><span className="text-xl font-bold text-amber-400 flex items-center gap-1">+{Math.floor(score / 10)} <Coins size={18} /></span></div></div>
             <div className="flex gap-3 w-full max-w-xs">
                <button onClick={startGame} className="flex-1 bg-white text-black font-bold p-4 rounded-xl shadow-lg hover:bg-gray-200 transition-colors flex items-center justify-center gap-2"><RotateCcw size={20} /> Еще раз</button>
                <button onClick={() => { onReward(Math.floor(score / 10)); onClose(); }} className="flex-[2] bg-amber-500 text-black font-bold py-4 px-6 rounded-xl shadow-lg hover:bg-amber-400 transition-colors flex items-center justify-center gap-2">ЗАБРАТЬ</button>
             </div>
          </div>
       )}
    </div>
  );
};

const PetPvPGame = ({ pet1, pet2, onClose, onReward }) => {
    const canvasRef = useRef(null);
    const [gameOver, setGameOver] = useState(false);
    const [winner, setWinner] = useState(null); // 'p1' or 'p2'
    const [p1HP, setP1HP] = useState(3);
    const [p2HP, setP2HP] = useState(3);
    const ARENA_RADIUS = 150;
    const elementName1 = pet1.element?.name || 'Earth';
    const PROJECTILE_SPEED = { Earth: 3, Air: 8, Fire: 5, Water: 4, Ether: 6 };
    const PROJECTILE_SIZE = { Earth: 15, Air: 6, Fire: 10, Water: 12, Ether: 10 };
    const COOLDOWN = { Earth: 1500, Air: 500, Fire: 1000, Water: 1200, Ether: 900 };
    const gameState = useRef({ p1: { x: 0, y: 0, hp: 3, lastShot: 0, element: elementName1 }, p2: { x: 0, y: 0, hp: 3, lastShot: 0, element: 'Air' }, projectiles: [], running: true });

    useEffect(() => {
        const canvas = canvasRef.current; const ctx = canvas.getContext('2d'); let animationId;
        const resize = () => { canvas.width = window.innerWidth; canvas.height = window.innerHeight; const cx = canvas.width / 2; const cy = canvas.height / 2; gameState.current.p1.x = cx; gameState.current.p1.y = cy + ARENA_RADIUS - 20; gameState.current.p2.x = cx; gameState.current.p2.y = cy - ARENA_RADIUS + 20; };
        window.addEventListener('resize', resize); resize();

        const spawnProjectile = (owner, targetX, targetY) => {
            const source = owner === 'p1' ? gameState.current.p1 : gameState.current.p2; const speed = PROJECTILE_SPEED[source.element] || 5; const angle = Math.atan2(targetY - source.y, targetX - source.x);
            const elemConfig = ELEMENTS[source.element] || ELEMENTS['Earth'];
            gameState.current.projectiles.push({ x: source.x, y: source.y, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed, type: source.element, owner: owner, radius: PROJECTILE_SIZE[source.element] || 10, color: elemConfig.colors.accent });
        };

        const update = (time) => {
            const state = gameState.current; if (!state.running) return;
            if (time - state.p2.lastShot > (COOLDOWN[state.p2.element] || 1000)) { spawnProjectile('p2', state.p1.x, state.p1.y); state.p2.lastShot = time; }
            state.projectiles.forEach((p, i) => {
                p.x += p.vx; p.y += p.vy;
                const target = p.owner === 'p1' ? state.p2 : state.p1; const dist = Math.hypot(p.x - target.x, p.y - target.y);
                if (dist < 30) { target.hp -= 1; state.projectiles.splice(i, 1); if (p.owner === 'p1') setP2HP(target.hp); else setP1HP(target.hp); if (target.hp <= 0) { state.running = false; setWinner(p.owner); setGameOver(true); } }
            });
            state.projectiles = state.projectiles.filter(p => p.x > 0 && p.x < canvas.width && p.y > 0 && p.y < canvas.height);
        };

        const draw = (time) => {
            const state = gameState.current; ctx.clearRect(0, 0, canvas.width, canvas.height); const cx = canvas.width / 2; const cy = canvas.height / 2;
            ctx.beginPath(); ctx.arc(cx, cy, ARENA_RADIUS, 0, Math.PI * 2); ctx.strokeStyle = 'rgba(255, 255, 255, 0.1)'; ctx.lineWidth = 2; ctx.stroke(); ctx.fillStyle = 'rgba(255, 255, 255, 0.02)'; ctx.fill();
            ctx.font = '40px serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
            const emoji1 = PET_EMOJI_MAP[pet1.species?.name] || '🐾';
            ctx.fillText(emoji1, state.p1.x, state.p1.y); ctx.fillText("🤖", state.p2.x, state.p2.y);
            state.projectiles.forEach(p => { ctx.beginPath(); ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2); ctx.fillStyle = p.color; ctx.fill(); ctx.shadowBlur = 10; ctx.shadowColor = p.color; }); ctx.shadowBlur = 0;
            if (state.running) { update(time); animationId = requestAnimationFrame(draw); }
        };
        animationId = requestAnimationFrame(draw);
        const handleTap = (e) => { if (!gameState.current.running) return; const now = performance.now(); if (now - gameState.current.p1.lastShot > (COOLDOWN[gameState.current.p1.element] || 1000)) { spawnProjectile('p1', gameState.current.p2.x, gameState.current.p2.y); gameState.current.p1.lastShot = now; } };
        canvas.addEventListener('pointerdown', handleTap);
        return () => { cancelAnimationFrame(animationId); window.removeEventListener('resize', resize); canvas.removeEventListener('pointerdown', handleTap); };
    }, [pet1]);

    return (
        <div className="fixed inset-0 z-[200] bg-[#0f0c29] flex flex-col font-sans">
            <canvas ref={canvasRef} className="w-full h-full block touch-none" />
            <div className="absolute top-4 left-0 w-full px-6 flex justify-between items-center pointer-events-none">
                <div className="flex gap-1">{[...Array(3)].map((_, i) => (<Heart key={i} size={20} className={i < p2HP ? "text-red-500 fill-red-500" : "text-gray-700"} />))}</div>
                <div className="text-gray-500 font-bold">VS</div>
                <div className="flex gap-1">{[...Array(3)].map((_, i) => (<Heart key={i} size={20} className={i < p1HP ? "text-green-500 fill-green-500" : "text-gray-700"} />))}</div>
            </div>
            <div className="absolute bottom-8 w-full flex justify-center pointer-events-none"><div className="text-white/50 text-sm animate-pulse">Тапни, чтобы стрелять!</div></div>
            {gameOver && (<div className="absolute inset-0 flex flex-col items-center justify-center bg-black/80 backdrop-blur-md"><h2 className="text-4xl font-black text-white mb-4">{winner === 'p1' ? 'ПОБЕДА!' : 'ПОРАЖЕНИЕ'}</h2><button onClick={() => { onReward(winner === 'p1' ? 100 : 0); onClose(); }} className="bg-amber-500 text-black font-bold py-3 px-8 rounded-full hover:scale-105 transition-transform">ВЕРНУТЬСЯ</button></div>)}
        </div>
    );
};

const DailyTasksModal = ({ tasks, progress, onClaim, onClose }) => {
  return (
    <div className="absolute inset-0 bg-slate-900/95 backdrop-blur-sm z-[150] flex flex-col items-center justify-center p-4 animate-fade-in">
      <div className="w-full max-w-sm bg-[#1e1b4b] rounded-3xl border border-slate-700 p-6 shadow-2xl relative">
        <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-white"><X size={20}/></button>
        <h2 className="text-2xl font-black text-white mb-6 text-center uppercase tracking-widest flex items-center justify-center gap-2"><ClipboardList className="text-amber-400" /> Ежедневные Задания</h2>
        <div className="space-y-4">
          {tasks.map((task) => {
            const isCompleted = progress[task.id] >= task.target; const isClaimed = task.claimed;
            return (
              <div key={task.id} className="bg-slate-800/50 p-4 rounded-xl border border-white/5 flex items-center justify-between">
                <div><div className="text-sm font-bold text-white mb-1">{task.title}</div><div className="text-xs text-slate-400">Прогресс: <span className={isCompleted ? "text-green-400" : "text-amber-400"}>{progress[task.id] || 0}/{task.target}</span></div></div>
                {isClaimed ? (<div className="bg-green-500/20 text-green-400 px-3 py-1 rounded-lg text-xs font-bold flex items-center gap-1 border border-green-500/30"><Check size={12} /> ЗАБРАНО</div>) : (<button onClick={() => onClaim(task.id)} disabled={!isCompleted} className={`px-4 py-2 rounded-lg text-xs font-bold transition-all ${isCompleted ? 'bg-amber-500 hover:bg-amber-400 text-black shadow-lg shadow-amber-500/20' : 'bg-slate-700 text-slate-500 cursor-not-allowed'}`}>{isCompleted ? 'ЗАБРАТЬ' : 'В ПРОЦЕССЕ'}</button>)}
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

// ==========================================
// 4. SCREENS
// ==========================================

const HomeScreen = ({ user, pets, onUnequip, onUpdatePet, showToast, refreshUser }) => {
  const [selectedPet, setSelectedPet] = useState(null);

  const activePets = pets.filter(p => p.is_active);

  const slots = [
    { id: 1, element: 'Earth' },
    { id: 2, element: 'Air' },
    { id: 3, element: 'Fire' }
  ];

  const renderSlots = () => {
    const availablePets = [...activePets];
    return slots.map(slot => {
      const petIndex = availablePets.findIndex(p => p.element?.name === slot.element);
      if (petIndex !== -1) {
        const pet = availablePets[petIndex];
        availablePets.splice(petIndex, 1);
        return <ActivePetCard key={`slot-${slot.id}`} pet={pet} onClick={setSelectedPet} />;
      } else {
        return <EmptySlotCard key={`slot-${slot.id}`} requiredElement={slot.element} />;
      }
    });
  };

  return (
    <div className="flex flex-col h-full relative overflow-hidden">
      {selectedPet && <PetDetailModal pet={selectedPet} type="active" onClose={() => setSelectedPet(null)} onUnequip={onUnequip} onUpdatePet={onUpdatePet} showToast={showToast} />}
      <div className="absolute top-0 left-0 w-full h-2/3 bg-gradient-to-b from-indigo-900/30 to-transparent opacity-60 rounded-b-[3rem] blur-3xl -z-10" />
      <div className="px-4 pt-6 z-10 flex justify-between items-center mb-6">
        <TopResourceBar
          icon={<div className="w-5 h-5 rounded-full bg-amber-500 border-2 border-amber-200 shadow-sm" />}
          value={user?.balance || 0}
          buttonIcon={<Plus className="text-white w-5 h-5" strokeWidth={4} />}
          onButtonClick={() => console.log('Add Coins')}
        />
        <div className="mr-4">
          <div className="relative flex items-center h-10">
            <div className="bg-[#2e1065]/60 backdrop-blur-md border border-white/15 rounded-xl flex items-center px-4 h-full shadow-lg pr-10">
              <div className="flex items-center gap-2">
                <div className="w-5 h-5 rounded-full bg-gradient-to-tr from-cyan-400 to-blue-600 border border-white/50" />
                <span className="text-white font-bold text-sm tracking-wide drop-shadow-sm">{user?.wallet_address ? `${user.wallet_address.substring(0, 4)}...${user.wallet_address.substring(user.wallet_address.length - 4)}` : 'Подключить'}</span>
              </div>
            </div>
            <div className="absolute -right-3 top-1/2 transform -translate-y-1/2">
              <TonConnectButton />
            </div>
          </div>
        </div>
      </div>
      <div className="flex-1 px-4 overflow-y-auto pb-24 pt-4">
        <div className="flex items-center gap-2 mb-4">
          <Swords className="text-amber-500" size={20} />
          <h2 className="text-xl font-black text-white uppercase tracking-wide">Активный отряд</h2>
        </div>
        <div className="grid grid-cols-3 gap-2">{renderSlots()}</div>
        <div className="mt-8 p-4 bg-gradient-to-r from-indigo-900/60 to-purple-900/60 rounded-2xl border border-white/10 flex items-center justify-between backdrop-blur-sm">
          <div>
            <div className="text-white font-bold text-lg">Арена ждет!</div>
            <div className="text-indigo-200 text-xs max-w-[150px]">Побеждай в битвах, чтобы открыть новые слоты.</div>
          </div>
          <Trophy size={48} className="text-amber-400 drop-shadow-lg" />
        </div>
      </div>
    </div>
  );
};

const BattleScreen = ({ onStartGame, onStartPvP, onChangePet, selectedPet }) => {
  const [tip, setTip] = useState(null);
  const [loadingTip, setLoadingTip] = useState(false);

  const getBattleTip = async () => {
    setLoadingTip(true);
    const apiKey = ""; // Gemini API key (optional)
    if (apiKey) {
      try {
        const response = await fetch(
          `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-09-2025:generateContent?key=${apiKey}`,
          {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              contents: [{ parts: [{ text: "Provide a short, 1-sentence strategic tip for a fantasy RPG pet battle game in Russian" }] }]
            })
          }
        );
        const data = await response.json();
        setTip(data.candidates?.[0]?.content?.parts?.[0]?.text || "Используй преимущества элементов!");
      } catch (e) {
        setTip("Используй преимущества элементов в битве!");
      }
    } else {
      setTip("Используй преимущества элементов в битве!");
    }
    setLoadingTip(false);
  };

  return (
    <div className="h-full flex flex-col relative">
      <div className="absolute top-0 w-full h-64 bg-gradient-to-b from-rose-900/50 to-transparent -z-10" />
      <div className="p-6 pt-10">
        <h1 className="text-4xl font-black text-white mb-2 italic tracking-tighter uppercase">Арена</h1>
        <p className="text-rose-200/70 font-medium">Сражайся за славу и награды</p>
      </div>

      <div className="px-4 mb-4">
        <button
          onClick={getBattleTip}
          disabled={loadingTip}
          className="w-full bg-purple-900/40 border border-purple-500/30 p-3 rounded-xl flex items-center justify-center gap-2 text-purple-200 hover:bg-purple-900/60 transition-all"
        >
          <Sparkles size={18} />
          <span className="text-sm font-bold">{loadingTip ? "Анализ..." : "✨ Получить совет Оракула"}</span>
        </button>
        {tip && (
          <div className="mt-2 bg-black/40 p-3 rounded-lg border border-purple-500/20 text-xs text-purple-100 animate-fade-in">
            "{tip}"
          </div>
        )}
      </div>

      <div className="flex-1 px-4 flex flex-col justify-center gap-6 pb-24">
         <div className="bg-gradient-to-r from-slate-800 to-slate-900 rounded-3xl p-1 shadow-2xl relative group cursor-pointer">
            <div className="absolute -right-6 -top-6 bg-amber-500 text-black font-bold text-xs px-3 py-1 rounded-full shadow-lg rotate-12 z-20 border-2 border-black">РЕКОМЕНДУЕМ</div>
            <div className="bg-slate-950/80 backdrop-blur-md p-6 rounded-[20px] relative overflow-hidden border border-white/10 h-40 flex items-center">
               <div className="relative z-10 w-full">
                 <h3 className="text-2xl font-bold text-white mb-1">Приключение</h3>
                 <p className="text-slate-400 text-xs max-w-[60%] mb-4">Исследуй мир, побеждай монстров и получай опыт.</p>
                 <div className="flex gap-2">
                   <button onClick={onStartGame} className="flex-1 bg-white/10 hover:bg-white/20 text-white px-4 py-2 rounded-lg text-xs font-bold backdrop-blur-md border border-white/10 flex items-center justify-center gap-2">
                     {selectedPet ? `ИГРАТЬ: ${selectedPet.name}` : "ВЫБРАТЬ ПИТОМЦА"}
                   </button>
                   {selectedPet && (
                     <button onClick={onChangePet} className="bg-white/10 hover:bg-white/20 text-white px-3 py-2 rounded-lg backdrop-blur-md border border-white/10">
                       <RefreshCw size={16} />
                     </button>
                   )}
                 </div>
               </div>
               <Mountain className="absolute right-4 bottom-4 text-white/5 w-32 h-32 group-hover:scale-110 transition-transform duration-500 pointer-events-none" />
            </div>
         </div>

         <div className="bg-gradient-to-r from-rose-900 to-rose-950 rounded-3xl p-1 shadow-2xl shadow-rose-900/20 relative group cursor-pointer">
            <div className="bg-slate-950/80 backdrop-blur-md p-6 rounded-[20px] relative overflow-hidden border border-white/10 h-40 flex items-center">
               <div className="relative z-10">
                 <h3 className="text-2xl font-bold text-white mb-1 flex items-center gap-2">
                   PvP Битва <Swords className="w-5 h-5 text-rose-400" />
                 </h3>
                 <p className="text-rose-200/60 text-xs max-w-[60%] mb-4">Сразись с реальными игроками за рейтинг.</p>
                 <div className="flex gap-2">
                   <button
                     onClick={onStartPvP}
                     className="flex-1 bg-rose-600 hover:bg-rose-500 text-white px-6 py-2 rounded-lg text-xs font-bold shadow-lg shadow-rose-900/50 animate-pulse flex items-center justify-center gap-2"
                   >
                     {selectedPet ? `ДУЭЛЬ: ${selectedPet.name}` : "ВЫБРАТЬ ДЛЯ PVP"}
                   </button>
                   {selectedPet && (
                     <button onClick={onChangePet} className="bg-white/10 hover:bg-white/20 text-white px-3 py-2 rounded-lg backdrop-blur-md border border-white/10">
                       <RefreshCw size={16} />
                     </button>
                   )}
                 </div>
               </div>
               <Trophy className="absolute right-[-10px] bottom-[-10px] text-amber-500/20 w-40 h-40 group-hover:rotate-12 transition-transform duration-500" />
            </div>
         </div>
      </div>
    </div>
  );
};

const InventoryScreen = ({ pets, slots, onEquip, onUpdatePet, showToast }) => {
  const [activeTab, setActiveTab] = useState('pets');
  const [selectedPet, setSelectedPet] = useState(null);

  const inventoryPets = pets.filter(p => !p.is_active);

  const INVENTORY_DATA = [
    { id: 1, type: 'case', name: 'Кейс Земли', rarity: 'Common', count: 2, icon: '🎁', desc: 'Обычный', color: 'from-emerald-800 to-emerald-950', labelColor: 'bg-emerald-600', elementId: 'Earth' },
    { id: 2, type: 'case', name: 'Кейс Ветра', rarity: 'Rare', count: 1, icon: '🎁', desc: 'Редкий', color: 'from-sky-800 to-sky-950', labelColor: 'bg-sky-600', elementId: 'Air' },
    { id: 3, type: 'boost', name: 'XP Буст', rarity: 'Epic', count: 5, icon: '⚡', desc: '+50% опыта', color: 'from-yellow-800 to-yellow-950', labelColor: 'bg-yellow-600' },
    { id: 4, type: 'boost', name: 'Энергетик', rarity: 'Common', count: 3, icon: '💪', desc: 'Восст. энергии', color: 'from-rose-800 to-rose-950', labelColor: 'bg-rose-600' }
  ];

  const filteredItems = INVENTORY_DATA.filter(item => {
    if (activeTab === 'cases') return item.type === 'case';
    if (activeTab === 'boosts') return item.type === 'boost';
    return true;
  });

  return (
    <div className="flex flex-col h-full">
       {selectedPet && <PetDetailModal pet={selectedPet} type="inventory" onClose={() => setSelectedPet(null)} onEquip={onEquip} onUpdatePet={onUpdatePet} showToast={showToast} />}
       <div className="px-4 pt-4 pb-2 bg-[#0f0c29]/90 backdrop-blur-xl z-20 sticky top-0 border-b border-white/5">
         <h1 className="text-2xl font-black text-white mb-4 flex items-center gap-2">
           <Backpack className="text-cyan-400" /> Инвентарь
         </h1>
         <div className="flex gap-2 bg-slate-950 p-1 rounded-xl border border-white/10">
           <button onClick={() => setActiveTab('pets')} className={`flex-1 py-2 rounded-lg text-xs font-bold ${activeTab === 'pets' ? 'bg-cyan-600 text-white' : 'text-slate-400'}`}>Питомцы</button>
           <button onClick={() => setActiveTab('cases')} className={`flex-1 py-2 rounded-lg text-xs font-bold ${activeTab === 'cases' ? 'bg-cyan-600 text-white' : 'text-slate-400'}`}>Кейсы</button>
           <button onClick={() => setActiveTab('boosts')} className={`flex-1 py-2 rounded-lg text-xs font-bold ${activeTab === 'boosts' ? 'bg-cyan-600 text-white' : 'text-slate-400'}`}>Бусты</button>
         </div>
       </div>
       <div className="flex-1 overflow-y-auto custom-scrollbar p-4 pb-24">
         <div className="grid grid-cols-3 gap-x-2 gap-y-6 mt-2">
           {activeTab === 'pets' && inventoryPets.map((pet) => {
             const emoji = PET_EMOJI_MAP[pet.species?.name] || '🐾';
             const elStyle = ELEMENTS[pet.element?.name || 'Earth'];
             const rarityStyle = RARITY_CARD_STYLES[pet.rarity] || RARITY_CARD_STYLES.Common;
             const rarityTextColor = RARITY_TEXT_COLORS[pet.rarity] || RARITY_TEXT_COLORS.Common;

             return (
               <button
                 key={pet.id}
                 onClick={() => setSelectedPet(pet)}
                 className={`relative w-full aspect-square rounded-xl border shadow-lg overflow-hidden group hover:scale-[1.02] transition-all ${rarityStyle} backdrop-blur-sm`}
               >
                 <div className={`absolute top-1 left-1 z-10 ${elStyle.badgeBg} p-1 rounded-md shadow-sm border border-white/20`}>
                   <div className="w-3 h-3 text-white">{elStyle.icon}</div>
                 </div>
                 <div className={`absolute inset-0 bg-gradient-to-b ${elStyle.bg} opacity-30 group-hover:opacity-50 transition-opacity`} />
                 <div className="absolute inset-0 flex items-center justify-center text-4xl transform group-hover:scale-110 transition-transform duration-300 z-0">
                   {emoji}
                 </div>
                 <div className="absolute bottom-0 w-full bg-slate-950/80 backdrop-blur-md p-1.5 flex justify-between items-center border-t border-white/5">
                   <span className={`text-[10px] font-bold truncate max-w-[60px] ${rarityTextColor}`}>{pet.name}</span>
                   <span className="text-[9px] font-mono text-slate-300 bg-white/5 px-1 rounded">Lvl{pet.level}</span>
                 </div>
               </button>
             );
           })}

           {(activeTab === 'cases' || activeTab === 'boosts') && filteredItems.map((item) => (
             <ShelfCard
               key={item.id}
               title={item.name}
               subtitle={item.desc}
               rarity="Common"
               icon={item.icon}
               actionLabel={item.type === 'case' ? 'ОТКР.' : 'ЮЗ'}
               onAction={() => console.log('Use Item', item.name)}
             />
           ))}

           {activeTab === 'pets' && inventoryPets.length === 0 && (
             <div className="col-span-3 text-center text-slate-500 text-xs py-8">Нет питомцев в запасе</div>
           )}
         </div>
       </div>
    </div>
  );
};

// FantasyChest Component for 3D chests
const FantasyChest = ({ element, rarity }) => {
  const { colors } = element;
  const isLegendary = rarity === 'Legendary' || rarity === 'Mythical';
  const isMythical = rarity === 'Mythical';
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
          <pattern id="pattern-fire" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M5,0 L5,10 M0,5 L10,5" stroke="#000" strokeOpacity="0.2" strokeWidth="1" transform="rotate(45)"/></pattern>
          <filter id={`glow-${uid}`}><feGaussianBlur stdDeviation="4" result="coloredBlur" /><feMerge><feMergeNode in="coloredBlur" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
        </defs>
        <ellipse cx="150" cy="260" rx="80" ry="10" fill="black" opacity="0.5" filter={`url(#glow-${uid})`} />
        <path d="M70,140 L50,220 L250,220 L230,140 Z" fill={`url(#grad-metal-${uid})`} stroke={isLegendary ? `url(#grad-gold-${uid})` : '#334155'} strokeWidth="2" />
        <path d="M60,210 L75,150 L85,210 Z" fill={colors.accent} opacity="0.3" className="animate-pulse" />
        <path d="M240,210 L225,150 L215,210 Z" fill={colors.accent} opacity="0.3" className="animate-pulse" />
        <g className={isMythical ? "animate-bounce" : ""}>
           <path d="M70,140 L80,80 L220,80 L230,140 Z" fill={`url(#grad-metal-${uid})`} stroke={isLegendary ? `url(#grad-gold-${uid})` : '#475569'} strokeWidth="2" />
           <path d="M95,90 L205,90 L210,130 L90,130 Z" fill={colors.accent} fillOpacity={isLegendary ? "0.4" : "0.2"} stroke={colors.accent} strokeWidth={isLegendary ? 2 : 0} filter={`url(#glow-${uid})`} />
           <path d="M70,140 L80,80 L95,80 L85,140 Z" fill={colors.rim} />
           <path d="M230,140 L220,80 L205,80 L215,140 Z" fill={colors.rim} />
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
  const rarityStyle = RARITY_CARD_STYLES[rarity] || 'border-white/10 bg-slate-800/40';
  const isCase = title && title.includes('Кейс');

  return (
    <div className={`relative w-full h-auto rounded-2xl p-3 flex flex-col items-center justify-between overflow-hidden shadow-xl bg-gradient-to-br from-slate-900 to-black border border-white/10 group transition-all duration-300 transform hover:scale-105 hover:shadow-2xl ${isLocked ? 'opacity-50 grayscale' : ''}`} onClick={!isLocked ? onClick : undefined}>
      <div className={`absolute inset-0 rounded-full blur-3xl opacity-10 group-hover:opacity-20 transition-opacity`} style={{ background: elStyle ? elStyle.colors.accent : '#64748b' }} />
      <div className="mt-2 flex-grow flex items-center justify-center relative z-10 h-24 w-full">
        {isCase && element && rarity ? (<FantasyChest element={elStyle} rarity={rarity} />) : (<div className="text-5xl filter drop-shadow-lg transform group-hover:scale-110 transition-transform duration-300">{icon}</div>)}
        {isLocked && subtitle === 'SOLD' && (<div className="absolute inset-0 flex items-center justify-center z-30"><div className="bg-red-600 text-white font-black text-lg px-2 py-0.5 border-4 border-white/20 transform -rotate-12 shadow-xl">SOLD</div></div>)}
      </div>
      <div className="text-center mb-2 z-10 w-full">
        <h3 className={`text-[10px] font-bold leading-tight uppercase truncate w-full ${rarityTextColor}`}>{title}</h3>
        <p className="text-[9px] text-slate-500 font-mono uppercase tracking-widest mt-0.5">{subtitle}</p>
      </div>
      {(price || actionLabel) && (
        <button onClick={(e) => { e.stopPropagation(); onAction && onAction(); }} disabled={isLocked} className={`relative w-full py-2 rounded-lg font-extrabold text-[10px] uppercase tracking-wider transition-all duration-300 transform ${!isLocked ? 'bg-gradient-to-r from-amber-500 to-orange-600 text-white shadow-lg hover:scale-[1.02] hover:shadow-amber-500/50 active:scale-[0.98]' : 'bg-gray-700 text-gray-400 cursor-not-allowed border border-gray-600'} flex items-center justify-center gap-1`}>
          {(!isLocked && (price || (typeof actionLabel === 'string' && actionLabel.includes('💰')))) && <Gem size={12} className="text-yellow-200 fill-yellow-200" />}
          {price || actionLabel}
        </button>
      )}
    </div>
  );
};

const ShopScreen = () => {
  const [activeTab, setActiveTab] = useState('cases');
  const [activeElement, setActiveElement] = useState('Earth');
  const CASES_CONFIG = [
    { rarity: 'Common', name: 'Новичок', price: 100 },
    { rarity: 'Rare', name: 'Искатель', price: 500 },
    { rarity: 'Epic', name: 'Мастер', price: 1500 },
    { rarity: 'Legendary', name: 'Легенда', price: 5000, locked: true },
    { rarity: 'Mythical', name: 'Божество', price: 10000, locked: true }
  ];
  const BOOSTS_CONFIG = [
    { id: 1, type: 'boost', name: 'Малое зелье', xp: '+100 XP', price: 50, icon: '🧪' },
    { id: 2, type: 'boost', name: 'Среднее зелье', xp: '+500 XP', price: 200, icon: '⚗️' },
    { id: 3, type: 'boost', name: 'Эликсир', xp: '+1k XP', price: 350, icon: '🔮' },
    { id: 4, type: 'boost', name: 'Фолиант', xp: '+5k XP', price: 1500, icon: '📖' }
  ];
  const currentElement = ELEMENTS[activeElement];
  return (
    <div className="flex flex-col h-full">
      <div className="px-4 pt-4 pb-2 bg-[#0f0c29]/80 backdrop-blur-xl z-20 sticky top-0 border-b border-white/5">
        <h1 className="text-2xl font-black text-white mb-4 flex items-center gap-2"><ShoppingBag className="text-amber-400 fill-amber-400" /> Магазин</h1>
        <div className="flex gap-2 bg-slate-950 p-1 rounded-xl border border-white/10">
          <button onClick={() => setActiveTab('cases')} className={`flex-1 py-2 rounded-lg text-sm font-bold transition-all ${activeTab === 'cases' ? 'bg-amber-500 text-black shadow-lg' : 'text-slate-400 hover:text-white'}`}>Кейсы</button>
          <button onClick={() => setActiveTab('boosts')} className={`flex-1 py-2 rounded-lg text-sm font-bold transition-all ${activeTab === 'boosts' ? 'bg-fuchsia-500 text-white shadow-lg' : 'text-slate-400 hover:text-white'}`}>Бусты</button>
        </div>
        {activeTab === 'cases' && (
          <div className="flex gap-2 mt-3 overflow-x-auto no-scrollbar pb-1">
            {Object.values(ELEMENTS).map((el) => (
              <button key={el.id} onClick={() => setActiveElement(el.id)} className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg border transition-all duration-300 text-xs whitespace-nowrap ${activeElement === el.id ? `${el.buttonBg} ${el.border} text-white shadow` : 'bg-slate-800/50 border-transparent text-slate-500 hover:bg-slate-800'}`}>
                {el.icon}<span className="font-bold">{el.name}</span>
              </button>
            ))}
          </div>
        )}
      </div>
      <div className="flex-1 overflow-y-auto custom-scrollbar p-4 pb-24">
        <div className="grid grid-cols-3 gap-x-2 gap-y-6 mt-2">
          {activeTab === 'cases' && CASES_CONFIG.map((item, i) => (
            <ShelfCard
              key={i}
              title={`Кейс ${item.name}`}
              subtitle={item.rarity}
              rarity={item.rarity}
              element={activeElement}
              price={item.price}
              isLocked={item.locked}
              onAction={() => console.log('Buy', item.name)}
            />
          ))}
          {activeTab === 'boosts' && BOOSTS_CONFIG.map((item, i) => (
            <ShelfCard
              key={i}
              title={item.name}
              subtitle={item.xp}
              rarity="Common"
              icon={item.icon}
              price={item.price}
              isLocked={false}
              onAction={() => console.log('Buy', item.name)}
            />
          ))}
        </div>
      </div>
    </div>
  );
};

const SettingsScreen = () => {
  const [sound, setSound] = useState(true);
  const [lang, setLang] = useState('RU');
  return (
    <div className="p-4 pb-24 pt-10">
      <h1 className="text-3xl font-black text-white mb-6 flex items-center gap-2">
        <Settings className="text-slate-400" /> Настройки
      </h1>
      <div className="bg-[#0f0c29]/50 backdrop-blur-md rounded-2xl overflow-hidden border border-white/5 divide-y divide-white/5">
        <div className="p-5 flex justify-between items-center">
          <div className="flex items-center gap-4">
            <div className={`p-2 rounded-lg ${sound ? 'bg-emerald-500/20 text-emerald-400' : 'bg-rose-500/20 text-rose-400'}`}>
              {sound ? <Volume2 size={20} /> : <VolumeX size={20} />}
            </div>
            <div>
              <div className="font-bold text-white text-sm">Звуковые эффекты</div>
              <div className="text-xs text-slate-500">Музыка и звуки интерфейса</div>
            </div>
          </div>
          <button onClick={() => setSound(!sound)} className={`w-12 h-7 rounded-full relative transition-colors duration-300 ${sound ? 'bg-emerald-600' : 'bg-slate-700'}`}>
            <div className={`absolute top-1 w-5 h-5 bg-white rounded-full shadow-md transition-all duration-300 ${sound ? 'left-6' : 'left-1'}`} />
          </button>
        </div>
        <div className="p-5 flex justify-between items-center">
          <div className="flex items-center gap-4">
            <div className="p-2 rounded-lg bg-cyan-500/20 text-cyan-400">
              <Languages size={20} />
            </div>
            <div>
              <div className="font-bold text-white text-sm">Язык интерфейса</div>
              <div className="text-xs text-slate-500">Текущий: {lang === 'RU' ? 'Русский' : 'English'}</div>
            </div>
          </div>
          <button onClick={() => setLang(lang === 'RU' ? 'EN' : 'RU')} className="bg-slate-700 hover:bg-slate-600 px-3 py-1.5 rounded-lg text-white text-xs font-bold min-w-[50px] transition-colors">
            {lang}
          </button>
        </div>
        <a href="https://t.me/your_channel" target="_blank" rel="noopener noreferrer" className="p-5 flex justify-between items-center hover:bg-white/5 transition-colors group">
          <div className="flex items-center gap-4">
            <div className="p-2 rounded-lg bg-indigo-500/20 text-indigo-400">
              <Send size={20} />
            </div>
            <div>
              <div className="font-bold text-white text-sm group-hover:text-indigo-400 transition-colors">Telegram Канал</div>
              <div className="text-xs text-slate-500">Новости и обновления</div>
            </div>
          </div>
          <ChevronRight className="text-slate-600 group-hover:text-white transition-colors" size={20} />
        </a>
      </div>
      <div className="mt-8 text-center">
        <p className="text-slate-600 text-xs font-mono">ID: 849302 • v1.3.0</p>
      </div>
    </div>
  );
};

// ==========================================
// 5. MAIN APP
// ==========================================

export default function HuntApp() {
  const [activeTab, setActiveTab] = useState('home');
  const [user, setUser] = useState(null);
  const [pets, setPets] = useState([]);
  const [toast, setToast] = useState(null);
  const [gameActive, setGameActive] = useState(false);
  const [pvpActive, setPvpActive] = useState(false);
  const [selectedGamePetId, setSelectedGamePetId] = useState(null);
  const [showGameSelection, setShowGameSelection] = useState(false);
  const [selectionMode, setSelectionMode] = useState(null); // 'sprint' or 'pvp'
  const [loading, setLoading] = useState(true);
  const [showStarterSelection, setShowStarterSelection] = useState(false);
  const [starterPets, setStarterPets] = useState([]);
  const [showDailyTasks, setShowDailyTasks] = useState(false);
  const [dailyProgress, setDailyProgress] = useState({ levelUp: 0, adventure: 0, pvp: 0 });
  const [claimedTasks, setClaimedTasks] = useState({});

  const walletAddress = useTonAddress();
  const [tonConnectUI] = useTonConnectUI();

  const showToast = (message, type = 'success') => {
    setToast({ message, type });
  };

  const refreshUser = async () => {
    if (!user) return;
    try {
      const response = await userAPI.getById(user.id);
      setUser(response.data);
    } catch (error) {
      console.error('Failed to refresh user:', error);
    }
  };

  const refreshPets = async () => {
    if (!user) return;
    try {
      const response = await petAPI.getUserPets(user.id);
      setPets(response.data);
    } catch (error) {
      console.error('Failed to refresh pets:', error);
    }
  };

  // Initialize app
  useEffect(() => {
    const initializeApp = async () => {
      try {
        setLoading(true);

        // Initialize Telegram WebApp
        if (window.Telegram?.WebApp) {
          window.Telegram.WebApp.ready();
          window.Telegram.WebApp.expand();
        }

        const telegramUser = getTelegramUser();
        const telegramId = parseInt(telegramUser.id, 10);

        let userData;
        try {
          const response = await userAPI.getByTelegramId(telegramId);
          userData = response.data;
        } catch (error) {
          if (error.response?.status === 404) {
            const response = await userAPI.create({
              telegram_id: telegramId,
              username: telegramUser.username || '',
              first_name: telegramUser.first_name || '',
              last_name: telegramUser.last_name || ''
            });
            userData = response.data;
          } else {
            throw error;
          }
        }

        setUser(userData);

        // Load pets
        try {
          const petsResponse = await petAPI.getUserPets(userData.id);
          setPets(petsResponse.data);

          if (petsResponse.data.length === 0) {
            // Load starter pets
            const startersResponse = await userAPI.getStarterPets();
            // Transform starter pets data to match expected format
            const transformedStarters = startersResponse.data.options.map(opt => ({
              species: {
                id: opt.species_id,
                name: opt.species_name,
                description: opt.description
              },
              element: {
                id: opt.element_id,
                name: opt.element_name
              },
              base_stats: opt.base_stats
            }));
            setStarterPets(transformedStarters);
            setShowStarterSelection(true);
          }
        } catch (petsError) {
          console.error('Failed to load pets:', petsError);
        }
      } catch (error) {
        console.error('Failed to initialize app:', error);
        showToast('Ошибка инициализации', 'error');
      } finally {
        setLoading(false);
      }
    };

    initializeApp();
  }, []);

  // Handle TON wallet connection
  useEffect(() => {
    if (walletAddress && user && user.wallet_address !== walletAddress) {
      userAPI.linkWallet(user.id, walletAddress)
        .then(() => {
          setUser({ ...user, wallet_address: walletAddress });
          showToast('Кошелек подключен!');
        })
        .catch(error => {
          console.error('Failed to link wallet:', error);
          showToast('Ошибка подключения кошелька', 'error');
        });
    }
  }, [walletAddress, user]);

  const handleSelectStarter = async (starterPet) => {
    try {
      await userAPI.chooseStarter(user.id, starterPet.species.id, starterPet.element.id, starterPet.species.name);
      showToast(`${starterPet.species.name} выбран!`);
      setShowStarterSelection(false);
      await refreshPets();
    } catch (error) {
      console.error('Failed to choose starter:', error);
      showToast('Ошибка выбора стартового питомца', 'error');
    }
  };

  const handleEquipPet = (petToEquip) => {
    // Локальное управление активными питомцами без сохранения в БД
    const elementName = petToEquip.element?.name || 'Earth';
    const activePetsOfSameElement = pets.filter(p => p.is_active && p.element?.name === elementName);

    // Проверяем есть ли свободный слот (максимум 3 слота одного элемента)
    if (activePetsOfSameElement.length < 3) {
      setPets(prev => prev.map(p => p.id === petToEquip.id ? { ...p, is_active: true } : p));
      showToast(`${petToEquip.name} добавлен в отряд!`);
    } else {
      showToast(`Нет свободного слота стихии ${ELEMENTS[elementName]?.name || elementName}!`, 'error');
    }
  };

  const handleUnequipPet = (petToUnequip) => {
    setPets(prev => prev.map(p => p.id === petToUnequip.id ? { ...p, is_active: false } : p));
    showToast(`${petToUnequip.name} убран в инвентарь.`);
    if (selectedGamePetId === petToUnequip.id) {
      setSelectedGamePetId(null);
    }
  };

  const handleUpdatePet = async (updatedPet) => {
    setPets(prev => prev.map(p => p.id === updatedPet.id ? updatedPet : p));
  };

  const DAILY_QUESTS = [
    { id: 'levelUp', title: 'Повысить уровень до 2', target: 1, reward: 500, claimed: claimedTasks['levelUp'] },
    { id: 'adventure', title: 'Сыграть в Спринт', target: 1, reward: 200, claimed: claimedTasks['adventure'] },
    { id: 'pvp', title: 'Победить в PvP', target: 1, reward: 300, claimed: claimedTasks['pvp'] }
  ];

  const handleClaimTask = (taskId) => {
    const task = DAILY_QUESTS.find(t => t.id === taskId);
    if (task && !claimedTasks[taskId]) {
      setUser(prev => ({ ...prev, balance: prev.balance + task.reward }));
      setClaimedTasks(prev => ({ ...prev, [taskId]: true }));
      showToast(`Награда получена: ${task.reward} монет!`);
    }
  };

  const handleBattleStartClick = () => {
    const activeGamePet = pets.find(p => p.id === selectedGamePetId && p.is_active);
    if (activeGamePet) {
      setSelectionMode('sprint');
      setGameActive(true);
    } else {
      setSelectionMode('sprint');
      setShowGameSelection(true);
    }
  };

  const handlePvPStartClick = () => {
    const activeGamePet = pets.find(p => p.id === selectedGamePetId && p.is_active);
    if (activeGamePet) {
      setSelectionMode('pvp');
      setPvpActive(true);
    } else {
      setSelectionMode('pvp');
      setShowGameSelection(true);
    }
  };

  const handleChangeFighter = () => {
    setShowGameSelection(true);
  };

  const handleGameReward = async (reward) => {
    try {
      // Update user balance
      setUser(prev => ({ ...prev, balance: prev.balance + reward }));
      showToast(`Получено ${reward} монет!`);
      setGameActive(false);

      // Update daily progress
      if (selectionMode === 'sprint') {
        setDailyProgress(prev => ({ ...prev, adventure: 1 }));
      }

      await refreshUser();
    } catch (error) {
      console.error('Failed to process reward:', error);
    }
  };

  const handlePvPReward = async (reward) => {
    try {
      setUser(prev => ({ ...prev, balance: prev.balance + reward }));
      if (reward > 0) {
        showToast(`Победа! Получено ${reward} монет!`);
        setDailyProgress(prev => ({ ...prev, pvp: 1 }));
      } else {
        showToast('Поражение!', 'error');
      }
      setPvpActive(false);
      await refreshUser();
    } catch (error) {
      console.error('Failed to process PvP reward:', error);
    }
  };

  const currentSelectedPet = pets.find(p => p.id === selectedGamePetId);

  if (loading) {
    return (
      <div className="min-h-screen bg-[conic-gradient(at_top_left,_var(--tw-gradient-stops))] from-slate-900 via-[#240b36] to-slate-900 flex items-center justify-center">
        <Loader2 className="w-12 h-12 text-white animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[conic-gradient(at_top_left,_var(--tw-gradient-stops))] from-slate-900 via-[#240b36] to-slate-900 font-sans select-none flex justify-center text-white">
      <div className="w-full max-w-md bg-transparent shadow-2xl min-h-screen relative flex flex-col overflow-hidden">
        {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}

        {showStarterSelection && starterPets.length > 0 && (
          <StarterSelectionScreen onSelect={handleSelectStarter} starterPets={starterPets} />
        )}

        {showGameSelection && (
          <GamePetSelectionModal
            pets={pets}
            onClose={() => setShowGameSelection(false)}
            onSelect={(pet) => {
              setSelectedGamePetId(pet.id);
              setShowGameSelection(false);
              if (selectionMode === 'sprint') {
                setGameActive(true);
              } else if (selectionMode === 'pvp') {
                setPvpActive(true);
              }
            }}
          />
        )}

        {showDailyTasks && (
          <DailyTasksModal
            tasks={DAILY_QUESTS}
            progress={dailyProgress}
            onClaim={handleClaimTask}
            onClose={() => setShowDailyTasks(false)}
          />
        )}

        {gameActive && currentSelectedPet && (
          <PetSprintGame
            pet={currentSelectedPet}
            onClose={() => setGameActive(false)}
            onReward={handleGameReward}
            onReselect={() => { setGameActive(false); setSelectionMode('sprint'); setShowGameSelection(true); }}
          />
        )}

        {pvpActive && currentSelectedPet && (
          <PetPvPGame
            pet1={currentSelectedPet}
            pet2={{ species: { name: 'Griffin' }, element: { name: 'Air' } }}
            onClose={() => setPvpActive(false)}
            onReward={handlePvPReward}
          />
        )}

        <div className="flex-1 overflow-y-auto custom-scrollbar relative z-10">
          {activeTab === 'home' && (
            <>
              <div className="absolute top-20 right-4 z-20">
                <button onClick={() => setShowDailyTasks(true)} className="bg-slate-800/80 p-3 rounded-full border border-white/20 shadow-lg hover:bg-slate-700 transition-colors">
                  <ClipboardList className="text-amber-400" size={24} />
                  {!Object.values(claimedTasks).every(Boolean) && Object.keys(dailyProgress).some(k => dailyProgress[k] >= 1 && !claimedTasks[k]) && (
                    <div className="absolute top-0 right-0 w-3 h-3 bg-red-500 rounded-full border border-black" />
                  )}
                </button>
              </div>
              <HomeScreen
                user={user}
                pets={pets}
                onUnequip={handleUnequipPet}
                onUpdatePet={handleUpdatePet}
                showToast={showToast}
                refreshUser={refreshUser}
              />
            </>
          )}
          {activeTab === 'shop' && <ShopScreen />}
          {activeTab === 'battle' && (
            <BattleScreen
              onStartGame={handleBattleStartClick}
              onStartPvP={handlePvPStartClick}
              onChangePet={handleChangeFighter}
              selectedPet={currentSelectedPet}
            />
          )}
          {activeTab === 'inventory' && (
            <InventoryScreen
              pets={pets}
              onEquip={handleEquipPet}
              onUpdatePet={handleUpdatePet}
              showToast={showToast}
            />
          )}
          {activeTab === 'settings' && <SettingsScreen />}
        </div>

        <div className="fixed bottom-6 left-1/2 transform -translate-x-1/2 w-[90%] max-w-[380px] bg-[#0f0c29]/80 backdrop-blur-xl border border-white/10 rounded-3xl p-2 flex justify-between items-center shadow-2xl z-50">
          <NavIcon active={activeTab === 'shop'} onClick={() => setActiveTab('shop')} icon={<ShoppingBag />} />
          <NavIcon active={activeTab === 'inventory'} onClick={() => setActiveTab('inventory')} icon={<Backpack />} />
          <div className="relative -top-6">
            <button onClick={() => setActiveTab('home')} className={`w-16 h-16 rounded-full bg-gradient-to-tr from-fuchsia-600 to-purple-700 shadow-lg shadow-fuchsia-500/40 flex items-center justify-center text-white border-4 border-[#0f0c29] transform transition-transform active:scale-95 ${activeTab === 'home' ? 'scale-110' : ''}`}>
              <Home size={28} fill="currentColor" className="text-white" />
            </button>
          </div>
          <NavIcon active={activeTab === 'battle'} onClick={() => setActiveTab('battle')} icon={<Swords />} />
          <NavIcon active={activeTab === 'settings'} onClick={() => setActiveTab('settings')} icon={<Settings />} />
        </div>
      </div>

      <style>{`
        @keyframes float { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-10px); } }
        .animate-float { animation: float 4s ease-in-out infinite; }
        @keyframes fade-in { from { opacity: 0; } to { opacity: 1; } }
        .animate-fade-in { animation: fade-in 0.3s ease-out; }
        @keyframes scale-in { from { transform: scale(0); } to { transform: scale(1); } }
        .animate-scale-in { animation: scale-in 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275); }
        .custom-scrollbar::-webkit-scrollbar { width: 6px; }
        .custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
        .custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255, 255, 255, 0.1); border-radius: 3px; }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover { background: rgba(255, 255, 255, 0.2); }
        .no-scrollbar::-webkit-scrollbar { display: none; }
        .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
      `}</style>
    </div>
  );
}
