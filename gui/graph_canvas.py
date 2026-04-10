"""
Canvas de visualisation du graphe du réseau.

Dessine les arrêts (cercles) et les connexions (lignes), affiche les
distances sur les arêtes (bonus), et met en évidence le chemin calculé.
Option d'animation du chemin pour un rendu plus vivant (bonus).
"""

import math
import tkinter as tk
from typing import Callable, Optional

from models import Network
from models.stop import Stop

from .styles import COLORS, GRAPH_COLORS, FONTS


class GraphCanvas(tk.Canvas):
    """
    Zone de dessin du graphe : nœuds (arrêts), arêtes (connexions),
    chemin mis en évidence et labels (distances/temps).
    """

    def __init__(self, parent: tk.Widget, **kwargs: object) -> None:
        super().__init__(
            parent,
            bg=COLORS["bg_dark"],
            highlightthickness=0,
            **kwargs,
        )
        self._network: Optional[Network] = None
        self._path_ids: list[str] = []
        self._highlight_path: list[str] = []
        self._show_distances = True
        self._on_stop_click: Optional[Callable[[str], None]] = None
        self._node_positions: dict[str, tuple[float, float]] = {}
        self._node_shapes: dict[str, list] = {}
        self._edge_shapes: list = []

    def set_network(self, network: Optional[Network]) -> None:
        """Associe un réseau et redessine le graphe."""
        self._network = network
        self._highlight_path = []
        self.refresh()

    def set_highlight_path(self, path: list[str]) -> None:
        """Définit le chemin à mettre en évidence (liste d'ids)."""
        self._highlight_path = path
        self.refresh()

    def set_show_distances(self, show: bool) -> None:
        """Affiche ou masque les distances sur les arêtes."""
        self._show_distances = show
        self.refresh()

    def on_stop_click(self, callback: Callable[[str], None]) -> None:
        """Enregistre un rappel lors du clic sur un arrêt (pour sélection départ/arrivée)."""
        self._on_stop_click = callback

    def _compute_layout(self) -> dict[str, tuple[float, float]]:
        """
        Calcule les positions (x, y) des nœuds pour le dessin.
        Si un arrêt a (0, 0) et que tous sont à 0, on utilise un layout circulaire.
        Sinon on utilise les coordonnées du modèle (éventuellement normalisées).
        """
        if not self._network:
            return {}
        stops = self._network.list_stops()
        if not stops:
            return {}

        # Vérifier si au moins un arrêt a des coords non nulles
        has_coords = any(s.x != 0 or s.y != 0 for s in stops)
        w = self.winfo_width() or 400
        h = self.winfo_height() or 300
        cx, cy = w / 2, h / 2
        margin = 50
        r = min(w, h) / 2 - margin

        positions: dict[str, tuple[float, float]] = {}
        if has_coords:
            # Normaliser les coords du modèle dans la zone utile
            xs = [s.x for s in stops]
            ys = [s.y for s in stops]
            min_x, max_x = min(xs), max(xs) or 1
            min_y, max_y = min(ys), max(ys) or 1
            range_x = max_x - min_x or 1
            range_y = max_y - min_y or 1
            for s in stops:
                nx = margin + (s.x - min_x) / range_x * (w - 2 * margin)
                ny = margin + (s.y - min_y) / range_y * (h - 2 * margin)
                positions[s.id] = (nx, ny)
        else:
            # Layout circulaire
            n = len(stops)
            for i, s in enumerate(stops):
                angle = 2 * math.pi * i / n - math.pi / 2
                positions[s.id] = (cx + r * math.cos(angle), cy + r * math.sin(angle))

        return positions

    def refresh(self) -> None:
        """Redessine entièrement le graphe."""
        self.delete("all")
        self._node_shapes.clear()
        self._edge_shapes.clear()
        self._node_positions = self._compute_layout()
        if not self._network:
            return

        path_set = set(self._highlight_path)
        # Dessiner les arêtes en premier (sous les nœuds)
        for conn in self._network.list_connections():
            a, b = conn.stop_a, conn.stop_b
            pos_a = self._node_positions.get(a)
            pos_b = self._node_positions.get(b)
            if not pos_a or not pos_b:
                continue
            on_path = (a in path_set and b in path_set and
                       self._path_consecutive(a, b))
            self._draw_edge(pos_a, pos_b, conn, on_path)

        # Puis les nœuds
        for stop in self._network.list_stops():
            pos = self._node_positions.get(stop.id)
            if pos is None:
                continue
            selected = stop.id in path_set
            self._draw_node(pos, stop, selected)

    def _path_consecutive(self, a: str, b: str) -> bool:
        p = self._highlight_path
        for i in range(len(p) - 1):
            if (p[i] == a and p[i + 1] == b) or (p[i] == b and p[i + 1] == a):
                return True
        return False

    def _draw_edge(
        self,
        pos_a: tuple[float, float],
        pos_b: tuple[float, float],
        conn: object,
        on_path: bool,
    ) -> None:
        color = GRAPH_COLORS["edge_highlight"] if on_path else GRAPH_COLORS["edge"]
        width = GRAPH_COLORS["edge_highlight_width"] if on_path else GRAPH_COLORS["edge_width"]
        line = self.create_line(
            pos_a[0], pos_a[1], pos_b[0], pos_b[1],
            fill=color, width=width, capstyle="round",
        )
        self._edge_shapes.append(line)

        if self._show_distances and hasattr(conn, "distance"):
            mx = (pos_a[0] + pos_b[0]) / 2
            my = (pos_a[1] + pos_b[1]) / 2
            label = f"{conn.distance:.0f}"
            if hasattr(conn, "duration_minutes"):
                label += f" | {conn.duration_minutes:.0f}min"
            self.create_text(mx, my, text=label, fill=GRAPH_COLORS["label_fg"], font=FONTS["small"])
        self.tag_lower(line)

    def _draw_node(self, pos: tuple[float, float], stop: Stop, selected: bool) -> None:
        x, y = pos
        r = GRAPH_COLORS["node_radius"]
        fill = GRAPH_COLORS["node_selected"] if selected else GRAPH_COLORS["node_fill"]
        outline = GRAPH_COLORS["node_outline"]

        oval = self.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline=outline, width=2)
        text = self.create_text(x, y + r + 12, text=stop.name, fill=GRAPH_COLORS["label_fg"], font=FONTS["small"])
        self._node_shapes[stop.id] = [oval, text]

        def on_click(event: tk.Event) -> None:
            if self._on_stop_click:
                self._on_stop_click(stop.id)

        self.tag_bind(oval, "<Button-1>", on_click)
        self.tag_bind(text, "<Button-1>", on_click)

    def animate_path(self, path: list[str], steps: int = 20, delay_ms: int = 80) -> None:
        """
        Anime progressivement l'affichage du chemin (bonus).
        Affiche les nœuds et arêtes du chemin un par un.
        """
        if not path or steps < 1:
            self.set_highlight_path(path)
            return
        self._highlight_path = []
        self.refresh()
        idx = 0

        def step() -> None:
            nonlocal idx
            if idx < len(path):
                self._highlight_path.append(path[idx])
                idx += 1
                self.refresh()
                self.after(delay_ms, step)
            else:
                self._highlight_path = path
                self.refresh()

        self.after(delay_ms, step)
