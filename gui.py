"""Tkinter interface for the Smart Campus route planner."""

import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from algorithms import a_star, bfs, compare_all, dfs
from graph_data import JUNCTION_NODES, blocked_edges, campus_graph, node_coords


COLORS = {
    "window": "#FFFFFF",
    "canvas": "#FFFFFF",
    "border": "#D1D5DB",
    "text": "#1F2937",
    "secondary": "#4B5563",
    "edge": "#9CA3AF",
    "frontier": "#F59E0B",
    "visited": "#60A5FA",
    "path": "#1A73E8",
    "path_outline": "#174EA6",
    "blocked": "#D93025",
}

SHORT_LABELS = {
    "Admin Block": "Admin",
    "Block A (Computing)": "Block A",
    "Block B (Academic)": "Block B",
    "Block C1 (Medical)": "Block C1",
    "Block C2 (SinoPak AI)": "Block C2",
    "Football Ground": "Football",
    "Cricket Ground": "Cricket",
    "Basketball Court": "Basketball",
    "Tennis Court": "Tennis",
    "Volleyball Court": "Volleyball",
    "Central Library": "Library",
    "Boys Hostel B": "Hostel B",
    "Boys Hostel C": "Hostel C",
    "Girls Hostel": "Girls Hostel",
}

LABEL_OFFSETS = {
    "Admin Block": (-5, 19),
    "Block A (Computing)": (-15, -17),
    "Block B (Academic)": (-13, -19),
    "Block C1 (Medical)": (-18, -17),
    "Block C2 (SinoPak AI)": (4, -17),
    "STC": (-10, 20),
    "Central Library": (5, -18),
    "Basketball Court": (-18, 20),
    "Tennis Court": (0, -18),
    "Volleyball Court": (19, 11),
    "Open Gym": (15, -15),
    "Football Ground": (-6, 18),
    "Cricket Ground": (0, 18),
}


