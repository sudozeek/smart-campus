"""Campus landmarks, walking links, and graph utilities."""

import math


JUNCTION_NODES = {
    "Dam North Junction",
    "Dam South Junction",
    "Library Road Junction",
    "Courts South Junction",
}

node_coords = {
    "Parking": (-35.0, 68.0),
    "Main Gate": (0.0, 0.0),
    "Khyber Bank": (33.0, -44.0),
    "Dam North Junction": (90.0, 93.0),
    "Dam South Junction": (145.0, 10.0),
    "Library Road Junction": (255.0, 163.0),
    "Courts South Junction": (303.0, 64.0),
    "Admin Block": (58.0, 114.0),
    "Block A (Computing)": (125.0, 108.0),
    "Block B (Academic)": (183.0, 156.0),
    "Block C1 (Medical)": (237.0, 196.0),
    "Block C2 (SinoPak AI)": (290.0, 200.0),
    "STC": (280.0, 146.0),
    "Central Library": (317.0, 154.0),
    "Football Ground": (131.0, 60.0),
    "Cricket Ground": (190.0, 83.0),
    "Basketball Court": (263.0, 94.0),
    "Tennis Court": (277.0, 104.0),
    "Volleyball Court": (289.0, 88.0),
    "Open Gym": (303.0, 116.0),
    "Boys Hostel B": (170.0, -22.0),
    "Boys Hostel C": (207.0, 2.0),
    "Girls Hostel": (237.0, 28.0),
}

# Real campus road/dike walking edges only (meters).
edge_list = [
    ("Parking", "Main Gate", 90),
    ("Main Gate", "Khyber Bank", 65),
    ("Main Gate", "Admin Block", 140),
    ("Admin Block", "Dam North Junction", 50),
    ("Dam North Junction", "Block A (Computing)", 45),
    ("Block A (Computing)", "Block B (Academic)", 85),
    ("Block B (Academic)", "Library Road Junction", 85),
    ("Library Road Junction", "Block C1 (Medical)", 45),
    ("Block C1 (Medical)", "Block C2 (SinoPak AI)", 60),
    ("Block C2 (SinoPak AI)", "Central Library", 60),
    ("Library Road Junction", "STC", 35),
    ("STC", "Central Library", 45),
    ("STC", "Open Gym", 45),
    ("Central Library", "Open Gym", 45),
    ("Dam North Junction", "Football Ground", 60),
    ("Football Ground", "Dam South Junction", 60),
    ("Dam South Junction", "Boys Hostel B", 55),
    ("Dam South Junction", "Boys Hostel C", 75),
    ("Boys Hostel B", "Boys Hostel C", 55),
    ("Boys Hostel C", "Girls Hostel", 50),
    ("Girls Hostel", "Courts South Junction", 85),
    ("Courts South Junction", "Volleyball Court", 35),
    ("Courts South Junction", "Open Gym", 60),
    ("Volleyball Court", "Open Gym", 35),
    ("Volleyball Court", "Tennis Court", 25),
    ("Tennis Court", "Basketball Court", 25),
    ("Tennis Court", "Open Gym", 35),
    ("Basketball Court", "Courts South Junction", 55),
    ("Football Ground", "Cricket Ground", 70),
    ("Cricket Ground", "Block B (Academic)", 85),
]

campus_graph = {name: {} for name in node_coords}
for node_a, node_b, distance in edge_list:
    campus_graph[node_a][node_b] = distance
    campus_graph[node_b][node_a] = distance

blocked_edges = set()


def get_neighbors(node, graph=None, blocked=None):
    """Return unblocked adjacent nodes in deterministic alphabetical order."""
    graph = campus_graph if graph is None else graph
    blocked = blocked_edges if blocked is None else blocked
    return [
        neighbor
        for neighbor in sorted(graph.get(node, {}))
        if tuple(sorted((node, neighbor))) not in blocked
    ]


def euclidean_distance(node_a, node_b, coordinates=None):
    """Measure straight-line distance between two named landmarks."""
    coordinates = node_coords if coordinates is None else coordinates
    x_a, y_a = coordinates[node_a]
    x_b, y_b = coordinates[node_b]
    return math.hypot(x_b - x_a, y_b - y_a)


def is_edge_blocked(node_a, node_b, blocked=None):
    """Check a road using its canonical, direction-independent edge key."""
    blocked = blocked_edges if blocked is None else blocked
    return tuple(sorted((node_a, node_b))) in blocked


def validate_graph(graph=None, coordinates=None):
    """Return whether graph links are symmetric and dominate the heuristic."""
    graph = campus_graph if graph is None else graph
    coordinates = node_coords if coordinates is None else coordinates

    for node, neighbors in graph.items():
        if node not in coordinates:
            return False
        for neighbor, weight in neighbors.items():
            if neighbor not in graph or neighbor not in coordinates:
                return False
            if graph[neighbor].get(node) != weight:
                return False
            if weight < 0 or euclidean_distance(node, neighbor, coordinates) > weight:
                return False
    return True
