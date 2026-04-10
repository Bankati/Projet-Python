# Documentation du projet — Système de calcul d'itinéraire (réseau de bus)

Ce document décrit l'architecture, l'utilisation et les choix techniques de l'application. Il s'adresse aux développeurs et aux utilisateurs qui souhaitent comprendre ou faire évoluer le projet.

---

## 1. Vue d'ensemble

### 1.1 Objectif

L'application permet de :

- **Modéliser** un réseau de bus sous forme de graphe (arrêts = nœuds, liaisons = arêtes).
- **Gérer** les arrêts et les connexions (ajout, modification, suppression).
- **Calculer** le meilleur itinéraire entre deux arrêts (distance minimale ou temps minimal).
- **Visualiser** le réseau et le chemin calculé dans une interface graphique.
- **Sauvegarder et charger** le réseau au format JSON.

### 1.2 Public cible

- Étudiants et correcteurs (projet Master).
- Utilisateurs finaux souhaitant planifier un trajet dans un réseau de bus.
- Développeurs souhaitant maintenir ou étendre le code.

### 1.3 Technologies

| Composant        | Technologie                          |
|------------------|--------------------------------------|
| Langage          | Python 3.8+                           |
| Interface        | Tkinter (bibliothèque standard)      |
| Algorithme       | Dijkstra (plus court chemin)         |
| Persistance      | JSON (fichier)                       |
| Dépendances      | Aucune (stdlib uniquement)           |

---

## 2. Installation et exécution

### 2.1 Prérequis

- **Python** : version 3.8 ou supérieure.
- **Tkinter** : inclus dans l’installation standard de Python (sous Windows, macOS et la plupart des distributions Linux).

Vérification de l’installation :

```bash
python --version
python -c "import tkinter; print('Tkinter OK')"
```

### 2.2 Lancer l’application

Depuis la racine du projet :

```bash
cd "chemin/vers/python project"
python main.py
```

Aucune commande `pip install` n’est nécessaire.

### 2.3 Structure des dossiers

```
python project/
├── main.py                 # Point d'entrée
├── models/                 # Modèle de domaine
│   ├── __init__.py
│   ├── stop.py
│   ├── connection.py
│   └── network.py
├── services/               # Logique métier
│   ├── __init__.py
│   ├── route_service.py
│   └── storage_service.py
├── gui/                    # Interface graphique
│   ├── __init__.py
│   ├── styles.py
│   ├── graph_canvas.py
│   └── main_window.py
├── docs/
│   └── DOCUMENTATION.md    # Ce fichier
├── requirements.txt
├── README.md
└── exemple_reseau.json
```

---

## 3. Architecture

### 3.1 Séparation des responsabilités

L’application suit une séparation claire en trois couches :

| Couche   | Dossier    | Rôle |
|----------|------------|------|
| **Modèle** | `models/`  | Entités métier (Stop, Connection, Network). Aucune dépendance vers la GUI ou le disque. |
| **Services** | `services/` | Calcul d’itinéraire (Dijkstra), sauvegarde/chargement JSON. Utilisent le modèle uniquement. |
| **Interface** | `gui/`     | Fenêtres, formulaires, dessin du graphe. Appellent le modèle et les services. |

Le point d’entrée `main.py` crée la fenêtre principale et lance la boucle Tkinter.

### 3.2 Modèle de domaine (`models/`)

#### Stop (`models/stop.py`)

- **Rôle** : représenter un arrêt de bus.
- **Attributs** : `id` (unique), `name`, `x`, `y` (coordonnées pour l’affichage).
- **Méthodes** : `to_dict()`, `from_dict()` pour la sérialisation JSON.

#### Connection (`models/connection.py`)

- **Rôle** : représenter une liaison entre deux arrêts (arête du graphe).
- **Attributs** : `stop_a`, `stop_b` (identifiants), `distance`, `duration_minutes`.
- **Méthodes** : `connects(stop_id)`, `other_stop(stop_id)`, `to_dict()`, `from_dict()`.

#### Network (`models/network.py`)

- **Rôle** : représenter le graphe complet (ensemble d’arrêts et de connexions).
- **Opérations** :
  - Arrêts : `add_stop`, `get_stop`, `update_stop`, `remove_stop`, `list_stops`.
  - Connexions : `add_connection`, `get_connection`, `update_connection`, `remove_connection`, `list_connections`.
