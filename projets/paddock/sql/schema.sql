-- Schéma de la base Paddock (SQLite). Rien n'est jamais effacé ici : recharger une course remplace
-- seulement ses lignes (socle/db.py, supprimer_course), et la base grandit course après course.


-- Une ligne par course chargée.
CREATE TABLE IF NOT EXISTS sessions (
    session_key   INTEGER PRIMARY KEY,
    meeting_key   INTEGER NOT NULL,
    year          INTEGER NOT NULL CHECK (year >= 2023),
    circuit       TEXT    NOT NULL,
    country       TEXT    NOT NULL,
    date_start    TEXT    NOT NULL,
    total_laps    INTEGER NOT NULL CHECK (total_laps > 0)
);

CREATE TABLE IF NOT EXISTS drivers (
    session_key   INTEGER NOT NULL REFERENCES sessions (session_key),
    driver_number INTEGER NOT NULL,
    acronym       TEXT    NOT NULL,
    full_name     TEXT,
    team          TEXT,
    team_colour   TEXT,                           -- couleur de l'écurie (hexadécimal OpenF1, sans #)
    PRIMARY KEY (session_key, driver_number)
);

-- Relais : un train de pneus entre deux arrêts.
CREATE TABLE IF NOT EXISTS stints (
    session_key       INTEGER NOT NULL,
    driver_number     INTEGER NOT NULL,
    stint_number      INTEGER NOT NULL CHECK (stint_number >= 1),
    compound          TEXT    NOT NULL
        CHECK (compound IN ('SOFT', 'MEDIUM', 'HARD', 'INTERMEDIATE', 'WET', 'UNKNOWN')),
    lap_start         INTEGER NOT NULL CHECK (lap_start >= 1),
    lap_end           INTEGER NOT NULL,
    tyre_age_at_start INTEGER NOT NULL CHECK (tyre_age_at_start >= 0),
    PRIMARY KEY (session_key, driver_number, stint_number),
    FOREIGN KEY (session_key, driver_number) REFERENCES drivers (session_key, driver_number),
    CHECK (lap_end >= lap_start)
);

CREATE TABLE IF NOT EXISTS pit_stops (
    session_key     INTEGER NOT NULL,
    driver_number   INTEGER NOT NULL,
    lap_number      INTEGER NOT NULL,
    lane_duration_s REAL CHECK (lane_duration_s > 0),
    stop_duration_s REAL CHECK (stop_duration_s >= 0),
    PRIMARY KEY (session_key, driver_number, lap_number),
    FOREIGN KEY (session_key, driver_number) REFERENCES drivers (session_key, driver_number)
);

-- Messages de la direction de course, utilisés par le nettoyage.
CREATE TABLE IF NOT EXISTS race_control (
    session_key INTEGER NOT NULL REFERENCES sessions (session_key),
    msg_id      INTEGER NOT NULL,
    date        TEXT    NOT NULL,
    lap_number  INTEGER,
    category    TEXT,
    flag        TEXT,
    scope       TEXT,
    sector      INTEGER,
    message     TEXT    NOT NULL,
    PRIMARY KEY (session_key, msg_id)
);

-- Une ligne par tour et par pilote, enrichie par le nettoyage (cleaning.py).
CREATE TABLE IF NOT EXISTS laps (
    session_key    INTEGER NOT NULL,
    driver_number  INTEGER NOT NULL,
    lap_number     INTEGER NOT NULL CHECK (lap_number >= 1),
    date_start     TEXT,
    lap_time_s     REAL CHECK (lap_time_s > 0),
    s1_s           REAL,
    s2_s           REAL,
    s3_s           REAL,
    speed_trap_kmh REAL,
    stint_number   INTEGER,
    compound       TEXT,
    tyre_age       INTEGER CHECK (tyre_age >= 0),
    is_pit_out_lap INTEGER NOT NULL DEFAULT 0 CHECK (is_pit_out_lap IN (0, 1)),
    is_pit_in_lap  INTEGER NOT NULL DEFAULT 0 CHECK (is_pit_in_lap IN (0, 1)),
    track_status   TEXT    NOT NULL DEFAULT 'GREEN'
        CHECK (track_status IN ('GREEN', 'YELLOW', 'VSC', 'SC', 'RED')),
    gap_ahead_s    REAL,
    is_clean       INTEGER NOT NULL DEFAULT 0 CHECK (is_clean IN (0, 1)),
    exclusion      TEXT,
    PRIMARY KEY (session_key, driver_number, lap_number),
    FOREIGN KEY (session_key, driver_number) REFERENCES drivers (session_key, driver_number),
    FOREIGN KEY (session_key, driver_number, stint_number)
        REFERENCES stints (session_key, driver_number, stint_number)
);

