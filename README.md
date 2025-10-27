# ShadeFinder

A route planning application that helps tourists and locals in Singapore find the most shaded walking paths during peak sun hours.

## Features

- **Shade-Optimized Routing**: Calculate walking routes that maximize shade coverage based on:
  - Real-time sun position (altitude and azimuth)
  - Building shadows cast at current time
  - Covered walkways and sheltered paths (LTA DataMall data)
  - Tree canopy coverage

- **Real-Time Adaptation**: Routes automatically adjust based on current time of day and sun conditions

- **Interactive Map**: Visual representation of shade coverage and recommended routes

## User Story

*"As a person exploring an unfamiliar part of Singapore, I want to find the most shaded walking route to my destination so that I can comfortably walk without excessive sweating or needing to take expensive transport."*

## Tech Stack

- **Backend**: Python 3.11+ with FastAPI
- **Frontend**: React with Leaflet
- **Geospatial**: GeoPandas, Shapely, NetworkX
- **Sun Calculations**: PySolar / SunCalc algorithms
- **Data**: LTA DataMall (sheltered walkways), OpenStreetMap

## Project Structure

```
shadefinder/
├── backend/              # Python FastAPI server
│   ├── api/             # API endpoints
│   ├── core/            # Core business logic
│   │   ├── sun.py      # Sun position calculations
│   │   ├── shadow.py   # Building shadow calculations
│   │   └── routing.py  # Shade-optimized routing algorithm
│   ├── data/            # Data processing and storage
│   └── models/          # Data models
├── frontend/            # React application
│   ├── src/
│   │   ├── components/  # UI components
│   │   ├── services/    # API services
│   │   └── utils/       # Utilities
├── data/                # Raw and processed data
│   ├── sheltered_walkways/
│   ├── buildings/
│   └── street_network/
└── docs/                # Documentation
```

## Installation

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm start
```

## API Endpoints

- `POST /api/route/shade-optimized` - Calculate shade-optimized route
- `GET /api/sun/position` - Get current sun position
- `GET /api/shade/coverage` - Get shade coverage for area
- `GET /api/walkways/covered` - Get covered walkway segments

## Data Sources

- **LTA DataMall**: Covered linkways and sheltered walkways
- **OpenStreetMap**: Building footprints and street network
- **HDB/URA**: Building heights (for shadow calculation)

## Algorithm Overview

1. **Sun Position**: Calculate solar altitude and azimuth for current time
2. **Shadow Projection**: Project building shadows onto street network
3. **Shade Scoring**: Assign shade scores to each street segment:
   - Covered walkway: 100% shade
   - Building shadow: 80-90% shade
   - Tree canopy: 60-70% shade
   - Open: 0% shade
4. **Route Optimization**: Modified Dijkstra's algorithm with shade weight factor

## License

MIT
