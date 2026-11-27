# WAYGO Testing Results

> **Status note (2026-11-26):** Earlier sections describe the historical baseline. The latest Step 56B–56C update at the end of this file supersedes outdated implementation status; unverified items remain pending.

## 1. Testing Objectives

The testing process aims to verify:

- Database connectivity.
- POI data processing.
- Route optimization functionality.
- LINE Bot user interactions.
- Map visualization.
- Module integration.
- System stability after refactoring.

## 2. Testing Environment

| Component | Environment |
|---|---|
| Operating System | Windows |
| Development Tool | Visual Studio Code |
| Terminal | PowerShell |
| Programming Language | Python |
| Virtual Environment | .venv |
| Database | PostgreSQL |
| Backend Framework | Flask |
| Routing Engine | Valhalla |
| Map Library | Leaflet |
| Messaging Platform | LINE |
| Development Tunnel | ngrok |

## 3. Test Status Definitions

- PASS: Test executed successfully.
- FAIL: Test executed but did not meet expectations.
- RECOVERED: A previously failed function was restored.
- PENDING: Test has not been fully verified.

---

## 4. Database Testing

### TEST-DB-001 - PostgreSQL Connectivity

Objective:

Verify that the application can connect to PostgreSQL.

Test command:

python -m tests.test_database

Observed result:

- PostgreSQL connection successful.
- Existing database tables were accessible.

Status: PASS

### TEST-DB-002 - Database Configuration Path

Objective:

Verify that the database test can locate the root
.env file after moving into the tests directory.

Observed result:

Database connectivity remained functional after
updating the environment file path.

Status: PASS

### TEST-DB-003 - Repository Integration

Objective:

Verify all database repository modules after
backend modularization.

Status: PENDING

---

## 5. POI Data Testing

### TEST-POI-001 - Database Growth

Previously recorded POI database counts:

| Import Stage | Total POIs |
|---|---:|
| Initial dataset | 34 |
| Additional Tamkang dataset | 75 |
| Expanded Tamsui dataset | 541 |
| Additional Danjiang Bridge POI | 542 |

These values represent previously recorded database
counts rather than a new database query.

Status: PASS for the recorded import operations.

### TEST-POI-002 - Duplicate Prevention

Objective:

Prevent duplicate OSM records during data import.

Recorded result:

| Dataset | Parsed POIs | Inserted | Skipped |
|---|---:|---:|---:|
| Tamkang | 64 | 41 | 23 |
| Expanded Tamsui | 478 | 466 | 12 |

Status: PASS

### TEST-POI-003 - Category Classification

Objective:

Verify the corrected bubble tea classification.

Observed result:

14 POIs were classified as bubble_tea.

Status: PASS

### TEST-POI-004 - GeoJSON Loader Migration

Objective:

Verify GeoJSON file accessibility after moving
data files into data/raw/.

Observed result:

- File exists: True
- Loaded POIs: 37

Status: PASS

Note:

The current loader count of 37 is different from
the initial database import count of 34.

The reason for this difference has not been
fully verified.

### TEST-POI-005 - All GeoJSON Files

Objective:

Verify that all four relocated GeoJSON files
can be processed successfully.

Status: PENDING

### TEST-POI-006 - Data Management Scripts

Objective:

Verify the relocated import and category
update scripts without modifying database records.

Status: PENDING

---

## 6. Algorithm Testing

### TEST-ALG-001 - Greedy Route Optimization

Test date: 2026-11-26

Algorithm:

Nearest-neighbor algorithm.

Routing provider:

Valhalla.

Test command:

python -m tests.test_route_optimizer

Starting point:

Tamsui MRT Station.

Selected POIs: 4

Observed visiting order:

1. Tamsui Old Street
2. Tamsui Customs Officer's Residence
3. Fort San Domingo
4. Tamsui Customs Wharf

Total walking time: 31.9 minutes

Status: PASS

### TEST-ALG-002 - Walking Distance Retrieval

The following distances were returned during
the greedy route test.

| Route Segment | Distance (km) |
|---|---:|
| Tamsui MRT Station to Tamsui Old Street | 0.70 |
| Tamsui Old Street to Little White House | 0.79 |
| Little White House to Fort San Domingo | 0.34 |
| Fort San Domingo to Tamsui Customs Wharf | 0.55 |
| Total | 2.38 |

