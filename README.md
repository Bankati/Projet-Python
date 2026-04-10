# Système de calcul d'itinéraire dans un réseau de bus

Application Python de gestion et de calcul d'itinéraires pour un réseau de transport urbain (bus). Projet réalisé dans le cadre du TP Algo Avancé Python (Master).

## Objectifs

- Modéliser un réseau de transport sous forme de **graphe** (arrêts = nœuds, connexions = arêtes).
- Gérer dynamiquement les **arrêts** et les **connexions** (CRUD).
- Calculer le **plus court chemin** entre deux arrêts (critère : **distance minimale** ou **temps minimal**).
- **Visualiser** le réseau et le chemin calculé dans une interface graphique.
- **Sauvegarder** et **recharger** le réseau au format JSON.

## Architecture du projet

```
python project/
├── main.py              # Point d'entrée
├── models/              # Modèle de domaine (POO)
│   ├── __init__.py
│   ├── stop.py          # Entité Arrêt (id, nom, x, y)
│   ├── connection.py    # Entité Connexion (arrêt A, B, distance, temps)
│   └── network.py       # Réseau = graphe (arrêts + connexions)
├── services/            # Logique métier
│   ├── __init__.py
│   ├── route_service.py # Calcul d'itinéraire (algorithme de Dijkstra)
│   └── storage_service.py # Sauvegarde / chargement JSON
├── gui/                 # Interface graphique
│   ├── __init__.py
│   ├── styles.py        # Thème (couleurs, polices)
│   ├── graph_canvas.py  # Dessin du graphe et mise en évidence du chemin
│   └── main_window.py   # Fenêtre principale (formulaires + canvas)
├── requirements.txt
├── README.md
└── exemple_reseau.json  # Fichier d'exemple (optionnel)
```

### Séparation des responsabilités

- **Modèle** (`models/`) : entités métier (Stop, Connection, Network), indépendantes de l’interface et de la persistance.
- **Logique métier** (`services/`) : calcul du plus court chemin (Dijkstra), sauvegarde/chargement JSON.
- **Interface graphique** (`gui/`) : saisie, affichage des listes, visualisation du graphe, résultats.

## Choix techniques

- **Langage** : Python 3.8+ (typage avec type hints, dataclasses).
- **Interface** : Tkinter (stdlib, pas de dépendance externe).
- **Algorithme** : Dijkstra avec file de priorité (heapq) pour le plus court chemin selon un critère (distance ou temps).
- **Persistance** : JSON (structure lisible : `stops`, `connections`).
- **Visualisation** : Canvas Tkinter ; layout automatique en cercle si les arrêts n’ont pas de coordonnées, sinon utilisation des coordonnées (x, y) du modèle.

## Instructions d’exécution

1. **Environnement** : Python 3.8 ou supérieur (Tkinter fourni avec l’installation standard sous Windows/macOS/Linux).

2. **Lancer l’application** (depuis la racine du projet) :
   ```bash
   cd "C:\Users\BK\Documents\python project"
   python main.py
   ```

3. **Utilisation** :
   - **Arrêts** : ajouter (id + nom), modifier (id + nouveau nom), supprimer (id). Les arrêts s’affichent dans la liste et sur le graphe.
   - **Connexions** : créer (arrêt A, arrêt B, distance, temps en min), modifier, supprimer.
   - **Itinéraire** : choisir départ et arrivée (saisie manuelle ou clic sur le graphe via « Depuis graphe »), choisir le critère (distance ou temps), lancer le calcul. Le chemin s’affiche dans l’onglet Résultat et est mis en évidence sur le graphe (avec option d’animation).
   - **Fichier** : Charger / Sauvegarder au format JSON.

## Fonctionnalités bonus

- **Affichage des distances et temps** sur les arêtes du graphe (option activable).
- **Positions (x, y)** : support des coordonnées par arrêt pour un placement personnalisé ; sinon placement en cercle.
- **Animation du chemin** : affichage progressif du chemin calculé (option dans l’onglet Itinéraire).
- **Sélection par clic** : choix du départ et de l’arrivée en cliquant sur les nœuds du graphe.
- **Interface** : thème sombre, onglets, barre de statut et messages clairs pour une meilleure UX.

## Critères du cahier des charges

| Exigence | Réalisation |
|----------|-------------|
| Modélisation graphe | Réseau = graphe (Network avec listes d’adjacence) |
| Gestion arrêts | Ajout, modification, suppression, liste |
| Gestion connexions | Création (distance, temps), modification, suppression, liste |
| Calcul itinéraire | Départ, arrivée, critère distance/temps, affichage chemin + distance + temps |
| Visualisation | Arrêts = cercles, connexions = lignes, chemin mis en évidence |
| Sauvegarde / chargement | JSON (fichier) |
| Interface graphique | Tkinter : gestion arrêts, connexions, itinéraire, graphe, résultats |
| POO | Classes Stop, Connection, Network, RouteService, StorageService, MainWindow / GraphCanvas |
| Algorithme plus court chemin | Dijkstra (route_service.py) |
| Code structuré | Modules model / services / gui, typage, docstrings |

## Auteur

Projet TP Algo Avancé Python — Master.
