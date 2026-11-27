# WAYGO Technical Decisions

> **Status note (2026-11-26):** Earlier sections describe the historical baseline. The latest Step 56B–56C update at the end of this file supersedes outdated implementation status; unverified items remain pending.

## TD-001 - Python

### Decision

Use Python as the primary programming language.

### Rationale

- Supports algorithm development and testing.
- Provides libraries for API integration.
- Supports PostgreSQL database operations.
- Reduces development complexity for an individual developer.

## TD-002 - Flask

### Decision

Use Flask as the backend web framework.

### Rationale

- Lightweight framework suitable for the MVP.
- Supports LINE webhook integration.
- Supports REST API endpoints.
- Supports HTML templates and static files.

## TD-003 - PostgreSQL

### Decision

Use PostgreSQL as the primary database.

### Rationale

- Supports relational data management.
- Maintains relationships between users, trips, and POIs.
- Supports database constraints and duplicate prevention.
- Allows future database expansion.

## TD-004 - LINE Bot

### Decision

Use LINE Bot as the primary user interface.

### Rationale

- Provides a familiar messaging interface.
- Does not require a separate mobile application.
- Supports Rich Menu and Flex Messages.
- Reduces frontend development complexity.

## TD-005 - OpenStreetMap and Overpass API

### Decision

Use OpenStreetMap as the primary POI data source
and Overpass API for POI data collection.

### Rationale

- Provides open geographic data.
- Supports geographic and category-based queries.
- Allows POI data to be processed locally.
- Reduces dependence on commercial POI services.

### Limitations

- POI coverage varies by geographic area.
- Some POIs have incomplete names or categories.
- Opening hours may be missing or outdated.
- Data quality requires validation.

## TD-006 - Local POI Database

### Decision

Process collected GeoJSON files and store POIs
in PostgreSQL.

### Rationale

- Reduces repeated external API requests.
- Supports consistent POI classification.
- Allows duplicate prevention.
- Supports reusable POI records across trips.

### Current Limitation

POI coverage depends on the collected datasets.
Automatic data refresh has not been implemented.

## TD-007 - Valhalla Routing Engine

### Decision

Use Valhalla to obtain walking route information.

### Rationale

- Supports pedestrian routing.
- Provides road-network-based travel information.
- Provides walking time and distance.
- Separates routing calculations from itinerary optimization.

### Responsibility Separation

Valhalla calculates walking routes between locations.

WAYGO determines the visiting order of selected POIs.

### Limitations

- Depends on external routing service availability.
- Routing quality depends on geographic data quality.
- Pedestrian accessibility requires validation.

## TD-008 - Nearest-Neighbor Algorithm

### Decision

Implement the nearest-neighbor algorithm as
an initial route optimization approach.

### Rationale

- Simple to implement and understand.
- Suitable as a baseline algorithm.
- Provides a practical visiting order.
- Supports future algorithm comparison.

### Limitation

Selecting the nearest next location does not
guarantee a globally optimal route.

## TD-009 - Exhaustive Search

### Decision

Use exhaustive search for small-scale itinerary
optimization in the current implementation.

### Rationale

- Evaluates possible visiting orders.
- Identifies the minimum-cost order within
  the supplied walking time matrix and constraints.
- Suitable for the current small POI limit.
- Provides a reference for algorithm evaluation.

### Limitations

- Factorial growth in the number of permutations.
- Not suitable for large POI collections.
- Results depend on the quality of the time matrix.

### Current Implementation

The current itinerary planning service supports
a maximum of five selected POIs.

The existing implementation uses a fixed starting
point. Flexible starting and ending points are
planned but not yet implemented.

## TD-010 - Leaflet

### Decision

Use Leaflet for web-based map visualization.

### Rationale

- Lightweight JavaScript mapping library.
- Supports interactive map markers.
- Supports OpenStreetMap-based map tiles.
- Can be integrated with Flask web pages.

### Current Limitation

The current map connects POIs using straight-line
visual guides instead of actual walking route geometry.

## TD-011 - Walking-Focused MVP

### Decision

Focus the current MVP on urban walking trips
in Taipei and New Taipei City.