Status: PASS

### TEST-ALG-003 - Distance Consistency

Expected result:

The sum of individual route segment distances
should match the reported total distance.

Calculation:

0.70 + 0.79 + 0.34 + 0.55 = 2.38 km

Observed total: 2.38 km

Status: PASS

### TEST-ALG-004 - Exhaustive Search Regression

Objective:

Verify exhaustive search execution after
backend modularization.

Status: PENDING

### TEST-ALG-005 - Flexible Starting Point

Objective:

Verify that all selected POIs can be considered
as possible starting locations.

Status: PENDING

### TEST-ALG-006 - Controlled Algorithm Comparison

Objective:

Compare nearest-neighbor and exhaustive search
using identical input data and routing constraints.

Evaluation metrics:

- Total walking time.
- Algorithm execution time.
- Number of evaluated visiting orders.
- Difference from the exact solution.

Status: PENDING

### Current Algorithm Test Limitations

- Fixed starting point.
- Approximate test POI coordinates.
- Additional routing requests for distance retrieval.
- No controlled comparison between algorithms yet.

The current greedy route result does not prove
global route optimality.

---

## 7. LINE Bot Testing

### TEST-LINE-001 - Trip Management

Verified scenarios:

- Create a trip.
- Select an existing trip.
- Display selected POIs.
- Display relevant trip action buttons.

Status: PASS before the latest refactoring.

### TEST-LINE-002 - POI Exploration

Verified scenarios:

- Select a travel location.
- Display POI categories.
- Display POI recommendations.
- Retrieve additional recommendation pages.
- Add a selected POI to a trip.

Status: PASS before the latest refactoring.

### TEST-LINE-003 - Recommended Landmarks

Objective:

Verify the expanded recommended landmark list.

Observed result:

10 recommended landmarks were displayed.

Status: PASS before the latest refactoring.

### TEST-LINE-004 - Conversation State Management

Verified scenarios:

- Switch menu functions during trip creation.
- Switch between trip management and exploration.
- Access help without retaining an unrelated state.

Status: PASS before the latest refactoring.

### TEST-LINE-005 - Trip Context Preservation

Objective:

Verify that previously displayed trip-specific
POI cards preserve the intended trip association.

Observed result:

POI addition to the intended trip was verified
after switching active trips.

Status: PASS for the tested scenarios.

### TEST-LINE-006 - Full Regression Test

Objective:

Repeat all major LINE Bot workflows after
the latest project modularization.

Status: PENDING

---

## 8. Frontend and Map Testing

### TEST-FE-001 - HTML Loading

Endpoint:

/map

Observed HTTP status: 200

Status: PASS

### TEST-FE-002 - CSS Loading

Endpoint:

/static/css/map.css

Observed HTTP status: 200

The stylesheet response contained content.

Status: PASS

### TEST-FE-003 - JavaScript Loading

Endpoint:

/static/js/map.js

Observed HTTP status: 200

The JavaScript response contained Leaflet
map initialization code.

Status: PASS

### TEST-FE-004 - Frontend Integration

Verified results:

- HTML loaded successfully.
- CSS loaded successfully.
- JavaScript loaded successfully.
- HTML referenced the external resources.

Status: PASS

### TEST-FE-005 - Actual Walking Route Geometry

Objective:

Verify that the map displays actual pedestrian
routes instead of straight-line visual guides.

Status: PENDING

---

## 9. Backend Integration Testing

### TEST-API-001 - Application Import

Objective:

Verify that run.py can import the Flask application.

Status: PASS

### TEST-API-002 - Itinerary Planning Dependency

Initial result:

FAIL

Observed error:

NameError: name 'get_trip_pois' is not defined

Solution:

Restore the missing repository import.

Verification:

The repository dependency import test passed.

Status: RECOVERED

### TEST-API-003 - Map Link Configuration

Initial result:

FAIL

Observed error:

KeyError: 'MAP_LINK_SECRET_KEY'

Solution:

Restore the required environment configuration
and restart Flask.

Observed result:

The itinerary map became accessible again.

Status: RECOVERED

### TEST-API-004 - Full Itinerary Planning

Objective:

Verify the complete itinerary planning service
after all module migrations.