- **Pour l’algorithme** : `get_adjacency()` retourne le graphe en listes d’adjacence (voisins avec distance et temps).

### 3.3 Services (`services/`)

#### RouteService (`services/route_service.py`)

- **Rôle** : calcul du plus court chemin entre deux arrêts.
- **Algorithme** : Dijkstra avec file de priorité (`heapq`).
- **Critères** : `OptimizationCriteria.MIN_DISTANCE` ou `MIN_TIME`.
- **Entrée** : identifiants départ et arrivée, critère.
- **Sortie** : `RouteResult` (chemin, distance totale, temps total, succès, message).

#### StorageService (`services/storage_service.py`)

- **Rôle** : sauvegarde et chargement du réseau en JSON.
- **Méthodes** :
  - `save(network, filepath)` → `(bool, message)`.
  - `load(filepath)` → `(Network | None, message)`.

### 3.4 Interface graphique (`gui/`)

#### MainWindow (`gui/main_window.py`)

- **Rôle** : fenêtre principale, construction des onglets et liaison avec le modèle/services.
- **Contenu** :
  - Barre d’outils : Charger, Sauvegarder, option « Afficher distances/temps sur le graphe ».
  - Onglet **Arrêts** : formulaires ajout / modification / suppression, liste des arrêts.
  - Onglet **Connexions** : idem pour les connexions.
  - Onglet **Itinéraire** : départ, arrivée, critère, bouton « Calculer », zone résultat, option « Animer le chemin ».
  - Canvas : graphe à droite.
  - Barre de statut en bas.

#### GraphCanvas (`gui/graph_canvas.py`)

- **Rôle** : dessiner le graphe (nœuds, arêtes) et mettre en évidence le chemin calculé.
- **Comportement** :
  - Positions : utilisation des coordonnées (x, y) des arrêts si présentes ; sinon placement en cercle.
  - Arêtes : lignes entre les nœuds ; option d’affichage des distances/temps sur les arêtes.
  - Chemin : arêtes et nœuds du chemin en surbrillance ; animation optionnelle (affichage progressif).
- **Interaction** : clic sur un nœud peut être utilisé pour choisir le départ ou l’arrivée (via « Depuis graphe »).

#### Styles (`gui/styles.py`)

- **Rôle** : centraliser couleurs, polices et espacements (thème sombre).

---

## 4. Guide d’utilisation

### 4.1 Démarrer avec un réseau vide

1. Lancer `python main.py`.
2. Onglet **Arrêts** : ajouter des arrêts (ex. id `G1`, nom `Gare Nord`).
3. Onglet **Connexions** : créer des liaisons entre deux arrêts (id A, id B, distance, temps en minutes).
4. Le graphe à droite se met à jour après chaque ajout.

### 4.2 Charger un réseau existant

- **Fichier → Charger** (ou bouton « Charger ») : choisir un fichier `.json` au format du projet (voir section 5).
- Le fichier `exemple_reseau.json` fourni peut servir de modèle.

### 4.3 Calculer un itinéraire

1. Onglet **Itinéraire**.
2. **Départ** et **Arrivée** : saisir les identifiants à la main, ou cliquer sur « Depuis graphe » puis sur un nœud du graphe (une fois pour le départ, une fois pour l’arrivée).
3. Choisir le **critère** : Distance minimale ou Temps minimal.
4. Cliquer sur **Calculer l’itinéraire**.
5. Le chemin, la distance totale et le temps total s’affichent dans la zone Résultat ; le chemin est mis en évidence sur le graphe. Activer « Animer le chemin » pour un affichage progressif.

### 4.4 Sauvegarder le réseau

- **Fichier → Sauvegarder** (ou bouton « Sauvegarder ») : choisir l’emplacement et le nom du fichier `.json`.

### 4.5 Options d’affichage

- **Afficher distances/temps sur le graphe** : affiche sur chaque arête la distance et le temps (si activé).
- **Animer le chemin** : affiche le chemin calculé de façon progressive (nœud par nœud).

---

## 5. Format du fichier JSON

Un fichier de réseau valide contient deux clés principales :

