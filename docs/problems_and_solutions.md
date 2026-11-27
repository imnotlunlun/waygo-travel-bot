# WAYGO Problems and Solutions

> **Status note (2026-11-26):** Earlier sections describe the historical baseline. The latest Step 56B–56C update at the end of this file supersedes outdated implementation status; unverified items remain pending.

## Record Structure

Each development issue is documented using:

- Problem

- Cause

- Solution

- Verification

- Status

Status definitions:

- Resolved: Solution implemented and verified.

- Pending Verification: Solution implemented but not fully tested.

- Open: Further development or investigation is required.

---

## P-001 - Duplicate POI Records

### Problem

POIs collected from different geographic queries

may overlap and produce duplicate database records.

### Cause

Overlapping OpenStreetMap search areas may return

the same geographic objects.

### Solution

- Identify POIs using their OSM identifiers.

- Apply duplicate prevention during data processing.

- Use PostgreSQL ON CONFLICT DO NOTHING during import.

### Verification

Previous import operations successfully added new

POIs while skipping existing records.

### Status

Resolved for the current import workflow.

---

## P-002 - Incomplete POI Classification

### Problem

Bubble tea shops were not consistently classified

under the intended POI category.

### Cause

OpenStreetMap tags do not always directly match

WAYGO's internal category definitions.

### Solution

- Inspect available OSM tags.

- Improve category mapping rules.

- Update affected database records.

### Verification

14 POIs were classified under the bubble_tea category.

### Status

Resolved for the identified dataset.

---

## P-003 - Irrelevant POI Recommendations

### Problem

Some artwork records appeared in general

POI exploration results.

### Cause

The collected geographic data included objects

outside the intended recommendation scope.

### Solution

Exclude artwork records from the relevant

POI exploration queries.

### Verification

POI exploration functionality was tested

after the filtering changes.

### Status

Resolved for the current exploration workflow.

---

## P-004 - Ambiguous Location Search

### Problem

The original nearby attraction feature could

suggest that users must share their current location.

### Cause

The feature name and instructions did not clearly

distinguish current location from travel destination.

### Solution

- Rename the feature to Explore Attractions.

- Allow users to select their intended travel location.

- Use the selected location as the search center.

### Verification

Location-based POI exploration was tested

through the LINE Bot interface.

### Status

Resolved.

---

## P-005 - Conversation State Conflicts

### Problem

Switching LINE Rich Menu functions during an

unfinished operation could interfere with the

next user interaction.

### Cause

Previous conversation states remained active

when users switched between functions.

### Solution

Reset relevant conversation states when users

enter independent menu functions.

### Verification

Menu switching, trip creation, POI exploration,

and help functions were tested.

### Status

Resolved for the tested scenarios.

---

## P-006 - Incorrect Trip Association Risk

### Problem

Previously displayed POI cards could be used

after the active trip had changed.

### Cause

Relying only on the currently active trip could

associate a POI with an unintended trip.

### Solution

- Include trip identifiers in trip-specific actions.

- Validate trip ownership.

- Preserve the intended trip context.

### Verification

Previously displayed trip-specific POI cards

were tested after switching active trips.

### Status

Resolved for the tested POI addition workflow.

---

## P-007 - POI Pagination Context

### Problem

POI pagination needed to preserve the original

search and trip context.

### Cause

Additional result requests require the original

location, category, offset, and trip information.

### Solution

Include the required context in pagination actions

and validate the context on the backend.

### Verification

Additional POI results and trip-specific

POI addition were tested successfully.

### Status

Resolved for the tested scenarios.

---

## P-008 - Fixed Starting Point Constraint

- **Problem:** Fixing the first selected POI can prevent the minimum-time open route.
- **Cause:** Exhaustive search previously permuted only the remaining locations.
- **Solution:** Add `fixed_start` to the optimizer and support flexible start/end in the service and LINE workflow.
- **Verification (2026-11-26):** Synthetic matrix: fixed A → B → C, 40 minutes; flexible B → A → C, 20 minutes. LINE flexible-mode integration reported successful by the user. The 50% reduction applies only to the synthetic example.
- **Status:** Resolved for flexible mode; external start integration remains open (P-023).

---

## P-009 - Pedestrian Accessibility

### Problem

A landmark's geographic coordinates do not

necessarily represent an accessible pedestrian

entrance.

### Example

Danjiang Bridge was added to the POI database.

However, pedestrian accessibility at the selected

coordinates has not been fully verified.

### Planned Solution

- Inspect relevant geographic data.

- Verify pedestrian routing availability.

- Identify a suitable accessible location.

- Avoid presenting unverified accessibility as fact.

### Status

Open.

---

## P-010 - Straight-Line Map Visualization

### Problem

The current Leaflet map displays straight lines

between itinerary locations.

### Cause

The frontend connects POI coordinates directly

using a Leaflet polyline.

