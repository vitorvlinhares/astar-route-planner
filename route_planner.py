"""A* route planning over Fortaleza's real road network (OpenStreetMap)."""

import heapq
import math
import statistics
import time
from pathlib import Path

CITY = "Fortaleza, Brazil"
EARTH_RADIUS_M = 6_371_009  # same radius OSMnx uses to compute edge lengths
TIMING_RUNS = 7

# (latitude, longitude), taken from OpenStreetMap
PLACES = {
    "RioMar Mall": (-3.7416193, -38.4732918),
    "UNIFOR": (-3.7687254, -38.4776938),
    "Iguatemi Mall": (-3.7553560, -38.4889164),
    "Benfica Mall": (-3.7390701, -38.5401686),
    "Beira Mar (west end)": (-3.7200865, -38.5122823),
    "Beira Mar (east end)": (-3.7218750, -38.4789852),
}

ROUTES = [
    ("RioMar Mall", "UNIFOR"),
    ("Iguatemi Mall", "Benfica Mall"),
    ("Beira Mar (west end)", "Beira Mar (east end)"),
]


def zero(graph, node, goal):
    """No heuristic: A* degrades to Dijkstra. Used as the baseline."""
    return 0.0


def euclidean(graph, node, goal):
    """Straight-line distance. Needs a projected graph (coordinates in meters)."""
    a, b = graph.nodes[node], graph.nodes[goal]
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"])


def haversine(graph, node, goal):
    """Great-circle distance. Needs an unprojected graph (coordinates in degrees)."""
    a, b = graph.nodes[node], graph.nodes[goal]
    lat1, lat2 = math.radians(a["y"]), math.radians(b["y"])
    dlat = lat2 - lat1
    dlon = math.radians(b["x"] - a["x"])
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(h))


def a_star(graph, start, goal, heuristic):
    """Return (path, length in meters, expanded nodes). Path is None if unreachable."""
    queue = [(heuristic(graph, start, goal), start)]
    cost = {start: 0.0}
    parent = {start: None}
    closed = set()

    while queue:
        _, node = heapq.heappop(queue)
        if node in closed:
            continue  # stale entry: a cheaper one was already expanded
        closed.add(node)

        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = parent[node]
            return path[::-1], cost[goal], len(closed)

        for neighbor, edges in graph[node].items():
            if neighbor in closed:
                continue
            # Two nodes can be joined by parallel streets: take the shortest.
            new_cost = cost[node] + min(edge["length"] for edge in edges.values())
            if new_cost < cost.get(neighbor, math.inf):
                cost[neighbor] = new_cost
                parent[neighbor] = node
                heapq.heappush(queue, (new_cost + heuristic(graph, neighbor, goal), neighbor))

    return None, math.inf, len(closed)


def median_ms(graph, start, goal, heuristic):
    samples = []
    for _ in range(TIMING_RUNS):
        begin = time.perf_counter()
        a_star(graph, start, goal, heuristic)
        samples.append((time.perf_counter() - begin) * 1000)
    return statistics.median(samples)


def main():
    import matplotlib

    matplotlib.use("Agg")
    import osmnx as ox

    graph = ox.graph_from_place(CITY, network_type="drive")
    projected = ox.project_graph(graph)
    print(f"{CITY}: {len(graph):,} nodes, {graph.number_of_edges():,} edges\n")

    searches = [
        ("Dijkstra", graph, zero),
        ("A* Euclidean", projected, euclidean),
        ("A* Haversine", graph, haversine),
    ]
    out = Path("docs")
    out.mkdir(exist_ok=True)

    print("| Route | Search | Distance (km) | Expanded nodes | Median time (ms) |")
    print("|---|---|---:|---:|---:|")
    for index, (origin, destination) in enumerate(ROUTES, start=1):
        start, goal = (
            ox.distance.nearest_nodes(graph, X=PLACES[p][1], Y=PLACES[p][0])
            for p in (origin, destination)
        )
        for name, g, heuristic in searches:
            path, meters, expanded = a_star(g, start, goal, heuristic)
            if path is None:
                print(f"| {origin} → {destination} | {name} | no route | {expanded:,} | - |")
                continue
            elapsed = median_ms(g, start, goal, heuristic)
            print(
                f"| {origin} → {destination} | {name} | {meters / 1000:.2f} "
                f"| {expanded:,} | {elapsed:.1f} |"
            )
        if path is not None:
            ox.plot_graph_route(
                graph, path, route_linewidth=5, node_size=0, edge_linewidth=0.4,
                show=False, close=True, save=True, filepath=out / f"route-{index}.png", dpi=130,
            )


if __name__ == "__main__":
    main()
