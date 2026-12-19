"""Collecte des papiers : arXiv (prépublications) + OpenAlex (revues, citations, références).

    python -m veille.papiers

Écrit dans resultats/veille/ :
- papiers.csv : tout le corpus filtré, avec citations globales, citations locales et score ;
- liens.csv : qui cite qui à l'intérieur du corpus (graphe de citations local) ;
- papiers.md : les classements lisibles (les plus repris, les fondateurs du corpus, les montants).

« Repris dans d'autres recherches » se mesure de deux façons :
- citations globales (OpenAlex cited_by_count) : notoriété générale, biaisée vers les vieux papiers ;
- citations locales : nombre de papiers DU CORPUS qui le citent. C'est la mesure la plus utile
  ici, car elle dit ce que les chercheurs du sujet réutilisent réellement.
"""
import math
import re
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import date

import pandas as pd

from .config import (ANNEE_MIN, CATEGORIES_ARXIV, MOTS_FINANCE, PAPIERS_PAR_REQUETE_ARXIV,
                     PAPIERS_PAR_REQUETE_OPENALEX, RESULTATS, THEMES)
from .http import obtenir

OPENALEX = "https://api.openalex.org/works"
ARXIV = "https://export.arxiv.org/api/query"
CHAMPS = ("id,doi,title,publication_year,cited_by_count,referenced_works,authorships,"
          "primary_location,locations,abstract_inverted_index,type,counts_by_year")
ATOM = {"a": "http://www.w3.org/2005/Atom"}
ANNEE = date.today().year


# ---------- arXiv ----------

def requete_arxiv(texte: str) -> str:
    mots = " AND ".join(f"abs:{m}" for m in texte.split())
    cats = " OR ".join(f"cat:{c}" for c in CATEGORIES_ARXIV)
    return f"({mots}) AND ({cats})"


def chercher_arxiv(texte: str) -> list[dict]:
    params = {"search_query": requete_arxiv(texte), "start": 0,
              "max_results": PAPIERS_PAR_REQUETE_ARXIV, "sortBy": "relevance"}
    xml = obtenir(f"{ARXIV}?{urllib.parse.urlencode(params)}", pause=3.1, json_attendu=False)
    sortie = []
    for e in ET.fromstring(xml).findall("a:entry", ATOM):
        ident = e.findtext("a:id", "", ATOM).rsplit("/abs/", 1)[-1]
        ident = re.sub(r"v\d+$", "", ident)
        sortie.append({
            "arxiv": ident,
            "titre": " ".join(e.findtext("a:title", "", ATOM).split()),
            "resume": " ".join(e.findtext("a:summary", "", ATOM).split()),
            "annee": int(e.findtext("a:published", "0000", ATOM)[:4]),
            "auteurs": ", ".join(a.findtext("a:name", "", ATOM) for a in e.findall("a:author", ATOM)),
        })
    return sortie


# ---------- OpenAlex ----------

def resume_openalex(index: dict | None) -> str:
    if not index:
        return ""
    positions = [(p, mot) for mot, ps in index.items() for p in ps]
    return " ".join(mot for _, mot in sorted(positions))


def arxiv_de(oeuvre: dict) -> str:
    for loc in oeuvre.get("locations") or []:
        url = (loc or {}).get("landing_page_url") or ""
        m = re.search(r"arxiv\.org/abs/([\w.\-/]+?)(v\d+)?$", url)
        if m:
            return m.group(1)
    doi = (oeuvre.get("doi") or "").lower()
    if "10.48550/arxiv." in doi:
        return doi.split("10.48550/arxiv.")[-1]
    return ""


def normaliser(oeuvre: dict) -> dict:
    loc = oeuvre.get("primary_location") or {}
    source = (loc.get("source") or {}).get("display_name") or ""
    auteurs = [a["author"]["display_name"] for a in oeuvre.get("authorships") or [] if a.get("author")]
    return {
        "openalex": [oeuvre["id"].rsplit("/", 1)[-1]],
        "doi": (oeuvre.get("doi") or "").replace("https://doi.org/", ""),
        "arxiv": arxiv_de(oeuvre),
        "titre": oeuvre.get("title") or "",
        "resume": resume_openalex(oeuvre.get("abstract_inverted_index")),
        "annee": oeuvre.get("publication_year") or 0,
        "auteurs": ", ".join(auteurs[:6]) + (" et al." if len(auteurs) > 6 else ""),
        "source": source,
        "citations": oeuvre.get("cited_by_count") or 0,
        "references": [r.rsplit("/", 1)[-1] for r in oeuvre.get("referenced_works") or []],
        "citations_2ans": sum(c["cited_by_count"] for c in oeuvre.get("counts_by_year") or []
                              if c["year"] >= ANNEE - 1),
    }


