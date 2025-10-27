import React, { useState } from 'react'
import { MapContainer, TileLayer, Marker, Polyline, Popup, useMapEvents } from 'react-leaflet'
import L from 'leaflet'

// Fix for default marker icons in React-Leaflet
import markerIcon from 'leaflet/dist/images/marker-icon.png'
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png'
import markerShadow from 'leaflet/dist/images/marker-shadow.png'

delete L.Icon.Default.prototype._getIconUrl
L.Icon.Default.mergeOptions({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
})

// Custom marker icons
const originIcon = new L.Icon({
  iconUrl: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iOCIgZmlsbD0iIzRjYWY1MCIgc3Ryb2tlPSJ3aGl0ZSIgc3Ryb2tlLXdpZHRoPSIyIi8+PC9zdmc+',
  iconSize: [24, 24],
  iconAnchor: [12, 12],
})

const destinationIcon = new L.Icon({
  iconUrl: 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iOCIgZmlsbD0iI2YzNTA1MCIgc3Ryb2tlPSJ3aGl0ZSIgc3Ryb2tlLXdpZHRoPSIyIi8+PC9zdmc+',
  iconSize: [24, 24],
  iconAnchor: [12, 12],
})

function MapClickHandler({ onMapClick }) {
  const [clickMode, setClickMode] = useState('origin')

  useMapEvents({
    click(e) {
      onMapClick([e.latlng.lat, e.latlng.lng], clickMode)
      // Toggle mode after each click
      setClickMode(clickMode === 'origin' ? 'destination' : 'origin')
    },
  })

  return null
}

function Map({ center, origin, destination, route, onMapClick }) {
  const getRouteColor = (shadeScore) => {
    if (shadeScore >= 70) return '#4caf50'  // Green - high shade
    if (shadeScore >= 40) return '#ff9800'  // Orange - moderate shade
    return '#f44336'  // Red - low shade
  }

  return (
    <MapContainer
      center={center}
      zoom={14}
      style={{ height: '100%', width: '100%' }}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />

      <MapClickHandler onMapClick={onMapClick} />

      {origin && (
        <Marker position={origin} icon={originIcon}>
          <Popup>
            Origin<br />
            {origin[0].toFixed(6)}, {origin[1].toFixed(6)}
          </Popup>
        </Marker>
      )}

      {destination && (
        <Marker position={destination} icon={destinationIcon}>
          <Popup>
            Destination<br />
            {destination[0].toFixed(6)}, {destination[1].toFixed(6)}
          </Popup>
        </Marker>
      )}

      {route && route.segments && route.segments.map((segment, index) => (
        <Polyline
          key={index}
          positions={segment.coordinates}
          color={getRouteColor(segment.shade_score.percentage)}
          weight={6}
          opacity={0.8}
        >
          <Popup>
            <strong>{segment.instructions || 'Continue'}</strong><br />
            Distance: {segment.distance.toFixed(0)}m<br />
            Shade: {segment.shade_score.percentage.toFixed(0)}%<br />
            Type: {segment.shade_score.type}
          </Popup>
        </Polyline>
      ))}
    </MapContainer>
  )
}

export default Map
