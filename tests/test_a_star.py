import math
import random
import sys
from pathlib import Path

import networkx as nx
import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))
from route_planner import a_star, euclidean, haversine, zero


def random_graph(seed):
    """Random planar points; edges are never shorter than the straight line."""
    rng = random.Random(seed)
    graph = nx.MultiDiGraph()
    for node in range(60):
        graph.add_node(node, x=rng.uniform(0, 1000), y=rng.uniform(0, 1000))
    for _ in range(260):
        u, v = rng.sample(range(60), 2)
        graph.add_edge(u, v, length=euclidean(graph, u, v) * rng.uniform(1, 2))
    return graph


@pytest.mark.parametrize("heuristic", [zero, euclidean])
@pytest.mark.parametrize("seed", range(20))
def test_matches_networkx_shortest_path(seed, heuristic):
    graph = random_graph(seed)
    path, length, _ = a_star(graph, 0, 1, heuristic)
    if not nx.has_path(graph, 0, 1):
        assert path is None
        return
    assert path[0] == 0 and path[-1] == 1
    assert length == pytest.approx(nx.shortest_path_length(graph, 0, 1, weight="length"))


def test_uses_shortest_parallel_edge():
    graph = nx.MultiDiGraph()
    graph.add_node(0, x=0, y=0)
    graph.add_node(1, x=1, y=0)
    graph.add_edge(0, 1, length=50)
    graph.add_edge(0, 1, length=10)
    assert a_star(graph, 0, 1, zero)[:2] == ([0, 1], 10)


def test_unreachable_goal():
    graph = nx.MultiDiGraph()
    graph.add_node(0, x=0, y=0)
    graph.add_node(1, x=1, y=0)
    path, length, _ = a_star(graph, 0, 1, euclidean)
    assert path is None and length == math.inf


def test_haversine_one_degree_of_latitude():
    graph = nx.MultiDiGraph()
    graph.add_node(0, x=0, y=0)
    graph.add_node(1, x=0, y=1)
    assert haversine(graph, 0, 1) == pytest.approx(111_195, abs=1)
