"""Requêtes HTTP avec cache disque et pauses polies.

Chaque réponse est gardée dans data/cache/ (clé = hash de l'URL) : relancer une collecte
ne refait aucune requête, et le corpus d'une date donnée reste reproductible.
"""
import hashlib
import json
import time

import requests

from .config import CACHE

AGENT = "regimes-veille/0.1 (projet de recherche personnel)"
_dernier_appel: dict[str, float] = {}


def _chemin(url: str, suffixe: str):
    cle = hashlib.sha256(url.encode()).hexdigest()[:24]
    return CACHE / f"{cle}.{suffixe}"


def obtenir(url: str, *, pause: float = 1.0, json_attendu: bool = True, en_tetes: dict | None = None,
            essais: int = 4):
    """GET avec cache. `pause` = secondes minimales entre deux appels au même hôte."""
    suffixe = "json" if json_attendu else "txt"
    chemin = _chemin(url, suffixe)
    if chemin.exists():
        texte = chemin.read_text(encoding="utf-8")
        return json.loads(texte) if json_attendu else texte

    hote = url.split("/")[2]
    for essai in range(essais):
        attente = pause - (time.monotonic() - _dernier_appel.get(hote, 0.0))
        if attente > 0:
            time.sleep(attente)
        _dernier_appel[hote] = time.monotonic()
        r = requests.get(url, headers={"User-Agent": AGENT, **(en_tetes or {})}, timeout=60)
        if r.status_code in (429, 500, 502, 503, 504):
            reprise = r.headers.get("Retry-After")
            time.sleep(float(reprise) if reprise and reprise.isdigit() else 5 * 2 ** essai)
            continue
        r.raise_for_status()
        CACHE.mkdir(parents=True, exist_ok=True)
        chemin.write_text(r.text, encoding="utf-8")
        return r.json() if json_attendu else r.text
    raise RuntimeError(f"Échec après {essais} essais : {url}")
