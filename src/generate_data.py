import sqlite3
import random
import argparse
import os
from datetime import datetime, timedelta


def create_schema(conn, schema_path=None):
    if schema_path and os.path.exists(schema_path):
        with open(schema_path, 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
    else:
        conn.executescript('''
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
            pressure REAL
        );
        CREATE TABLE IF NOT EXISTS failures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id INTEGER,
            cycle INTEGER,
            failure INTEGER DEFAULT 0
        );
        ''')


def generate_machine_profiles(n_machines):
    models = ['A', 'B', 'C']
    profiles = []
    for i in range(1, n_machines + 1):
        profiles.append((i, random.choice(models), datetime.utcnow().isoformat()))
    return profiles


def generate_sensor_sequence(machine_id, n_cycles, failure_cycle=None):
    base_vibration = random.uniform(0.2, 0.8)
    base_temp = random.uniform(40, 80)
    base_current = random.uniform(5, 15)
    base_pressure = random.uniform(1, 3)

    rows = []
    ts = datetime.utcnow()
    for cycle in range(1, n_cycles + 1):
        vibration = base_vibration + 0.001 * cycle + random.gauss(0, 0.02)
        temperature = base_temp + 0.02 * cycle + random.gauss(0, 0.5)
        current = base_current + 0.01 * cycle + random.gauss(0, 0.2)
        pressure = base_pressure + random.gauss(0, 0.05)

        rows.append((machine_id, cycle, (ts + timedelta(seconds=cycle)).isoformat(),
                     vibration, temperature, current, pressure))

    return rows


def main(db, n_machines=20, n_cycles=100, schema_path=None):
    conn = sqlite3.connect(db)
    create_schema(conn, schema_path)
    cur = conn.cursor()

    machines = generate_machine_profiles(n_machines)
    cur.executemany('INSERT OR REPLACE INTO machines (machine_id, model, install_date) VALUES (?,?,?)', machines)

    failure_rows = []
    reading_rows = []
    for m_id, _, _ in machines:
        if random.random() < 0.3:
            fail_cycle = random.randint(int(n_cycles*0.6), n_cycles)
        else:
            fail_cycle = None

        seq = generate_sensor_sequence(m_id, n_cycles, fail_cycle)
        reading_rows.extend(seq)

        if fail_cycle:
            failure_rows.append((m_id, fail_cycle, 1))

    cur.executemany('''INSERT INTO sensor_readings (machine_id, cycle, timestamp, vibration, temperature, current, pressure)
                    VALUES (?,?,?,?,?,?,?)''', reading_rows)

    if failure_rows:
        cur.executemany('INSERT INTO failures (machine_id, cycle, failure) VALUES (?,?,?)', failure_rows)

    conn.commit()
    conn.close()
    print(f'Gerado DB em {db} com {n_machines} máquinas e {n_cycles} ciclos')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='db/data.sqlite')
    parser.add_argument('--n_machines', type=int, default=20)
    parser.add_argument('--n_cycles', type=int, default=100)
    parser.add_argument('--schema', default='db/schema.sql')
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.db), exist_ok=True)
    main(args.db, args.n_machines, args.n_cycles, args.schema)
import sqlite3
import random
import argparse
import os
from datetime import datetime, timedelta


def create_schema(conn, schema_path=None):
    if schema_path and os.path.exists(schema_path):
        with open(schema_path, 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
    else:

        conn.executescript('''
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
            pressure REAL
        );
        CREATE TABLE IF NOT EXISTS failures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id INTEGER,
            cycle INTEGER,
            failure INTEGER DEFAULT 0
        );
        ''')


def generate_machine_profiles(n_machines):
    models = ['A', 'B', 'C']
    profiles = []
    for i in range(1, n_machines + 1):
        profiles.append((i, random.choice(models), datetime.utcnow().isoformat()))
    return profiles


def generate_sensor_sequence(machine_id, n_cycles, failure_cycle=None):
    base_vibration = random.uniform(0.2, 0.8)
    base_temp = random.uniform(40, 80)
    base_current = random.uniform(5, 15)
    base_pressure = random.uniform(1, 3)

    rows = []
    ts = datetime.utcnow()
    for cycle in range(1, n_cycles + 1):
        # drift and noise
        vibration = base_vibration + 0.001 * cycle + random.gauss(0, 0.02)
        temperature = base_temp + 0.02 * cycle + random.gauss(0, 0.5)
        current = base_current + 0.01 * cycle + random.gauss(0, 0.2)
        pressure = base_pressure + random.gauss(0, 0.05)

        rows.append((machine_id, cycle, (ts + timedelta(seconds=cycle)).isoformat(),
                     vibration, temperature, current, pressure))

    return rows


def main(db, n_machines=20, n_cycles=100, schema_path=None):
    conn = sqlite3.connect(db)
    create_schema(conn, schema_path)
    cur = conn.cursor()

    machines = generate_machine_profiles(n_machines)
    cur.executemany('INSERT OR REPLACE INTO machines (machine_id, model, install_date) VALUES (?,?,?)', machines)

    failure_rows = []
    reading_rows = []
    for m_id, _, _ in machines:
        # choose a random failure cycle or None
        if random.random() < 0.3:
            fail_cycle = random.randint(int(n_cycles*0.6), n_cycles)
        else:
            fail_cycle = None

        seq = generate_sensor_sequence(m_id, n_cycles, fail_cycle)
        reading_rows.extend(seq)

        if fail_cycle:
            failure_rows.append((m_id, fail_cycle, 1))

    cur.executemany('''INSERT INTO sensor_readings (machine_id, cycle, timestamp, vibration, temperature, current, pressure)
                    VALUES (?,?,?,?,?,?,?)''', reading_rows)

    if failure_rows:
        cur.executemany('INSERT INTO failures (machine_id, cycle, failure) VALUES (?,?,?)', failure_rows)

    conn.commit()
    conn.close()
    print(f'Gerado DB em {db} com {n_machines} máquinas e {n_cycles} ciclos')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='db/data.sqlite')
    parser.add_argument('--n_machines', type=int, default=20)
    parser.add_argument('--n_cycles', type=int, default=100)
    parser.add_argument('--schema', default='db/schema.sql')
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.db), exist_ok=True)
    main(args.db, args.n_machines, args.n_cycles, args.schema)
