# WAYGO Algorithm Evaluation

> **Status note (2026-11-26):** Earlier sections describe the historical baseline. The latest Step 56B–56C update at the end of this file supersedes outdated implementation status; unverified items remain pending.

## 1. Research Objective

The objective of WAYGO's route optimization is
to minimize the total walking time required to
visit a set of user-selected points of interest.

The system separates two computational tasks:

- Valhalla calculates walking route information.
- WAYGO determines the visiting order of POIs.

The optimization objective is walking time,
rather than straight-line geographic distance.

## 2. Algorithm Implementation

| Algorithm | Implementation File |
|---|---|
| Nearest Neighbor | backend/algorithms/route_optimizer.py |
| Exhaustive Search | backend/algorithms/route_optimizer_exact.py |
| Walking Time Matrix | backend/services/route_matrix.py |
| Routing Provider | backend/providers/route_service.py |
| Itinerary Planning | backend/services/itinerary_planning_service.py |

## 3. Mathematical Model

Let:

- n represent the number of locations.
- V represent the set of locations.
- T represent the walking time matrix.
- T[i][j] represent the walking time from location i to j.
- P represent a possible visiting order.

The objective is to minimize:

C(P) = sum of T[P[k]][P[k+1]]

for k = 0, 1, ..., n-2.

Each selected POI should be visited once.

The current implementation uses a fixed starting
location and an open ending location.

The planned implementation will allow both
the starting and ending locations to be flexible.

The problem is related to an open-path version
of the Traveling Salesman Problem (TSP).

## 4. Walking Time Matrix

The walking time matrix represents the travel
time between pairs of locations.

Example:

| From / To | A | B | C |
|---|---:|---:|---:|
| A | 0 | 10 | 5 |
| B | 10 | 0 | 8 |
| C | 5 | 8 | 0 |

Unit: minutes.

This matrix is an illustrative example,
not an actual Valhalla response.

Actual walking time matrices may be asymmetric
because travel conditions can differ by direction.

Matrix construction and algorithm execution
should be evaluated separately.

## 5. Nearest-Neighbor Algorithm

### Description

The nearest-neighbor algorithm selects the
unvisited location with the lowest walking
time from the current location.

### Procedure

1. Select the starting location.
2. Identify all unvisited POIs.
3. Obtain walking times to candidate POIs.
4. Select the candidate with minimum walking time.
5. Move to the selected POI.
6. Repeat until all POIs have been visited.

### Time Complexity

O(n^2)

The current implementation requests walking
route information while selecting candidates.

External API latency is not represented by
the algorithm's computational complexity alone.

### Advantages

- Simple implementation.
- Relatively low computational complexity.
- Suitable as a baseline algorithm.

### Limitations

- Makes locally optimal decisions.
- Depends on the starting location.
- Does not guarantee a globally optimal route.

## 6. Exhaustive Search

### Description

Exhaustive search evaluates every permitted
visiting order and selects the order with
the lowest total walking time.

### Procedure

1. Obtain the selected locations.
2. Build the walking time matrix.
3. Generate possible visiting orders.
4. Calculate the total walking time of each order.
5. Compare all valid route costs.
6. Return the minimum-cost visiting order.

### Fixed Starting Point

For n total locations, including the fixed
starting location:

Number of permutations = (n-1)!

Each route requires up to n-1 cost calculations.

Time complexity:

O(n * (n-1)!) = O(n!)

### Flexible Starting and Ending Points

For n selected locations:

Number of permutations = n!

Time complexity:

O(n * n!)

### Advantages

- Evaluates every permitted visiting order.
- Guarantees the minimum-cost visiting order
  for a valid and complete input matrix.
- Suitable for small-scale optimization.

### Limitations

- Factorial growth in computational cost.
- Not suitable for large numbers of POIs.
- Depends on the accuracy and completeness
  of the walking time matrix.

## 7. Permutation Growth

The following values use n as the total
number of locations being arranged.

