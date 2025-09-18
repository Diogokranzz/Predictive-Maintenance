PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS machines (
    machine_id INTEGER PRIMARY KEY,
    model TEXT,
    install_date TEXT
);

CREATE TABLE IF NOT EXISTS sensor_readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id INTEGER,
    cycle INTEGER,
    timestamp TEXT,
    vibration REAL,
    temperature REAL,
    current REAL,
    pressure REAL,
    FOREIGN KEY(machine_id) REFERENCES machines(machine_id)
);

CREATE TABLE IF NOT EXISTS failures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id INTEGER,
    cycle INTEGER,
    failure INTEGER DEFAULT 0,
    FOREIGN KEY(machine_id) REFERENCES machines(machine_id)
);

PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS machines (
    machine_id INTEGER PRIMARY KEY,
    model TEXT,
    install_date TEXT
);

CREATE TABLE IF NOT EXISTS sensor_readings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id INTEGER,
    cycle INTEGER,
    timestamp TEXT,
    vibration REAL,
    temperature REAL,
    current REAL,
    pressure REAL,
    FOREIGN KEY(machine_id) REFERENCES machines(machine_id)
);

CREATE TABLE IF NOT EXISTS failures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    machine_id INTEGER,
    cycle INTEGER,
    failure INTEGER DEFAULT 0,
    FOREIGN KEY(machine_id) REFERENCES machines(machine_id)
);
