import React, { useState, useEffect } from 'react'
import Map from './components/Map'
import RouteForm from './components/RouteForm'
import SunInfo from './components/SunInfo'
import RouteResults from './components/RouteResults'
import { getSunPosition, calculateRoute } from './services/api'

// Default location: Singapore (Raffles Place)
const DEFAULT_CENTER = [1.2850, 103.8510]

function App() {
  const [origin, setOrigin] = useState(null)
  const [destination, setDestination] = useState(null)
  const [route, setRoute] = useState(null)
  const [sunPosition, setSunPosition] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [mapCenter, setMapCenter] = useState(DEFAULT_CENTER)

  // Fetch sun position on load
  useEffect(() => {
    fetchSunPosition(DEFAULT_CENTER[0], DEFAULT_CENTER[1])
  }, [])

  const fetchSunPosition = async (lat, lon) => {
    try {
      const data = await getSunPosition(lat, lon)
      setSunPosition(data.sun)
    } catch (err) {
      console.error('Error fetching sun position:', err)
    }
  }

  const handleCalculateRoute = async (formData) => {
    setLoading(true)
    setError(null)

    try {
      const routeData = await calculateRoute({
        origin: formData.origin,
        destination: formData.destination,
        shade_preference: formData.shadePreference,
        avoid_stairs: formData.avoidStairs
      })

      setRoute(routeData)
      setOrigin(formData.origin)
      setDestination(formData.destination)

      // Center map on route
      const midLat = (formData.origin[0] + formData.destination[0]) / 2
      const midLon = (formData.origin[1] + formData.destination[1]) / 2
      setMapCenter([midLat, midLon])

      // Update sun position for route location
      await fetchSunPosition(midLat, midLon)

    } catch (err) {
      setError(err.message || 'Error calculating route')
    } finally {
      setLoading(false)
    }
  }

  const handleMapClick = (latlng, type) => {
    if (type === 'origin') {
      setOrigin(latlng)
    } else if (type === 'destination') {
      setDestination(latlng)
    }
  }

  return (
    <div className="app-container">
      <div className="sidebar">
        <div className="header">
          <h1>ShadeFinder</h1>
          <p>Find the most shaded walking routes in Singapore</p>
        </div>

        <RouteForm
          origin={origin}
          destination={destination}
          onSubmit={handleCalculateRoute}
          loading={loading}
        />

        {sunPosition && (
          <SunInfo sunPosition={sunPosition} />
        )}

        {error && (
          <div className="error" style={{ margin: '20px' }}>
            {error}
          </div>
        )}

        {route && (
          <RouteResults route={route} />
        )}
      </div>

      <div className="map-container">
        <Map
          center={mapCenter}
          origin={origin}
          destination={destination}
          route={route}
          onMapClick={handleMapClick}
        />
      </div>
    </div>
  )
}

export default App
