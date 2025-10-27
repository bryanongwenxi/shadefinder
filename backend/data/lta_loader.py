"""
LTA DataMall data loader for covered walkways

Loads and processes sheltered walkway data from LTA DataMall.
For actual usage, you'll need to register at:
https://datamall.lta.gov.sg/content/datamall/en.html
"""
import requests
import json
import logging
from typing import List, Dict, Optional
from pathlib import Path
import geopandas as gpd
from shapely.geometry import LineString, Point

logger = logging.getLogger(__name__)


class LTADataLoader:
    """Load covered walkway data from LTA DataMall"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize LTA data loader

        Args:
            api_key: LTA DataMall API key (get from https://datamall.lta.gov.sg/)
        """
        self.api_key = api_key
        self.base_url = "http://datamall2.mytransport.sg/ltaodataservice"
        self.covered_walkways = []

    def load_covered_linkways(self, data_file: Optional[str] = None) -> List[Dict]:
        """
        Load covered linkway data

        Args:
            data_file: Path to local data file (if available)
                      Format: GeoJSON or CSV with coordinates

        Returns:
            List of covered walkway segments
        """
        if data_file:
            return self._load_from_file(data_file)
        elif self.api_key:
            return self._load_from_api()
        else:
            logger.warning("No API key or data file provided, using sample data")
            return self._generate_sample_data()

    def _load_from_file(self, file_path: str) -> List[Dict]:
        """Load from local GeoJSON or CSV file"""
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {file_path}")

        if path.suffix.lower() == '.geojson':
            return self._load_geojson(file_path)
        elif path.suffix.lower() in ['.csv', '.txt']:
            return self._load_csv(file_path)
        else:
            raise ValueError(f"Unsupported file format: {path.suffix}")

    def _load_geojson(self, file_path: str) -> List[Dict]:
        """Load from GeoJSON file"""
        gdf = gpd.read_file(file_path)

        walkways = []
        for idx, row in gdf.iterrows():
            geom = row.geometry

            if isinstance(geom, LineString):
                coords = [(point[1], point[0]) for point in geom.coords]  # lat, lon

                walkway = {
                    "id": f"walkway_{idx}",
                    "name": row.get("name", f"Covered Walkway {idx}"),
                    "coordinates": coords,
                    "length": geom.length * 111320,  # Rough degrees to meters
                    "coverage_type": row.get("type", "full_cover")
                }
                walkways.append(walkway)

        logger.info(f"Loaded {len(walkways)} covered walkways from GeoJSON")
        return walkways

    def _load_csv(self, file_path: str) -> List[Dict]:
        """Load from CSV file with coordinate columns"""
        import pandas as pd

        df = pd.read_csv(file_path)

        # Expected columns: lat_start, lon_start, lat_end, lon_end, name, length
        walkways = []

        for idx, row in df.iterrows():
            coords = [
                (row['lat_start'], row['lon_start']),
                (row['lat_end'], row['lon_end'])
            ]

            walkway = {
                "id": f"walkway_{idx}",
                "name": row.get("name", f"Covered Walkway {idx}"),
                "coordinates": coords,
                "length": row.get("length", 100),  # meters
                "coverage_type": row.get("type", "full_cover")
            }
            walkways.append(walkway)

        logger.info(f"Loaded {len(walkways)} covered walkways from CSV")
        return walkways

    def _load_from_api(self) -> List[Dict]:
        """
        Load from LTA DataMall API

        Note: This requires an API key from LTA DataMall
        Dataset: "Covered Linkways"
        """
        headers = {
            "AccountKey": self.api_key,
            "accept": "application/json"
        }

        # API endpoint for covered linkways (static data)
        # Note: Actual endpoint URL may vary - check LTA documentation
        url = f"{self.base_url}/CoveredLinkways"

        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()

            data = response.json()

            # Process API response
            # Format depends on actual LTA API response structure
            walkways = self._process_api_response(data)

            logger.info(f"Loaded {len(walkways)} covered walkways from API")
            return walkways

        except requests.RequestException as e:
            logger.error(f"Error loading from LTA API: {e}")
            logger.info("Falling back to sample data")
            return self._generate_sample_data()

    def _process_api_response(self, data: Dict) -> List[Dict]:
        """Process LTA API response"""
        walkways = []

        # This structure depends on actual LTA API format
        # Adjust based on real API response
        for item in data.get("value", []):
            walkway = {
                "id": item.get("LinkwayID", ""),
                "name": item.get("Name", ""),
                "coordinates": self._parse_coordinates(item.get("Coordinates", "")),
                "length": item.get("Length", 0),
                "coverage_type": "full_cover"
            }
            walkways.append(walkway)

        return walkways

    def _parse_coordinates(self, coord_string: str) -> List[Tuple[float, float]]:
        """Parse coordinate string from API"""
        # Format varies - adjust based on actual API
        # Example: "1.2345,103.6789;1.2346,103.6790"
        coords = []

        if not coord_string:
            return coords

        points = coord_string.split(";")
        for point in points:
            try:
                lat, lon = point.split(",")
                coords.append((float(lat), float(lon)))
            except (ValueError, IndexError):
                continue

        return coords

    def _generate_sample_data(self) -> List[Dict]:
        """
        Generate sample covered walkway data for Singapore

        Uses known areas with extensive covered walkways:
        - Orchard Road
        - Marina Bay
        - Jurong East
        - Tampines
        """
        sample_walkways = [
            {
                "id": "walkway_orchard_1",
                "name": "Orchard Road Covered Walkway",
                "coordinates": [
                    (1.3048, 103.8318),
                    (1.3055, 103.8330),
                    (1.3062, 103.8340)
                ],
                "length": 150,
                "coverage_type": "full_cover"
            },
            {
                "id": "walkway_marinabay_1",
                "name": "Marina Bay Link",
                "coordinates": [
                    (1.2820, 103.8540),
                    (1.2825, 103.8550),
                    (1.2830, 103.8555)
                ],
                "length": 200,
                "coverage_type": "full_cover"
            },
            {
                "id": "walkway_jurongeast_1",
                "name": "Jurong East MRT Linkway",
                "coordinates": [
                    (1.3329, 103.7424),
                    (1.3335, 103.7430),
                    (1.3340, 103.7435)
                ],
                "length": 180,
                "coverage_type": "full_cover"
            },
            {
                "id": "walkway_tampines_1",
                "name": "Tampines Hub Linkway",
                "coordinates": [
                    (1.3530, 103.9440),
                    (1.3535, 103.9445),
                    (1.3540, 103.9450)
                ],
                "length": 120,
                "coverage_type": "full_cover"
            },
            {
                "id": "walkway_raffles_1",
                "name": "Raffles Place Covered Walk",
                "coordinates": [
                    (1.2840, 103.8510),
                    (1.2845, 103.8515)
                ],
                "length": 80,
                "coverage_type": "partial_cover"
            }
        ]

        logger.info(f"Generated {len(sample_walkways)} sample covered walkways")
        return sample_walkways

    def save_to_geojson(self, walkways: List[Dict], output_file: str):
        """Save walkways to GeoJSON file"""
        features = []

        for walkway in walkways:
            coords = [(lon, lat) for lat, lon in walkway["coordinates"]]  # GeoJSON uses lon, lat

            feature = {
                "type": "Feature",
                "geometry": {
                    "type": "LineString",
                    "coordinates": coords
                },
                "properties": {
                    "id": walkway["id"],
                    "name": walkway["name"],
                    "length": walkway["length"],
                    "coverage_type": walkway["coverage_type"]
                }
            }
            features.append(feature)

        geojson = {
            "type": "FeatureCollection",
            "features": features
        }

        with open(output_file, 'w') as f:
            json.dump(geojson, f, indent=2)

        logger.info(f"Saved {len(features)} walkways to {output_file}")