Status: PENDING

---

## 10. Test Structure Verification

### TEST-STRUCT-001 - Test Module Imports

Objective:

Verify that all five retained test modules
can be imported successfully.

Observed result:

All five test modules loaded normally.

Status: PASS

### TEST-STRUCT-002 - Independent Execution

Objective:

Prevent test workflows from running
automatically during module imports.

Observed result:

The retained test modules were imported
without executing their main test workflows.

Status: PASS

### TEST-STRUCT-003 - Redundant Test Removal

Objective:

Remove redundant or outdated test scripts.

Observed Git result:

D test_database_route.py
D test_osm.py

Status: PASS

---

## 11. Remaining Acceptance Tests

- Verify all relocated GeoJSON files.
- Verify data management script imports.
- Verify all database repositories.
- Verify exhaustive search execution.
- Verify the full itinerary planning service.
- Repeat all major LINE Bot workflows.
- Verify map markers and itinerary rendering.
- Verify the final project structure.
- Commit and push the completed refactoring.

## 12. Evidence Management

Future testing records should include:

- Test date.
- Test objective.
- Input data.
- Expected result.
- Actual result.
- Terminal output or screenshot.
- Test status.
- Related issue identifier.

Only executed and verified tests should
be reported as successful.

---

## 13. Steps 56B–56C Test Evidence — 2026-11-26

| ID | Test / evidence | Result |
|---|---|---|
| TEST-DB-004–008 | Trip 10 versions 4/5: flexible/external start persistence, current/previous retention, same three POIs, external start excluded from items | PASS (SQL output) |
| TEST-DB-009 | Independent itinerary reconstruction command | PENDING |
| TEST-ALG-007 | Dual-mode exact synthetic test: fixed 40 min, flexible 20 min | PASS |
| TEST-ALG-008 | Matrix greedy fixed/flexible, cost 19 | PASS |
| TEST-ALG-009 | Asymmetric 2-opt: 25 to 11 min | PASS |
| TEST-ALG-010–012 | Hybrid thresholds, both modes, 5/9/10/15 accepted and 16 rejected | PASS (10 cases) |
| TEST-API-005 | Batched 16 × 16 live matrix: 256 cells, 5.186 s | PASS |
| TEST-API-006 | Mock block counts and global indices, 6/10/11/15/16 locations | PASS |
| TEST-API-007 | Live 3 × 3 distance matrix and provider validation | PASS |
| TEST-API-008 | Restored route import and walking-time matrix | PASS |
| TEST-API-009 | Unbatched 16 × 16 request | FAIL: HTTP 400/error 150; subsequently mitigated |
| TEST-SVC-001 | Hybrid planning service, 9/10/15/16 POIs in both modes | PASS (8 cases, mock) |
| TEST-E2E-001–002 | 10-POI flexible LINE route and map | PASS (7/7 user-reported checks) |
| TEST-E2E-003–005 | 15-POI fixed-start LINE route, location handling, map with S | PASS (9/9 user-reported checks) |

The new TEST-API-007–009 identifiers avoid collisions with the original TEST-API-003–004 entries. Historical pending tests are not automatically marked passed.

### Reproducible test commands

- `python -m tests.test_greedy_route`
- `python -m tests.test_two_opt`
- `python -m tests.test_hybrid_route`
- `python -m tests.benchmark_route_optimizers`
- `python -m tests.test_matrix_batch`
- `python -m tests.test_hybrid_planning_service`

### Observed matrix results

Distance matrix (km): [[0, 1.686, 1.276], [1.696, 0, 0.951], [1.251, 0.951, 0]]. Walking-time matrix (min): [[0, 28.9, 21.9], [29.1, 0, 16.3], [21.4, 16.3, 0]].

Live synthetic-coordinate requests: 6 × 6 = 1.291 s; 10 × 10 = 1.279 s; unbatched 16 × 16 rejected; batched 16 × 16 = 5.186 s. Mock block counts: 1, 1, 4, 4, 4 respectively for 6, 10, 11, 15, 16 locations.

### Remaining verification

Full regression, authorization/race handling, unreachable-route behavior, real route geometry, actual production HTTP counts, public API policy, and distance consistency across routing methods remain pending. User-reported acceptance is not a production trace or independent database audit.
