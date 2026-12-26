# Smart Campus & Emergency Route Planner

**Status: Under construction**

An educational third-semester final project for PAF-IAST. The goal is to help students, staff, visitors, and campus responders explore walking routes between campus landmarks while demonstrating classical graph-search algorithms in a desktop application.

This is a student project and is **not a certified emergency-response system**. Do not rely on it as the sole source of directions during a real emergency.

## Current implementation

- A Python/Tkinter desktop application with a landmark selector, algorithm controls, route animation, road blocking, and a results table.
- Campus graph with 23 nodes (19 landmarks and 4 road junctions) and 30 symmetric walking edges.
- BFS finds a minimum-hop path; DFS performs iterative depth-first search; A* searches for a minimum-distance route.
- A* uses Euclidean distance from the local campus coordinates. The graph validator checks symmetry and that edge weights are not shorter than their straight-line heuristic distances.
- Routes report distance, hops, explored-node count, and runtime.
- The GUI supports a satellite-image layer and overlays campus nodes and walking edges using the current coordinate-bounds mapping.

## Work in progress and known limitations

- **The satellite image is not included.** The application looks for a locally supplied `campus_map.png` (960×540) beside `main.py`. Without it, the app reports that it is missing and remains usable on a plain canvas.
- The Google Maps link is a location reference, not an image asset. Google satellite imagery must not be scraped or redistributed. Any background image added to the project must be owned by the project team or used under a license that permits the intended use and attribution.
- Node coordinates and edge weights are local campus data and should be checked against reliable measurements and actual walkable paths before anyone relies on the routes.
- The current image overlay maps the graph's coordinate bounds onto the image dimensions. It assumes a north-up image covering those bounds; it has not yet been calibrated against an included image.
- This application is a prototype. Emergency-specific features and operational validation are future work.

## Roadmap for future contributors

1. **Establish an authorized map source.** Obtain a team-owned or properly licensed campus image, or choose an official interactive map provider and comply with its licensing, attribution, API-key, and billing requirements. Never commit private API keys.
2. **Georeference the campus.** Record verified latitude/longitude or local projected coordinates for all landmarks and junctions. Calibrate image pixels to coordinates using known reference points; do not rely on an unverified full-image stretch.
3. **Verify the walk network.** Confirm each edge against real paved paths and dike access, including entrances, accessibility, closures, and emergency restrictions. Keep every undirected edge symmetric.
4. **Improve the map interaction.** Add map-aligned pan and zoom, make node positions and edge hit-testing follow the same transform, and preserve route overlays when the image is resized or the view changes.
5. **Develop and test emergency workflows.** Define appropriate emergency destinations and route constraints with campus stakeholders. Validate routes with real users and document that the app is advisory until formally approved.
6. **Add focused tests.** Cover graph symmetry and heuristic validity, blocked-edge behavior, disconnected routes, start-equals-goal, and coordinate-to-pixel alignment.

### Map implementation decision

The current application uses Tkinter and the Python standard library only. A static local image works within that constraint. A genuinely interactive Google-Maps-like layer may require an approved map service and a browser-based rendering component; that would change the current dependency and licensing constraints. Confirm the provider and project requirements before choosing that approach.

## Run the application

Use Python 3.8 or newer with Tkinter installed:

```bash
python3 main.py
```

On Debian or Ubuntu, Tkinter may need to be installed separately:

```bash
sudo apt install python3-tk
```

No `pip` packages are required by the current application.

## Project structure

```text
.
├── algorithms.py  # BFS, DFS, A*, and comparison logic
├── graph_data.py  # Campus coordinates, undirected edges, and validation
├── gui.py         # Tkinter interface, map layer, and route visualization
├── main.py        # Application entry point
├── README.md      # Project overview and contributor handoff
└── .gitignore
```

## Contributor handoff

Before continuing, read this README and inspect the current graph and GUI. Preserve the standard-library-only design unless the project team explicitly approves a dependency change. Keep route-search logic independent of Tkinter. Do not invent paths or present approximate campus data as verified. The missing `campus_map.png` and the uncalibrated map transform are the most immediate map-layer blockers.