| Locations | Fixed Start | Flexible Start |
|---:|---:|---:|
| 2 | 1 | 2 |
| 3 | 2 | 6 |
| 4 | 6 | 24 |
| 5 | 24 | 120 |
| 6 | 120 | 720 |
| 7 | 720 | 5040 |
| 8 | 5040 | 40320 |
| 9 | 40320 | 362880 |
| 10 | 362880 | 3628800 |

These values are theoretical permutation counts,
not measured execution times.

## 8. Current Implementation Constraints

The current itinerary planning service
supports a maximum of five selected POIs.

The existing exact optimizer fixes the first
location and evaluates the remaining locations.

The flexible starting point feature has not
yet been implemented.

The POI limit should be reviewed after
controlled performance testing.

## 9. Recorded Greedy Algorithm Test

Test date: 2026-11-26

Starting location:

Tamsui MRT Station

Selected POIs: 4

Observed route:

1. Tamsui MRT Station
2. Tamsui Old Street
3. Little White House
4. Fort San Domingo
5. Tamsui Customs Wharf

Total walking time:

31.9 minutes

Total walking distance:

2.38 km

Route segment distances:

| Segment | Distance (km) |
|---|---:|
| MRT Station to Old Street | 0.70 |
| Old Street to Little White House | 0.79 |
| Little White House to Fort San Domingo | 0.34 |
| Fort San Domingo to Customs Wharf | 0.55 |

Status: PASS

This test confirms that the greedy optimizer
can generate a visiting order and retrieve
walking route information.

It does not establish global route optimality.

## 10. Controlled Comparison Methodology

Future experiments should compare the
nearest-neighbor and exhaustive search
algorithms under identical conditions.

### Controlled Variables

- Identical POI sets.
- Identical geographic coordinates.
- Identical walking time matrices.
- Identical starting point constraints.
- Identical ending point constraints.
- Identical routing data.
- Identical execution environment.

The greedy algorithm should be adapted to
use the same precomputed matrix for a fair
comparison of algorithm execution time.

### Independent Variable

Route optimization algorithm.

### Dependent Variables

- Total walking time.
- Total walking distance.
- Algorithm execution time.
- Number of evaluated candidates or orders.
- External API request count.
- Difference from the exact solution.

## 11. Evaluation Metrics

### Walking Time Difference

Time Difference = Greedy Cost - Exact Cost

### Relative Optimality Gap

Optimality Gap (%) =
(Greedy Cost - Exact Cost) / Exact Cost * 100

This metric is applicable when Exact Cost
is greater than zero.

### Execution Time

Measure algorithm execution time separately
from external API request time.

Python time.perf_counter() may be used
for future performance measurements.

### Route Validity

Verify that:

- Every selected POI appears exactly once.
- No selected POI is silently omitted.
- Starting and ending constraints are satisfied.
- All required route segments are available.
- Reported costs match the selected route.

## 12. Planned Experiments

| Experiment | Description | Status |
|---|---|---|
| EXP-001 | Greedy functional test | Completed |
| EXP-002 | Exact optimizer regression test | Pending |
| EXP-003 | Flexible starting point test | Pending |
| EXP-004 | Same-matrix algorithm comparison | Pending |
| EXP-005 | Algorithm execution time comparison | Pending |
| EXP-006 | Increasing POI count evaluation | Pending |
| EXP-007 | Invalid or unavailable route handling | Pending |
| EXP-008 | Real-world walking route validation | Pending |

## 13. Potential Algorithm Improvements

The following approaches may be considered
after completing the current MVP:

- Multi-start nearest neighbor.
- 2-opt local search.
- Dynamic programming.
- Other heuristic optimization methods.

These approaches are research candidates
and are not currently implemented.

## 14. Current Research Limitations

- Fixed starting point in the existing optimizer.
- Limited POI count.
- Dependence on external routing data.
- Approximate coordinates in early test datasets.
- Repeated routing API requests in the greedy test.
- Incomplete pedestrian accessibility validation.
- No controlled algorithm comparison yet.
- No measured scalability benchmark yet.

## 15. Conclusion

WAYGO currently contains two route optimization
approaches: nearest neighbor and exhaustive search.

The greedy algorithm has passed a functional
walking route test.