class RoutePlannerApp:
    """Owns the window, route state, rendering, and animation lifecycle."""

    def __init__(self, root):
        self.root = root
        self.root.title("Smart Campus & Emergency Route Planner")
        self.root.geometry("1220x680")
        self.root.minsize(1000, 600)
        self.root.configure(bg=COLORS["window"])

        self.font_family = self._font_family()
        self.style = ttk.Style(self.root)
        self.style.theme_use("clam")
        self._configure_styles()
        self.map_img = None
        self.map_image_error = ""
        try:
            self.map_img = tk.PhotoImage(file="campus_map.png")
        except tk.TclError as error:
            self.map_image_error = str(error)

        self.after_id = None
        self.run_id = 0
        self.animation_steps = []
        self.animation_index = 0
        self.active_result = None
        self.results = []
        self.frontier_nodes = set()
        self.visited_nodes = set()
        self.path_nodes = set()
        self.path_edges = set()
        self.positions = {}
        self.edge_items = {}
        self.node_items = {}
        self.selected_algorithm = tk.StringVar(value="A*")
        self.start_var = tk.StringVar(value="Main Gate")
        self.goal_var = tk.StringVar(value="Central Library")
        self.block_mode = tk.BooleanVar(value=False)
        self.show_satellite_var = tk.BooleanVar(value=True)
        self.speed_var = tk.IntVar(value=180)

        self._build_layout()
        self.canvas.bind("<Configure>", self._draw_graph)
        self._draw_graph()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    @staticmethod
    def _font_family():
        available_fonts = set(tkfont.families())
        for family in ("Noto Sans", "DejaVu Sans"):
            if family in available_fonts:
                return family
        return "TkDefaultFont"

    def _configure_styles(self):
        self.style.configure(".", font=(self.font_family, 9))
        self.style.configure("TFrame", background=COLORS["window"])
        self.style.configure("TLabel", background=COLORS["window"], foreground=COLORS["text"])
        self.style.configure("Heading.TLabel", font=(self.font_family, 15, "bold"))
        self.style.configure("Field.TLabel", foreground=COLORS["secondary"], font=(self.font_family, 9, "bold"))
        self.style.configure("TCheckbutton", background=COLORS["window"], foreground=COLORS["text"])
        self.style.configure("TRadiobutton", background=COLORS["window"], foreground=COLORS["text"])
        self.style.configure(
            "Run.TButton",
            background="#1A73E8",
            foreground="#FFFFFF",
            padding=(8, 7),
            borderwidth=0,
        )
        self.style.map(
            "Run.TButton",
            background=[("active", "#1765CC"), ("pressed", "#174EA6")],
            foreground=[("disabled", "#FFFFFF")],
        )
        self.style.configure(
            "Treeview",
            background="#FFFFFF",
            fieldbackground="#FFFFFF",
            foreground=COLORS["text"],
            rowheight=24,
            font=(self.font_family, 9),
        )
        self.style.configure(
            "Treeview.Heading",
            background="#F1F3F4",
            foreground=COLORS["text"],
            font=(self.font_family, 9, "bold"),
        )
        self.style.map("Treeview.Heading", background=[("active", "#E8EAED")])

    def _build_layout(self):
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

        sidebar = ttk.Frame(self.root, width=240, padding=14)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        ttk.Label(
            sidebar,
            text="Route Planner",
            style="Heading.TLabel",
        ).pack(anchor="w", pady=(0, 15))

        names = sorted(set(node_coords) - JUNCTION_NODES)
        self._field_label(sidebar, "Start")
        self.start_menu = ttk.Combobox(sidebar, textvariable=self.start_var, values=names, state="readonly")
        self.start_menu.pack(fill="x", pady=(0, 10))
        self._field_label(sidebar, "Destination")
        self.goal_menu = ttk.Combobox(sidebar, textvariable=self.goal_var, values=names, state="readonly")
        self.goal_menu.pack(fill="x", pady=(0, 12))

        self._field_label(sidebar, "Algorithm")
        for label in ("BFS", "DFS", "A*", "Compare All"):
            ttk.Radiobutton(
                sidebar,
                text=label,
                value=label,
                variable=self.selected_algorithm,
            ).pack(fill="x")

        self._field_label(sidebar, "Speed (delay ms)")
        ttk.Scale(
            sidebar,
            from_=20,
            to=700,
            orient="horizontal",
            variable=self.speed_var,
        ).pack(fill="x", pady=(0, 8))

        ttk.Checkbutton(
            sidebar,
            text="Block/Unblock Road",
            variable=self.block_mode,
        ).pack(fill="x", pady=(0, 9))

        ttk.Checkbutton(
            sidebar,
            text="Show Satellite Layer",
            variable=self.show_satellite_var,
            command=self._draw_graph,
        ).pack(fill="x", pady=(0, 9))
        if self.map_image_error:
            ttk.Label(
                sidebar,
                text="campus_map.png unavailable. Add the 960x540 image beside main.py.",
                foreground=COLORS["blocked"],
                wraplength=205,
            ).pack(anchor="w", pady=(0, 8))

        ttk.Button(sidebar, text="Run", command=self.run_search, style="Run.TButton").pack(
            fill="x", pady=(0, 7)
        )
        ttk.Button(sidebar, text="Reset Blocks", command=self.reset_blocks).pack(fill="x", pady=(0, 13))
        self._field_label(sidebar, "Legend")
        self._legend_item(sidebar, "Frontier", COLORS["frontier"])
        self._legend_item(sidebar, "Visited", COLORS["visited"])
        self._legend_item(sidebar, "Path", COLORS["path"])
        self._legend_item(sidebar, "Blocked", COLORS["blocked"])

        content = ttk.Frame(self.root)
        content.grid(row=0, column=1, sticky="nsew", padx=(0, 12), pady=12)
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)

        canvas_frame = tk.Frame(content, bg=COLORS["border"], padx=1, pady=1)
        canvas_frame.grid(row=0, column=0, sticky="nsew")
        self.canvas = tk.Canvas(
            canvas_frame,
            bg=COLORS["canvas"],
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.pack(fill="both", expand=True)

        console = ttk.Frame(content, height=140, padding=(0, 8, 0, 0))
        console.grid(row=1, column=0, sticky="ew")
        console.grid_propagate(False)
        console.grid_columnconfigure(0, weight=1)
        ttk.Label(
            console,
            textvariable=self._make_route_var(),
            anchor="w",
        ).grid(row=0, column=0, sticky="ew", pady=(0, 6))
        columns = ("algorithm", "distance", "hops", "explored", "time")
        self.table = ttk.Treeview(console, columns=columns, show="headings", height=4)
        headings = {
            "algorithm": ("Algorithm", 115),
            "distance": ("Distance (m)", 150),
            "hops": ("Hops", 90),
            "explored": ("Explored", 110),
            "time": ("Time (ms)", 110),
        }
        for column, (heading, width) in headings.items():
            self.table.heading(column, text=heading)
            self.table.column(column, width=width, anchor="center", stretch=True)
        self.table.tag_configure("active", foreground=COLORS["path"])
        self.table.grid(row=1, column=0, sticky="ew")

    def _make_route_var(self):
        self.route_var = tk.StringVar(value="Route: Choose locations and run a search.")
        return self.route_var

    @staticmethod
    def _field_label(parent, text):
        ttk.Label(
            parent,
            text=text,
            style="Field.TLabel",
        ).pack(fill="x", pady=(3, 4))

    def _legend_item(self, parent, label, color):
        row = ttk.Frame(parent)
        row.pack(fill="x", pady=1)
        swatch = tk.Canvas(row, width=12, height=12, bg=COLORS["window"], highlightthickness=0)
        swatch.create_rectangle(1, 1, 11, 11, fill=color, outline=color)
        swatch.pack(side="left", padx=(0, 7))
        ttk.Label(row, text=label).pack(side="left")

    def _cancel_animation(self):
        self.run_id += 1
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def _run_selected(self):
        start, goal = self.start_var.get(), self.goal_var.get()
        mode = self.selected_algorithm.get()
        if mode == "BFS":
            return [bfs(start, goal, blocked=blocked_edges)]
        if mode == "DFS":
            return [dfs(start, goal, blocked=blocked_edges)]
        if mode == "Compare All":
            return compare_all(start, goal, blocked=blocked_edges)
        return [a_star(start, goal, blocked=blocked_edges)]

    def run_search(self):
        self._cancel_animation()
        self.results = self._run_selected()
        self.active_result = self.results[-1] if self.selected_algorithm.get() == "Compare All" else self.results[0]
        self.frontier_nodes.clear()
        self.visited_nodes.clear()
        self.path_nodes.clear()
        self.path_edges.clear()
        self._update_console()

        self.animation_steps = self.active_result["steps"]
        self.animation_index = 0
        current_run = self.run_id
        if self.active_result["path"] and not self.animation_steps:
            self._finish_run(current_run)
            return
        self._animate_step(current_run)

    def _animate_step(self, current_run):
        if current_run != self.run_id:
            return
        if self.animation_index >= len(self.animation_steps):
            self._finish_run(current_run)
            return
        frontier, visited = self.animation_steps[self.animation_index]
        self.frontier_nodes = set(frontier)
        self.visited_nodes = set(visited)
        self.animation_index += 1
        self._draw_graph()
        self.after_id = self.root.after(self.speed_var.get(), self._animate_step, current_run)

    def _finish_run(self, current_run):
        if current_run != self.run_id:
            return
        self.after_id = None
        path = self.active_result["path"] if self.active_result else []
        self.path_nodes = set(path)
        self.path_edges = {
            tuple(sorted((node, next_node)))
            for node, next_node in zip(path, path[1:])
        }
        self.frontier_nodes.clear()
        if path:
            landmark_path = [node for node in path if node not in JUNCTION_NODES]
            self.route_var.set("Route: " + " -> ".join(landmark_path))
        else:
            self.route_var.set("Route: No route found")
        self._draw_graph()

    def _update_console(self):
        for item in self.table.get_children():
            self.table.delete(item)
        compare = self.selected_algorithm.get() == "Compare All"
        for result in self.results:
            active = result["algorithm"] == ("A*" if compare else self.active_result["algorithm"])
            self.table.insert(
                "",
                "end",
                values=(
                    result["algorithm"],
                    f'{result["cost"]:.1f}' if result["path"] else "—",
                    result["hops"],
                    result["nodes_explored"],
                    f'{result["time_ms"]:.3f}',
                ),
                tags=("active",) if active else (),
            )
        if self.active_result and not self.active_result["path"]:
            self.route_var.set("Route: No route found")
        elif self.active_result:
            self.route_var.set("Route: Searching...")

    def reset_blocks(self):
        self._cancel_animation()
        blocked_edges.clear()
        self.run_search()

    def _canvas_geometry(self):
        width = max(1, self.canvas.winfo_width())
        height = max(1, self.canvas.winfo_height())
        xs = [point[0] for point in node_coords.values()]
        ys = [point[1] for point in node_coords.values()]
        image_width = self.map_img.width() if self.map_img else 960
        image_height = self.map_img.height() if self.map_img else 540
        offset_x = (width - image_width) / 2
        offset_y = (height - image_height) / 2
        scale_x = image_width / (max(xs) - min(xs))
        scale_y = image_height / (max(ys) - min(ys))
        self.map_transform = (min(xs), max(ys), scale_x, scale_y, offset_x, offset_y)
        return {
            name: self._project_point(x, y)
            for name, (x, y) in node_coords.items()
        }

    def _project_point(self, x, y):
        min_x, max_y, scale_x, scale_y, offset_x, offset_y = self.map_transform
        return offset_x + (x - min_x) * scale_x, offset_y + (max_y - y) * scale_y

    def _draw_graph(self, _event=None):
        if not hasattr(self, "canvas"):
            return
        self.canvas.delete("all")
        self.positions = self._canvas_geometry()
        self.edge_items.clear()
        self.node_items.clear()
        canvas_width = max(1, self.canvas.winfo_width())
        canvas_height = max(1, self.canvas.winfo_height())
        if self.map_img and self.show_satellite_var.get():
            self.canvas.create_image(
                canvas_width / 2,
                canvas_height / 2,
                image=self.map_img,
                anchor="center",
                tags=("satellite",),
            )
        elif not self.map_img:
            self.canvas.create_text(
                canvas_width / 2,
                canvas_height / 2,
                text="Add campus_map.png beside main.py to show the satellite layer.",
                fill=COLORS["secondary"],
                font=(self.font_family, 11),
            )

        for node, neighbors in campus_graph.items():
            for neighbor, distance in neighbors.items():
                edge = tuple(sorted((node, neighbor)))
                if node >= neighbor:
                    continue
                x1, y1 = self.positions[node]
                x2, y2 = self.positions[neighbor]
                is_blocked = edge in blocked_edges
                line = self.canvas.create_line(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=COLORS["blocked"] if is_blocked else COLORS["edge"],
                    width=4 if is_blocked else 1.5,
                    dash=(6, 4) if is_blocked else (),
                    tags=("edge",),
                )
                self.edge_items[edge] = (line, x1, y1, x2, y2)

        route = self.active_result["path"] if self.path_edges and self.active_result else []
        route_coordinates = [
            coordinate
            for node in route
            for coordinate in self.positions[node]
        ]
        if len(route_coordinates) >= 4:
            self.canvas.create_line(
                *route_coordinates,
                fill=COLORS["path_outline"],
                width=7,
                smooth=True,
                capstyle=tk.ROUND,
                tags=("route_casing",),
            )
            self.canvas.create_line(
                *route_coordinates,
                fill=COLORS["path"],
                width=5,
                smooth=True,
                capstyle=tk.ROUND,
                tags=("edge",),
            )

        for node, neighbors in campus_graph.items():
            for neighbor, distance in neighbors.items():
                edge = tuple(sorted((node, neighbor)))
                if node >= neighbor:
                    continue
                x1, y1 = self.positions[node]
                x2, y2 = self.positions[neighbor]
                label_x, label_y = self._edge_label_position(x1, y1, x2, y2)
                self.canvas.create_text(
                    label_x,
                    label_y,
                    text=str(distance),
                    fill=COLORS["text"],
                    font=(self.font_family, 7),
                    tags=("edge_label",),
                )

        for node, (x, y) in self.positions.items():
            if node in JUNCTION_NODES:
                on_path = node in self.path_nodes
                radius = 3 if on_path else 2
                dot = self.canvas.create_oval(
                    x - radius,
                    y - radius,
                    x + radius,
                    y + radius,
                    fill=COLORS["path"] if on_path else "#9AA0A6",
                    outline="#FFFFFF",
                    width=1,
                    tags=("junction",),
                )
                self.node_items[node] = dot
                self.canvas.tag_bind(
                    dot,
                    "<Enter>",
                    lambda event, junction=node: self._show_junction_name(event, junction),
                )
                self.canvas.tag_bind(dot, "<Leave>", self._hide_junction_name)
                continue

            fill = (
                COLORS["path"] if node in self.path_nodes
                else COLORS["frontier"] if node in self.frontier_nodes
                else COLORS["visited"] if node in self.visited_nodes
                else "#FFFFFF"
            )
            if node == self.start_var.get():
                self.canvas.create_oval(x - 11, y - 11, x + 11, y + 11, outline="#174EA6", width=2)
            if node == self.goal_var.get():
                self.canvas.create_oval(x - 14, y - 14, x + 14, y + 14, outline="#174EA6", width=2)
            oval = self.canvas.create_oval(
                x - 7, y - 7, x + 7, y + 7,
                fill=fill,
                outline=COLORS["text"],
                width=1,
                tags=("node",),
            )
            self.node_items[node] = oval
            dx, dy = LABEL_OFFSETS.get(node, (0, -15))
            label = SHORT_LABELS.get(node, node)
            self.canvas.create_text(
                x + dx,
                y + dy,
                text=label,
                fill="#FFFFFF" if self.map_img and self.show_satellite_var.get() else COLORS["text"],
                font=(self.font_family, 8, "bold"),
                anchor="center",
            )

        self.canvas.tag_bind("edge", "<Button-1>", self._on_edge_click)

    def _show_junction_name(self, event, junction):
        self._hide_junction_name()
        self.canvas.create_text(
            event.x + 8,
            event.y - 9,
            text=junction,
            anchor="sw",
            fill=COLORS["secondary"],
            font=("TkDefaultFont", 8),
            tags=("junction_tooltip",),
        )

    def _hide_junction_name(self, _event=None):
        self.canvas.delete("junction_tooltip")

    @staticmethod
    def _edge_label_position(x1, y1, x2, y2):
        midpoint_x = (x1 + x2) / 2
        midpoint_y = (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        length = max(1, (dx * dx + dy * dy) ** 0.5)
        return midpoint_x - (dy / length) * 8, midpoint_y + (dx / length) * 8

    def _on_edge_click(self, event):
        if not self.block_mode.get():
            return
        closest_edge = None
        closest_distance = 12
        for edge, (_item, x1, y1, x2, y2) in self.edge_items.items():
            distance = self._point_segment_distance(event.x, event.y, x1, y1, x2, y2)
            if distance < closest_distance:
                closest_edge = edge
                closest_distance = distance
        if closest_edge is None:
            return
        if closest_edge in blocked_edges:
            blocked_edges.remove(closest_edge)
        else:
            blocked_edges.add(closest_edge)
        self.run_search()

    @staticmethod
    def _point_segment_distance(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        length_squared = dx * dx + dy * dy
        if not length_squared:
            return ((px - x1) ** 2 + (py - y1) ** 2) ** 0.5
        projection = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / length_squared))
        nearest_x, nearest_y = x1 + projection * dx, y1 + projection * dy
        return ((px - nearest_x) ** 2 + (py - nearest_y) ** 2) ** 0.5

    def _on_close(self):
        self._cancel_animation()
        self.root.destroy()


def launch_app():
    root = tk.Tk()
    RoutePlannerApp(root)
    root.mainloop()
