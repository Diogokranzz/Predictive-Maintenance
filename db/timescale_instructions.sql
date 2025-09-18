-- TimescaleDB / Postgres setup instructions
-- 1) Criar database e user
-- CREATE DATABASE pm_db;
-- CREATE USER pm_user WITH ENCRYPTED PASSWORD 'yourpassword';
-- GRANT ALL PRIVILEGES ON DATABASE pm_db TO pm_user;

-- 2) Criar tabelas (exemplo)
CREATE TABLE IF NOT EXISTS machines (
    machine_id INTEGER PRIMARY KEY,
    model TEXT,
    install_date TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sensor_readings (
    id SERIAL PRIMARY KEY,
    machine_id INTEGER,
    cycle INTEGER,
    timestamp TIMESTAMP,
    vibration DOUBLE PRECISION,
    temperature DOUBLE PRECISION,
    current DOUBLE PRECISION,
    pressure DOUBLE PRECISION
);

CREATE TABLE IF NOT EXISTS failures (
    id SERIAL PRIMARY KEY,
    machine_id INTEGER,
    cycle INTEGER,
    failure INTEGER DEFAULT 0
);

-- 3) Ativar extensão TimescaleDB e criar hypertable
-- CREATE EXTENSION IF NOT EXISTS timescaledb;
-- SELECT create_hypertable('sensor_readings', 'timestamp');