Exhaustive search is used to evaluate possible
visiting orders for small-scale itineraries.

Further controlled experiments are required
before drawing conclusions about comparative
performance, scalability, and route quality.

---

## 16. Steps 56B–56C Evaluation Update — 2026-11-26

### Current implementation

Flexible start/end and optional external fixed start/free end are implemented. LINE supports 2–15 selected POIs. The external start is excluded from the POI count. Exact search is used through nine POIs; greedy + 2-opt is used for 10–15. The objective is the sum of directed routed-distance-based walking times at 3.5 km/h, excluding visits and rest.

| Component | File |
|---|---|
| Matrix greedy | backend/algorithms/route_optimizer_greedy.py |
| 2-opt | backend/algorithms/route_optimizer_two_opt.py |
| Combined heuristic | backend/algorithms/route_optimizer_heuristic.py |
| Hybrid selection | backend/algorithms/route_optimizer_hybrid.py |
| Matrix provider | backend/providers/matrix_service.py |

For n total nodes, matrix nearest neighbor is O(n²) with a fixed start and O(n³) when trying every start. 2-opt recalculates directed open-path costs and accepts strictly improving reversals; one full candidate sweep is O(n³), with a variable number of sweeps. For p selected POIs, exact search evaluates p! orders in either flexible or external-fixed-start mode.

### EXP-004/005 — Controlled synthetic comparison

One asymmetric random matrix per size (seed 42+n, off-diagonal integer costs 3–40), flexible mode, identical matrix per algorithm. Times are elapsed algorithm milliseconds, not CPU time or API latency.

| POIs | Exact cost | Greedy cost | Greedy + 2-opt cost | Exact ms | Greedy ms | Heuristic ms | Heuristic gap |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 19 | 19 | 19 | 0.070 | 0.029 | 0.041 | 0% |
| 6 | 49 | 49 | 49 | 0.358 | 0.035 | 0.053 | 0% |
| 7 | 53 | 53 | 53 | 2.528 | 0.038 | 0.061 | 0% |
| 8 | 58 | 60 | 60 | 22.952 | 0.070 | 0.106 | 3.45% |
| 9 | 68 | 91 | 91 | 233.758 | 0.080 | 0.133 | 33.82% |
| 10 | — | 65 | 65 | — | 0.096 | 0.164 | — |
| 12 | — | 91 | 91 | — | 0.132 | 0.241 | — |
| 15 | — | 104 | 93 | — | 0.221 | 0.598 | — |

At 15 POIs the heuristic improved greedy cost by 10.58%; exact cost was not measured. A separate asymmetric four-node test improved 25 to 11 (56%). Neither establishes typical real-world improvement. EXP-002/003 have synthetic dual-mode evidence; full regression remains pending. EXP-006 has initial scalability evidence. Original EXP-007/008 remain pending.

### EXP-009 — Matrix API scalability

| Locations | Matrix | Observed elapsed seconds | Result |
|---:|---|---:|---|
| 6 | 6 × 6 | 1.291 | PASS |
| 10 | 10 × 10 | 1.279 | PASS |
| 16 | 16 × 16 unbatched | — | FAIL (HTTP 400/error 150) |
| 16 | 16 × 16 batched | 5.186 | PASS |

Synthetic geographic coordinates, one measurement per case. Four sequential 8 × 8 blocks replace 240 theoretical off-diagonal pairwise requests at 16 locations (98.33% fewer requests by design, confirmed at block-call level with mocks). No measured old-versus-new latency comparison or production HTTP trace exists. Earlier EXP-006–008 labels used in chat for API cases are consolidated here under EXP-009 to preserve the original experiment registry.

### Remaining limitations

Heuristic global optimality is not guaranteed. Exact fallback for wholly infeasible matrices needs correction; the current provider rejects invalid cells. The fixed-start count assumes an external start. Real-world distance consistency, public API policy, repeated latency measurements and actual road geometry remain unverified. LINE acceptance passed for 10 flexible and 15 fixed-start POIs, but these tests do not measure optimality or full end-to-end latency.
