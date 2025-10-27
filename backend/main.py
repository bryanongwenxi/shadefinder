"""
ShadeFinder - Main FastAPI Application
Provides shade-optimized route planning for Singapore
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Tuple
from datetime import datetime
import logging

from core.sun import SunCalculator
from core.shadow import ShadowCalculator
from core.routing import ShadeRouter
from models.route import RouteRequest, RouteResponse, ShadeScore

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="ShadeFinder API",
    description="Shade-optimized route planning for Singapore",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core components
sun_calculator = SunCalculator()
shadow_calculator = ShadowCalculator()
shade_router = ShadeRouter()


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "ShadeFinder API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/api/sun/position")
async def get_sun_position(
    lat: float = 1.3521,  # Singapore default
    lon: float = 103.8198,
    timestamp: Optional[str] = None
):
    """
    Get sun position (altitude and azimuth) for given location and time

    Args:
        lat: Latitude
        lon: Longitude
        timestamp: ISO format timestamp (defaults to current time)

    Returns:
        Sun altitude, azimuth, and additional info
    """
    try:
        dt = datetime.fromisoformat(timestamp) if timestamp else datetime.now()
        position = sun_calculator.get_sun_position(lat, lon, dt)

        return {
            "timestamp": dt.isoformat(),
            "location": {"lat": lat, "lon": lon},
            "sun": position,
            "is_daytime": position["altitude"] > 0
        }
    except Exception as e:
        logger.error(f"Error calculating sun position: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/route/shade-optimized")
async def calculate_shade_route(request: RouteRequest):
    """
    Calculate shade-optimized walking route

    Args:
        request: Route request with origin, destination, and preferences

    Returns:
        Optimized route with shade coverage information
    """
    try:
        logger.info(f"Calculating shade route from {request.origin} to {request.destination}")

        # Get current sun position
        sun_pos = sun_calculator.get_sun_position(
            request.origin[0],
            request.origin[1],
            request.timestamp or datetime.now()
        )

        # Calculate route with shade optimization
        route = shade_router.calculate_route(
            origin=request.origin,
            destination=request.destination,
            timestamp=request.timestamp or datetime.now(),
            sun_position=sun_pos,
            shade_preference=request.shade_preference
        )

        return route

    except Exception as e:
        logger.error(f"Error calculating route: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/shade/coverage")
async def get_shade_coverage(
    lat: float,
    lon: float,
    radius: float = 500,  # meters
    timestamp: Optional[str] = None
):
    """
    Get shade coverage for an area

    Args:
        lat: Center latitude
        lon: Center longitude
        radius: Radius in meters
        timestamp: Time for shade calculation

    Returns:
        Shade coverage data for the area
    """
    try:
        dt = datetime.fromisoformat(timestamp) if timestamp else datetime.now()

        # Get sun position
        sun_pos = sun_calculator.get_sun_position(lat, lon, dt)

        # Calculate shade coverage
        coverage = shadow_calculator.get_area_coverage(
            center=(lat, lon),
            radius=radius,
            sun_position=sun_pos
        )

        return {
            "center": {"lat": lat, "lon": lon},
            "radius": radius,
            "timestamp": dt.isoformat(),
            "sun_position": sun_pos,
            "coverage": coverage
        }

    except Exception as e:
        logger.error(f"Error calculating shade coverage: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/walkways/covered")
async def get_covered_walkways(
    lat: float,
    lon: float,
    radius: float = 1000
):
    """
    Get covered/sheltered walkways in area (from LTA data)

    Args:
        lat: Center latitude
        lon: Center longitude
        radius: Search radius in meters

    Returns:
        List of covered walkway segments
    """
    try:
        walkways = shade_router.get_covered_walkways(
            center=(lat, lon),
            radius=radius
        )

        return {
            "count": len(walkways),
            "walkways": walkways
        }

    except Exception as e:
        logger.error(f"Error fetching covered walkways: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "sun_calculator": "ok",
            "shadow_calculator": "ok",
            "router": "ok"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
