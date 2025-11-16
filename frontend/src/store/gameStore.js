import { create } from 'zustand'

const useGameStore = create((set, get) => ({
  // User state
  user: null,
  setUser: (user) => set({ user }),

  // Pets state
  pets: [],
  selectedPet: null,
  setPets: (pets) => set({ pets }),
  setSelectedPet: (pet) => set({ selectedPet: pet }),
  updatePet: (updatedPet) => set((state) => ({
    pets: state.pets.map(p => p.id === updatedPet.id ? updatedPet : p),
    selectedPet: state.selectedPet?.id === updatedPet.id ? updatedPet : state.selectedPet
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

  // UI state
  loading: false,
  setLoading: (loading) => set({ loading }),
  notification: null,
  showNotification: (message, type = 'info') =>
    set({ notification: { message, type } }),
  clearNotification: () => set({ notification: null }),

  // Starter selection state
  starterSelectionActive: false,
  setStarterSelectionActive: (active) => set({ starterSelectionActive: active })
}))

export default useGameStore