def chercher_openalex(texte: str) -> list[dict]:
    params = {"search": texte, "per-page": PAPIERS_PAR_REQUETE_OPENALEX, "select": CHAMPS,
              "filter": f"publication_year:>{ANNEE_MIN - 1},type:article|preprint|review|book-chapter"}
    data = obtenir(f"{OPENALEX}?{urllib.parse.urlencode(params)}", pause=0.2)
    return [normaliser(o) for o in data["results"]]


def openalex_par_arxiv(identifiants: list[str]) -> dict[str, dict]:
    """arXiv id -> notice OpenAlex, via le DOI arXiv (10.48550/arXiv.<id>)."""
    trouves = {}
    for i in range(0, len(identifiants), 40):
        lot = identifiants[i:i + 40]
        dois = "|".join(f"10.48550/arxiv.{a}" for a in lot)
        params = {"filter": f"doi:{dois}", "per-page": 50, "select": CHAMPS}
        for o in obtenir(f"{OPENALEX}?{urllib.parse.urlencode(params)}", pause=0.2)["results"]:
            n = normaliser(o)
            if n["arxiv"]:
                trouves[n["arxiv"]] = n
    return trouves


# ---------- Fusion, filtre, scores ----------

def cle_titre(titre: str) -> str:
    return re.sub(r"[^a-z0-9]", "", titre.lower())[:90]


def est_finance(p: dict) -> bool:
    texte = f"{p['titre']} {p['resume']}".lower()
    return any(m in texte for m in MOTS_FINANCE)


def fusionner(papiers: list[dict]) -> dict[str, dict]:
    """Une entrée par titre : la prépublication arXiv et la version revue ne font qu'un."""
    corpus: dict[str, dict] = {}
    for p in papiers:
        cle = cle_titre(p["titre"])
        if not cle:
            continue
        if cle not in corpus:
            corpus[cle] = {**p, "openalex": list(p.get("openalex", [])), "themes": set(p["themes"]),
                           "requetes": set(p["requetes"]), "references": set(p.get("references", []))}
            continue
        c = corpus[cle]
        c["themes"] |= p["themes"]
        c["requetes"] |= p["requetes"]
        c["references"] |= set(p.get("references", []))
        c["openalex"] += [o for o in p.get("openalex", []) if o not in c["openalex"]]
        for champ in ("doi", "arxiv", "resume", "source", "auteurs"):
            if not c.get(champ) and p.get(champ):
                c[champ] = p[champ]
        # La version la plus citée porte les citations ; on ne les additionne pas
        # (un même article cité deux fois compterait double).
        if p.get("citations", 0) > c.get("citations", 0):
            c["citations"], c["citations_2ans"] = p["citations"], p.get("citations_2ans", 0)
        if p.get("annee") and (not c.get("annee") or p["annee"] < c["annee"]):
            c["annee"] = p["annee"]
    return corpus


def citations_locales(corpus: dict[str, dict]) -> list[tuple[str, str]]:
    vers_cle = {oa: cle for cle, p in corpus.items() for oa in p["openalex"]}
    liens = set()
    for cle, p in corpus.items():
        for ref in p["references"]:
            cible = vers_cle.get(ref)
            if cible and cible != cle:
                liens.add((cle, cible))
    for p in corpus.values():
        p["citations_locales"] = 0
    for _, cible in liens:
        corpus[cible]["citations_locales"] += 1
    return sorted(liens)


