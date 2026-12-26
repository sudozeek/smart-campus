"""Unweighted and heuristic campus route search algorithms."""

import heapq
import time
from collections import deque

from graph_data import campus_graph, euclidean_distance, get_neighbors, node_coords


def _result(algorithm, path, cost, nodes_explored, started_at, steps):
    """Build the common result shape used by the GUI and callers."""
    return {
        "algorithm": algorithm,
        "path": path,
        "cost": cost,
        "hops": max(0, len(path) - 1),
        "nodes_explored": nodes_explored,
        "time_ms": (time.perf_counter() - started_at) * 1000,
        "steps": steps,
    }


def _path_cost(path, graph):
    return sum(graph[node][next_node] for node, next_node in zip(path, path[1:]))


def _reconstruct_path(came_from, start, goal):
    path = [goal]
    while path[-1] != start:
        path.append(came_from[path[-1]])
    path.reverse()
    return path


def _frontier_snapshot(frontier):
    return list(frontier)


def bfs(start, goal, graph=None, blocked=None):
    """Find a minimum-hop route using a FIFO queue."""
    started_at = time.perf_counter()
    graph = campus_graph if graph is None else graph
    steps = []
    if start not in graph or goal not in graph:
        return _result("BFS", [], 0, 0, started_at, steps)

    frontier = deque([start])
    visited = set()
    came_from = {}
    nodes_explored = 0

    while frontier:
        node = frontier.popleft()
        if node in visited:
            continue
        visited.add(node)
        nodes_explored += 1
        if node == goal:
            steps.append((_frontier_snapshot(frontier), sorted(visited)))
            path = _reconstruct_path(came_from, start, goal) if start != goal else [start]
            return _result("BFS", path, _path_cost(path, graph), nodes_explored, started_at, steps)
        for neighbor in get_neighbors(node, graph, blocked):
            if neighbor not in visited and neighbor not in came_from and neighbor not in frontier:
                came_from[neighbor] = node
                frontier.append(neighbor)
        # Snapshot after expansion so each animation frame shows the resulting search state.
        steps.append((_frontier_snapshot(frontier), sorted(visited)))

    return _result("BFS", [], 0, nodes_explored, started_at, steps)


def dfs(start, goal, graph=None, blocked=None):
    """Find a route with an iterative LIFO stack and sorted neighbor order."""
    started_at = time.perf_counter()
    graph = campus_graph if graph is None else graph
    steps = []
    if start not in graph or goal not in graph:
        return _result("DFS", [], 0, 0, started_at, steps)

    frontier = [start]
    visited = set()
    came_from = {}
    nodes_explored = 0

    while frontier:
        node = frontier.pop()
        if node in visited:
            continue
        visited.add(node)
        nodes_explored += 1
        if node == goal:
            steps.append((_frontier_snapshot(frontier), sorted(visited)))
            path = _reconstruct_path(came_from, start, goal) if start != goal else [start]
            return _result("DFS", path, _path_cost(path, graph), nodes_explored, started_at, steps)
        # Reverse push order makes the alphabetically first neighbor pop first.
        for neighbor in reversed(get_neighbors(node, graph, blocked)):
            if neighbor not in visited and neighbor not in came_from and neighbor not in frontier:
                came_from[neighbor] = node
                frontier.append(neighbor)
        steps.append((_frontier_snapshot(frontier), sorted(visited)))

    return _result("DFS", [], 0, nodes_explored, started_at, steps)


def a_star(start, goal, graph=None, coordinates=None, blocked=None):
    """Find a minimum-distance route using Euclidean A* priorities."""
    started_at = time.perf_counter()
    graph = campus_graph if graph is None else graph
    coordinates = node_coords if coordinates is None else coordinates
    steps = []
    if start not in graph or goal not in graph or start not in coordinates or goal not in coordinates:
        return _result("A*", [], 0, 0, started_at, steps)

    # The validated road weights are at least their straight-line lengths, so this
    # Euclidean heuristic never overestimates the remaining road distance.
    frontier = [(euclidean_distance(start, goal, coordinates), 0.0, start)]
    came_from = {}
    best_cost = {start: 0.0}
    visited = set()
    nodes_explored = 0

    while frontier:
        _, cost_so_far, node = heapq.heappop(frontier)
        if cost_so_far != best_cost.get(node) or node in visited:
            continue
        visited.add(node)
        nodes_explored += 1
        if node == goal:
            steps.append(([entry[2] for entry in sorted(frontier)], sorted(visited)))
            path = _reconstruct_path(came_from, start, goal) if start != goal else [start]
            return _result("A*", path, cost_so_far, nodes_explored, started_at, steps)

        for neighbor in get_neighbors(node, graph, blocked):
            new_cost = cost_so_far + graph[node][neighbor]
            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                came_from[neighbor] = node
                priority = new_cost + euclidean_distance(neighbor, goal, coordinates)
                heapq.heappush(frontier, (priority, new_cost, neighbor))
        # Record frontier/visited state after each expansion for the animation.
        steps.append(([entry[2] for entry in sorted(frontier)], sorted(visited)))

    return _result("A*", [], 0, nodes_explored, started_at, steps)


def compare_all(start, goal, graph=None, coordinates=None, blocked=None):
    """Run all three searches with the same graph and blocked-road set."""
    return [
        bfs(start, goal, graph, blocked),
        dfs(start, goal, graph, blocked),
        a_star(start, goal, graph, coordinates, blocked),
    ]
