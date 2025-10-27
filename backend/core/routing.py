"""
Shade-optimized routing algorithm

Combines street network data with shade information to find
the most comfortable walking routes.
"""
import math
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime
from shapely.geometry import LineString, Point
import heapq

logger = logging.getLogger(__name__)


class RouteNode:
    """Node in the street network"""

    def __init__(self, node_id: str, lat: float, lon: float):
        self.id = node_id
        self.lat = lat
        self.lon = lon
        self.edges = []  # List of connected edges

    def __lt__(self, other):
        """For priority queue comparison"""
        return self.id < other.id


class RouteEdge:
    """Edge (street segment) in the network"""

    def __init__(
        self,
        edge_id: str,
        from_node: RouteNode,
        to_node: RouteNode,
        geometry: LineString,
        distance: float,
        street_name: Optional[str] = None
    ):
        self.id = edge_id
        self.from_node = from_node
        self.to_node = to_node
        self.geometry = geometry
        self.distance = distance
        self.street_name = street_name
        self.shade_score = 0  # Will be calculated based on sun position
        self.is_covered_walkway = False


class ShadeRouter:
    """Route planning with shade optimization"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.nodes = {}
        self.edges = {}
        self.covered_walkways = []

        # Routing parameters
        self.WALKING_SPEED = 1.4  # m/s (average walking speed)
        self.SHADE_WEIGHT_FACTORS = {
            "maximum_shade": 5.0,  # Heavily weight shade
            "balanced": 2.0,  # Balance shade and distance
            "minimal_detour": 0.5  # Prefer shorter routes
        }

    def load_street_network(self, nodes: List[RouteNode], edges: List[RouteEdge]):
        """Load street network data"""
        self.nodes = {node.id: node for node in nodes}
        self.edges = {edge.id: edge for edge in edges}

        # Build adjacency
        for edge in edges:
            edge.from_node.edges.append(edge)

        self.logger.info(f"Loaded network: {len(nodes)} nodes, {len(edges)} edges")

    def load_covered_walkways(self, walkways: List[Dict]):
        """Load covered walkway data from LTA"""
        self.covered_walkways = walkways
        self.logger.info(f"Loaded {len(walkways)} covered walkways")

        # Mark edges that are covered walkways
        self._mark_covered_edges()

    def _mark_covered_edges(self):
        """Mark edges that overlap with covered walkways"""
        for edge in self.edges.values():
            for walkway in self.covered_walkways:
                walkway_geom = LineString(walkway.get("coordinates", []))
                if edge.geometry.intersects(walkway_geom):
                    edge.is_covered_walkway = True
                    break

    def calculate_shade_scores(
        self,
        sun_position: Dict[str, float],
        shadow_calculator=None
    ):
        """
        Calculate shade scores for all edges based on current sun position

        Args:
            sun_position: Sun altitude and azimuth
            shadow_calculator: ShadowCalculator instance (optional)
        """
        for edge in self.edges.values():
            # Covered walkways get maximum shade
            if edge.is_covered_walkway:
                edge.shade_score = 100
                continue

            # Calculate shade from building shadows if calculator available
            if shadow_calculator:
                shade_pct = shadow_calculator.get_shade_along_line(
                    edge.geometry,
                    sun_position["altitude"],
                    sun_position["azimuth"]
                )
                edge.shade_score = shade_pct * 0.9  # 90% shade from buildings
            else:
                # Default: no shade on open streets
                edge.shade_score = 0

        self.logger.debug("Updated shade scores for all edges")

    def calculate_route(
        self,
        origin: Tuple[float, float],
        destination: Tuple[float, float],
        timestamp: datetime,
        sun_position: Dict[str, float],
        shade_preference: str = "balanced"
    ) -> Dict:
        """
        Calculate shade-optimized route

        Args:
            origin: (lat, lon) start point
            destination: (lat, lon) end point
            timestamp: Time for route calculation
            sun_position: Sun position data
            shade_preference: How to weight shade vs distance

        Returns:
            Route response with segments and statistics
        """
        # Find nearest nodes to origin and destination
        start_node = self._find_nearest_node(origin)
        end_node = self._find_nearest_node(destination)

        if not start_node or not end_node:
            raise ValueError("Could not find route nodes near origin/destination")

        # Get shade weight factor
        shade_weight = self.SHADE_WEIGHT_FACTORS.get(shade_preference, 2.0)

        # Run modified Dijkstra's algorithm
        path, total_distance = self._dijkstra_shade_weighted(
            start_node,
            end_node,
            shade_weight
        )

        if not path:
            raise ValueError("No route found between origin and destination")

        # Build route segments
        segments = self._build_route_segments(path)

        # Calculate statistics
        stats = self._calculate_route_statistics(segments, total_distance)

        # Compare with shortest path (shade_weight = 0)
        shortest_path, shortest_distance = self._dijkstra_shade_weighted(
            start_node, end_node, shade_weight=0
        )

        comparison = {
            "shortest_distance": shortest_distance,
            "distance_difference": total_distance - shortest_distance,
            "detour_percentage": ((total_distance - shortest_distance) / shortest_distance * 100)
            if shortest_distance > 0 else 0
        }

        return {
            "segments": segments,
            "total_distance": total_distance,
            "total_duration": stats["duration"],
            "overall_shade_score": stats["avg_shade"],
            "sun_exposure_time": stats["sun_exposure"],
            "comparison": comparison
        }

    def _find_nearest_node(self, point: Tuple[float, float]) -> Optional[RouteNode]:
        """Find nearest node to a point"""
        if not self.nodes:
            # Create sample nodes if network not loaded
            return self._create_sample_node(point)

        min_dist = float('inf')
        nearest_node = None

        for node in self.nodes.values():
            dist = self._haversine_distance(
                (point[0], point[1]),
                (node.lat, node.lon)
            )
            if dist < min_dist:
                min_dist = dist
                nearest_node = node

        return nearest_node

    def _create_sample_node(self, point: Tuple[float, float]) -> RouteNode:
        """Create a sample node (for demo when no network loaded)"""
        return RouteNode(f"node_{point[0]}_{point[1]}", point[0], point[1])

    def _dijkstra_shade_weighted(
        self,
        start: RouteNode,
        end: RouteNode,
        shade_weight: float
    ) -> Tuple[List[RouteEdge], float]:
        """
        Modified Dijkstra's algorithm with shade weighting

        Args:
            start: Start node
            end: End node
            shade_weight: How much to weight shade (0 = ignore shade)

        Returns:
            (path as list of edges, total distance)
        """
        # Priority queue: (cost, node, path)
        pq = [(0, start, [])]
        visited = set()
        costs = {start.id: 0}

        while pq:
            current_cost, current_node, path = heapq.heappop(pq)

            if current_node.id in visited:
                continue

            visited.add(current_node.id)

            # Check if we reached destination
            if current_node.id == end.id:
                total_distance = sum(edge.distance for edge in path)
                return path, total_distance

            # Explore neighbors
            for edge in current_node.edges:
                neighbor = edge.to_node

                if neighbor.id in visited:
                    continue

                # Calculate edge cost with shade weighting
                # Lower shade score = higher cost penalty
                shade_factor = 1 - (edge.shade_score / 100)  # 0 = full shade, 1 = no shade
                shade_penalty = edge.distance * shade_factor * shade_weight

                edge_cost = edge.distance + shade_penalty

                new_cost = current_cost + edge_cost

                if neighbor.id not in costs or new_cost < costs[neighbor.id]:
                    costs[neighbor.id] = new_cost
                    new_path = path + [edge]
                    heapq.heappush(pq, (new_cost, neighbor, new_path))

        # No path found
        return [], 0

    def _build_route_segments(self, edges: List[RouteEdge]) -> List[Dict]:
        """Convert edge path to route segments"""
        segments = []

        for edge in edges:
            # Determine shade type
            if edge.is_covered_walkway:
                shade_type = "covered_walkway"
            elif edge.shade_score > 50:
                shade_type = "building_shadow"
            else:
                shade_type = "open"

            segment = {
                "coordinates": [(coord[1], coord[0]) for coord in edge.geometry.coords],
                "distance": edge.distance,
                "shade_score": {
                    "percentage": edge.shade_score,
                    "type": shade_type,
                    "confidence": 0.8
                },
                "street_name": edge.street_name,
                "instructions": self._generate_instruction(edge)
            }
            segments.append(segment)

        return segments

    def _generate_instruction(self, edge: RouteEdge) -> str:
        """Generate turn-by-turn instruction"""
        street = edge.street_name or "unnamed road"

        if edge.is_covered_walkway:
            return f"Continue on covered walkway ({street})"
        else:
            return f"Walk along {street}"

    def _calculate_route_statistics(
        self,
        segments: List[Dict],
        total_distance: float
    ) -> Dict:
        """Calculate overall route statistics"""
        total_shade_score = 0
        sun_exposure_time = 0

        for segment in segments:
            shade_pct = segment["shade_score"]["percentage"]
            total_shade_score += shade_pct * segment["distance"]

            # Calculate time in sun
            segment_time = segment["distance"] / self.WALKING_SPEED
            sun_time = segment_time * (1 - shade_pct / 100)
            sun_exposure_time += sun_time

        avg_shade = (total_shade_score / total_distance) if total_distance > 0 else 0
        duration = total_distance / self.WALKING_SPEED

        return {
            "avg_shade": avg_shade,
            "duration": duration,
            "sun_exposure": sun_exposure_time
        }

    def _haversine_distance(
        self,
        point1: Tuple[float, float],
        point2: Tuple[float, float]
    ) -> float:
        """
        Calculate distance between two lat/lon points in meters

        Args:
            point1: (lat, lon)
            point2: (lat, lon)

        Returns:
            Distance in meters
        """
        lat1, lon1 = math.radians(point1[0]), math.radians(point1[1])
        lat2, lon2 = math.radians(point2[0]), math.radians(point2[1])

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))

        # Earth radius in meters
        r = 6371000

        return c * r

    def get_covered_walkways(
        self,
        center: Tuple[float, float],
        radius: float
    ) -> List[Dict]:
        """Get covered walkways near a point"""
        walkways = []

        center_point = Point(center[1], center[0])

        for walkway in self.covered_walkways:
            walkway_geom = LineString(walkway.get("coordinates", []))

            # Check if within radius
            if walkway_geom.distance(center_point) < (radius / 111320):  # Rough conversion
                walkways.append(walkway)

        return walkways