Actual walking route geometry is not currently

used for map rendering.

### Planned Solution

- Retrieve actual walking route geometry.

- Process the returned route coordinates.

- Display road-network-based walking paths.

- Validate the map against routing results.

### Status

Open.

---

## P-011 - Project Structure Complexity

### Problem

Python modules, data files, test scripts,

and frontend resources were insufficiently

separated in the earlier project structure.

### Cause

New files were added incrementally during

feature development.

### Solution

Organize the project into:

- backend/

- frontend/

- data/

- scripts/

- tests/

- docs/

Introduce run.py as the application entry point.

### Verification

Module imports and frontend resource loading

were tested during the migration.

### Status

Pending final integration verification.

---

## P-012 - Incorrect File Paths After Migration

### Problem

Moving Python modules changed their relative

file locations.

### Cause

Existing paths were calculated relative to

the original module locations.

### Solution

Update paths using pathlib and the appropriate

parent directory references.

### Verification

The POI loader successfully located its GeoJSON

file and loaded 37 POIs.

The database connection test also passed after

updating the environment file path.

### Status

Resolved for the verified modules.

---

## P-013 - Frontend Resource Loading

### Problem

Frontend CSS loading initially returned

an empty response.

The HTML also contained an incorrect

stylesheet link structure.

### Cause

An invalid HTML stylesheet structure was

identified.

The exact cause of the initial empty CSS

response was not confirmed.

### Solution

- Separate HTML, CSS, and JavaScript.

- Configure Flask template and static directories.

- Correct the stylesheet link.

- Reference external JavaScript correctly.

### Verification

Map HTML: HTTP 200

Map CSS: HTTP 200

Map JavaScript: HTTP 200

Frontend integration test passed.

### Status

Resolved.

---

## P-014 - Missing Repository Import

### Problem

Itinerary planning failed with a NameError

after backend modularization.

### Error

NameError: name 'get_trip_pois' is not defined

### Cause

The itinerary planning service did not import

the required repository function.

### Solution

Add the missing import:

from backend.repositories.trip_poi_repository import get_trip_pois

### Verification

The repository dependency import test passed.

### Status

Resolved.

---

## P-015 - Missing Environment Configuration

### Problem

Map link generation failed after modularization.

### Error

KeyError: 'MAP_LINK_SECRET_KEY'

### Cause

The required environment variable was missing.

WAYGO_PUBLIC_BASE_URL was also found to be missing.

The reason these configuration entries became

missing was not confirmed.

### Solution

- Restore MAP_LINK_SECRET_KEY.

- Restore WAYGO_PUBLIC_BASE_URL.

- Restart the Flask application.

### Verification

The LINE itinerary map became accessible again.

### Status

Resolved.

---

## P-016 - Outdated Test Imports

### Problem

Some test scripts referenced modules using

their previous root-level import paths.

### Cause

The backend modules had been moved into

the new package structure.

### Solution

Update imports to use the backend package paths.

### Verification

All five retained test modules loaded successfully.

### Status

Resolved.

---

## P-017 - Unintended Test Execution

### Problem

Some test scripts executed database queries,

requested user input, or called external APIs

when imported.

### Cause

Executable test logic was placed directly

at the module level.

### Solution

- Move executable logic into main().

- Add independent execution entry points.

### Verification

All five retained test modules were imported

without triggering their main test workflows.

### Status

Resolved.

---

## P-018 - Redundant Test Scripts

### Problem

Multiple test scripts contained overlapping

route optimization functionality.

### Solution

- Review seven existing test scripts.

- Retain five core test scripts.

- Integrate walking distance testing.

- Remove redundant or outdated scripts.

### Verification

The consolidated greedy route test returned:

- Total walking time: 31.9 minutes

- Total walking distance: 2.38 km

Git status confirmed the removal of two

old test scripts.

### Status

Resolved.

---

## P-019 - Inconsistent Algorithm Comparison

### Problem

An earlier exact route test compared its result

against a hard-coded value of 118.4 minutes.

### Cause

The historical comparison value was not

recalculated under controlled test conditions.

### Solution

Remove the hard-coded comparison value.

Future experiments must use:

- Identical POIs.

- Identical walking time matrices.

- Identical starting and ending constraints.

- Consistent evaluation metrics.

### Status

Pending controlled algorithm evaluation.

---

## P-020 - Repeated Routing API Requests

### Problem

The consolidated greedy route test requests

additional routing information to calculate

walking distances.

### Cause

The existing optimizer does not return all

route segment information required by the test.

### Planned Solution

Reuse routing results containing both walking

time and distance where appropriate.

### Status

Open.

---

## P-021 - Git Removal Protection

### Problem

Git rejected the removal of a redundant

test script.

### Error

The following file has local modifications.

### Cause

The file contained uncommitted changes.

### Solution

Review the local changes before removing

the redundant file.

### Verification

