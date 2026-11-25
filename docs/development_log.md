# WAYGO Development Log

## 1. Project Overview

- Project Name: WAYGO
- Project Type: Independent Travel Planning System
- User Interface: LINE Bot
- Target Area: Taipei and New Taipei City
- Core Function: Walking itinerary optimization

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Database | PostgreSQL |
| Messaging Platform | LINE Messaging API |
| POI Data Source | OpenStreetMap |
| POI Data Collection | Overpass API |
| Routing Engine | Valhalla |
| Map Visualization | Leaflet |
| Version Control | Git and GitHub |
| Development Tunnel | ngrok |

## 3. Development Milestones

### Phase 1 - System Foundation

- Established the Python development environment.
- Configured PostgreSQL database connectivity.
- Integrated LINE Messaging API.
- Established the Flask webhook.
- Configured ngrok for local development.

### Phase 2 - POI Data Management

- Collected POI data from OpenStreetMap.
- Processed GeoJSON data using Python.
- Implemented POI category classification.
- Implemented duplicate POI prevention.
- Imported POI data into PostgreSQL.

Recorded database growth:

34 -> 75 -> 541 -> 542 POIs

### Phase 3 - Route Optimization

- Implemented the nearest-neighbor algorithm.
- Integrated Valhalla walking route requests.
- Implemented walking time matrix generation.
- Implemented exhaustive search optimization.
- Connected itinerary planning with PostgreSQL.

### Phase 4 - LINE Bot User Experience

- Implemented trip creation and selection.
- Implemented selected POI management.
- Implemented POI category exploration.
- Implemented paginated POI recommendations.
- Expanded recommended landmarks to 10 POIs.
- Improved conversation state management.

### Phase 5 - Map Visualization

- Integrated Leaflet with the Flask application.
- Implemented itinerary location markers.
- Implemented numbered POI markers.
- Implemented signed map access tokens.
- Connected LINE itinerary results to the map page.

Current limitation:

The map displays straight-line visual guides between
POIs rather than actual walking route geometry.

### Phase 6 - Project Scope Adjustment

The project scope was adjusted to focus on urban
walking trips in Taipei and New Taipei City.

Public transportation and multi-day itinerary
planning were removed from the current MVP scope.

The primary development priorities are:

- Walking route optimization.
- Flexible starting and ending points.
- Walking time and distance.
- Estimated POI visit duration.
- Total estimated trip duration.
- Map visualization quality.
- POI opening hours information.

### Phase 7 - Project Modularization

- Organized backend algorithms.
- Separated API and service modules.
- Organized database repositories.
- Separated external routing providers.
- Organized LINE Flex Message modules.
- Separated frontend HTML, CSS, and JavaScript.
- Organized GeoJSON files under data/raw.
- Organized data management scripts.
- Consolidated test scripts.
- Introduced run.py as the application entry point.

## 4. Development Record - 2026-11-26

### Test Structure Refactoring

- Reviewed seven existing test scripts.
- Retained five core test scripts.
- Removed two redundant or outdated test scripts.
- Updated module import paths.
- Added independent execution entry points.
- Integrated walking distance testing.

### Verified Results

- PostgreSQL connection: Passed.
- Five test module imports: Passed.
- Greedy route execution: Passed.
- Walking distance retrieval: Passed.

Greedy route test:

- Starting point: Tamsui MRT Station
- Selected POIs: 4
- Total walking time: 31.9 minutes
- Total walking distance: 2.38 km

### Pending Verification

- Full itinerary planning regression test.
- Exact route optimization regression test.
- Data management script verification.
- Complete LINE Bot integration test.
- Final Git commit and GitHub push.

## 5. Upcoming Development Tasks

- Complete project modularization.
- Remove the fixed starting point constraint.
- Implement flexible route optimization.
- Improve walking distance and time presentation.
- Implement estimated POI visit duration.
- Calculate total estimated trip duration.
- Improve Leaflet route visualization.
- Add POI opening hours information.
- Expand Taipei and New Taipei POI coverage.
- Conduct controlled algorithm comparison.
- Prepare the final Project Report and flowcharts.