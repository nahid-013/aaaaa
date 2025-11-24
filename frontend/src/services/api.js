import axios from 'axios'

const DEFAULT_API_PATH = '/api/v1'

const normalizeBase = (base) => {
  if (!base) return base
  return base.endsWith('/') ? base.slice(0, -1) : base
}

const resolveApiBase = () => {

  const url = `http://localhost:8000${DEFAULT_API_PATH}`;
  console.log('Using API_BASE:', url);
  return url;
}

const API_BASE = resolveApiBase()

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
    // 'ngrok-skip-browser-warning': 'true'
  }
})


// User API
export const userAPI = {
  create: (userData) => api.post('/users/', userData),
  getByTelegramId: (telegramId) => api.get(`/users/telegram/${telegramId}`),
  getById: (userId) => api.get(`/users/${userId}`),
  update: (userId, updateData) => api.put(`/users/${userId}`, updateData),
  linkWallet: (userId, walletAddress) =>
    api.post(`/users/${userId}/wallet/link`, { wallet_address: walletAddress }),
  unlinkWallet: (userId) => api.post(`/users/${userId}/wallet/unlink`),
  donate: (userId, amount, transactionHash = null) =>
    api.post(`/users/${userId}/donate`, { amount, transaction_hash: transactionHash }),
  getStarterPets: () => api.get('/users/starter-pets'),
  chooseStarter: (userId, speciesId, elementId, petName) =>
    api.post(`/users/${userId}/choose-starter`, {
      species_id: speciesId,
      element_id: elementId,
      pet_name: petName
    })
}

// Pet API
export const petAPI = {
  create: (ownerId, petData) => api.post(`/pets/?owner_id=${ownerId}`, petData),
  getById: (petId) => api.get(`/pets/${petId}`),
  getUserPets: (userId) => api.get(`/pets/user/${userId}`),
  update: (petId, updateData) => api.put(`/pets/${petId}`, updateData),
  care: (petId, action) => api.post(`/pets/${petId}/care`, { action })
}

// Battle API
export const battleAPI = {
  create: (initiatorId, petIds, defenderId = null) =>
    api.post(`/battles/?initiator_id=${initiatorId}`, {
      pet_ids: petIds,
      defender_id: defenderId
    }),
  getById: (battleId) => api.get(`/battles/${battleId}`),
  getUserBattles: (userId, limit = 10) =>
    api.get(`/battles/user/${userId}?limit=${limit}`)
}

// Breeding API
export const breedingAPI = {
  create: (ownerId, parent1Id, parent2Id) =>
    api.post(`/breeding/?owner_id=${ownerId}`, {
      parent1_id: parent1Id,
      parent2_id: parent2Id
    }),
  complete: (breedingId) => api.post(`/breeding/${breedingId}/complete`),
  getById: (breedingId) => api.get(`/breeding/${breedingId}`),
  getUserBreedings: (userId) => api.get(`/breeding/user/${userId}`)
}

// Reward API
export const rewardAPI = {
  claim: (userId, petId = null) =>
    api.post(`/rewards/claim?user_id=${userId}`, { pet_id: petId }),
  getTodayStatus: (userId) => api.get(`/rewards/today/${userId}`)
}

// Solo Run API
export const soloRunAPI = {
  start: (userId, petId) =>
    api.post(`/solo-runs/start?user_id=${userId}`, { pet_id: petId }),
  complete: (runId, metrics) =>
    api.post(`/solo-runs/${runId}/complete`, metrics),
  getUserHistory: (userId, limit = 10, offset = 0) =>
    api.get(`/solo-runs/history/${userId}?limit=${limit}&offset=${offset}`),
  getPetHistory: (petId, limit = 10) =>
    api.get(`/solo-runs/pet/${petId}/history?limit=${limit}`)
}

// Elements API
export const elementsAPI = {
  getAll: () => api.get('/elements/'),
  getById: (elementId) => api.get(`/elements/${elementId}`)
}

// Pet Species API
export const speciesAPI = {
  getAll: () => api.get('/pet-species/'),
  getById: (speciesId) => api.get(`/pet-species/${speciesId}`)
}

// Quests API
export const questsAPI = {
  getUserQuests: (userId) => api.get(`/quests/user/${userId}`),
  claimQuest: (userId, questId) => api.post(`/quests/user/${userId}/claim/${questId}`)
}

// Admin API
export const adminAPI = {
  getAllUsers: (adminUserId, skip = 0, limit = 100) =>
    api.get(`/admin/users?admin_user_id=${adminUserId}&skip=${skip}&limit=${limit}`),
  toggleUserAdmin: (adminUserId, userId, makeAdmin) =>
    api.put(`/admin/users/${userId}/admin?admin_user_id=${adminUserId}&make_admin=${makeAdmin}`),
  addPetToUser: (adminUserId, userId, petData) =>
    api.post(`/admin/users/${userId}/pets?admin_user_id=${adminUserId}`, petData),
  removePet: (adminUserId, petId) =>
    api.delete(`/admin/pets/${petId}?admin_user_id=${adminUserId}`),
  getUserPets: (adminUserId, userId) =>
    api.get(`/admin/users/${userId}/pets?admin_user_id=${adminUserId}`)
}

// Case API
export const caseAPI = {
  getAllCases: (activeOnly = true) => api.get(`/cases/?active_only=${activeOnly}`),
  getCaseById: (caseId) => api.get(`/cases/${caseId}`),
  getUserCases: (userId, includeOpened = false) =>
    api.get(`/cases/user/${userId}/cases?include_opened=${includeOpened}`),
  getReadyCases: (userId) => api.get(`/cases/user/${userId}/cases/ready`),
  startUnlocking: (userId, userCaseId) =>
    api.post(`/cases/user/${userId}/unlock/start`, { user_case_id: userCaseId }),
  openCase: (userId, userCaseId) =>
    api.post(`/cases/user/${userId}/open`, { user_case_id: userCaseId }),
  speedUpCase: (userId, userCaseId) =>
    api.post(`/cases/user/${userId}/speedup`, { user_case_id: userCaseId }),
  purchaseCase: (userId, caseId, quantity = 1) =>
    api.post(`/cases/purchase`, { user_id: userId, case_id: caseId, quantity })
}

export default api
