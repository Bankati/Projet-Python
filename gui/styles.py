"""
Styles et thème de l'interface (UX).

Centralise couleurs, polices et espacements pour un rendu cohérent
et professionnel. Thème sombre moderne pour réduire la fatigue visuelle
et mettre en valeur le graphe.
"""

# Couleurs principales (thème sombre)
COLORS = {
    "bg_dark": "#1a1d23",
    "bg_panel": "#252830",
    "bg_input": "#2d3139",
    "bg_button": "#3d7ea6",
    "bg_button_hover": "#4a8fb8",
    "bg_primary": "#2d5a7b",
    "fg": "#e8eaed",
    "fg_dim": "#9aa0a6",
    "accent": "#5dade2",
    "success": "#58d68d",
    "warning": "#f4d03f",
    "error": "#e74c3c",
    "border": "#3d4248",
}

# Graphe
GRAPH_COLORS = {
    "node_fill": "#3d7ea6",
    "node_outline": "#5dade2",
    "node_selected": "#f4d03f",
    "edge": "#5dade2",
    "edge_highlight": "#58d68d",
    "edge_width": 2,
    "edge_highlight_width": 4,
    "node_radius": 14,
    "label_fg": "#e8eaed",
}

# Polices
FONTS = {
    "title": ("Segoe UI", 14, "bold"),
    "section": ("Segoe UI", 11, "bold"),
    "body": ("Segoe UI", 10),
    "small": ("Segoe UI", 9),
}

# Espacements (padding, marges)
PAD = 8
PAD_SM = 4
PAD_LG = 12
