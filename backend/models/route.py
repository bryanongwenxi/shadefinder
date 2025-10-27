"""
Data models for route planning
"""
from pydantic import BaseModel, Field
from typing import List, Tuple, Optional
from datetime import datetime
from enum import Enum


class ShadePreference(str, Enum):
    """How much to prioritize shade vs distance"""
    MAXIMUM_SHADE = "maximum_shade"  # Prioritize shade heavily
    BALANCED = "balanced"  # Balance shade and distance
    MINIMAL_DETOUR = "minimal_detour"  # Prefer shorter routes with some shade


class ShadeType(str, Enum):
    """Type of shade coverage"""
    COVERED_WALKWAY = "covered_walkway"
    BUILDING_SHADOW = "building_shadow"
    TREE_CANOPY = "tree_canopy"
    OPEN = "open"


class ShadeScore(BaseModel):
    """Shade score for a route segment"""
    percentage: float = Field(..., ge=0, le=100, description="Shade coverage percentage")
    type: ShadeType
    confidence: float = Field(..., ge=0, le=1, description="Confidence in shade calculation")


class RouteSegment(BaseModel):
    """A segment of the route"""
    coordinates: List[Tuple[float, float]] = Field(..., description="[lat, lon] pairs")
    distance: float = Field(..., description="Distance in meters")
    shade_score: ShadeScore
    street_name: Optional[str] = None
    instructions: Optional[str] = None


class RouteRequest(BaseModel):
    """Request for route calculation"""
    origin: Tuple[float, float] = Field(..., description="Origin [lat, lon]")
    destination: Tuple[float, float] = Field(..., description="Destination [lat, lon]")
    timestamp: Optional[datetime] = Field(None, description="Time for route (default: now)")
    shade_preference: ShadePreference = Field(
        default=ShadePreference.BALANCED,
        description="How to weight shade vs distance"
    )
    avoid_stairs: bool = Field(default=False, description="Avoid stairs/steep inclines")
    max_detour: Optional[float] = Field(
        None,
        description="Maximum acceptable detour in meters compared to shortest route"
    )


class RouteResponse(BaseModel):
    """Response with calculated route"""
    segments: List[RouteSegment]
    total_distance: float = Field(..., description="Total distance in meters")
    total_duration: float = Field(..., description="Estimated walking time in seconds")
    overall_shade_score: float = Field(..., ge=0, le=100, description="Average shade coverage %")
    sun_exposure_time: float = Field(..., description="Estimated time in direct sun (seconds)")
    comparison: Optional[dict] = Field(
        None,
        description="Comparison with shortest route (distance, shade difference)"
    )


class SunPosition(BaseModel):
    """Sun position data"""
    altitude: float = Field(..., description="Sun altitude in degrees (-90 to 90)")
    azimuth: float = Field(..., description="Sun azimuth in degrees (0-360)")
    timestamp: datetime
    is_daytime: bool


class CoveredWalkway(BaseModel):
    """Covered/sheltered walkway segment"""
    id: str
    name: Optional[str] = None
    coordinates: List[Tuple[float, float]]
    length: float = Field(..., description="Length in meters")
    width: Optional[float] = None
    coverage_type: str = Field(..., description="e.g., 'full_cover', 'partial_cover'")
