"""
Tests for routing algorithms
"""
import pytest
from shapely.geometry import LineString, Point
from core.routing import ShadeRouter, RouteNode, RouteEdge


def test_haversine_distance():
    """Test distance calculation"""
    router = ShadeRouter()

    # Singapore: Raffles Place to Marina Bay Sands (~1.5km)
    point1 = (1.2840, 103.8510)
    point2 = (1.2840, 103.8607)

    distance = router._haversine_distance(point1, point2)

    # Should be roughly 1000m (longitude difference at equator)
    assert 800 < distance < 1200


def test_route_node_creation():
    """Test creating route nodes"""
    node = RouteNode("node1", 1.2850, 103.8510)

    assert node.id == "node1"
    assert node.lat == 1.2850
    assert node.lon == 103.8510
    assert len(node.edges) == 0


def test_route_edge_creation():
    """Test creating route edges"""
    node1 = RouteNode("node1", 1.2850, 103.8510)
    node2 = RouteNode("node2", 1.2860, 103.8520)

    geom = LineString([(103.8510, 1.2850), (103.8520, 1.2860)])

    edge = RouteEdge(
        "edge1",
        node1,
        node2,
        geom,
        distance=150.0,
        street_name="Test Street"
    )

    assert edge.id == "edge1"
    assert edge.distance == 150.0
    assert edge.street_name == "Test Street"
    assert edge.shade_score == 0  # Default


def test_covered_walkway_marking():
    """Test marking edges as covered walkways"""
    router = ShadeRouter()

    node1 = RouteNode("node1", 1.2850, 103.8510)
    node2 = RouteNode("node2", 1.2860, 103.8520)

    geom = LineString([(103.8510, 1.2850), (103.8520, 1.2860)])
    edge = RouteEdge("edge1", node1, node2, geom, 150.0)

    # Mark as covered walkway
    edge.is_covered_walkway = True

    # Calculate shade scores
    router.edges = {"edge1": edge}
    router.calculate_shade_scores({"altitude": 60, "azimuth": 180})

    # Covered walkway should have 100% shade
    assert edge.shade_score == 100


def test_shade_preference_weights():
    """Test shade preference weight factors"""
    router = ShadeRouter()

    assert "maximum_shade" in router.SHADE_WEIGHT_FACTORS
    assert "balanced" in router.SHADE_WEIGHT_FACTORS
    assert "minimal_detour" in router.SHADE_WEIGHT_FACTORS

    # Maximum shade should have highest weight
    assert router.SHADE_WEIGHT_FACTORS["maximum_shade"] > \
           router.SHADE_WEIGHT_FACTORS["balanced"]

    # Minimal detour should have lowest weight
    assert router.SHADE_WEIGHT_FACTORS["minimal_detour"] < \
           router.SHADE_WEIGHT_FACTORS["balanced"]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
