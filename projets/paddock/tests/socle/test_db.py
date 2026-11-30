"""Base Paddock : une sélection copie les bonnes courses, dans le bon ordre ; supprimer une course ne touche qu'elle."""
import pytest
from sqlalchemy import text

from paddock.socle.db import create_schema, get_engine, read_sql, selection, supprimer_course

COURSES = [(1, 2025, "Monza", "2025-09-07"), (2, 2025, "Sakhir", "2025-04-13"), (3, 2024, "Monza", "2024-09-01")]


@pytest.fixture
def base(tmp_path, monkeypatch):
    path = tmp_path / "paddock.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{path}")
    engine = get_engine()
    create_schema(engine)
    with engine.begin() as conn:
        for sk, year, circuit, date in COURSES:
            conn.execute(text("INSERT INTO sessions VALUES (:sk, :sk, :y, :c, 'X', :d, 50)"),
                         {"sk": sk, "y": year, "c": circuit, "d": date})
            conn.execute(text("INSERT INTO drivers VALUES (:sk, 4, 'NOR', 'Lando Norris', 'McLaren')"), {"sk": sk})
    return engine


def test_selection_keeps_one_season_in_calendar_order(base):
    sel = selection(2025)
    assert set(read_sql(sel, "SELECT circuit FROM sessions")["circuit"]) == {"Sakhir", "Monza"}
    # sessions est rangée par clé (INTEGER PRIMARY KEY) ; l'ordre d'insertion se voit dans les autres tables.
    assert list(read_sql(sel, "SELECT session_key FROM drivers ORDER BY rowid")["session_key"]) == [2, 1]


def test_selection_follows_requested_order(base):
    sel = selection(2025, ["Monza", "Sakhir"])
    assert list(read_sql(sel, "SELECT session_key FROM drivers ORDER BY rowid")["session_key"]) == [1, 2]


def test_selection_names_missing_races(base):
    with pytest.raises(ValueError, match="Spa"):
        selection(2025, ["Monza", "Spa"])


def test_selection_to_file_replaces_previous_copy(base, tmp_path):
    path = tmp_path / "copie.db"
    selection(2025, ["Monza"], path)
    copy = selection(2025, ["Sakhir"], path)
    assert list(read_sql(copy, "SELECT circuit FROM sessions")["circuit"]) == ["Sakhir"]


def test_supprimer_course_only_removes_that_race(base):
    with base.begin() as conn:
        supprimer_course(conn, 1)
    assert list(read_sql(base, "SELECT session_key FROM sessions ORDER BY session_key")["session_key"]) == [2, 3]
    assert list(read_sql(base, "SELECT session_key FROM drivers ORDER BY session_key")["session_key"]) == [2, 3]
