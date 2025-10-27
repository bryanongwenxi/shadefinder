"""
Tests for sun position calculations
"""
import pytest
from datetime import datetime
from core.sun import SunCalculator


def test_sun_calculator_singapore():
    """Test sun position calculation for Singapore"""
    calc = SunCalculator()

    # Singapore coordinates
    lat, lon = 1.3521, 103.8198

    # Test at noon (should have high altitude)
    test_time = datetime(2024, 6, 21, 12, 0, 0)  # Summer solstice, noon

    position = calc.get_sun_position(lat, lon, test_time)

    # Assertions
    assert 'altitude' in position
    assert 'azimuth' in position
    assert 'solar_intensity' in position

    # At noon in Singapore, sun should be high (>60°)
    assert position['altitude'] > 60
    assert position['altitude'] <= 90

    # Azimuth should be roughly south (180°) at noon
    assert 160 <= position['azimuth'] <= 200

    # Solar intensity should be high
    assert position['solar_intensity'] > 0.7


def test_sun_calculator_night():
    """Test sun position at night"""
    calc = SunCalculator()

    lat, lon = 1.3521, 103.8198

    # Test at midnight (should be below horizon)
    test_time = datetime(2024, 6, 21, 0, 0, 0)

    position = calc.get_sun_position(lat, lon, test_time)

    # Sun should be below horizon
    assert position['altitude'] < 0
    assert position['solar_intensity'] == 0


def test_shadow_length_ratio():
    """Test shadow length calculation"""
    calc = SunCalculator()

    # High sun (small shadow)
    ratio_high = calc._calculate_shadow_length_ratio(80)
    assert ratio_high < 0.2

    # Medium sun (medium shadow)
    ratio_medium = calc._calculate_shadow_length_ratio(45)
    assert 0.8 < ratio_medium < 1.2

    # Low sun (long shadow)
    ratio_low = calc._calculate_shadow_length_ratio(15)
    assert ratio_low > 3.0


def test_peak_sun_hours():
    """Test peak sun hour detection"""
    calc = SunCalculator()

    # High altitude should be peak hours
    is_peak = calc._is_peak_sun_hours(70, datetime(2024, 6, 21, 13, 0, 0))
    assert is_peak is True

    # Low altitude and morning should not be peak
    is_peak = calc._is_peak_sun_hours(30, datetime(2024, 6, 21, 8, 0, 0))
    assert is_peak is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
