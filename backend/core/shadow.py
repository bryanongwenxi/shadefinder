"""
Building shadow calculation for shade optimization

Calculates shadow coverage on streets based on building heights,
sun position, and geometry.
"""
import math
from typing import Dict, List, Tuple, Optional
import logging
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
import numpy as np

logger = logging.getLogger(__name__)


class Building:
    """Represents a building with height for shadow calculation"""

    def __init__(
        self,
        footprint: Polygon,
        height: float,
        building_id: Optional[str] = None
    ):
        self.footprint = footprint
        self.height = height
        self.id = building_id or str(id(self))


class ShadowCalculator:
    """Calculate shadows cast by buildings"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.buildings = []

    def load_buildings(self, buildings: List[Building]):
        """Load building data for shadow calculations"""
        self.buildings = buildings
        self.logger.info(f"Loaded {len(buildings)} buildings for shadow calculation")

    def calculate_building_shadow(
        self,
        building: Building,
        sun_altitude: float,
        sun_azimuth: float
    ) -> Optional[Polygon]:
        """
        Calculate shadow polygon cast by a building

        Args:
            building: Building object with footprint and height
            sun_altitude: Sun altitude in degrees (0-90)
            sun_azimuth: Sun azimuth in degrees (0-360)

        Returns:
            Shadow polygon or None if sun is too low/building casts no shadow
        """
        if sun_altitude <= 0:
            # Night time - no shadows (or entire area is dark)
            return None

        if sun_altitude >= 89:
            # Sun directly overhead - minimal shadow
            return building.footprint.buffer(0.5)  # Tiny shadow

        # Calculate shadow length
        shadow_length = building.height / math.tan(math.radians(sun_altitude))

        if shadow_length <= 0:
            return None

        # Calculate shadow direction (opposite to sun)
        shadow_direction = (sun_azimuth + 180) % 360

        # Convert direction to radians
        direction_rad = math.radians(shadow_direction)

        # Calculate displacement vector
        dx = shadow_length * math.sin(direction_rad)
        dy = shadow_length * math.cos(direction_rad)

        # Project building footprint to create shadow
        shadow_coords = []
        for x, y in building.footprint.exterior.coords:
            shadow_coords.append((x + dx, y + dy))

        shadow_polygon = Polygon(shadow_coords)

        # Create full shadow area (union of building footprint and shadow projection)
        # This creates a quadrilateral-like shadow
        all_coords = list(building.footprint.exterior.coords) + shadow_coords[::-1]
        full_shadow = Polygon(all_coords)

        return full_shadow

    def calculate_shadows_for_area(
        self,
        center: Tuple[float, float],
        radius: float,
        sun_altitude: float,
        sun_azimuth: float
    ) -> List[Polygon]:
        """
        Calculate all building shadows in an area

        Args:
            center: (lat, lon) center point
            radius: Radius in meters
            sun_altitude: Sun altitude in degrees
            sun_azimuth: Sun azimuth in degrees

        Returns:
            List of shadow polygons
        """
        # Create search area
        center_point = Point(center[1], center[0])  # lon, lat for Shapely
        search_area = center_point.buffer(radius / 111320)  # Rough meters to degrees

        shadows = []
        for building in self.buildings:
            # Check if building is in search area
            if building.footprint.intersects(search_area):
                shadow = self.calculate_building_shadow(
                    building, sun_altitude, sun_azimuth
                )
                if shadow:
                    shadows.append(shadow)

        self.logger.debug(f"Calculated {len(shadows)} shadows in area")
        return shadows

    def get_shade_coverage_at_point(
        self,
        point: Tuple[float, float],
        sun_altitude: float,
        sun_azimuth: float,
        search_radius: float = 100
    ) -> Dict[str, any]:
        """
        Determine shade coverage at a specific point

        Args:
            point: (lat, lon)
            sun_altitude: Sun altitude in degrees
            sun_azimuth: Sun azimuth in degrees
            search_radius: Radius to search for buildings (meters)

        Returns:
            Dictionary with shade information
        """
        point_geom = Point(point[1], point[0])

        # Calculate shadows in area
        shadows = self.calculate_shadows_for_area(
            point, search_radius, sun_altitude, sun_azimuth
        )

        # Check if point is in any shadow
        in_shadow = False
        shadow_type = "none"

        for shadow in shadows:
            if shadow.contains(point_geom):
                in_shadow = True
                shadow_type = "building"
                break

        shade_percentage = 90 if in_shadow else 0

        return {
            "in_shade": in_shadow,
            "shade_type": shadow_type,
            "shade_percentage": shade_percentage,
            "sun_altitude": sun_altitude,
            "sun_azimuth": sun_azimuth
        }

    def get_shade_along_line(
        self,
        line: LineString,
        sun_altitude: float,
        sun_azimuth: float,
        sample_points: int = 10
    ) -> float:
        """
        Calculate average shade coverage along a line (street segment)

        Args:
            line: LineString geometry
            sun_altitude: Sun altitude in degrees
            sun_azimuth: Sun azimuth in degrees
            sample_points: Number of points to sample along line

        Returns:
            Average shade percentage (0-100)
        """
        # Sample points along the line
        distances = np.linspace(0, line.length, sample_points)
        shaded_points = 0

        # Get shadows in area around line
        line_center = line.centroid
        search_radius = max(line.length * 111320, 100)  # Convert degrees to meters roughly

        shadows = self.calculate_shadows_for_area(
            (line_center.y, line_center.x),
            search_radius,
            sun_altitude,
            sun_azimuth
        )

        # Merge all shadows into one geometry for faster checking
        if shadows:
            merged_shadows = unary_union(shadows)
        else:
            merged_shadows = None

        # Check each sample point
        for distance in distances:
            point = line.interpolate(distance)

            if merged_shadows and merged_shadows.contains(point):
                shaded_points += 1

        # Calculate percentage
        shade_percentage = (shaded_points / sample_points) * 100

        return shade_percentage

    def get_area_coverage(
        self,
        center: Tuple[float, float],
        radius: float,
        sun_position: Dict[str, float]
    ) -> Dict[str, any]:
        """
        Get overall shade coverage statistics for an area

        Args:
            center: (lat, lon) center point
            radius: Radius in meters
            sun_position: Sun position dict with altitude and azimuth

        Returns:
            Coverage statistics
        """
        shadows = self.calculate_shadows_for_area(
            center,
            radius,
            sun_position["altitude"],
            sun_position["azimuth"]
        )

        # Calculate total shadow area
        if shadows:
            merged_shadows = unary_union(shadows)
            shadow_area = merged_shadows.area
        else:
            shadow_area = 0

        # Calculate search area
        search_area = math.pi * (radius / 111320) ** 2  # Rough conversion

        coverage_percentage = (shadow_area / search_area * 100) if search_area > 0 else 0

        return {
            "total_shadows": len(shadows),
            "shadow_area_sq_deg": shadow_area,
            "coverage_percentage": min(100, coverage_percentage),
            "sun_altitude": sun_position["altitude"],
            "is_peak_sun": sun_position.get("is_peak_sun", False)
        }
