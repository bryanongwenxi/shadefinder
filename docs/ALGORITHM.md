# ShadeFinder Algorithm Documentation

This document explains the algorithms and calculations used in ShadeFinder.

## Overview

ShadeFinder combines multiple data sources and calculations to find shaded walking routes:

1. **Sun Position Calculation**: Determine current sun altitude and azimuth
2. **Shadow Projection**: Calculate shadows cast by buildings
3. **Shade Scoring**: Assign shade scores to street segments
4. **Route Optimization**: Find optimal route balancing shade and distance

---

## 1. Sun Position Calculation

### Algorithm

We use astronomical algorithms to calculate sun position:

```
Given: latitude (φ), longitude (λ), datetime (t)
```

**Step 1: Calculate Julian Date**
```
JD = Julian day number + fractional day
```

**Step 2: Calculate Sun's Position**
```
n = days since J2000.0 epoch
L = mean longitude of the sun
g = mean anomaly
λ_sun = ecliptic longitude
α = right ascension
δ = declination
```

**Step 3: Calculate Local Position**
```
H = hour angle = sidereal time + longitude - right ascension
altitude = arcsin(sin(φ)·sin(δ) + cos(φ)·cos(δ)·cos(H))
azimuth = arccos((sin(δ) - sin(φ)·sin(altitude)) / (cos(φ)·cos(altitude)))
```

### Output

- **Altitude**: Angle above horizon (-90° to 90°)
  - 0°: Sun at horizon
  - 90°: Sun directly overhead
  - <0°: Sun below horizon (night)

- **Azimuth**: Compass direction (0° to 360°)
  - 0°/360°: North
  - 90°: East
  - 180°: South
  - 270°: West

### Singapore Specifics

Singapore is at approximately **1.3°N, 103.8°E**:
- Sun altitude ranges from ~65° to ~90° at solar noon
- Peak sun hours: 11 AM - 3 PM (altitude > 60°)
- Daylight: ~7 AM to ~7 PM (minimal seasonal variation)

---

## 2. Shadow Projection

### Building Shadow Calculation

Given a building with:
- Footprint polygon: `P`
- Height: `h`
- Sun altitude: `α`
- Sun azimuth: `θ`

**Step 1: Calculate Shadow Length**
```
shadow_length = h / tan(α)
```

**Step 2: Calculate Shadow Direction**
```
shadow_direction = (θ + 180°) mod 360°  // Opposite to sun
```

**Step 3: Project Shadow**

For each point `(x, y)` on building footprint:
```
shadow_x = x + shadow_length · sin(shadow_direction)
shadow_y = y + shadow_length · cos(shadow_direction)
```

Create shadow polygon from original footprint + projected points.

### Shadow Characteristics

**High Sun (altitude > 60°)**:
- Short, compact shadows
- Shadow length ≈ 0.5 × height
- Less useful for shade

**Medium Sun (altitude 30° - 60°)**:
- Moderate shadows
- Shadow length ≈ 1-2 × height
- Good for shade coverage

**Low Sun (altitude < 30°)**:
- Long shadows
- Shadow length > 2 × height
- Excellent shade but less common in Singapore

### Shade Quality

Building shadows provide ~80-90% shade:
- Not complete darkness
- Some light scattering
- Temperature reduction: 5-10°C typically

---

## 3. Shade Scoring

Each street segment receives a shade score (0-100%):

### Covered Walkways
```
shade_score = 100%
confidence = 0.95
```
- Complete protection from sun
- Data from LTA (authoritative)

### Building Shadows
```
For each sample point along segment:
  if point in shadow polygon:
    shaded_points += 1

shade_score = (shaded_points / total_points) × 90%
confidence = 0.75-0.85
```
- Sample 10-20 points per segment
- 90% max (not complete darkness)
- Lower confidence (calculated, not measured)

### Tree Canopy
```
shade_score = (canopy_coverage) × 70%
confidence = 0.60-0.70
```
- Based on tree location data
- 70% max (dappled shade)
- Lower confidence (trees vary by season)

### Open Areas
```
shade_score = 0%
confidence = 1.0
```
- No shade coverage
- Full sun exposure

### Combined Scoring

