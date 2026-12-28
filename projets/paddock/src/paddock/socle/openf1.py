"""Client minimal de l'API publique OpenF1, avec cache disque partagé et limite de débit (~28 requêtes/min)."""
import hashlib
import json
import time
from contextlib import contextmanager
from urllib.parse import quote

import requests

from .config import RAW_DIR

BASE_URL = "https://api.openf1.org/v1"
MIN_INTERVAL_S = 2.1  # ~28 requêtes/min, sous la limite d'OpenF1
_last_call = 0.0
_rafraichir = False
modifiees: list[str] = []   # réponses du cache dont le contenu a changé pendant un rafraîchissement


class Indisponible(RuntimeError):
    """OpenF1 ne répond pas : les données manquent, elles ne sont pas fausses."""


class AccesRefuse(Indisponible):
    pass


def _build_url(endpoint: str, params: dict) -> str:
    # OpenF1 attend les opérateurs dans la clé (ex. "date>"), on ne les encode pas.
    query = "&".join(f"{k}={quote(str(v), safe=':')}" for k, v in params.items())
    return f"{BASE_URL}/{endpoint}?{query}" if query else f"{BASE_URL}/{endpoint}"


@contextmanager
def sans_cache():
    """Retélécharge chaque réponse au lieu de lire le cache, puis met le cache à jour."""
    global _rafraichir
    _rafraichir = True
    try:
        yield
    finally:
        _rafraichir = False


def get(endpoint: str, retries: int = 6, **params) -> list[dict]:
    global _last_call
    url = _build_url(endpoint, params)
    path = RAW_DIR / f"{endpoint}_{hashlib.sha1(url.encode()).hexdigest()[:16]}.json"
    if path.exists() and not _rafraichir:
        return json.loads(path.read_text())

    for attempt in range(retries):
        wait = MIN_INTERVAL_S - (time.monotonic() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()
        resp = requests.get(url, timeout=60)
        if resp.status_code == 401:
            try:
                detail = resp.json().get("detail", resp.text)
            except ValueError:
                detail = resp.text
            raise AccesRefuse(f"OpenF1 refuse la requête (erreur 401) : {detail}")
        if resp.status_code == 429 or resp.status_code >= 500:
            retry_after = resp.headers.get("Retry-After", "")
            time.sleep(float(retry_after) if retry_after.isdigit() else 15 * (attempt + 1))
            continue
        resp.raise_for_status()
        data = resp.json()
        # OpenF1 renvoie un objet {"detail": ...} quand aucune donnée ne correspond.
        if isinstance(data, dict):
            data = []
        if path.exists():
            ancien = json.loads(path.read_text())
            if ancien and not data:
                return ancien   # réponse vide passagère : la version en cache reste la bonne
            if ancien != data:
                modifiees.append(path.name)
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
        return data
    raise Indisponible(f"OpenF1 indisponible après {retries} essais : {url}")
