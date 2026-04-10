"""
Point d'entrée de l'application - Système de calcul d'itinéraire (réseau de bus).

Lance l'interface graphique après chargement des modules (modèle, services, gui).
Conçu pour un projet Master : POO, séparation des responsabilités, algorithme
de plus court chemin (Dijkstra), sauvegarde JSON et visualisation du graphe.
"""

import sys

# Assurer que le répertoire projet est dans le path pour les imports
if __name__ == "__main__":
    from gui.main_window import run_app
    run_app()
    sys.exit(0)
