"""Recherche des dépôts GitHub existants (API de recherche publique, sans jeton).

    python -m veille.repos

Écrit resultats/veille/repos.csv : un dépôt par ligne, avec les signaux de santé
(étoiles, dernier push, licence, issues, archivé). L'audit du code est fait à part
(veille/audit.py) sur une sélection.
"""
import math
import urllib.parse
from datetime import datetime, timezone

import pandas as pd

from .config import ETOILES_MIN, REPOS_PAR_REQUETE, REPOS_REFERENCE, REQUETES_GITHUB, RESULTATS
from .http import obtenir

API = "https://api.github.com/search/repositories"
ENTETES = {"Accept": "application/vnd.github+json"}


def chercher(q: str) -> list[dict]:
    params = {"q": f"{q} stars:>={ETOILES_MIN}", "sort": "stars", "order": "desc",
              "per_page": REPOS_PAR_REQUETE}
    # Sans jeton : 10 recherches par minute -> une toutes les 6,5 s.
    data = obtenir(f"{API}?{urllib.parse.urlencode(params)}", pause=6.5, en_tetes=ENTETES)
    return data.get("items", [])


def references() -> list[dict]:
    """Dépôts de référence, par la recherche (« repo:a/b OR repo:c/d ») : l'API /repos/ n'est
    pas ouverte dans tous les environnements, la recherche l'est."""
    items = []
    for i in range(0, len(REPOS_REFERENCE), 6):
        q = " ".join(f"repo:{n}" for n in REPOS_REFERENCE[i:i + 6])
        params = {"q": q, "per_page": 30}
        items += obtenir(f"{API}?{urllib.parse.urlencode(params)}", pause=6.5, en_tetes=ENTETES)["items"]
    return items


def main() -> None:
    RESULTATS.mkdir(parents=True, exist_ok=True)
    maintenant = datetime.now(timezone.utc)
    depots: dict[str, dict] = {}
    lots = [(theme, q, chercher(q)) for theme, qs in REQUETES_GITHUB.items() for q in qs]
    lots.append(("reference", "liste de référence", references()))
    for theme, q, items in lots:
        print(f"{theme:11} {q:40} {len(items):3}")
        for it in items:
            nom = it["full_name"]
            if nom in depots:
                depots[nom]["requetes"].add(q)
                depots[nom]["themes"].add(theme)
                continue
            pousse = datetime.fromisoformat(it["pushed_at"].replace("Z", "+00:00"))
            depots[nom] = {
                "depot": nom, "url": it["html_url"], "description": (it.get("description") or "")[:300],
                "etoiles": it["stargazers_count"], "forks": it["forks_count"],
                "issues_ouvertes": it["open_issues_count"], "langage": it.get("language") or "",
                "licence": (it.get("license") or {}).get("spdx_id") or "aucune",
                "archive": it.get("archived", False),
                "cree": it["created_at"][:10], "dernier_push": it["pushed_at"][:10],
                "jours_sans_push": (maintenant - pousse).days,
                "sujets": ";".join(it.get("topics") or []),
                "themes": {theme}, "requetes": {q},
            }
    df = pd.DataFrame(depots.values())
    df["themes"] = df["themes"].map(lambda s: ";".join(sorted(s)))
    df["requetes"] = df["requetes"].map(lambda s: ";".join(sorted(s)))
    # Santé : popularité (log étoiles) pénalisée par l'inactivité (demi-vie d'un an).
    df["score_sante"] = (df["etoiles"].map(math.log10)
                         * 0.5 ** (df["jours_sans_push"] / 365)
                         * (~df["archive"]).astype(float)).round(3)
    df = df.sort_values("score_sante", ascending=False)
    df.to_csv(RESULTATS / "repos.csv", index=False)
    print(f"\n{len(df)} dépôts -> {RESULTATS / 'repos.csv'}")


if __name__ == "__main__":
    main()