If multiple shade sources overlap:
```
shade_score = max(covered_walkway_score,
                  building_shadow_score,
                  tree_canopy_score)
```
We use maximum rather than sum (can't have >100% shade).

---

## 4. Route Optimization

### Modified Dijkstra's Algorithm

We use a **shade-weighted graph search** algorithm.

**Graph Construction:**
```
Nodes: Street intersections
Edges: Street segments
```

**Edge Weights:**
```
For shade preference factor w:

base_cost = distance (meters)
shade_factor = 1 - (shade_score / 100)  // 0 = full shade, 1 = no shade
shade_penalty = base_cost × shade_factor × w

total_cost = base_cost + shade_penalty
```

**Shade Preference Factors:**
- `maximum_shade`: w = 5.0 (heavily penalize sun)
- `balanced`: w = 2.0 (balance shade and distance)
- `minimal_detour`: w = 0.5 (prefer shorter routes)

### Algorithm Pseudocode

```python
def find_shade_route(start, end, shade_preference):
    w = SHADE_WEIGHT[shade_preference]

    # Priority queue: (cost, node, path)
    pq = [(0, start, [])]
    visited = set()
    costs = {start: 0}

    while pq:
        current_cost, node, path = pq.pop_min()

        if node == end:
            return path

        if node in visited:
            continue

        visited.add(node)

        for edge in node.edges:
            neighbor = edge.to_node

            # Calculate edge cost
            shade_factor = 1 - (edge.shade_score / 100)
            shade_penalty = edge.distance * shade_factor * w
            edge_cost = edge.distance + shade_penalty

            new_cost = current_cost + edge_cost

            if neighbor not in costs or new_cost < costs[neighbor]:
                costs[neighbor] = new_cost
                pq.push((new_cost, neighbor, path + [edge]))

    return None  # No path found
```

### Example

**Scenario**: 1000m route, 60% average shade

**For "balanced" (w = 2.0):**
```
Distance: 1000m
Shade factor: 1 - 0.60 = 0.40
Shade penalty: 1000 × 0.40 × 2.0 = 800m
Total cost: 1000 + 800 = 1800 units
```

**For "maximum_shade" (w = 5.0):**
```
Distance: 1000m
Shade penalty: 1000 × 0.40 × 5.0 = 2000m
Total cost: 1000 + 2000 = 3000 units
```

The algorithm prefers routes with higher shade scores to minimize total cost.

---

## 5. Route Statistics

### Overall Shade Score

Weighted average by distance:
```
total_shade = sum(segment.distance × segment.shade_score)
overall_shade = total_shade / total_distance
```

### Walking Time

```
walking_speed = 1.4 m/s (average adult walking speed)
total_duration = total_distance / walking_speed
```

### Sun Exposure Time

Time spent in direct sun:
```
For each segment:
    segment_time = segment.distance / walking_speed
    sun_time = segment_time × (1 - segment.shade_score/100)

total_sun_exposure = sum(sun_time for all segments)
```

### Detour Comparison

```
shortest_route = dijkstra(start, end, shade_weight=0)
optimized_route = dijkstra(start, end, shade_weight=w)

distance_difference = optimized_route.distance - shortest_route.distance
detour_percentage = (distance_difference / shortest_route.distance) × 100
```

---

## 6. Real-Time Adaptation

Routes automatically adapt to current conditions:

### Time-Based Updates

Every route calculation:
1. Get current timestamp
2. Calculate sun position
3. Update building shadows
4. Recalculate shade scores
5. Find optimal route

### Dynamic Factors

**Sun Position Changes:**
- Altitude changes ~15° per hour
- Shadow direction rotates ~15° per hour
- Shadow length varies with altitude

**Example**: Same route at different times

| Time | Sun Alt | Shadow Length | Avg Shade | Route Distance |
|------|---------|---------------|-----------|----------------|
| 8 AM | 30° | Long | 65% | 1100m |
| 12 PM | 85° | Short | 40% | 1250m |
| 4 PM | 45° | Medium | 55% | 1150m |

The algorithm automatically finds the best route for current sun conditions.

---

## 7. Optimization Considerations

### Performance

**Street Network Size:**
- Singapore: ~10,000-50,000 nodes
- Dijkstra complexity: O(E log V)
- Typical query time: <1 second

**Shadow Calculations:**
- Pre-filter buildings by distance
- Cache building geometries
- Use spatial indexing (R-tree)

### Accuracy vs Speed

**Trade-offs:**

1. **Sample points per segment**: More = accurate but slower
   - Default: 10 points
   - High accuracy: 20 points

2. **Building search radius**: Larger = accurate but slower
   - Default: 100m radius
   - High accuracy: 200m radius

3. **Shadow complexity**: Full 3D vs 2D projection
   - Default: 2D (sufficient for most cases)
   - 3D: More accurate but 10x slower

---

## 8. Limitations and Future Improvements

### Current Limitations

1. **Static building heights**: Assumes buildings are rectangular prisms
2. **No mutual shading**: Buildings don't cast shadows on each other
3. **Weather**: Doesn't account for cloud cover
4. **Tree canopy**: Limited data availability
5. **Reflected heat**: Doesn't consider heat from buildings/pavement

### Potential Improvements

1. **3D shadow modeling**: Account for building geometry
2. **Weather integration**: Use real-time cloud cover data
3. **Heat mapping**: Include surface temperature data
4. **Wind corridors**: Factor in cooling breezes
5. **Air conditioning outlets**: Avoid areas with hot air exhaust
6. **Humidity**: Consider feels-like temperature
7. **Machine learning**: Learn user preferences over time

---

## References

1. **Sun Position**: NOAA Solar Calculator algorithms
2. **Shadow Projection**: Standard computer graphics techniques
3. **Route Optimization**: Dijkstra's algorithm with custom weights
4. **Singapore Data**: LTA DataMall, OpenStreetMap

---

## Testing

To validate algorithms:

```python
# Test sun position
from core.sun import SunCalculator

calc = SunCalculator()
pos = calc.get_sun_position(1.3521, 103.8198, datetime.now())
print(f"Sun altitude: {pos['altitude']}°")
print(f"Sun azimuth: {pos['azimuth']}°")

# Test shadow calculation
from core.shadow import ShadowCalculator, Building
from shapely.geometry import Polygon

building = Building(
    footprint=Polygon([(0, 0), (10, 0), (10, 10), (0, 10)]),
    height=30
)

shadow_calc = ShadowCalculator()
shadow = shadow_calc.calculate_building_shadow(
    building,
    sun_altitude=60,
    sun_azimuth=180
)
```
