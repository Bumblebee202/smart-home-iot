import sqlite3
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS devices (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS readings (
    id INTEGER PRIMARY KEY,
    device_id INTEGER NOT NULL REFERENCES devices(id),
    timestamp TEXT NOT NULL,
    indoor_temperature REAL,
    outdoor_temperature REAL,
    illuminance REAL,
    motion_detected INTEGER CHECK (motion_detected IN (0, 1)),
    heating_enabled INTEGER CHECK (heating_enabled IN (0, 1)),
    lighting_enabled INTEGER CHECK (lighting_enabled IN (0, 1)),
    power_w REAL,
    energy_kwh REAL,
    source TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_readings_device_time ON readings(device_id, timestamp);
"""


def connect(path: str):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.executescript(SCHEMA)
    connection.execute("INSERT OR IGNORE INTO devices (id, name) VALUES (1, 'room-1')")
    return connection


def insert(connection, row):
    fields = ("timestamp", "indoor_temperature", "outdoor_temperature", "illuminance",
              "motion_detected", "heating_enabled", "lighting_enabled", "power_w",
              "energy_kwh", "source")
    values = [row.get(k) for k in fields]
    connection.execute(
        "INSERT INTO readings (device_id, " + ", ".join(fields) + ") VALUES (1, " + ", ".join("?" for _ in fields) + ")",
        values,
    )
