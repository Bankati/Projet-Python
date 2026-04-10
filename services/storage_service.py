"""
Service de persistance - Sauvegarde et chargement du réseau.

Sauvegarde le réseau au format JSON et permet de recharger un fichier
existant. Gestion des erreurs de fichier (fichier absent, JSON invalide).
"""

import json
from pathlib import Path
from typing import Optional

from models.network import Network


class StorageService:
    """
    Sauvegarde et chargement du réseau dans un fichier JSON.
    """

    @staticmethod
    def save(network: Network, filepath: str | Path) -> tuple[bool, str]:
        """
        Sauvegarde le réseau dans un fichier JSON.

        Returns:
            (succès, message)
        """
        path = Path(filepath)
        try:
            data = network.to_dict()
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True, f"Réseau sauvegardé dans {path}"
        except OSError as e:
            return False, f"Erreur d'écriture : {e}"
        except Exception as e:
            return False, str(e)

    @staticmethod
    def load(filepath: str | Path) -> tuple[Optional[Network], str]:
        """
        Charge un réseau depuis un fichier JSON.

        Returns:
            (network ou None, message)
        """
        path = Path(filepath)
        if not path.exists():
            return None, f"Le fichier {path} n'existe pas."
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            network = Network.from_dict(data)
            return network, f"Réseau chargé depuis {path}"
        except json.JSONDecodeError as e:
            return None, f"Fichier JSON invalide : {e}"
        except (KeyError, ValueError, TypeError) as e:
            return None, f"Format de réseau invalide : {e}"
        except OSError as e:
            return None, f"Erreur de lecture : {e}"
