import React from 'react'

function RouteResults({ route }) {
  const getShadeClass = (percentage) => {
    if (percentage >= 70) return 'shade-high'
    if (percentage >= 40) return 'shade-medium'
    return 'shade-low'
  }

  const getShadeLabel = (percentage) => {
    if (percentage >= 70) return 'High Shade'
    if (percentage >= 40) return 'Moderate Shade'
    return 'Low Shade'
  }

  const formatDistance = (meters) => {
    if (meters >= 1000) {
      return `${(meters / 1000).toFixed(2)} km`
    }
    return `${meters.toFixed(0)} m`
  }

  const formatDuration = (seconds) => {
    const minutes = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    if (minutes > 0) {
      return `${minutes}m ${secs}s`
    }
    return `${secs}s`
  }

  return (
    <div className="route-results">
      <h3>Route Summary</h3>

      <div className="route-stats">
        <div className="stat-row">
          <span className="stat-label">Total Distance</span>
          <span className="stat-value">
            {formatDistance(route.total_distance)}
          </span>
        </div>

        <div className="stat-row">
          <span className="stat-label">Walking Time</span>
          <span className="stat-value">
            {formatDuration(route.total_duration)}
          </span>
        </div>

        <div className="stat-row">
          <span className="stat-label">Overall Shade</span>
          <span className="stat-value">
            <span className={`shade-indicator ${getShadeClass(route.overall_shade_score)}`}>
              {getShadeLabel(route.overall_shade_score)} ({route.overall_shade_score.toFixed(0)}%)
            </span>
          </span>
        </div>

        <div className="stat-row">
          <span className="stat-label">Sun Exposure</span>
          <span className="stat-value">
            {formatDuration(route.sun_exposure_time)}
          </span>
        </div>

        {route.comparison && (
          <>
            <div className="stat-row">
              <span className="stat-label">vs Shortest Route</span>
              <span className="stat-value">
                +{formatDistance(route.comparison.distance_difference)}
                {' '}
                ({route.comparison.detour_percentage.toFixed(1)}% longer)
              </span>
            </div>
          </>
        )}
      </div>

      {route.segments && route.segments.length > 0 && (
        <div className="route-segments">
          <h4 style={{ fontSize: '14px', marginBottom: '12px', color: '#333' }}>
            Turn-by-Turn Directions
          </h4>

          {route.segments.map((segment, index) => (
            <div key={index} className="segment">
              <div className="segment-header">
                <div className="segment-instruction">
                  {index + 1}. {segment.instructions || 'Continue straight'}
                </div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '12px', color: '#666' }}>
                <span>{formatDistance(segment.distance)}</span>
                <span className={`shade-indicator ${getShadeClass(segment.shade_score.percentage)}`}>
                  {segment.shade_score.percentage.toFixed(0)}% shade
                </span>
              </div>

              {segment.street_name && (
                <div style={{ fontSize: '12px', color: '#999', marginTop: '4px' }}>
                  {segment.street_name}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default RouteResults
