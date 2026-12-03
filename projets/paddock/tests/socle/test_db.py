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
            conn.execute(text("INSERT INTO drivers (session_key, driver_number, acronym, full_name, team) VALUES (:sk, 4, 'NOR', 'Lando Norris', 'McLaren')"), {"sk": sk})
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


def test_old_base_is_migrated_and_still_copies(tmp_path):
    """Une base d'avant la couleur d'écurie et le tracé : la copie marche, la migration ajoute la colonne."""
    from paddock.socle.db import copie, create_schema, get_engine, read_sql
    ancienne = tmp_path / "ancienne.db"
    with get_engine(ancienne).begin() as conn:
        conn.exec_driver_sql("CREATE TABLE sessions (session_key INTEGER PRIMARY KEY, meeting_key INTEGER, year INTEGER,"
                             " circuit TEXT, country TEXT, date_start TEXT, total_laps INTEGER)")
        conn.exec_driver_sql("CREATE TABLE drivers (session_key INTEGER, driver_number INTEGER, acronym TEXT,"
                             " full_name TEXT, team TEXT, PRIMARY KEY (session_key, driver_number))")
        conn.exec_driver_sql("INSERT INTO sessions VALUES (1, 1, 2025, 'Monza', 'Italy', '2025-09-07', 53)")
        conn.exec_driver_sql("INSERT INTO drivers VALUES (1, 4, 'NOR', 'Lando Norris', 'McLaren')")
    c = read_sql(copie([1], source=ancienne), "SELECT acronym, team_colour FROM drivers")
    assert c.to_dict("records") == [{"acronym": "NOR", "team_colour": None}]
    create_schema(get_engine(ancienne))
    assert "team_colour" in read_sql(get_engine(ancienne), "SELECT * FROM drivers").columns