### Rationale

- Reduces development complexity.
- Establishes a clear product scope.
- Prioritizes route optimization quality.
- Supports short urban sightseeing trips.

### Deferred Features

- Public transportation integration.
- Multi-day itinerary planning.
- Custom daily travel time limits.
- Complex transportation mode selection.

## TD-012 - Modular Architecture

### Decision

Separate the project into backend, frontend,
data, scripts, tests, and documentation.

### Rationale

- Improves code readability.
- Separates system responsibilities.
- Simplifies maintenance and debugging.
- Supports independent module testing.
- Reduces the risk of unrelated changes.

## TD-013 - Signed Map Access Tokens

### Decision

Use signed, time-limited tokens for itinerary
map access.

### Rationale

- Supports controlled access to trip map data.
- Allows LINE users to open itinerary map links.
- Reduces unauthorized modification of link parameters.

### Current Configuration

- Token library: itsdangerous
- Token validity: 24 hours
- Secret key: Environment variable

### Limitation

Signed tokens do not encrypt their contents.
A valid link may be shared with another person.

## TD-014 - Environment Variables

### Decision

Store sensitive configuration in a local .env file.

### Rationale

- Separates configuration from source code.
- Prevents accidental exposure of credentials in Git.
- Supports local development configuration.

### Examples

- DATABASE_URL
- LINE_CHANNEL_ACCESS_TOKEN
- LINE_CHANNEL_SECRET
- MAP_LINK_SECRET_KEY
- WAYGO_PUBLIC_BASE_URL

The .env file must not be committed to Git.

## TD-015 - Test Structure

### Decision

Maintain separate test modules under tests/.

### Rationale

- Separates testing from production code.
- Supports database connectivity verification.
- Supports algorithm testing.
- Supports itinerary planning integration testing.
- Preserves development evidence.

### Current Limitation

Most existing tests are manually executed diagnostic
and integration scripts rather than a complete
automated regression test suite.

## TD-016 - Git and GitHub

### Decision

Use Git and GitHub for source code version control.

### Rationale

- Records development changes.
- Supports recovery of committed source code.
- Preserves project development history.
- Supports future maintenance.

### Limitation

GitHub source code backups do not automatically
include PostgreSQL database contents or local
environment configuration.

---

## TD-017 - Dual Route Modes

Support flexible start/end or a user-selected external fixed start with free end. The external start is not counted as a selected POI. Store its coordinates and name on the itinerary version, not as an itinerary item. Preserve current and previous versions.

## TD-018 - Matrix-Based Greedy and 2-opt

Use a shared directed time matrix. Try every start in flexible nearest-neighbor mode; use only the specified start in fixed mode. Recalculate the entire open-route cost for each 2-opt reversal because the matrix may be asymmetric. Improve the best greedy candidate; global optimality is not guaranteed.

## TD-019 - Hybrid Optimization

Use exact search for 2–9 selected POIs and greedy + 2-opt for 10–15 in the LINE workflow. Reject more than 15. Thresholds are provisional engineering choices supported by synthetic benchmarks and functional tests, not universal optimal thresholds.

## TD-020 - Routed Distance Matrix

Use Valhalla sources_to_targets for pedestrian distances and estimate walking time at 3.5 km/h. Do not substitute straight-line distances. Retain the individual route provider for other routing needs.

## TD-021 - Sequential Matrix Batching

Use a single request for up to 100 source-target pairs; otherwise split into blocks of at most 8 × 8 and merge directed cells using global offsets. Avoid parallel requests. A 16-location test completed in 5.186 seconds; mock tests verified four block calls and correct indices.

## TD-022 - Provider Request Limit

The tested endpoint returned HTTP 400, error 150, Exceeded max locations: 100.000000 for 16 × 16. A 10 × 10 request succeeded. Treat 100 pairs as the observed endpoint limit, not a universal Valhalla limit. Public-service usage policy remains unverified.

## TD-023 - Centralized POI Limit

Define MAX_POIS = 15 in route_optimizer_hybrid.py and import it through the planning service into the LINE webhook. Keep five-item display pagination independent. Update user-facing planning instructions accordingly.
