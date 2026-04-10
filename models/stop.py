"""
Modèle Stop (arrêt de bus).

Représente un arrêt dans le réseau : identifiant, nom et coordonnées (x, y)
pour la visualisation graphique. Les coordonnées permettent de positionner
les nœuds sur le canvas (bonus : positions pour le graphe).
"""

from dataclasses import dataclass
from typing import Any


@dataclass
class Stop:
    """
    Arrêt de bus dans le réseau.

    Attributes:
        id: Identifiant unique de l'arrêt.
        name: Nom affiché (ex: "Gare Nord", "Place Centrale").
        x: Abscisse pour la visualisation (0-1 ou pixels).
        y: Ordonnée pour la visualisation (0-1 ou pixels).
    """

    id: str
    name: str
    x: float = 0.0
    y: float = 0.0

    def __post_init__(self) -> None:
        """Validation basique des champs."""
        if not self.id.strip():
            raise ValueError("L'identifiant de l'arrêt ne peut pas être vide.")
        if not self.name.strip():
            raise ValueError("Le nom de l'arrêt ne peut pas être vide.")

    def to_dict(self) -> dict[str, Any]:
        """Sérialisation pour la sauvegarde JSON."""
        return {
            "id": self.id,
            "name": self.name,
            "x": self.x,
            "y": self.y,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Stop":
        """Désérialisation depuis JSON."""
        return cls(
            id=data["id"],
            name=data["name"],
            x=data.get("x", 0.0),
            y=data.get("y", 0.0),
        )

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Stop):
            return NotImplemented
        return self.id == other.id

    def __str__(self) -> str:
        return f"{self.name} ({self.id})"
