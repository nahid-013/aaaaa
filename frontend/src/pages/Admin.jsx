import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import useGameStore from '../store/gameStore'
import { adminAPI } from '../services/api'

const Admin = () => {
  const navigate = useNavigate()
  const { user } = useGameStore()
  const [users, setUsers] = useState([])
  const [selectedUser, setSelectedUser] = useState(null)
  const [userPets, setUserPets] = useState([])
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')

  // Pet creation form
  const [petForm, setPetForm] = useState({
    name: '',
    species_id: 1
  })

  useEffect(() => {
    // Check if user is admin
    if (!user?.is_admin) {
      navigate('/')
      return
    }
    loadUsers()
  }, [user, navigate])

  const loadUsers = async () => {
    try {
      setLoading(true)
      const response = await adminAPI.getAllUsers(user.id)
      setUsers(response.data)
    } catch (error) {
      console.error('Failed to load users:', error)
      setMessage('Failed to load users')
    } finally {
      setLoading(false)
    }
  }

  const loadUserPets = async (userId) => {
    try {
      const response = await adminAPI.getUserPets(user.id, userId)
      setUserPets(response.data)
    } catch (error) {
      console.error('Failed to load user pets:', error)
      setMessage('Failed to load user pets')
    }
  }

  const handleSelectUser = (selectedUser) => {
    setSelectedUser(selectedUser)
    setUserPets([])
    loadUserPets(selectedUser.id)
  }

  const handleToggleAdmin = async (targetUser) => {
    try {
      setLoading(true)
      await adminAPI.toggleUserAdmin(user.id, targetUser.id, !targetUser.is_admin)
      setMessage(`Successfully ${!targetUser.is_admin ? 'granted' : 'revoked'} admin access for ${targetUser.first_name}`)
      loadUsers()
      if (selectedUser?.id === targetUser.id) {
        setSelectedUser({ ...selectedUser, is_admin: !targetUser.is_admin })
      }
    } catch (error) {
      console.error('Failed to toggle admin status:', error)
      setMessage(`Failed to toggle admin status: ${error.response?.data?.detail || error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const handleAddPet = async (e) => {
    e.preventDefault()
    if (!selectedUser) return

    try {
      setLoading(true)
      await adminAPI.addPetToUser(user.id, selectedUser.id, petForm)
      setMessage(`Successfully added pet ${petForm.name} to ${selectedUser.first_name}`)
      loadUserPets(selectedUser.id)
      setPetForm({ name: '', species_id: 1 })
    } catch (error) {
      console.error('Failed to add pet:', error)
      setMessage(`Failed to add pet: ${error.response?.data?.detail || error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const handleRemovePet = async (pet) => {
    if (!window.confirm(`Are you sure you want to remove ${pet.name}?`)) return

    try {
      setLoading(true)
      await adminAPI.removePet(user.id, pet.id)
      setMessage(`Successfully removed pet ${pet.name}`)
      loadUserPets(selectedUser.id)
    } catch (error) {
      console.error('Failed to remove pet:', error)
      setMessage(`Failed to remove pet: ${error.response?.data?.detail || error.message}`)
    } finally {
      setLoading(false)
    }
  }

  if (!user?.is_admin) {
    return null
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">Admin Panel</h1>
        <p className="page-subtitle">Manage users and pets</p>
      </div>

      {message && (
        <div className="card" style={{ marginBottom: '16px', backgroundColor: 'var(--tg-theme-secondary-bg-color)' }}>
          <p>{message}</p>
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '16px' }}>
        {/* Users List */}
        <div className="card">
          <h3 style={{ marginBottom: '12px' }}>Users</h3>
          <div style={{ maxHeight: '500px', overflowY: 'auto' }}>
            {loading && users.length === 0 ? (
              <p>Loading users...</p>
            ) : (
              users.map((u) => (
                <div
                  key={u.id}
                  onClick={() => handleSelectUser(u)}
                  style={{
                    padding: '12px',
                    marginBottom: '8px',
                    backgroundColor: selectedUser?.id === u.id ? 'var(--tg-theme-button-color)' : 'var(--tg-theme-secondary-bg-color)',
                    borderRadius: '8px',
                    cursor: 'pointer'
                  }}
                >
                  <div style={{ fontWeight: 'bold' }}>
                    {u.first_name} {u.last_name}
                  </div>
                  <div style={{ fontSize: '12px', color: 'var(--tg-theme-hint-color)' }}>
                    @{u.username || 'No username'}
                  </div>
                  {u.is_admin && (
                    <div style={{ fontSize: '12px', color: 'var(--tg-theme-button-color)', marginTop: '4px' }}>
                      Admin
                    </div>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        {/* Selected User Details */}
        <div>
          {selectedUser ? (
            <>
              <div className="card" style={{ marginBottom: '16px' }}>
                <h3 style={{ marginBottom: '12px' }}>
                  {selectedUser.first_name} {selectedUser.last_name}
                </h3>
                <div style={{ fontSize: '14px', marginBottom: '8px' }}>
                  <strong>Telegram ID:</strong> {selectedUser.telegram_id}
                </div>
                <div style={{ fontSize: '14px', marginBottom: '8px' }}>
                  <strong>Level:</strong> {selectedUser.level} ({selectedUser.experience} XP)
                </div>
                <div style={{ fontSize: '14px', marginBottom: '8px' }}>
                  <strong>Coins:</strong> {selectedUser.coins}
                </div>
                <div style={{ fontSize: '14px', marginBottom: '12px' }}>
                  <strong>Admin:</strong> {selectedUser.is_admin ? 'Yes' : 'No'}
                </div>
                <button
                  className="action-button secondary-button"
                  onClick={() => handleToggleAdmin(selectedUser)}
                  disabled={loading}
                >
                  {selectedUser.is_admin ? 'Revoke Admin' : 'Grant Admin'}
                </button>
              </div>

              {/* Add Pet Form */}
              <div className="card" style={{ marginBottom: '16px' }}>
                <h3 style={{ marginBottom: '12px' }}>Add Pet</h3>
                <form onSubmit={handleAddPet}>
                  <div style={{ marginBottom: '12px' }}>
                    <label style={{ display: 'block', marginBottom: '4px', fontSize: '14px' }}>
                      Pet Name
                    </label>
                    <input
                      type="text"
                      value={petForm.name}
                      onChange={(e) => setPetForm({ ...petForm, name: e.target.value })}
                      required
                      style={{
                        width: '100%',
                        padding: '8px',
                        borderRadius: '8px',
                        border: '1px solid var(--tg-theme-hint-color)',
                        backgroundColor: 'var(--tg-theme-secondary-bg-color)',
                        color: 'var(--tg-theme-text-color)'
                      }}
                    />
                  </div>
                  <div style={{ marginBottom: '12px' }}>
                    <label style={{ display: 'block', marginBottom: '4px', fontSize: '14px' }}>
                      Species ID
                    </label>
                    <input
                      type="number"
                      value={petForm.species_id}
                      onChange={(e) => setPetForm({ ...petForm, species_id: parseInt(e.target.value) })}
                      required
                      min="1"
                      style={{
                        width: '100%',
                        padding: '8px',
                        borderRadius: '8px',
                        border: '1px solid var(--tg-theme-hint-color)',
                        backgroundColor: 'var(--tg-theme-secondary-bg-color)',
                        color: 'var(--tg-theme-text-color)'
                      }}
                    />
                  </div>
                  <button type="submit" className="action-button" disabled={loading}>
                    Add Pet
                  </button>
                </form>
              </div>

              {/* User Pets */}
              <div className="card">
                <h3 style={{ marginBottom: '12px' }}>User Pets ({userPets.length})</h3>
                <div style={{ maxHeight: '300px', overflowY: 'auto' }}>
                  {userPets.length === 0 ? (
                    <p style={{ color: 'var(--tg-theme-hint-color)' }}>No pets yet</p>
                  ) : (
                    userPets.map((pet) => (
                      <div
                        key={pet.id}
                        style={{
                          padding: '12px',
                          marginBottom: '8px',
                          backgroundColor: 'var(--tg-theme-secondary-bg-color)',
                          borderRadius: '8px',
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center'
                        }}
                      >
                        <div>
                          <div style={{ fontWeight: 'bold' }}>{pet.name}</div>
                          <div style={{ fontSize: '12px', color: 'var(--tg-theme-hint-color)' }}>
                            Level {pet.level} • Species ID: {pet.species_id}
                          </div>
                        </div>
                        <button
                          onClick={() => handleRemovePet(pet)}
                          disabled={loading}
                          style={{
                            padding: '6px 12px',
                            borderRadius: '6px',
                            backgroundColor: 'var(--tg-theme-destructive-text-color)',
                            color: 'white',
                            border: 'none',
                            cursor: 'pointer'
                          }}
                        >
                          Remove
                        </button>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </>
          ) : (
            <div className="card">
              <p style={{ color: 'var(--tg-theme-hint-color)' }}>
                Select a user to manage
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Admin
