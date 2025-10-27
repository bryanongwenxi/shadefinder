import React, { useState, useEffect } from 'react'

function RouteForm({ origin, destination, onSubmit, loading }) {
  const [formData, setFormData] = useState({
    originLat: '',
    originLon: '',
    destLat: '',
    destLon: '',
    shadePreference: 'balanced',
    avoidStairs: false
  })

  // Update form when origin/destination change from map clicks
  useEffect(() => {
    if (origin) {
      setFormData(prev => ({
        ...prev,
        originLat: origin[0].toFixed(6),
        originLon: origin[1].toFixed(6)
      }))
    }
  }, [origin])

  useEffect(() => {
    if (destination) {
      setFormData(prev => ({
        ...prev,
        destLat: destination[0].toFixed(6),
        destLon: destination[1].toFixed(6)
      }))
    }
  }, [destination])

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()

    const originCoords = [
      parseFloat(formData.originLat),
      parseFloat(formData.originLon)
    ]
    const destCoords = [
      parseFloat(formData.destLat),
      parseFloat(formData.destLon)
    ]

    if (isNaN(originCoords[0]) || isNaN(originCoords[1]) ||
        isNaN(destCoords[0]) || isNaN(destCoords[1])) {
      alert('Please enter valid coordinates')
      return
    }

    onSubmit({
      origin: originCoords,
      destination: destCoords,
      shadePreference: formData.shadePreference,
      avoidStairs: formData.avoidStairs
    })
  }

  const setDefaultLocations = () => {
    // Marina Bay Sands to Raffles Place
    setFormData(prev => ({
      ...prev,
      originLat: '1.2840',
      originLon: '103.8607',
      destLat: '1.2844',
      destLon: '103.8510'
    }))
  }

  return (
    <div className="route-form">
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Origin (Latitude, Longitude)</label>
          <div style={{ display: 'flex', gap: '8px' }}>
            <input
              type="number"
              name="originLat"
              placeholder="1.2850"
              step="0.000001"
              value={formData.originLat}
              onChange={handleChange}
              required
            />
            <input
              type="number"
              name="originLon"
              placeholder="103.8510"
              step="0.000001"
              value={formData.originLon}
              onChange={handleChange}
              required
            />
          </div>
          <small style={{ fontSize: '12px', color: '#666', marginTop: '4px', display: 'block' }}>
            Click on map to set origin
          </small>
        </div>

        <div className="form-group">
          <label>Destination (Latitude, Longitude)</label>
          <div style={{ display: 'flex', gap: '8px' }}>
            <input
              type="number"
              name="destLat"
              placeholder="1.2900"
              step="0.000001"
              value={formData.destLat}
              onChange={handleChange}
              required
            />
            <input
              type="number"
              name="destLon"
              placeholder="103.8500"
              step="0.000001"
              value={formData.destLon}
              onChange={handleChange}
              required
            />
          </div>
          <small style={{ fontSize: '12px', color: '#666', marginTop: '4px', display: 'block' }}>
            Click on map to set destination
          </small>
        </div>

        <div className="form-group">
          <label>Shade Preference</label>
          <select
            name="shadePreference"
            value={formData.shadePreference}
            onChange={handleChange}
          >
            <option value="maximum_shade">Maximum Shade (longer route)</option>
            <option value="balanced">Balanced (recommended)</option>
            <option value="minimal_detour">Minimal Detour (shorter route)</option>
          </select>
        </div>

        <div className="form-group">
          <label style={{ display: 'flex', alignItems: 'center', cursor: 'pointer' }}>
            <input
              type="checkbox"
              name="avoidStairs"
              checked={formData.avoidStairs}
              onChange={handleChange}
              style={{ marginRight: '8px' }}
            />
            Avoid stairs
          </label>
        </div>

        <button type="submit" className="btn" disabled={loading}>
          {loading ? 'Calculating Route...' : 'Find Shaded Route'}
        </button>

        <button
          type="button"
          onClick={setDefaultLocations}
          className="btn"
          style={{ marginTop: '8px', background: '#6c757d' }}
        >
          Use Example Route
        </button>
      </form>
    </div>
  )
}

export default RouteForm
