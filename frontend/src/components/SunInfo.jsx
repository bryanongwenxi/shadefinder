import React from 'react'

function SunInfo({ sunPosition }) {
  const getIntensityColor = (intensity) => {
    if (intensity > 0.7) return '#ff6b6b'
    if (intensity > 0.4) return '#ffa500'
    return '#51cf66'
  }

  const formatDegrees = (value) => {
    return `${value.toFixed(1)}°`
  }

  return (
    <div className="sun-info">
      <h3>Current Sun Conditions</h3>

      <div className="sun-metrics">
        <div className="sun-metric">
          <div className="label">Altitude</div>
          <div className="value">{formatDegrees(sunPosition.altitude)}</div>
        </div>

        <div className="sun-metric">
          <div className="label">Azimuth</div>
          <div className="value">{formatDegrees(sunPosition.azimuth)}</div>
        </div>

        <div className="sun-metric">
          <div className="label">Intensity</div>
          <div
            className="value"
            style={{ color: getIntensityColor(sunPosition.solar_intensity) }}
          >
            {(sunPosition.solar_intensity * 100).toFixed(0)}%
          </div>
        </div>

        <div className="sun-metric">
          <div className="label">Shadow Length</div>
          <div className="value">
            {sunPosition.shadow_length_ratio < 10
              ? `${sunPosition.shadow_length_ratio.toFixed(1)}x`
              : 'Very Long'}
          </div>
        </div>
      </div>

      {sunPosition.is_peak_sun && (
        <div
          style={{
            marginTop: '12px',
            padding: '8px',
            background: '#fff3cd',
            color: '#856404',
            borderRadius: '6px',
            fontSize: '13px',
            textAlign: 'center'
          }}
        >
          Peak sun hours - Shade is especially important!
        </div>
      )}
    </div>
  )
}

export default SunInfo
