"""
Modèle Connection (connexion entre deux arrêts).

Représente une liaison entre deux arrêts avec une distance et un temps
estimé en minutes. Utilisé comme arête du graphe pour le calcul
du plus court chemin (par distance ou par temps).
"""

from dataclasses import dataclass
from typing import Any

from .stop import Stop


@dataclass
class Connection:
    """
    Connexion entre deux arrêts (arête du graphe).

    Attributes:
        stop_a: Premier arrêt (identifiant).
        stop_b: Second arrêt (identifiant).
        distance: Distance en unités arbitraires (km ou m).
        duration_minutes: Temps de trajet estimé en minutes.
    """

    stop_a: str
    stop_b: str
    distance: float
    duration_minutes: float

    def __post_init__(self) -> None:
        if self.stop_a == self.stop_b:
            raise ValueError("Une connexion ne peut pas relier un arrêt à lui-même.")
        if self.distance < 0 or self.duration_minutes < 0:
            raise ValueError("Distance et durée doivent être positifs.")

    def connects(self, stop_id: str) -> bool:
        """Indique si cette connexion concerne l'arrêt donné."""
        return self.stop_a == stop_id or self.stop_b == stop_id

    def other_stop(self, stop_id: str) -> str:
        """Retourne l'autre arrêt de la connexion."""
        if self.stop_a == stop_id:
            return self.stop_b
        if self.stop_b == stop_id:
            return self.stop_a
        raise ValueError(f"L'arrêt {stop_id} n'appartient pas à cette connexion.")

    def to_dict(self) -> dict[str, Any]:
        """Sérialisation pour JSON."""
        return {
            "stop_a": self.stop_a,
            "stop_b": self.stop_b,
            "distance": self.distance,
            "duration_minutes": self.duration_minutes,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Connection":
        """Désérialisation depuis JSON."""
        return cls(
            stop_a=data["stop_a"],
            stop_b=data["stop_b"],
            distance=float(data["distance"]),
            duration_minutes=float(data["duration_minutes"]),
        )

    def __str__(self) -> str:
        return f"{self.stop_a} -- {self.stop_b} (d={self.distance}, t={self.duration_minutes} min)"
