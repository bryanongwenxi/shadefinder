# ShadeFinder API Documentation

## Base URL

```
http://localhost:8000
```

## Endpoints

### Health Check

#### GET `/`

Returns basic service information.

**Response:**
```json
{
  "service": "ShadeFinder API",
  "status": "running",
  "version": "1.0.0"
}
```

---

### Sun Position

#### GET `/api/sun/position`

Get current sun position (altitude and azimuth) for a location.

**Query Parameters:**
- `lat` (float): Latitude (default: 1.3521)
- `lon` (float): Longitude (default: 103.8198)
- `timestamp` (string, optional): ISO format timestamp

**Response:**
```json
{
  "timestamp": "2024-01-15T14:30:00",
  "location": {
    "lat": 1.3521,
    "lon": 103.8198
  },
  "sun": {
    "altitude": 75.3,
    "azimuth": 185.2,
    "solar_intensity": 0.92,
    "is_peak_sun": true,
    "shadow_length_ratio": 0.25
  },
  "is_daytime": true
}
```

---

### Shade-Optimized Route

#### POST `/api/route/shade-optimized`

Calculate a shade-optimized walking route between two points.

**Request Body:**
```json
{
  "origin": [1.2840, 103.8607],
  "destination": [1.2844, 103.8510],
  "timestamp": "2024-01-15T14:30:00",
  "shade_preference": "balanced",
  "avoid_stairs": false,
  "max_detour": 500
}
```

**Parameters:**
- `origin` (array): [latitude, longitude] of starting point
- `destination` (array): [latitude, longitude] of ending point
- `timestamp` (string, optional): ISO format timestamp (defaults to current time)
- `shade_preference` (string): One of:
  - `"maximum_shade"`: Heavily prioritize shade
  - `"balanced"`: Balance shade and distance (recommended)
  - `"minimal_detour"`: Prefer shorter routes with some shade
- `avoid_stairs` (boolean, optional): Avoid stairs (default: false)
- `max_detour` (float, optional): Maximum acceptable detour in meters

**Response:**
```json
{
  "segments": [
    {
      "coordinates": [[1.2840, 103.8607], [1.2841, 103.8605]],
      "distance": 150.5,
      "shade_score": {
        "percentage": 85.0,
        "type": "covered_walkway",
        "confidence": 0.95
      },
      "street_name": "Marina Boulevard",
      "instructions": "Continue on covered walkway (Marina Boulevard)"
    }
  ],
  "total_distance": 1250.5,
  "total_duration": 893.2,
  "overall_shade_score": 72.5,
  "sun_exposure_time": 245.6,
  "comparison": {
    "shortest_distance": 1000.0,
    "distance_difference": 250.5,
    "detour_percentage": 25.1
  }
}
```

---

### Shade Coverage

#### GET `/api/shade/coverage`

Get shade coverage information for an area.

**Query Parameters:**
- `lat` (float): Center latitude
- `lon` (float): Center longitude
- `radius` (float): Radius in meters (default: 500)
- `timestamp` (string, optional): ISO format timestamp

**Response:**
```json
{
  "center": {
    "lat": 1.2850,
    "lon": 103.8510
  },
  "radius": 500,
  "timestamp": "2024-01-15T14:30:00",
  "sun_position": {
    "altitude": 75.3,
    "azimuth": 185.2
  },
  "coverage": {
    "total_shadows": 45,
    "shadow_area_sq_deg": 0.00123,
    "coverage_percentage": 35.2,
    "sun_altitude": 75.3,
    "is_peak_sun": true
  }
}
```

---

### Covered Walkways

#### GET `/api/walkways/covered`

Get covered/sheltered walkways in an area.

**Query Parameters:**
- `lat` (float): Center latitude
- `lon` (float): Center longitude
- `radius` (float): Search radius in meters (default: 1000)

**Response:**
```json
{
  "count": 5,
  "walkways": [
    {
      "id": "walkway_orchard_1",
      "name": "Orchard Road Covered Walkway",
      "coordinates": [
        [1.3048, 103.8318],
        [1.3055, 103.8330],
        [1.3062, 103.8340]
      ],
      "length": 150,
      "coverage_type": "full_cover"
    }
  ]
}
```

---

### Health Check (Detailed)

#### GET `/api/health`

Detailed health check with component status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T14:30:00",
  "components": {
    "sun_calculator": "ok",
    "shadow_calculator": "ok",
    "router": "ok"
  }
}
```

---

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "detail": "Error message describing what went wrong"
}
```

**Common HTTP Status Codes:**
- `200`: Success
- `400`: Bad Request (invalid parameters)
- `404`: Not Found
- `500`: Internal Server Error

---

## Rate Limiting

Currently no rate limiting is implemented. For production use, implement appropriate rate limiting based on your needs.

---

## Authentication

Currently no authentication is required. For production use, implement appropriate authentication (API keys, OAuth, etc.).