Git status subsequently confirmed that both

obsolete test scripts were marked for deletion.

### Status

Resolved.

---

## Step 56B Updates — 2026-11-26

### P-006 Follow-up - Route Planning Card Context

- **Solution:** Extend trip-specific postback handling to `plan_route`, with `trip_id` and ownership validation through `get_user_trip`.
- **Verification:** Normal LINE flexible-mode planning reported successful; stale-card and unauthorized-access tests remain pending.
- **Status:** Pending Verification for route planning; original POI addition status unchanged.

## P-022 - Missing POIs in Planning Service

- **Problem:** Mock service test raised `AssertionError`.
- **Cause:** `locations.append()` was outside the POI loop.
- **Solution:** Correct indentation in `itinerary_planning_service.py`.
- **Verification:** Flexible start (20 min), external start (30 min), existing POI start (20 min) mock tests all passed.
- **Status:** Resolved for tested scenarios.

## P-023 - External Starting Location and Persistence

- **Problem:** A user-selected starting location may not have a POI ID; the existing save logic and inner JOIN cannot represent it correctly.
- **Cause:** All itinerary nodes were modeled as POIs.
- **Solution:** Use coordinates for routing; store optional `start_latitude`, `start_longitude`, `start_name` on each itinerary version. Keep external starts out of shared `pois` and `itinerary_items`. Add a migration and coordinate range/pair constraint; separate the external start (`id=None`) when saving, reconstruct it when reading, and display a distinct map marker.
- **Verification:** External-start service mock passed. Original schema inspected. Migration and save changes instructed; execution and persistence not yet verified. LINE location handling, map rendering, version consistency and access control remain pending.
- **Status:** Open. This is an identified compatibility risk, not an observed database write failure.

## P-024 - Exhaustive Search Scalability

- **Problem:** Factorial growth limits the number of selected POIs (currently 5).
- **Cause:** Flexible mode and fixed external start both evaluate n! orders for n selected POIs.
- **Planned Solution:** Benchmark exact search against Nearest Neighbor and 2-opt using identical matrices and constraints before choosing a hybrid threshold.
- **Status:** Open; no higher limit or performance improvement verified.

---

## Step 56B–56C Follow-up — 2026-11-26

- P-008/P-023: Dual modes and external start verified by user-reported LINE tests. Database trip 10 versions 4/5 showed previous flexible and current external-start records; all three selected POIs remained in itinerary items. Full authorization and database constraint tests remain pending.
- P-019: Controlled synthetic same-matrix comparison completed; real-world comparative evaluation remains pending.
- P-024: Hybrid optimizer and 15-POI limit implemented and tested; scalability beyond this limit is not established.

## P-025 - Pending Trip Context

- Problem: Location messages need the intended trip, not merely the active trip.
- Solution: Store pending_trip_id for awaiting_route_start and validate ownership.
- Verification: Normal fixed-start LINE workflow passed; stale-card/race tests pending.
- Status: Resolved for tested workflow.

## P-026 - Location Handler Misrouting

- Problem: Sharing a route start opened POI exploration.
- Cause: Missing awaiting_route_start branch in location handler.
- Solution: Add dedicated branch before exploration.
- Verification: 15-POI fixed-start LINE test passed without switching to exploration.
- Status: Resolved.

## P-027 - External Start Marker

- Problem: External start requires a distinct marker and must not count as a POI.
- Solution: Render stop_order 0 as S; number selected POIs separately.
- Verification: User confirmed 15 POIs and S marker on map.
- Status: Resolved for tested workflow.

## P-028 - Sequential Pairwise Matrix Requests

- Cause: One route request per directed off-diagonal pair.
- Solution: Use distance matrix API and bounded blocks.
- Verification: 16 × 16 live matrix passed; mock verified four blocks versus 240 theoretical pairwise calls.
- Status: Resolved in matrix builder; P-020 segment retrieval remains open.

## P-029 - Ineffective Matrix Cache

- Cause: Each index pair was visited only once within the old builder.
- Solution: Remove redundant local cache when replacing pairwise requests.
- Verification: New matrix integration passed.
- Status: Resolved in matrix builder.

## P-030 - Incorrect File Replacement

- Problem: ImportError for get_walking_route.
- Cause: Matrix builder code accidentally replaced providers/route_service.py.
- Solution: Restore route provider and update services/route_matrix.py instead.
- Verification: Route provider import and 3 × 3 walking-time matrix passed.
- Status: Resolved.

## P-031 - Matrix API Request Limit

- Problem: 16 × 16 request returned HTTP 400/error 150; limit reported as 100.
- Solution: Sequential 8 × 8 blocks, global index mapping and completeness validation.
- Verification: 256 cells returned in 5.186 seconds; mock mapping tests passed for 6, 10, 11, 15 and 16 locations.
- Status: Resolved for tested inputs; public API policy and cross-block distance consistency remain pending.
