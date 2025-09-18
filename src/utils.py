import sqlite3
import sqlite3
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import os


def read_sensor_data(db_path: str):
    """Lê tabelas `sensor_readings` e `failures` de um SQLite local.

    Retorna: (df_readings, df_failures)
    """
    conn = sqlite3.connect(db_path)
    df_readings = pd.read_sql_query('SELECT * FROM sensor_readings', conn)
    df_failures = pd.read_sql_query('SELECT * FROM failures', conn)
    conn.close()
    return df_readings, df_failures


def create_db_indexes(sqlite_db: str):
    """Cria índices úteis no banco SQLite para acelerar consultas exploratórias."""
    conn = sqlite3.connect(sqlite_db)
    cur = conn.cursor()
    try:
        cur.execute('CREATE INDEX IF NOT EXISTS idx_readings_machine_cycle ON sensor_readings(machine_id, cycle)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_readings_cycle ON sensor_readings(cycle)')
        cur.execute('CREATE INDEX IF NOT EXISTS idx_failures_machine ON failures(machine_id)')
        conn.commit()
    finally:
        conn.close()


def aggregate_features(df_readings: pd.DataFrame):
    """Agrega features por `machine_id` (média, std, max) e retorna DataFrame limpo."""
    df = df_readings.copy()
    agg = df.groupby('machine_id').agg({
        'vibration': ['mean', 'std', 'max'],
        'temperature': ['mean', 'std', 'max'],
        'current': ['mean', 'std', 'max'],
        'pressure': ['mean', 'std']
    })
    agg.columns = ['_'.join(col).strip() for col in agg.columns.values]
    agg = agg.reset_index()
    return agg


def add_time_features(df_readings: pd.DataFrame):
    """Adiciona recursos temporais úteis: ciclo relativo, diffs e rolling stats por máquina."""
    df = df_readings.copy()
    df = df.sort_values(['machine_id', 'cycle'])
    df['cycle_diff'] = df.groupby('machine_id')['cycle'].diff().fillna(0)
    features = ['vibration', 'temperature', 'current', 'pressure']
    for f in features:
        df[f + '_diff'] = df.groupby('machine_id')[f].diff().fillna(0)
        df[f + '_rolling_mean_3'] = df.groupby('machine_id')[f].rolling(3, min_periods=1).mean().reset_index(level=0, drop=True)
        df[f + '_rolling_std_3'] = df.groupby('machine_id')[f].rolling(3, min_periods=1).std().reset_index(level=0, drop=True).fillna(0)
    return df


def normalize_per_machine(df_readings: pd.DataFrame, features=None):
    """Normaliza (z-score) recursos por máquina. Retorna novo DataFrame e o dicionário de scalers."""
    if features is None:
        features = ['vibration', 'temperature', 'current', 'pressure']
    df = df_readings.copy()
    scalers = {}
    out = []
    for m, g in df.groupby('machine_id'):
        scaler = StandardScaler()
        g2 = g.copy()
        g2[features] = scaler.fit_transform(g2[features])
        scalers[m] = scaler
        out.append(g2)
    df_norm = pd.concat(out).sort_index()
    return df_norm, scalers


def build_sliding_windows(df_readings: pd.DataFrame, df_failures: pd.DataFrame, window=20, step=1, features=None):
    """Constrói matrizes X, y usando janelas deslizantes por máquina.

    X: (n_samples, window, n_features)
    y: (n_samples,) tempo até falha (ou ciclo de falha)
    """
    if features is None:
        features = ['vibration', 'temperature', 'current', 'pressure']
    machines = sorted(df_readings['machine_id'].unique())
    failure_map = df_failures.set_index('machine_id')['cycle'].to_dict() if not df_failures.empty else {}
    X_list = []
    y_list = []
    for m in machines:
        rows = df_readings[df_readings['machine_id'] == m].sort_values('cycle')
        arr = rows[features].values.astype(np.float32)
        n = arr.shape[0]
        for start in range(0, max(1, n - window + 1), step):
            win = arr[start:start + window]
            if win.shape[0] < window:
                pad = np.zeros((window - win.shape[0], arr.shape[1]), dtype=np.float32)
                win = np.vstack([pad, win])
            X_list.append(win)
            # label: cycles until failure from the last cycle in window
            last_cycle = rows['cycle'].iloc[min(start + window - 1, n - 1)]
            failure_cycle = failure_map.get(m, rows['cycle'].max())
            y_list.append(float(failure_cycle - last_cycle))
    X = np.stack(X_list) if X_list else np.zeros((0, window, len(features)), dtype=np.float32)
    y = np.array(y_list, dtype=np.float32)
    return X, y


def save_aggregates_csv(df_agg: pd.DataFrame, out_path: str = 'db/aggregates.csv'):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    df_agg.to_csv(out_path, index=False)
    return out_path
