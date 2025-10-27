"""
Tests for shadow calculations
"""
import pytest
from shapely.geometry import Polygon, Point
from core.shadow import ShadowCalculator, Building


def test_building_shadow_high_sun():
    """Test shadow calculation with high sun"""
    calc = ShadowCalculator()

    # Simple square building
    footprint = Polygon([(0, 0), (10, 0), (10, 10), (0, 10)])
    building = Building(footprint, height=30, building_id="test1")

    # High sun (small shadow)
    shadow = calc.calculate_building_shadow(building, sun_altitude=80, sun_azimuth=180)

    assert shadow is not None
    assert shadow.area > 0
    # Shadow should be small with high sun
    assert shadow.area < footprint.area * 5


def test_building_shadow_low_sun():
    """Test shadow calculation with low sun"""
    calc = ShadowCalculator()

    footprint = Polygon([(0, 0), (10, 0), (10, 10), (0, 10)])
    building = Building(footprint, height=30, building_id="test2")

    # Low sun (long shadow)
    shadow = calc.calculate_building_shadow(building, sun_altitude=20, sun_azimuth=180)

    assert shadow is not None
    # Shadow should be large with low sun
    assert shadow.area > footprint.area * 5


def test_shade_coverage_at_point():
    """Test shade coverage at a specific point"""
    calc = ShadowCalculator()

    # Create a building
    footprint = Polygon([(1.285, 103.85), (1.286, 103.85),
                        (1.286, 103.851), (1.285, 103.851)])
    building = Building(footprint, height=40, building_id="test3")

    calc.load_buildings([building])

    # Point in shadow
    point_in_shadow = (1.2845, 103.8505)  # Adjust based on shadow direction

    coverage = calc.get_shade_coverage_at_point(
        point_in_shadow,
        sun_altitude=45,
        sun_azimuth=180
    )

    assert 'in_shade' in coverage
    assert 'shade_percentage' in coverage
    assert coverage['shade_percentage'] >= 0


def test_no_shadow_at_night():
    """Test that no shadow is calculated at night"""
    calc = ShadowCalculator()

    footprint = Polygon([(0, 0), (10, 0), (10, 10), (0, 10)])
    building = Building(footprint, height=30, building_id="test4")

    # Sun below horizon
    shadow = calc.calculate_building_shadow(building, sun_altitude=-10, sun_azimuth=180)

    assert shadow is None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
