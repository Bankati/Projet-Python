"""
Modèle Network (réseau de transport).

Représente le graphe complet : ensemble d'arrêts et de connexions.
Offre les opérations CRUD sur les arrêts et les connexions, et expose
une structure adaptée au calcul du plus court chemin (listes d'adjacence).
"""

from typing import Optional

from .connection import Connection
from .stop import Stop


class Network:
    """
    Réseau de transport modélisé comme un graphe non orienté.

    Les arrêts sont les nœuds, les connexions sont les arêtes.
    Permet l'ajout, la modification et la suppression d'arrêts et de connexions.
    """

    def __init__(self) -> None:
        self._stops: dict[str, Stop] = {}
        self._connections: list[Connection] = []

    # --- Arrêts ---

    def add_stop(self, stop: Stop) -> None:
        """Ajoute un arrêt. Lève ValueError si l'id existe déjà."""
        if stop.id in self._stops:
            raise ValueError(f"Un arrêt avec l'id '{stop.id}' existe déjà.")
        self._stops[stop.id] = stop

    def get_stop(self, stop_id: str) -> Optional[Stop]:
        """Retourne l'arrêt par id ou None."""
        return self._stops.get(stop_id)

    def update_stop(self, stop_id: str, name: Optional[str] = None, x: Optional[float] = None, y: Optional[float] = None) -> None:
        """Met à jour un arrêt existant (nom et/ou coordonnées)."""
        stop = self._stops.get(stop_id)
        if not stop:
            raise ValueError(f"Arrêt '{stop_id}' introuvable.")
        if name is not None:
            stop.name = name
        if x is not None:
            stop.x = x
        if y is not None:
            stop.y = y

    def remove_stop(self, stop_id: str) -> None:
        """Supprime un arrêt et toutes ses connexions."""
        if stop_id not in self._stops:
            raise ValueError(f"Arrêt '{stop_id}' introuvable.")
        del self._stops[stop_id]
        self._connections = [c for c in self._connections if not c.connects(stop_id)]

    def list_stops(self) -> list[Stop]:
        """Retourne la liste de tous les arrêts."""
        return list(self._stops.values())

    # --- Connexions ---

    def add_connection(self, connection: Connection) -> None:
        """Ajoute une connexion. Vérifie que les arrêts existent."""
        if connection.stop_a not in self._stops or connection.stop_b not in self._stops:
            raise ValueError("Les deux arrêts de la connexion doivent exister dans le réseau.")
        if self._find_connection(connection.stop_a, connection.stop_b) is not None:
            raise ValueError(f"Une connexion existe déjà entre {connection.stop_a} et {connection.stop_b}.")
        self._connections.append(connection)

    def _find_connection(self, stop_a: str, stop_b: str) -> Optional[Connection]:
        """Retourne la connexion entre deux arrêts (ordre indifférent) ou None."""
        for c in self._connections:
            if (c.stop_a == stop_a and c.stop_b == stop_b) or (c.stop_a == stop_b and c.stop_b == stop_a):
                return c
        return None

    def get_connection(self, stop_a: str, stop_b: str) -> Optional[Connection]:
        return self._find_connection(stop_a, stop_b)

    def update_connection(self, stop_a: str, stop_b: str, distance: Optional[float] = None, duration_minutes: Optional[float] = None) -> None:
        """Met à jour une connexion existante."""
        conn = self._find_connection(stop_a, stop_b)
        if not conn:
            raise ValueError(f"Connexion entre {stop_a} et {stop_b} introuvable.")
        if distance is not None:
            conn.distance = distance
        if duration_minutes is not None:
            conn.duration_minutes = duration_minutes

    def remove_connection(self, stop_a: str, stop_b: str) -> None:
        """Supprime la connexion entre deux arrêts."""
        conn = self._find_connection(stop_a, stop_b)
        if not conn:
            raise ValueError(f"Connexion entre {stop_a} et {stop_b} introuvable.")
        self._connections.remove(conn)

    def list_connections(self) -> list[Connection]:
        """Retourne la liste de toutes les connexions."""
        return list(self._connections)

    # --- Structure pour le plus court chemin ---

    def get_adjacency(self) -> dict[str, list[tuple[str, float, float]]]:
        """
        Retourne le graphe en liste d'adjacence.
        Pour chaque arrêt : liste de (voisin, distance, durée_minutes).
        """
        adj: dict[str, list[tuple[str, float, float]]] = {sid: [] for sid in self._stops}
        for c in self._connections:
            adj[c.stop_a].append((c.stop_b, c.distance, c.duration_minutes))
            adj[c.stop_b].append((c.stop_a, c.distance, c.duration_minutes))
        return adj

    def to_dict(self) -> dict:
        """Sérialisation complète du réseau pour JSON."""
        return {
            "stops": [s.to_dict() for s in self._stops.values()],
            "connections": [c.to_dict() for c in self._connections],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Network":
        """Reconstruit un réseau depuis un dictionnaire (JSON)."""
        net = cls()
        for s in data.get("stops", []):
            net.add_stop(Stop.from_dict(s))
        for c in data.get("connections", []):
            net.add_connection(Connection.from_dict(c))
        return net