def references_externes(corpus: dict[str, dict], n: int = 60) -> pd.DataFrame:
    """Les papiers les plus cités PAR le corpus mais que les requêtes n'ont pas ramenés.

    C'est souvent là que se trouvent les classiques (Hamilton 1989...) : tout le monde les cite,
    mais leur titre ne contient pas les mots des requêtes.
    """
    internes = {oa for p in corpus.values() for oa in p["openalex"]}
    compte: dict[str, int] = {}
    for p in corpus.values():
        for ref in p["references"]:
            if ref not in internes:
                compte[ref] = compte.get(ref, 0) + 1
    top = sorted(compte.items(), key=lambda kv: -kv[1])[:n]
    notices = {}
    for i in range(0, len(top), 50):
        ids = "|".join(k for k, _ in top[i:i + 50])
        params = {"filter": f"openalex:{ids}", "per-page": 50, "select": CHAMPS}
        for o in obtenir(f"{OPENALEX}?{urllib.parse.urlencode(params)}", pause=0.2)["results"]:
            notices[o["id"].rsplit("/", 1)[-1]] = normaliser(o)
    lignes = []
    for oa, nb in top:
        p = notices.get(oa)
        if p:
            lignes.append({"titre": p["titre"], "auteurs": p["auteurs"], "annee": p["annee"],
                           "source": p["source"], "citations": p["citations"],
                           "citations_par_corpus": nb, "doi": p["doi"], "arxiv": p["arxiv"], "openalex": oa})
    return pd.DataFrame(lignes)


def rang_centile(s: pd.Series) -> pd.Series:
    return s.rank(pct=True, method="average")


def tableau(corpus: dict[str, dict]) -> pd.DataFrame:
    lignes = []
    for cle, p in corpus.items():
        age = max(1, ANNEE - (p.get("annee") or ANNEE) + 1)
        lignes.append({
            "cle": cle, "titre": p["titre"], "auteurs": p.get("auteurs", ""), "annee": p.get("annee"),
            "source": p.get("source", ""), "citations": p.get("citations", 0),
            "citations_par_an": round(p.get("citations", 0) / age, 1),
            "citations_2ans": p.get("citations_2ans", 0),
            "citations_locales": p["citations_locales"],
            "themes": ";".join(sorted(p["themes"])), "nb_requetes": len(p["requetes"]),
            "arxiv": p.get("arxiv", ""), "doi": p.get("doi", ""),
            "openalex": ";".join(p["openalex"]),
        })
        # Les résumés servent au filtre mais ne sont pas republiés (droits des éditeurs) :
        # ils restent dans le cache local.
    df = pd.DataFrame(lignes)
    # Score composite transparent : moyenne de rangs centiles (insensible aux valeurs extrêmes).
    df["score"] = (0.4 * rang_centile(df["citations_locales"])
                   + 0.3 * rang_centile(df["citations"].map(math.log1p))
                   + 0.3 * rang_centile(df["citations_par_an"])).round(3)
    return df.sort_values("score", ascending=False).reset_index(drop=True)


def lien(row) -> str:
    if row["arxiv"]:
        return f"[arXiv:{row['arxiv']}](https://arxiv.org/abs/{row['arxiv']})"
    if row["doi"]:
        return f"[doi](https://doi.org/{row['doi']})"
    return f"[OpenAlex](https://openalex.org/{row['openalex'].split(';')[0]})"


