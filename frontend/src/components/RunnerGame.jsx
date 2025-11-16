import { useEffect, useRef, useState } from 'react'
import useGameStore from '../store/gameStore'
import { soloRunAPI } from '../services/api'
import { hapticFeedback } from '../utils/telegram'
import '../styles/RunnerGame.css'

const RunnerGame = ({ runSession, pet, onComplete, onBack }) => {
  const canvasRef = useRef(null)
  const { user, showNotification } = useGameStore()
  const [gameState, setGameState] = useState('playing') // playing, completed, failed
  const [metrics, setMetrics] = useState({
    distance: 0,
    obstaclesCleared: 0,
    duration: 0,
    perfectRun: true
  })
  const [showRewards, setShowRewards] = useState(false)
  const [rewards, setRewards] = useState(null)
  const gameLoopRef = useRef(null)
  const startTimeRef = useRef(Date.now())

  // Game state
  const playerRef = useRef({
    x: 50,
    y: 300,
    width: 40,
    height: 40,
    velocityY: 0,
    isJumping: false,
    jumpPower: -15,
    gravity: 0.8
  })

  const obstaclesRef = useRef([])
  const gameSpeedRef = useRef(5)
  const distanceRef = useRef(0)
  const obstaclesClearedRef = useRef(0)
  const perfectRunRef = useRef(true)
  const lastObstacleTimeRef = useRef(0)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext('2d')
    canvas.width = window.innerWidth
    canvas.height = 400

    // Initialize game
    generateObstacle()

    // Start game loop
    gameLoopRef.current = setInterval(() => {
      update(ctx, canvas)
      render(ctx, canvas)
    }, 1000 / 60) // 60 FPS

    // Handle jump on click/tap
    const handleJump = (e) => {
      e.preventDefault()
      jump()
    }

    canvas.addEventListener('click', handleJump)
    canvas.addEventListener('touchstart', handleJump)

    // Cleanup
    return () => {
      if (gameLoopRef.current) {
        clearInterval(gameLoopRef.current)
      }
      canvas.removeEventListener('click', handleJump)
      canvas.removeEventListener('touchstart', handleJump)
    }
  }, [])

  const jump = () => {
    const player = playerRef.current
    if (!player.isJumping) {
      player.velocityY = player.jumpPower
      player.isJumping = true
      hapticFeedback('light')
    }
  }

  const generateObstacle = () => {
    const now = Date.now()
    if (now - lastObstacleTimeRef.current < 1500) return

    const obstacle = {
      x: canvasRef.current?.width || 800,
      y: 320,
      width: 30,
      height: 40,
      passed: false
    }
    obstaclesRef.current.push(obstacle)
    lastObstacleTimeRef.current = now
  }

  const checkCollision = (player, obstacle) => {
    return (
      player.x < obstacle.x + obstacle.width &&
      player.x + player.width > obstacle.x &&
      player.y < obstacle.y + obstacle.height &&
      player.y + player.height > obstacle.y
    )
  }

  const update = (ctx, canvas) => {
    if (gameState !== 'playing') return

    const player = playerRef.current
    const obstacles = obstaclesRef.current

    // Update player physics
    player.velocityY += player.gravity
    player.y += player.velocityY

    // Ground collision
    const groundY = 300
    if (player.y >= groundY) {
      player.y = groundY
      player.velocityY = 0
      player.isJumping = false
    }

    // Update distance
    distanceRef.current += gameSpeedRef.current * 0.1
    const duration = (Date.now() - startTimeRef.current) / 1000

    // Update obstacles
    for (let i = obstacles.length - 1; i >= 0; i--) {
      const obstacle = obstacles[i]
      obstacle.x -= gameSpeedRef.current

      // Check if player passed obstacle
      if (!obstacle.passed && obstacle.x + obstacle.width < player.x) {
        obstacle.passed = true
        obstaclesClearedRef.current++
        hapticFeedback('light')
      }

      // Check collision
      if (checkCollision(player, obstacle)) {
        perfectRunRef.current = false
        hapticFeedback('heavy')
        // Remove the obstacle on hit (optional: could also end game)
        obstacles.splice(i, 1)
        continue
      }

      // Remove off-screen obstacles
      if (obstacle.x + obstacle.width < 0) {
        obstacles.splice(i, 1)
      }
    }

    // Generate new obstacles
    if (obstacles.length < 3) {
      generateObstacle()
    }

    // Increase speed over time
    gameSpeedRef.current = Math.min(10, 5 + duration * 0.1)

    // Update metrics
    setMetrics({
      distance: distanceRef.current,
      obstaclesCleared: obstaclesClearedRef.current,
      duration: duration,
      perfectRun: perfectRunRef.current
    })

    // Check if run is complete (30 seconds)
    if (duration >= 30) {
      completeRun()
    }
  }

  const render = (ctx, canvas) => {
    // Clear canvas
    ctx.fillStyle = '#87CEEB'
    ctx.fillRect(0, 0, canvas.width, canvas.height)

    // Draw ground
    ctx.fillStyle = '#8B4513'
    ctx.fillRect(0, 340, canvas.width, 60)

    // Draw grass
    ctx.fillStyle = '#90EE90'
    ctx.fillRect(0, 335, canvas.width, 5)

    // Draw player (pet)
    const player = playerRef.current
    ctx.fillStyle = getElementColor(pet.pet_type)
    ctx.fillRect(player.x, player.y, player.width, player.height)

    // Draw pet face
    ctx.fillStyle = '#000'
    ctx.fillRect(player.x + 10, player.y + 10, 5, 5) // Eye
    ctx.fillRect(player.x + 25, player.y + 10, 5, 5) // Eye

    // Draw obstacles
    ctx.fillStyle = '#8B0000'
    obstaclesRef.current.forEach(obstacle => {
      ctx.fillRect(obstacle.x, obstacle.y, obstacle.width, obstacle.height)
    })

    // Draw UI
    ctx.fillStyle = '#000'
    ctx.font = '20px Arial'
    ctx.fillText(`Distance: ${Math.floor(distanceRef.current)}m`, 10, 30)
    ctx.fillText(`Obstacles: ${obstaclesClearedRef.current}`, 10, 60)
    ctx.fillText(`Time: ${metrics.duration.toFixed(1)}s`, 10, 90)
    if (perfectRunRef.current) {
      ctx.fillStyle = '#FFD700'
      ctx.fillText('✨ Perfect!', 10, 120)
    }
  }

  const getElementColor = (element) => {
    const colors = {
      fire: '#FF4500',
      water: '#4169E1',
      earth: '#8B4513',
      air: '#87CEEB',
      ether: '#9370DB'
    }
    return colors[element?.toLowerCase()] || '#808080'
  }

  const completeRun = async () => {
    if (gameState !== 'playing') return

    setGameState('completed')
    clearInterval(gameLoopRef.current)

    try {
      const response = await soloRunAPI.complete(runSession.id, {
        distance: distanceRef.current,
        obstacles_cleared: obstaclesClearedRef.current,
        duration: metrics.duration,
        perfect_run: perfectRunRef.current
      })

      setRewards(response.data.rewards)
      setShowRewards(true)
      hapticFeedback('heavy')
      showNotification('Run completed! 🎉', 'success')
    } catch (error) {
      console.error('Failed to complete run:', error)
      showNotification(error.response?.data?.detail || 'Failed to submit run results', 'error')
    }
  }

  if (showRewards && rewards) {
    return (
      <div className="rewards-screen">
        <div className="rewards-card">
          <h1>🎉 Run Complete!</h1>

          <div className="run-summary">
            <div className="summary-item">
              <span className="label">Distance</span>
              <span className="value">{Math.floor(metrics.distance)}m</span>
            </div>
            <div className="summary-item">
              <span className="label">Obstacles</span>
              <span className="value">{metrics.obstaclesCleared}</span>
            </div>
            <div className="summary-item">
              <span className="label">Time</span>
              <span className="value">{metrics.duration.toFixed(1)}s</span>
            </div>
            {metrics.perfectRun && (
              <div className="perfect-badge">✨ Perfect Run!</div>
            )}
          </div>

          <div className="rewards-earned">
            <h2>Rewards Earned</h2>
            <div className="reward-items">
              {rewards.coins > 0 && (
                <div className="reward-item">
                  <span className="reward-icon">🪙</span>
                  <span className="reward-amount">+{rewards.coins} Coins</span>
                </div>
              )}
              {rewards.experience > 0 && (
                <div className="reward-item">
                  <span className="reward-icon">⭐</span>
                  <span className="reward-amount">+{rewards.experience} XP</span>
                </div>
              )}
              {rewards.ton > 0 && (
                <div className="reward-item">
                  <span className="reward-icon">💎</span>
                  <span className="reward-amount">+{rewards.ton} TON</span>
                </div>
              )}
              {rewards.case_id && (
                <div className="reward-item special">
                  <span className="reward-icon">🎁</span>
                  <span className="reward-amount">{rewards.case_name || 'Mystery Case'}</span>
                </div>
              )}
            </div>
          </div>

          <button className="continue-button" onClick={onBack}>
            Run Again
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="runner-game">
      <div className="game-header">
        <div className="back-btn-placeholder" />
        <div className="pet-info-runner">
          <span>{pet.name}</span>
          <span className="level">Lvl {pet.level}</span>
        </div>
      </div>

      <div className="game-instructions">
        <p>Tap anywhere to jump over obstacles!</p>
      </div>

      <canvas ref={canvasRef} className="game-canvas" />

      <div className="game-stats">
        <div className="stat">
          <span className="stat-label">Distance</span>
          <span className="stat-value">{Math.floor(metrics.distance)}m</span>
        </div>
        <div className="stat">
          <span className="stat-label">Obstacles</span>
          <span className="stat-value">{metrics.obstaclesCleared}</span>
        </div>
        <div className="stat">
          <span className="stat-label">Time</span>
          <span className="stat-value">{metrics.duration.toFixed(1)}s / 30s</span>
        </div>
      </div>

      {metrics.perfectRun && (
        <div className="perfect-indicator">
          ✨ Perfect Run!
        </div>
      )}
    </div>
  )
}

export default RunnerGame
