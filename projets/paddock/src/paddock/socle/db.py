from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.pool import StaticPool

from .config import SQL_DIR, database_url

# Tables qui portent une course (session_key), parents d'abord : ordre de copie ; l'ordre inverse sert à supprimer.
TABLES = ("sessions", "drivers", "stints", "pit_stops", "race_control", "laps", "telemetry",
          "weather", "results", "lap_conditions", "etl_checks", "circuit_trace")

# Colonnes ajoutées après coup : le schéma ne fait jamais de DROP, une base existante les reçoit par ALTER TABLE.
COLONNES_AJOUTEES = {"drivers": {"team_colour": "TEXT"}, "circuit_trace": {"repris_de": "INTEGER"}}


def _engine(url: str, **kwargs) -> Engine:
    engine = create_engine(url, **kwargs)
    if engine.dialect.name == "sqlite":
        @event.listens_for(engine, "connect")
        def _fk_on(dbapi_conn, _):
            dbapi_conn.execute("PRAGMA foreign_keys = ON")
    return engine


def get_engine(chemin: Path | None = None) -> Engine:
    """La base Paddock (data/paddock.db par défaut), qui garde toutes les courses chargées, ou la base chemin."""
    url = f"sqlite:///{chemin}" if chemin else database_url()
    if url.startswith("sqlite:///"):
        Path(url.removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
    return _engine(url)


def chemin_base() -> Path:
    return Path(database_url().removeprefix("sqlite:///"))


def split_statements(sql: str) -> list[str]:
    """Découpe un script en instructions (les commentaires -- sont retirés)."""
    lines = [line.split("--", 1)[0] for line in sql.splitlines()]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def create_schema(engine: Engine) -> None:
    sql = (SQL_DIR / "schema.sql").read_text()
    with engine.begin() as conn:
        for stmt in split_statements(sql):
            conn.execute(text(stmt))
        for table, colonnes in COLONNES_AJOUTEES.items():
            presentes = {r[1] for r in conn.exec_driver_sql(f"PRAGMA table_info({table})")}
            for nom, type_ in colonnes.items():
                if nom not in presentes:
                    conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {nom} {type_}")


def read_sql(engine: Engine, sql: str, **params) -> pd.DataFrame:
    with engine.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params)


def supprimer_course(conn: Connection, session_key: int) -> None:
    for table in reversed(TABLES):
        conn.execute(text(f"DELETE FROM {table} WHERE session_key = :sk"), {"sk": session_key})


def selection(annee: int, circuits: list[str] | None = None, chemin: Path | None = None) -> Engine:
    """Copie des courses choisies dans une base à part (en mémoire, ou dans chemin), au format habituel.

    Les analyses supposent une saison et une course par circuit : elles tournent sur cette copie, sans filtre
    à ajouter dans leurs requêtes. Ordre des courses : celui de circuits, sinon le calendrier. Dans chaque
    table, les lignes gardent leur ordre d'insertion, comme dans les bases d'origine de chaque projet.
    """
    source = chemin_base()
    if not source.exists():
        raise FileNotFoundError(f"Base absente ({source}). Chargez d'abord des courses : python -m paddock charger")
    present = read_sql(get_engine(), "SELECT session_key, circuit FROM sessions WHERE year = :y ORDER BY date_start",
                       y=annee)
    if circuits is None:
        keys = list(present["session_key"])
    else:
        by_circuit = dict(zip(present["circuit"], present["session_key"]))
        missing = [c for c in circuits if c not in by_circuit]
        if missing:
            raise ValueError(f"Courses {annee} absentes de la base : {', '.join(missing)}. "
                             f"Chargez-les : python -m paddock charger --saison {annee} --courses {' '.join(missing)}")
        keys = [by_circuit[c] for c in circuits]
    return copie(keys, chemin)


def copie(keys: list[int], chemin: Path | None = None, source: Path | None = None) -> Engine:
    """Copie des courses keys (session_key) de source (la base Paddock par défaut), en mémoire ou dans chemin."""
    source = source or chemin_base()
    if chemin is None:
        # Une seule connexion, pour que la base en mémoire survive ; partagée entre fils (Streamlit), en lecture.
        target = _engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    else:
        Path(chemin).unlink(missing_ok=True)
        target = get_engine(chemin)
    create_schema(target)
    with target.connect() as conn:
        conn.exec_driver_sql("ATTACH DATABASE ? AS src", (str(source),))
        for table in TABLES:
            # Colonnes communes, nommées : la source peut dater d'avant une colonne ou une table ajoutée.
            cols = [r[1] for r in conn.exec_driver_sql(f"PRAGMA src.table_info({table})")]
            if not cols:
                continue
            liste = ", ".join(cols)
            for sk in keys:
                conn.exec_driver_sql(f"INSERT INTO {table} ({liste}) SELECT {liste} FROM src.{table} "
                                     "WHERE session_key = ? ORDER BY rowid", (int(sk),))
        conn.commit()
        conn.exec_driver_sql("DETACH DATABASE src")
    return target
