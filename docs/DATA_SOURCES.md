# Data Sources Guide

This document describes how to obtain and prepare data for ShadeFinder.

## LTA DataMall - Covered Walkways

### Getting Access

1. **Register for API access:**
   - Go to [https://datamall.lta.gov.sg/](https://datamall.lta.gov.sg/)
   - Click "Request for API Access"
   - Fill out the registration form
   - You'll receive an API key via email

2. **Find the dataset:**
   - Navigate to "Static Data" section
   - Look for "Covered Linkways" or "Sheltered Walkways"
   - Download the dataset (usually available as SHP, KML, or GeoJSON)

### Data Format

The covered walkways dataset typically includes:

- **Geometry**: LineString coordinates of the walkway
- **Attributes**:
  - Name/Description
  - Location/Area
  - Length
  - Coverage type (full/partial)

### Preparing the Data

#### Option 1: Direct API Access

Update your `.env` file:
```bash
LTA_API_KEY=your_api_key_here
```

The application will automatically fetch data from the API.

#### Option 2: Downloaded File

1. Download the dataset from LTA DataMall
2. Convert to GeoJSON if needed:
   ```bash
   # Using ogr2ogr (from GDAL)
   ogr2ogr -f GeoJSON covered_walkways.geojson covered_walkways.shp
   ```
3. Place in `data/raw/covered_walkways.geojson`
4. Update `.env`:
   ```bash
   WALKWAYS_DATA_FILE=../data/raw/covered_walkways.geojson
   ```

### Expected GeoJSON Format

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "LineString",
        "coordinates": [
          [103.8318, 1.3048],
          [103.8330, 1.3055]
        ]
      },
      "properties": {
        "name": "Orchard Road Covered Walkway",
        "length": 150,
        "type": "full_cover"
      }
    }
  ]
}
```

---

## Building Data

For accurate shadow calculations, building footprints and heights are needed.

### Sources

1. **OpenStreetMap (OSM)**
   - Free and open source
   - Good coverage of Singapore
   - Extract using tools like:
     - [Overpass API](https://overpass-turbo.eu/)
     - [OSMnx](https://github.com/gboeing/osmnx) (Python library)

2. **data.gov.sg**
   - Singapore government open data portal
   - May have building footprints and heights
   - Check: [https://data.gov.sg/](https://data.gov.sg/)

3. **HDB/URA Data**
   - Housing Development Board data
   - Urban Redevelopment Authority data
   - May require special access

### Extracting Building Data with OSMnx

```python
import osmnx as ox
import geopandas as gpd

# Define area (Singapore)
place = "Singapore"

# Download buildings
buildings = ox.features_from_place(place, tags={'building': True})

# Save to file
buildings.to_file("data/raw/buildings.geojson", driver="GeoJSON")
```

### Expected Building Data Format

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": {
        "type": "Polygon",
        "coordinates": [[
          [103.8510, 1.2850],
          [103.8512, 1.2850],
          [103.8512, 1.2852],
          [103.8510, 1.2852],
          [103.8510, 1.2850]
        ]]
      },
      "properties": {
        "height": 45.0,
        "building": "commercial",
        "name": "Example Building"
      }
    }
  ]
}
```

**Important fields:**
- `height`: Building height in meters
- If height is missing, estimate based on building type:
  - Residential: 3-4m per floor (assume 10-15 floors for HDB)
  - Commercial: 4-5m per floor
  - Default: 15m if unknown

---

## Street Network

For routing, we need street network data.

### Sources

1. **OpenStreetMap via OSMnx**
   - Best option for pedestrian networks
   - Includes walkways, footpaths, stairs

2. **LTA Road Network**
   - Available from LTA DataMall
   - Primarily for vehicles, but includes pedestrian paths

### Extracting Street Network with OSMnx

```python
import osmnx as ox

# Define area
place = "Singapore"

# Download pedestrian network
G = ox.graph_from_place(place, network_type='walk')

# Save as GeoJSON
ox.save_graph_geopackage(G, filepath="data/raw/singapore_walk_network.gpkg")
```

---

## Tree Canopy Data

For additional shade coverage (optional).

### Sources

1. **NParks Singapore**
   - National Parks Board
   - May have tree location data
   - Check: [https://www.nparks.gov.sg/](https://www.nparks.gov.sg/)

2. **OSM Tree Data**
   ```python
   trees = ox.features_from_place(place, tags={'natural': 'tree'})
   ```

3. **Satellite Imagery**
   - Use vegetation indices (NDVI) from satellite imagery
   - Sources: Sentinel-2, Landsat
   - Requires remote sensing processing

---

## Data Processing Pipeline

### 1. Download Raw Data

```bash
# Create directories
mkdir -p data/raw data/processed

# Download from LTA, OSM, etc.
# Place files in data/raw/
```

### 2. Process and Validate

```bash
cd backend
python -m data.process_walkways
python -m data.process_buildings
python -m data.process_network
```

### 3. Load into Application

The application automatically loads processed data on startup.

---

## Sample Data

For testing without external data sources, the application includes sample data for key Singapore locations:

- Orchard Road
- Marina Bay
- Raffles Place
- Jurong East
- Tampines

To use sample data only:
```bash
# In .env file
USE_SAMPLE_DATA=true
```

---

## Updating Data

Data should be updated periodically to reflect:
- New covered walkways
- New buildings
- Changes to street network

Recommended update frequency:
- Covered walkways: Monthly
- Buildings: Quarterly
- Street network: Quarterly
- Sun calculations: Real-time (automatic)

---

## Data Quality

### Covered Walkways
- **Completeness**: LTA data is generally complete for major walkways
- **Accuracy**: High (official government data)
- **Currency**: Updated periodically by LTA

### Building Data
- **Completeness**: OSM data varies by area (good in central Singapore)
- **Heights**: May be estimated if not explicitly provided
- **Accuracy**: Moderate to high

### Street Network
- **Completeness**: Excellent via OSM
- **Pedestrian paths**: Good coverage
- **Accessibility info**: Limited (stairs, ramps, etc.)

---

## Troubleshooting

### Issue: No covered walkways found

1. Check data file exists: `data/raw/covered_walkways.geojson`
2. Verify file format (valid GeoJSON)
3. Check coordinates are in WGS84 (EPSG:4326)
4. Enable sample data: `USE_SAMPLE_DATA=true`

### Issue: Inaccurate shadows

1. Verify building heights are realistic (5-100m typically)
2. Check building footprints are accurate
3. Ensure coordinates match (all in WGS84)

### Issue: API key not working

1. Verify key is correct in `.env`
2. Check LTA DataMall account is active
3. Ensure API quota hasn't been exceeded
4. Try downloading data manually instead

---

## Contributing Data

Found inaccuracies or missing data?

1. **For OSM data**: Contribute directly to OpenStreetMap
2. **For LTA data**: Contact LTA DataMall support
3. **For this app**: Submit corrections via GitHub issues