```json
{
  "stops": [
    {
      "id": "G1",
      "name": "Gare Nord",
      "x": 0.2,
      "y": 0.5
    }
  ],
  "connections": [
    {
      "stop_a": "G1",
      "stop_b": "P1",
      "distance": 2.5,
      "duration_minutes": 5
    }
  ]
}
```

- **stops** : tableau d’objets avec `id`, `name`, et optionnellement `x`, `y` (par défaut 0 si absents).
- **connections** : tableau d’objets avec `stop_a`, `stop_b`, `distance`, `duration_minutes`.

Les identifiants dans `connections` doivent correspondre à des `id` présents dans `stops`.

---

## 6. Algorithme de plus court chemin (Dijkstra)

### 6.1 Principe

- Le réseau est vu comme un **graphe pondéré non orienté**.
- Le **poids** d’une arête est soit la distance, soit le temps, selon le critère choisi.
- L’algorithme de **Dijkstra** avec une file de priorité (tas min) permet d’obtenir en temps raisonnable le plus court chemin entre le nœud de départ et le nœud d’arrivée.

### 6.2 Implémentation

- Fichier : `services/route_service.py`.
- Structure utilisée : listes d’adjacence fournies par `Network.get_adjacency()`.
- File de priorité : `heapq` (coût, nœud).
- En fin de calcul : reconstruction du chemin à partir de la table des prédécesseurs ; calcul des totaux distance et temps le long de ce chemin.

### 6.3 Cas particuliers

- Départ ou arrivée inexistant : message d’erreur, pas de chemin.
- Départ = arrivée : chemin réduit à un seul nœud, distance et temps nuls.
- Pas de chemin entre les deux nœuds : message « Aucun chemin trouvé ».

---

## 7. Personnalisation

### 7.1 Thème et couleurs

- Fichier : `gui/styles.py`.
- **COLORS** : fond, panneaux, boutons, texte, couleurs d’accent et de feedback (succès, erreur, avertissement).
- **GRAPH_COLORS** : couleurs des nœuds, des arêtes et du chemin mis en évidence.
- **FONTS** : polices pour titre, section, corps de texte, petit texte.
- **PAD**, **PAD_SM**, **PAD_LG** : espacements.

Modifier ces constantes permet d’adapter l’apparence sans toucher à la logique des autres modules.

### 7.2 Taille de la fenêtre

- Dans `gui/main_window.py`, `self._root.minsize(900, 650)` fixe la taille minimale. Elle peut être ajustée ou complétée par une taille par défaut (`geometry`).

---

## 8. Évolutions possibles

- **Plusieurs lignes de bus** : ajouter un attribut « ligne » aux connexions et filtrer l’affichage ou le calcul par ligne.
- **Export** : exporter le chemin ou la liste des arrêts en CSV/PDF.
- **Recherche d’arrêts** : champ de recherche dans la liste des arrêts et mise en évidence dans le graphe.
- **Undo/Redo** : historique des modifications du réseau (pile de commandes).

---

## 9. Dépannage

| Problème | Piste de résolution |
|----------|---------------------|
| `ModuleNotFoundError: No module named 'tkinter'` | Installer le paquet Tkinter (souvent `python3-tk` sous Linux). |
| La fenêtre ne s’affiche pas | Vérifier que l’environnement graphique est disponible (session avec bureau). |
| Erreur au chargement d’un JSON | Vérifier la syntaxe JSON et la présence des clés `stops` et `connections`. |
| « Aucun chemin trouvé » | Vérifier que le réseau est connexe entre le départ et l’arrivée (au moins une chaîne de connexions). |

---

## 10. Référence rapide des principaux modules

| Module | Classes / éléments principaux |
|--------|---------------------------------|
| `models.stop` | `Stop` |
| `models.connection` | `Connection` |
| `models.network` | `Network` |
| `services.route_service` | `RouteService`, `RouteResult`, `OptimizationCriteria` |
| `services.storage_service` | `StorageService` |
| `gui.main_window` | `MainWindow`, `run_app()` |
| `gui.graph_canvas` | `GraphCanvas` |
| `gui.styles` | `COLORS`, `GRAPH_COLORS`, `FONTS`, `PAD*` |

---

*Documentation du projet — Système de calcul d’itinéraire (réseau de bus). TP Algo Avancé Python, Master.*
