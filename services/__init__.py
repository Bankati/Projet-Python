"""
Package services - Logique métier.

Contient le service de calcul d'itinéraire (Dijkstra) et le service
de persistance (sauvegarde/chargement JSON). Séparation nette entre
modèle et interface.
"""

from .route_service import RouteService, RouteResult, OptimizationCriteria
from .storage_service import StorageService

__all__ = [
    "RouteService",
    "RouteResult",
    "OptimizationCriteria",
    "StorageService",
]
