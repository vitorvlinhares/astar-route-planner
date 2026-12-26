# A* route planner

A* search written from scratch and run over Fortaleza's real road network
(36,865 nodes and 96,464 edges from OpenStreetMap), compared against Dijkstra.

![Shortest route from Iguatemi Mall to Benfica Mall](docs/route.png)

## Results

Both heuristics find the same distance as Dijkstra while expanding 5 to 20 times fewer nodes.

| Route | Search | Distance (km) | Expanded nodes | Median time (ms) |
|---|---|---:|---:|---:|
| RioMar Mall → UNIFOR | Dijkstra | 4.96 | 3,503 | 12.8 |
| | A* Euclidean | 4.96 | 640 | 2.0 |
| | A* Haversine | 4.96 | 636 | 2.8 |
| Iguatemi Mall → Benfica Mall | Dijkstra | 7.83 | 10,199 | 39.4 |
| | A* Euclidean | 7.83 | 1,147 | 5.7 |
| | A* Haversine | 7.83 | 1,145 | 6.2 |
| Beira Mar, west → east | Dijkstra | 4.27 | 2,281 | 6.9 |
| | A* Euclidean | 4.27 | 117 | 0.3 |
| | A* Haversine | 4.27 | 117 | 0.4 |

Times are the median of 7 runs on one machine and will vary on yours.

## How it works

- **Euclidean** measures a straight line on a graph projected to meters.
- **Haversine** measures the great-circle distance from latitude and longitude, using
  the same Earth radius OSMnx uses for edge lengths.
- **Dijkstra** is the same code with a heuristic of zero, so the comparison is fair.
- When two intersections are joined by parallel streets, the shortest one is used.

The two heuristics expand almost the same nodes: at city scale the Earth's curvature
barely matters, so the cheaper calculation wins.

## Run it

```bash
pip install -r requirements.txt
python route_planner.py
```

It prints the table and saves the maps to `docs/`. Map data is cached in `cache/`.

## Tests

```bash
python -m pytest
```

The tests compare path lengths with NetworkX on random graphs, and cover parallel
edges and unreachable destinations.

Map data © OpenStreetMap contributors, ODbL.
