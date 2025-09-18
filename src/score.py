import argparse
import os
import sqlite3
from datetime import datetime

import joblib
import pandas as pd

from src.compute_aggregates import compute_and_save


def load_aggregates(sqlite_db: str):
    conn = sqlite3.connect(sqlite_db)
    try:
        df = pd.read_sql_query('SELECT * FROM machine_aggregates', conn)
        if df.empty:
           
            conn.close()
            compute_and_save(sqlite_db=sqlite_db, out_csv='db/aggregates.csv', to_sqlite=True)
            conn = sqlite3.connect(sqlite_db)
            df = pd.read_sql_query('SELECT * FROM machine_aggregates', conn)
    except Exception:
        conn.close()
        compute_and_save(sqlite_db=sqlite_db, out_csv='db/aggregates.csv', to_sqlite=True)
        conn = sqlite3.connect(sqlite_db)
        df = pd.read_sql_query('SELECT * FROM machine_aggregates', conn)
    finally:
        conn.close()
    return df


def compute_risk_score(preds):
   
    pmin = float(preds.min())
    pmax = float(preds.max())
    if pmax == pmin:
        return pd.Series([0.5] * len(preds))
    norm = (preds - pmin) / (pmax - pmin)
    risk = 1.0 - norm
    return pd.Series(risk)


def score_and_persist(sqlite_db: str, model_path: str, out_csv: str = None, write_sqlite: bool = True, model_version: str = None):
    os.makedirs(os.path.dirname(out_csv) if out_csv else 'predictions', exist_ok=True)

    df_agg = load_aggregates(sqlite_db)
    if df_agg.empty:
        print('Nenhum aggregate disponível para scoring.')
        return

    X = df_agg.drop(columns=['machine_id'], errors='ignore')

    model = joblib.load(model_path)
    preds = pd.Series(model.predict(X), name='predicted_ttf')

    risk = compute_risk_score(preds)

    created_at = datetime.utcnow().isoformat() + 'Z'
    score_date = created_at[:10]
    mv = model_version if model_version else os.path.basename(model_path)

    df_out = pd.DataFrame({
        'machine_id': df_agg['machine_id'],
        'predicted_ttf': preds,
        'risk_score': risk,
        'model_version': mv,
        'created_at': created_at,
        'score_date': score_date
    })

    if write_sqlite:
        conn = sqlite3.connect(sqlite_db)
        cur = conn.cursor()
       
        cur.execute('''
        CREATE TABLE IF NOT EXISTS predictions_v2 (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            machine_id INTEGER,
            predicted_ttf REAL,
            risk_score REAL,
            model_version TEXT,
            created_at TEXT,
            score_date TEXT,
            UNIQUE(machine_id, score_date)
        );
        ''')
        conn.commit()

        
        rows = df_out.to_dict(orient='records')
        for r in rows:
            cur.execute(
                '''INSERT OR REPLACE INTO predictions_v2 (machine_id, predicted_ttf, risk_score, model_version, created_at, score_date)
                   VALUES (?, ?, ?, ?, ?, ?)''',
                (int(r['machine_id']), float(r['predicted_ttf']), float(r['risk_score']), r['model_version'], r['created_at'], r['score_date'])
            )
        conn.commit()
        conn.close()
        print(f'Predictions gravadas em tabela `predictions_v2` do DB {sqlite_db} (n={len(df_out)})')

    if out_csv:
        df_out.to_csv(out_csv, index=False)
        print('Predictions salvas em', out_csv)


def cli():
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='db/data.sqlite')
    parser.add_argument('--model', default='models/rf_model.joblib')
    parser.add_argument('--out', default=None, help='Opção: caminho CSV de saída')
    parser.add_argument('--no-sqlite', action='store_true', help='Não gravar em SQLite')
    parser.add_argument('--model-version', default=None)
    args = parser.parse_args()

    out_csv = args.out
    if out_csv is None:
        
        date = datetime.utcnow().strftime('%Y-%m-%d')
        out_csv = f'predictions/daily_{date}.csv'

    score_and_persist(sqlite_db=args.db, model_path=args.model, out_csv=out_csv, write_sqlite=(not args.no_sqlite), model_version=args.model_version)


if __name__ == '__main__':
    cli()
