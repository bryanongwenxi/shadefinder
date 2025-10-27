# ShadeFinder - Quick Start Guide

Get up and running with ShadeFinder in 5 minutes!

## Prerequisites

- Python 3.11+
- Node.js 18+
- Git

## Option 1: Quick Setup (Recommended)

### 1. Clone and Setup

```bash
git clone <repository-url>
cd shadefinder
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### 2. Start the Application

```bash
chmod +x scripts/start.sh
./scripts/start.sh
```

The application will start:
- Backend API: http://localhost:8000
- Frontend: http://localhost:3000

### 3. Open in Browser

Navigate to http://localhost:3000

---

## Option 2: Manual Setup

### Backend

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env

# Start server
uvicorn main:app --reload
```

Backend will run at http://localhost:8000

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.example .env

# Start development server
npm run dev
```

Frontend will run at http://localhost:3000

---

## Option 3: Docker

```bash
# Start with Docker Compose
docker-compose up

# Or build and run manually
docker-compose up --build
```

---

## Using the Application

### 1. Set Origin and Destination

**Option A**: Click on the map
- First click = Origin (green marker)
- Second click = Destination (red marker)

**Option B**: Enter coordinates manually
- Enter latitude and longitude in the sidebar
- Or click "Use Example Route" for a demo

### 2. Choose Shade Preference

- **Maximum Shade**: Prioritizes shade heavily (may be longer route)
- **Balanced**: Balance between shade and distance (recommended)
- **Minimal Detour**: Shorter route with some shade consideration

### 3. Calculate Route

Click "Find Shaded Route" button.

The application will:
1. Calculate current sun position
2. Determine building shadows
3. Find optimal shaded route
4. Display route on map with color coding:
   - Green: High shade (70%+)
   - Orange: Moderate shade (40-70%)
   - Red: Low shade (<40%)

### 4. View Results

The sidebar shows:
- Total distance and walking time
- Overall shade coverage percentage
- Time in direct sun
- Turn-by-turn directions
- Comparison with shortest route

---

## Example Routes in Singapore

Try these popular routes:

### Marina Bay to Raffles Place
```
Origin: 1.2840, 103.8607 (Marina Bay Sands)
Destination: 1.2844, 103.8510 (Raffles Place)
```

### Orchard Road
```
Origin: 1.3048, 103.8318 (Orchard MRT)
Destination: 1.3062, 103.8340 (ION Orchard)
```

### Jurong East
```
Origin: 1.3329, 103.7424 (Jurong East MRT)
Destination: 1.3340, 103.7435 (JCube)
```

---

## Configuration

### LTA DataMall API Key (Optional)

For real covered walkway data:

1. Register at https://datamall.lta.gov.sg/
2. Get your API key
3. Add to `backend/.env`:
   ```
   LTA_API_KEY=your_api_key_here
   ```

**Note**: The app works with sample data if no API key is provided.

### Custom Data Files

Place your data in:
```
data/
  raw/
    covered_walkways.geojson
    buildings.geojson
    street_network.gpkg
  processed/
    (processed files go here)
```

See `docs/DATA_SOURCES.md` for details.

---

## Testing the API

### Using curl

```bash
# Get sun position
curl "http://localhost:8000/api/sun/position?lat=1.3521&lon=103.8198"

# Calculate route (POST request)
curl -X POST "http://localhost:8000/api/route/shade-optimized" \
  -H "Content-Type: application/json" \
  -d '{
    "origin": [1.2840, 103.8607],
    "destination": [1.2844, 103.8510],
    "shade_preference": "balanced"
  }'
```

### Using Python

```python
import requests

# Get sun position
response = requests.get(
    "http://localhost:8000/api/sun/position",
    params={"lat": 1.3521, "lon": 103.8198}
)
print(response.json())

# Calculate route
response = requests.post(
    "http://localhost:8000/api/route/shade-optimized",
    json={
        "origin": [1.2840, 103.8607],
        "destination": [1.2844, 103.8510],
        "shade_preference": "balanced"
    }
)
print(response.json())
```

---

## Troubleshooting

### Backend won't start

**Error**: Module not found
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

**Error**: Port 8000 already in use
```bash
# Kill existing process
lsof -ti:8000 | xargs kill

# Or use different port
uvicorn main:app --reload --port 8001
```

### Frontend won't start

**Error**: npm command not found
```bash
# Install Node.js from https://nodejs.org/
```

**Error**: Port 3000 already in use
```bash
# Kill existing process
lsof -ti:3000 | xargs kill

# Or Vite will automatically use next available port
```

### No route found

- Check coordinates are valid (Singapore: lat ~1.2-1.5, lon ~103.6-104.0)
- Ensure origin and destination are not too far apart
- Try using example route first

### Map not loading

- Check internet connection (map tiles load from OpenStreetMap)
- Wait a few seconds for tiles to load
- Try refreshing the page

---

## Development

### Running Tests

```bash
cd backend
source venv/bin/activate
pytest tests/ -v
```

### API Documentation

Interactive API docs available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Code Structure

```
backend/
  core/         # Core algorithms
    sun.py      # Sun position calculations
    shadow.py   # Shadow calculations
    routing.py  # Route optimization
  data/         # Data loading
  models/       # Data models
  main.py       # FastAPI app

frontend/
  src/
    components/ # React components
    services/   # API services
```

---

## Next Steps

1. **Read the Documentation**
   - `docs/API.md` - API reference
   - `docs/DATA_SOURCES.md` - Data sources guide
   - `docs/ALGORITHM.md` - Algorithm details

2. **Get Real Data**
   - Register for LTA DataMall API
   - Download building data from OpenStreetMap
   - See `docs/DATA_SOURCES.md`

3. **Customize**
   - Adjust shade preference weights
   - Add new shade sources (trees, etc.)
   - Customize UI styling

4. **Deploy**
   - Use Docker for production
   - Set up reverse proxy (nginx)
   - Configure HTTPS

---

## Support

- GitHub Issues: Report bugs and request features
- Documentation: See `/docs` folder
- API Docs: http://localhost:8000/docs

---

## License

MIT License - See LICENSE file for details

---

Enjoy finding shaded routes in Singapore!
