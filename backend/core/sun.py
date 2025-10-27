"""
Sun position calculations for shade optimization

Uses astronomical algorithms to calculate precise sun position
for any location and time in Singapore.
"""
import math
from datetime import datetime, timezone
from typing import Dict, Tuple
import logging

logger = logging.getLogger(__name__)

# Singapore timezone offset (UTC+8)
SINGAPORE_UTC_OFFSET = 8


class SunCalculator:
    """Calculate sun position (altitude and azimuth) for shade calculations"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def get_sun_position(
        self,
        latitude: float,
        longitude: float,
        dt: datetime
    ) -> Dict[str, float]:
        """
        Calculate sun position for given location and time

        Args:
            latitude: Latitude in degrees
            longitude: Longitude in degrees
            dt: Datetime (assumed Singapore time if naive, otherwise uses timezone)

        Returns:
            Dictionary with altitude, azimuth, and other sun data
        """
        # Convert to UTC if naive datetime
        if dt.tzinfo is None:
            # Assume Singapore time
            utc_dt = dt.replace(tzinfo=timezone.utc)
            # Adjust for Singapore timezone
            from datetime import timedelta
            utc_dt = utc_dt - timedelta(hours=SINGAPORE_UTC_OFFSET)
        else:
            utc_dt = dt.astimezone(timezone.utc)

        # Calculate Julian date
        jd = self._calculate_julian_date(utc_dt)

        # Calculate sun position
        altitude, azimuth = self._calculate_sun_position(
            latitude, longitude, jd, utc_dt
        )

        # Calculate solar intensity (approximate)
        solar_intensity = self._calculate_solar_intensity(altitude)

        return {
            "altitude": altitude,
            "azimuth": azimuth,
            "solar_intensity": solar_intensity,
            "is_peak_sun": self._is_peak_sun_hours(altitude, dt),
            "shadow_length_ratio": self._calculate_shadow_length_ratio(altitude)
        }

    def _calculate_julian_date(self, dt: datetime) -> float:
        """Calculate Julian date from datetime"""
        a = (14 - dt.month) // 12
        y = dt.year + 4800 - a
        m = dt.month + 12 * a - 3

        jdn = dt.day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045

        # Add fractional day
        jd = jdn + (dt.hour - 12) / 24.0 + dt.minute / 1440.0 + dt.second / 86400.0

        return jd

    def _calculate_sun_position(
        self,
        lat: float,
        lon: float,
        jd: float,
        dt: datetime
    ) -> Tuple[float, float]:
        """
        Calculate sun altitude and azimuth using simplified astronomical formulas

        Returns:
            Tuple of (altitude, azimuth) in degrees
        """
        # Days since J2000.0
        n = jd - 2451545.0

        # Mean longitude of the Sun
        L = (280.460 + 0.9856474 * n) % 360

        # Mean anomaly
        g = (357.528 + 0.9856003 * n) % 360
        g_rad = math.radians(g)

        # Ecliptic longitude
        lambda_sun = L + 1.915 * math.sin(g_rad) + 0.020 * math.sin(2 * g_rad)
        lambda_rad = math.radians(lambda_sun)

        # Obliquity of ecliptic
        epsilon = 23.439 - 0.0000004 * n
        epsilon_rad = math.radians(epsilon)

        # Right ascension and declination
        alpha = math.degrees(math.atan2(
            math.cos(epsilon_rad) * math.sin(lambda_rad),
            math.cos(lambda_rad)
        ))
        delta = math.degrees(math.asin(
            math.sin(epsilon_rad) * math.sin(lambda_rad)
        ))

        # Sidereal time
        theta_0 = (280.460 + 360.9856235 * n) % 360

        # Hour angle
        H = (theta_0 + lon - alpha) % 360
        if H > 180:
            H -= 360

        # Convert to radians for trigonometry
        H_rad = math.radians(H)
        lat_rad = math.radians(lat)
        delta_rad = math.radians(delta)

        # Calculate altitude
        sin_alt = (
            math.sin(lat_rad) * math.sin(delta_rad) +
            math.cos(lat_rad) * math.cos(delta_rad) * math.cos(H_rad)
        )
        altitude = math.degrees(math.asin(sin_alt))

        # Calculate azimuth
        cos_az = (
            (math.sin(delta_rad) - math.sin(lat_rad) * sin_alt) /
            (math.cos(lat_rad) * math.cos(math.radians(altitude)))
        )
        cos_az = max(-1, min(1, cos_az))  # Clamp to [-1, 1]

        azimuth = math.degrees(math.acos(cos_az))

        # Adjust azimuth based on hour angle
        if math.sin(H_rad) > 0:
            azimuth = 360 - azimuth

        return altitude, azimuth

    def _calculate_solar_intensity(self, altitude: float) -> float:
        """
        Calculate relative solar intensity (0-1) based on sun altitude

        Args:
            altitude: Sun altitude in degrees

        Returns:
            Solar intensity (0 = no sun, 1 = maximum)
        """
        if altitude <= 0:
            return 0.0

        # Simple model: intensity increases with altitude
        # Max intensity when sun is directly overhead (90°)
        # Account for atmospheric effects
        intensity = math.sin(math.radians(altitude)) ** 1.2

        return min(1.0, intensity)

    def _is_peak_sun_hours(self, altitude: float, dt: datetime) -> bool:
        """
        Determine if current time is during peak sun hours in Singapore

        Peak sun hours: 11 AM - 3 PM, or when sun altitude > 60°

        Args:
            altitude: Sun altitude in degrees
            dt: Current datetime

        Returns:
            True if peak sun hours
        """
        # Check altitude (Singapore gets very high sun angles)
        if altitude > 60:
            return True

        # Check time of day
        hour = dt.hour
        return 11 <= hour <= 15

    def _calculate_shadow_length_ratio(self, altitude: float) -> float:
        """
        Calculate shadow length ratio (shadow_length / object_height)

        Args:
            altitude: Sun altitude in degrees

        Returns:
            Shadow length ratio (higher = longer shadows)
        """
        if altitude <= 0:
            return float('inf')  # Night time, no shadow calc

        if altitude >= 89.9:
            return 0.0  # Sun directly overhead

        # Shadow length = height / tan(altitude)
        # Ratio = 1 / tan(altitude)
        altitude_rad = math.radians(altitude)
        ratio = 1.0 / math.tan(altitude_rad)

        return max(0, ratio)

    def calculate_shadow_direction(self, azimuth: float) -> float:
        """
        Calculate direction of shadow (opposite to sun azimuth)

        Args:
            azimuth: Sun azimuth in degrees (0-360)

        Returns:
            Shadow direction in degrees (0-360)
        """
        shadow_direction = (azimuth + 180) % 360
        return shadow_direction

    def get_daylight_hours(self, latitude: float, date: datetime) -> Tuple[datetime, datetime]:
        """
        Calculate approximate sunrise and sunset times

        Args:
            latitude: Latitude in degrees
            date: Date to calculate for

        Returns:
            Tuple of (sunrise_time, sunset_time)
        """
        # Simplified calculation for Singapore (near equator)
        # Sunrise roughly 7 AM, sunset roughly 7 PM year-round

        sunrise = date.replace(hour=7, minute=0, second=0, microsecond=0)
        sunset = date.replace(hour=19, minute=0, second=0, microsecond=0)

        return sunrise, sunset
