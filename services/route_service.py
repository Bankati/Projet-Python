"""
Service de calcul d'itinéraire (plus court chemin).

Implémente l'algorithme de Dijkstra sur le graphe du réseau, avec choix
du critère d'optimisation : distance minimale ou temps minimal.
Retourne le chemin (liste d'ids), la distance totale et le temps total.
"""

import heapq
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from models.network import Network


class OptimizationCriteria(Enum):
    """Critère d'optimisation pour le plus court chemin."""
    MIN_DISTANCE = "distance"
    MIN_TIME = "time"


@dataclass
class RouteResult:
    """
    Résultat du calcul d'itinéraire.

    Attributes:
        path: Liste des identifiants d'arrêts du départ à l'arrivée.
        total_distance: Distance totale du trajet.
        total_time_minutes: Temps total en minutes.
        success: True si un chemin a été trouvé.
        message: Message d'erreur ou d'information.
    """
    path: list[str]
    total_distance: float
    total_time_minutes: float
    success: bool
    message: str = ""


class RouteService:
    """
    Calcule le plus court chemin entre deux arrêts selon un critère
    (distance ou temps) en utilisant l'algorithme de Dijkstra.
    """

    def __init__(self, network: Network) -> None:
        self._network = network

    def compute_route(
        self,
        start_id: str,
        end_id: str,
        criteria: OptimizationCriteria,
    ) -> RouteResult:
        """
        Calcule le meilleur itinéraire entre start_id et end_id.

        Args:
            start_id: Identifiant de l'arrêt de départ.
            end_id: Identifiant de l'arrêt d'arrivée.
            criteria: MIN_DISTANCE ou MIN_TIME.

        Returns:
            RouteResult avec le chemin, distances et temps, ou message d'erreur.
        """
        if start_id not in self._network._stops:
            return RouteResult([], 0.0, 0.0, False, f"Arrêt de départ '{start_id}' introuvable.")
        if end_id not in self._network._stops:
            return RouteResult([], 0.0, 0.0, False, f"Arrêt d'arrivée '{end_id}' introuvable.")
        if start_id == end_id:
            return RouteResult([start_id], 0.0, 0.0, True, "Départ et arrivée identiques.")

        adj = self._network.get_adjacency()
        # (coût, noeud) pour la file de priorité ; coût = distance ou temps selon critère
        weight_index = 0 if criteria == OptimizationCriteria.MIN_DISTANCE else 1

        dist: dict[str, float] = {start_id: 0.0}
        prev: dict[str, Optional[str]] = {start_id: None}
        pq: list[tuple[float, str]] = [(0.0, start_id)]

        while pq:
            d, u = heapq.heappop(pq)
            if u == end_id:
                break
            if d > dist.get(u, float("inf")):
                continue
            for v, edge_dist, edge_time in adj.get(u, []):
                cost = edge_dist if weight_index == 0 else edge_time
                alt = dist[u] + cost
                if alt < dist.get(v, float("inf")):
                    dist[v] = alt
                    prev[v] = u
                    heapq.heappush(pq, (alt, v))

        if end_id not in prev:
            return RouteResult([], 0.0, 0.0, False, "Aucun chemin trouvé entre ces deux arrêts.")

        # Reconstruire le chemin
        path: list[str] = []
        cur: Optional[str] = end_id
        while cur is not None:
            path.append(cur)
            cur = prev[cur]
        path.reverse()

        # Calculer distance et temps totaux le long du chemin
        total_dist = 0.0
        total_time = 0.0
        for i in range(len(path) - 1):
            conn = self._network.get_connection(path[i], path[i + 1])
            if conn:
                total_dist += conn.distance
                total_time += conn.duration_minutes

        return RouteResult(
            path=path,
            total_distance=round(total_dist, 2),
            total_time_minutes=round(total_time, 2),
            success=True,
            message="Itinéraire calculé.",
        )