-- Télémétrie limitée au tour le plus rapide (drapeau vert) de chaque pilote, ~3,7 Hz.
CREATE TABLE IF NOT EXISTS telemetry (
    session_key   INTEGER NOT NULL,
    driver_number INTEGER NOT NULL,
    lap_number    INTEGER NOT NULL,
    sample_idx    INTEGER NOT NULL,
    t_s           REAL    NOT NULL CHECK (t_s >= 0),
    distance_m    REAL    NOT NULL CHECK (distance_m >= 0),
    sector        INTEGER NOT NULL CHECK (sector IN (1, 2, 3)),
    speed_kmh     REAL,
    throttle_pct  REAL CHECK (throttle_pct BETWEEN 0 AND 100),
    brake_on      INTEGER CHECK (brake_on IN (0, 1)),
    drs           INTEGER,                        -- code brut ; >= 10 = aileron ouvert
    gear          INTEGER CHECK (gear BETWEEN 0 AND 8),
    rpm           INTEGER,
    PRIMARY KEY (session_key, driver_number, lap_number, sample_idx),
    FOREIGN KEY (session_key, driver_number, lap_number)
        REFERENCES laps (session_key, driver_number, lap_number)
);

-- Index pensés pour les requêtes de sql/queries/ et le modèle.
CREATE INDEX IF NOT EXISTS idx_laps_clean_compound ON laps (session_key, is_clean, compound, tyre_age);
CREATE INDEX IF NOT EXISTS idx_laps_session_lap    ON laps (session_key, lap_number);
CREATE INDEX IF NOT EXISTS idx_stints_compound     ON stints (session_key, compound);
CREATE INDEX IF NOT EXISTS idx_telemetry_sector    ON telemetry (session_key, driver_number, sector);

-- Tables d'enrichissement (météo, classement, conditions par tour, contrôles), utilisées par le tableau de bord.


-- Mesures météo validées (environ une par minute), valeurs hors plage remplacées par NULL.
CREATE TABLE IF NOT EXISTS weather (
    session_key        INTEGER NOT NULL REFERENCES sessions (session_key),
    date               TEXT    NOT NULL,
    air_temp_c         REAL CHECK (air_temp_c BETWEEN -10 AND 50),
    track_temp_c       REAL CHECK (track_temp_c BETWEEN 5 AND 70),
    humidity_pct       REAL CHECK (humidity_pct BETWEEN 0 AND 100),
    pressure_hpa       REAL CHECK (pressure_hpa BETWEEN 800 AND 1100),
    wind_speed_ms      REAL CHECK (wind_speed_ms BETWEEN 0 AND 40),
    wind_direction_deg REAL CHECK (wind_direction_deg BETWEEN 0 AND 360),
    rainfall           INTEGER CHECK (rainfall IN (0, 1)),
    PRIMARY KEY (session_key, date)
);

-- Classement officiel OpenF1, contrôle des positions recalculées.
CREATE TABLE IF NOT EXISTS results (
    session_key    INTEGER NOT NULL,
    driver_number  INTEGER NOT NULL,
    position       INTEGER CHECK (position >= 1),
    number_of_laps INTEGER CHECK (number_of_laps >= 0),
    status         TEXT    NOT NULL CHECK (status IN ('FINISHED', 'DNF', 'DNS', 'DSQ')),
    points         REAL    CHECK (points >= 0),
    PRIMARY KEY (session_key, driver_number),
    FOREIGN KEY (session_key, driver_number) REFERENCES drivers (session_key, driver_number)
);

-- Une ligne par tour : position et écart recalculés aux passages sur la ligne, météo au milieu du tour.
CREATE TABLE IF NOT EXISTS lap_conditions (
    session_key     INTEGER NOT NULL,
    driver_number   INTEGER NOT NULL,
    lap_number      INTEGER NOT NULL,
    lap_end         TEXT,
    timing_repaired INTEGER NOT NULL DEFAULT 0 CHECK (timing_repaired IN (0, 1)),
    position        INTEGER CHECK (position >= 1),
    gap_to_leader_s REAL    CHECK (gap_to_leader_s >= 0),
    air_temp_c      REAL,
    track_temp_c    REAL,
    humidity_pct    REAL,
    wind_speed_ms   REAL,
    rain            INTEGER CHECK (rain IN (0, 1)),
    weather_status  TEXT    NOT NULL CHECK (weather_status IN ('measured', 'interpolated', 'missing')),
    PRIMARY KEY (session_key, driver_number, lap_number),
    FOREIGN KEY (session_key, driver_number, lap_number)
        REFERENCES laps (session_key, driver_number, lap_number)
);

-- Résultats des contrôles de cohérence de l'ETL, affichés dans le tableau de bord.
CREATE TABLE IF NOT EXISTS etl_checks (
    session_key INTEGER NOT NULL REFERENCES sessions (session_key),
    check_name  TEXT    NOT NULL,
    status      TEXT    NOT NULL CHECK (status IN ('ok', 'warning', 'fail')),
    value       REAL,
    detail      TEXT    NOT NULL,
    PRIMARY KEY (session_key, check_name)
);

-- Tracé du circuit : positions OpenF1 (x, y, non géoréférencées) et vitesse le long du tour le plus rapide.
CREATE TABLE IF NOT EXISTS circuit_trace (
    session_key INTEGER NOT NULL REFERENCES sessions (session_key),
    sample_idx  INTEGER NOT NULL,
    x           REAL    NOT NULL,
    y           REAL    NOT NULL,
    speed_kmh   REAL,
    repris_de   INTEGER,                          -- saison d'origine si le tracé vient d'une autre course du circuit
    PRIMARY KEY (session_key, sample_idx)
);

CREATE INDEX IF NOT EXISTS idx_weather_date       ON weather (session_key, date);
CREATE INDEX IF NOT EXISTS idx_conditions_lap     ON lap_conditions (session_key, lap_number);