def table_md(df: pd.DataFrame) -> str:
    lignes = ["| # | Papier | Année | Cit. | Cit./an | Cit. locales | Thèmes | Lien |",
              "|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(df.itertuples(index=False), 1):
        r = r._asdict()
        auteurs = r["auteurs"].split(",")[0] + (" et al." if "," in r["auteurs"] else "")
        titre = r["titre"].replace("|", "/")
        lignes.append(f"| {i} | **{titre}** — {auteurs} | {r['annee']} | {r['citations']} | "
                      f"{r['citations_par_an']} | {r['citations_locales']} | {r['themes']} | {lien(r)} |")
    return "\n".join(lignes)


def table_externes(ext: pd.DataFrame) -> str:
    lignes = ["| # | Papier | Année | Cit. totales | Cité par N papiers du corpus | Lien |",
              "|---|---|---|---|---|---|"]
    for i, r in enumerate(ext.to_dict("records"), 1):
        auteurs = r["auteurs"].split(",")[0] + (" et al." if "," in r["auteurs"] else "")
        lignes.append(f"| {i} | **{r['titre'].replace('|', '/')}** — {auteurs} | {r['annee']} | "
                      f"{r['citations']} | {r['citations_par_corpus']} | {lien(r)} |")
    return "\n".join(lignes)


def ecrire_markdown(df: pd.DataFrame, stats: dict, ext: pd.DataFrame) -> None:
    parties = [
        "# Veille papiers — classements",
        "",
        f"Généré le {date.today():%d/%m/%Y} par `python -m veille.papiers`. Corpus : {len(df)} papiers "
        f"après filtre finance ({stats['bruts']} notices brutes, {stats['arxiv']} venant d'arXiv, "
        f"{stats['liens']} liens de citation internes).",
        "",
        "- **Cit.** : citations totales (OpenAlex). **Cit./an** : rapportées à l'âge du papier.",
        "- **Cit. locales** : nombre de papiers du corpus qui le citent — ce que la recherche du sujet réutilise.",
        "- **Score** = 0,4 × rang(cit. locales) + 0,3 × rang(log cit.) + 0,3 × rang(cit./an).",
        "",
        "Ces listes sont un point d'entrée, pas un verdict : un papier très cité peut être cité pour être critiqué.",
        "",
        "## 1. Top 40 au score composite",
        "",
        table_md(df.head(40)),
        "",
        "## 2. Les fondateurs du corpus (les plus cités par les autres papiers du corpus)",
        "",
        table_md(df.sort_values(["citations_locales", "citations"], ascending=False).head(25)),
        "",
        "## 3. Les classiques hors requêtes (très cités par le corpus, absents des résultats de recherche)",
        "",
        table_externes(ext.head(30)),
        "",
        f"## 4. Les montants (publiés depuis {ANNEE - 5}, classés par citations par an)",
        "",
        table_md(df[df["annee"] >= ANNEE - 5].sort_values("citations_par_an", ascending=False).head(25)),
        "",
    ]
    for theme in THEMES:
        sous = df[df["themes"].str.contains(theme)]
        parties += [f"## Thème « {theme} » — top 15", "", table_md(sous.head(15)), ""]
    (RESULTATS / "papiers.md").write_text("\n".join(parties), encoding="utf-8")


def main() -> None:
    RESULTATS.mkdir(parents=True, exist_ok=True)
    bruts: list[dict] = []
    nb_arxiv = 0
    for theme, requetes in THEMES.items():
        for q in requetes:
            trouves_arxiv = chercher_arxiv(q)
            nb_arxiv += len(trouves_arxiv)
            notices = openalex_par_arxiv([p["arxiv"] for p in trouves_arxiv])
            for p in trouves_arxiv:
                n = notices.get(p["arxiv"], {})
                base = {**p, "openalex": [], "citations": 0, "references": [], "citations_2ans": 0}
                fusion = {**base, **{k: v for k, v in n.items() if v}}
                fusion["arxiv"] = p["arxiv"]
                bruts.append({**fusion, "themes": {theme}, "requetes": {q}})
            for p in chercher_openalex(q):
                bruts.append({**p, "themes": {theme}, "requetes": {q}})
            print(f"{theme:12} {q:50} arXiv {len(trouves_arxiv):3}  total {len(bruts)}")

    garde = [p for p in bruts if est_finance(p) and (p.get("annee") or 0) >= ANNEE_MIN]
    corpus = fusionner(garde)
    liens = citations_locales(corpus)
    df = tableau(corpus)
    df.to_csv(RESULTATS / "papiers.csv", index=False)
    pd.DataFrame([(corpus[a]["titre"], corpus[b]["titre"]) for a, b in liens],
                 columns=["citant", "cite"]).to_csv(RESULTATS / "liens.csv", index=False)
    ext = references_externes(corpus)
    ext.to_csv(RESULTATS / "classiques_hors_requetes.csv", index=False)
    ecrire_markdown(df, {"bruts": len(bruts), "arxiv": nb_arxiv, "liens": len(liens)}, ext)
    print(f"\n{len(df)} papiers, {len(liens)} liens internes -> {RESULTATS}")


if __name__ == "__main__":
    main()
