# WAYGO Algorithm Evaluation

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