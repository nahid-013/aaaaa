import { useState, useEffect } from 'react'
import { useTonConnectUI, useTonWallet, useTonAddress } from '@tonconnect/ui-react'
import useGameStore from '../store/gameStore'
import { userAPI } from '../services/api'

const Wallet = () => {
  const { user, setUser, showNotification } = useGameStore()
  const [tonConnectUI] = useTonConnectUI()
  const wallet = useTonWallet()
  const userFriendlyAddress = useTonAddress()
  const [loading, setLoading] = useState(false)
  const [donationAmount, setDonationAmount] = useState('')
  const [showDonateForm, setShowDonateForm] = useState(false)

  useEffect(() => {
    // Sync wallet address when wallet changes
    if (wallet?.account?.address && user && user.ton_wallet_address !== wallet.account.address) {
      handleLinkWallet(wallet.account.address)
    }
  }, [wallet?.account?.address, user])

  const handleLinkWallet = async (walletAddress) => {
    if (!user) return

    try {
      setLoading(true)
      const response = await userAPI.linkWallet(user.id, walletAddress)
      setUser(response.data)
      showNotification('Wallet linked successfully!', 'success')
    } catch (error) {
      console.error('Failed to link wallet:', error)
      showNotification(error.response?.data?.detail || 'Failed to link wallet', 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleUnlinkWallet = async () => {
    if (!user || !user.ton_wallet_address) return

    if (!confirm('Are you sure you want to unlink your wallet? You will need to reconnect it to earn TON rewards.')) {
      return
    }

    try {
      setLoading(true)

      // Disconnect from TON Connect
      if (wallet) {
        await tonConnectUI.disconnect()
      }

      // Unlink on backend
      const response = await userAPI.unlinkWallet(user.id)
      setUser(response.data.user)
      showNotification('Wallet unlinked successfully!', 'success')
    } catch (error) {
      console.error('Failed to unlink wallet:', error)
      showNotification(error.response?.data?.detail || 'Failed to unlink wallet', 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleConnectWallet = () => {
    tonConnectUI.openModal()
  }

  const handleDonate = async (e) => {
    e.preventDefault()

    if (!user || !user.ton_wallet_address) {
      showNotification('Please connect your wallet first', 'error')
      return
    }

    const amount = parseFloat(donationAmount)
    if (isNaN(amount) || amount <= 0) {
      showNotification('Please enter a valid amount', 'error')
      return
    }

    try {
      setLoading(true)

      // In a real implementation, you would:
      // 1. Create a TON transaction
      // 2. Wait for confirmation
      // 3. Get the transaction hash
      // 4. Send it to the backend

      // For now, we'll just track it in the backend
      const response = await userAPI.donate(user.id, amount)

      setUser({ ...user, ton_balance: response.data.new_balance })
      showNotification(response.data.message, 'success')
      setDonationAmount('')
      setShowDonateForm(false)
    } catch (error) {
      console.error('Failed to process donation:', error)
      showNotification(error.response?.data?.detail || 'Failed to process donation', 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">TON Wallet</h1>
        <p className="page-subtitle">Manage your cryptocurrency wallet</p>
      </div>

      <div className="card">
        <h3>Wallet Status</h3>

        {user?.ton_wallet_address ? (
          <div>
            <div style={{ marginTop: '16px' }}>
              <div style={{
                padding: '12px',
                background: 'rgba(76, 175, 80, 0.1)',
                borderRadius: '8px',
                marginBottom: '12px'
              }}>
                <div style={{ fontSize: '12px', color: 'var(--tg-theme-hint-color)', marginBottom: '4px' }}>
                  Connected Address
                </div>
                <div style={{
                  fontSize: '14px',
                  fontFamily: 'monospace',
                  wordBreak: 'break-all'
                }}>
                  {user.ton_wallet_address}
                </div>
              </div>

              <div style={{
                padding: '12px',
                background: 'rgba(33, 150, 243, 0.1)',
                borderRadius: '8px',
                marginBottom: '16px'
              }}>
                <div style={{ fontSize: '12px', color: 'var(--tg-theme-hint-color)', marginBottom: '4px' }}>
                  Total Donated
                </div>
                <div style={{ fontSize: '24px', fontWeight: 'bold' }}>
                  {user.ton_balance?.toFixed(2) || '0.00'} TON
                </div>
              </div>

              <div style={{ display: 'flex', gap: '8px', flexDirection: 'column' }}>
                <button
                  className="action-button secondary-button"
                  onClick={handleUnlinkWallet}
                  disabled={loading}
                >
                  {loading ? 'Processing...' : 'Unlink Wallet'}
                </button>

                {!showDonateForm ? (
                  <button
                    className="action-button"
                    onClick={() => setShowDonateForm(true)}
                  >
                    Donate to Game
                  </button>
                ) : null}
              </div>
            </div>
          </div>
        ) : (
          <div style={{ marginTop: '16px' }}>
            <p style={{
              fontSize: '14px',
              color: 'var(--tg-theme-hint-color)',
              marginBottom: '16px'
            }}>
              Connect your TON wallet to:
            </p>
            <ul style={{
              fontSize: '14px',
              color: 'var(--tg-theme-hint-color)',
              marginBottom: '16px',
              paddingLeft: '20px'
            }}>
              <li>Earn TON tokens from battles and tournaments</li>
              <li>Convert pets to NFTs</li>
              <li>Trade on the marketplace</li>
              <li>Support the game development</li>
            </ul>
            <button
              className="action-button"
              onClick={handleConnectWallet}
              disabled={loading}
            >
              {loading ? 'Connecting...' : 'Connect TON Wallet'}
            </button>
          </div>
        )}
      </div>

      {showDonateForm && user?.ton_wallet_address && (
        <div className="card" style={{ marginTop: '16px' }}>
          <h3>Donate TON</h3>
          <p style={{
            fontSize: '14px',
            color: 'var(--tg-theme-hint-color)',
            marginTop: '8px',
            marginBottom: '16px'
          }}>
            Support the game development and get recognized on our leaderboard!
          </p>

          <form onSubmit={handleDonate}>
            <div style={{ marginBottom: '16px' }}>
              <label style={{
                display: 'block',
                fontSize: '14px',
                marginBottom: '8px'
              }}>
                Amount (TON)
              </label>
              <input
                type="number"
                step="0.01"
                min="0.01"
                value={donationAmount}
                onChange={(e) => setDonationAmount(e.target.value)}
                placeholder="0.00"
                style={{
                  width: '100%',
                  padding: '12px',
                  fontSize: '16px',
                  borderRadius: '8px',
                  border: '1px solid var(--tg-theme-hint-color)',
                  background: 'var(--tg-theme-bg-color)',
                  color: 'var(--tg-theme-text-color)'
                }}
                required
              />
            </div>

            <div style={{ display: 'flex', gap: '8px' }}>
              <button
                type="submit"
                className="action-button"
                disabled={loading}
                style={{ flex: 1 }}
              >
                {loading ? 'Processing...' : 'Donate'}
              </button>
              <button
                type="button"
                className="action-button secondary-button"
                onClick={() => {
                  setShowDonateForm(false)
                  setDonationAmount('')
                }}
                disabled={loading}
                style={{ flex: 1 }}
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="card" style={{ marginTop: '16px' }}>
        <h3>Info</h3>
        <div style={{ fontSize: '14px', color: 'var(--tg-theme-hint-color)', marginTop: '12px' }}>
          <p style={{ marginBottom: '12px' }}>
            <strong>Note:</strong> Donations are tracked in-game and contribute to leaderboards and special rewards.
          </p>
          <p style={{ marginBottom: '12px' }}>
            You can unlink and change your wallet at any time. Your donation history will be preserved.
          </p>
          <p>
            <strong>Wallet powered by:</strong> TON Connect
          </p>
        </div>
      </div>
    </div>
  )
}

export default Wallet
