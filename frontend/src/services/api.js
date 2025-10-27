/**
 * API service for communicating with ShadeFinder backend
 */
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

/**
 * Get current sun position
 */
export const getSunPosition = async (lat, lon, timestamp = null) => {
  const params = { lat, lon }
  if (timestamp) {
    params.timestamp = timestamp
  }

  const response = await api.get('/api/sun/position', { params })
  return response.data
}

/**
 * Calculate shade-optimized route
 */
export const calculateRoute = async (routeRequest) => {
  try {
    const response = await api.post('/api/route/shade-optimized', routeRequest)
    return response.data
  } catch (error) {
    if (error.response?.data?.detail) {
      throw new Error(error.response.data.detail)
    }
    throw new Error('Failed to calculate route. Please try again.')
  }
}

/**
 * Get shade coverage for an area
 */
export const getShadeCoverage = async (lat, lon, radius = 500, timestamp = null) => {
  const params = { lat, lon, radius }
  if (timestamp) {
    params.timestamp = timestamp
  }

  const response = await api.get('/api/shade/coverage', { params })
  return response.data
}

/**
 * Get covered walkways in area
 */
export const getCoveredWalkways = async (lat, lon, radius = 1000) => {
  const params = { lat, lon, radius }
  const response = await api.get('/api/walkways/covered', { params })
  return response.data
}

/**
 * Health check
 */
export const checkHealth = async () => {
  const response = await api.get('/api/health')
  return response.data
}

export default api
