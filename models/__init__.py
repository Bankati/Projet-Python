"""
Package models - Modèle de données du réseau de transport.

Ce package contient les entités métier : Stop (arrêt), Connection (connexion)
et Network (réseau/graphe). Ces classes constituent le cœur du modèle de domaine
et sont indépendantes de l'interface et de la persistance.
"""

from .stop import Stop
from .connection import Connection
from .network import Network

__all__ = ["Stop", "Connection", "Network"]
