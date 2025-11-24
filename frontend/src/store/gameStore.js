import { create } from 'zustand'

const useGameStore = create((set, get) => ({
  // User state
  user: null,
  setUser: (user) => set({ user }),

  // Update user balance
  updateBalance: (coins = 0, ton = 0) => set((state) => ({
    user: state.user ? {
      ...state.user,
      coins: (state.user.coins || 0) + coins,
      ton_balance: (state.user.ton_balance || 0) + ton
    } : null
  })),

  // Pets state
  pets: [],
  selectedPet: null,
  setPets: (pets) => set({ pets }),
  setSelectedPet: (pet) => set({ selectedPet: pet }),
  addPet: (newPet) => set((state) => ({
    pets: [...state.pets, newPet]
  })),
  updatePet: (updatedPet) => set((state) => ({
    pets: state.pets.map(p => p.id === updatedPet.id ? updatedPet : p),
    selectedPet: state.selectedPet?.id === updatedPet.id ? updatedPet : state.selectedPet
  })),

  // Active squad (is_active = true)
  getActivePets: () => get().pets.filter(p => p.is_active),
  getInventoryPets: () => get().pets.filter(p => !p.is_active),

  // Slots state
  slots: [],
  setSlots: (slots) => set({ slots }),
  addSlot: (slot) => set((state) => ({
    slots: [...state.slots, slot]
  })),

  // Inventory items (cases, boosts)
  inventory: [],
  setInventory: (inventory) => set({ inventory }),
  addInventoryItem: (item) => set((state) => {
    const existingIndex = state.inventory.findIndex(i =>
      i.type === item.type && i.rarity === item.rarity && i.element_id === item.element_id
    );
    if (existingIndex !== -1) {
      return {
        inventory: state.inventory.map((i, idx) =>
          idx === existingIndex ? { ...i, count: i.count + 1 } : i
        )
      };
    }
    return { inventory: [...state.inventory, { ...item, count: 1 }] };
  }),
  removeInventoryItem: (itemId) => set((state) => ({
    inventory: state.inventory.map(i =>
      i.id === itemId ? { ...i, count: i.count - 1 } : i
    ).filter(i => i.count > 0)
  })),

  // Battle state
  battleTeam: [],
  addToBattleTeam: (pet) => set((state) => {
    if (state.battleTeam.length < 3 && !state.battleTeam.find(p => p.id === pet.id)) {
      return { battleTeam: [...state.battleTeam, pet] }
    }
    return state
  }),
  removeFromBattleTeam: (petId) => set((state) => ({
    battleTeam: state.battleTeam.filter(p => p.id !== petId)
  })),
  clearBattleTeam: () => set({ battleTeam: [] }),

  // Breeding state
  breedingParents: [],
  setBreedingParents: (parents) => set({ breedingParents: parents }),
  addBreedingParent: (pet) => set((state) => {
    if (state.breedingParents.length < 2 && !state.breedingParents.find(p => p.id === pet.id)) {
      return { breedingParents: [...state.breedingParents, pet] }
    }
    return state
  }),
  clearBreedingParents: () => set({ breedingParents: [] }),

  // Daily tasks
  dailyProgress: { levelUp: 0, adventure: 0, pvp: 0 },
  claimedTasks: {},
  setDailyProgress: (progress) => set({ dailyProgress: progress }),
  updateDailyProgress: (taskId, value) => set((state) => ({
    dailyProgress: { ...state.dailyProgress, [taskId]: value }
  })),
  setClaimedTask: (taskId) => set((state) => ({
    claimedTasks: { ...state.claimedTasks, [taskId]: true }
  })),

  // UI state
  loading: false,
  setLoading: (loading) => set({ loading }),
  notification: null,
  showNotification: (message, type = 'info') =>
    set({ notification: { message, type } }),
  clearNotification: () => set({ notification: null }),

  // Starter selection state
  starterSelectionActive: false,
  setStarterSelectionActive: (active) => set({ starterSelectionActive: active }),

  // Language
  lang: 'RU',
  setLang: (lang) => set({ lang }),

  // Elements (loaded from backend)
  elements: [],
  setElements: (elements) => set({ elements }),

  // Pet species (loaded from backend)
  species: [],
  setSpecies: (species) => set({ species })
}))

export default useGameStore
