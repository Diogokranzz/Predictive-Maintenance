import argparse
import sqlite3
import pandas as pd
import json
import os
from sqlalchemy import create_engine, text


def ingest(sqlite_db: str, pg_url: str, if_exists='append', create_timescale=False, hypertable_name='sensor_readings'):
    conn = sqlite3.connect(sqlite_db)
    df_readings = pd.read_sql_query('SELECT * FROM sensor_readings', conn)
    df_machines = pd.read_sql_query('SELECT * FROM machines', conn)
    df_failures = pd.read_sql_query('SELECT * FROM failures', conn)
    conn.close()

    engine = create_engine(pg_url)
    df_machines.to_sql('machines', engine, if_exists=if_exists, index=False)
    df_readings.to_sql('sensor_readings', engine, if_exists=if_exists, index=False)
    df_failures.to_sql('failures', engine, if_exists=if_exists, index=False)

    
    with engine.connect() as c:
        try:
            c.execute(text('CREATE INDEX IF NOT EXISTS idx_sensor_machine_cycle ON sensor_readings (machine_id, cycle)'))
            c.execute(text('CREATE INDEX IF NOT EXISTS idx_sensor_cycle ON sensor_readings (cycle)'))
            c.execute(text('CREATE INDEX IF NOT EXISTS idx_failures_machine ON failures (machine_id)'))
            if create_timescale:
              
                try:
                    c.execute(text(f"SELECT create_hypertable('sensor_readings', 'cycle', if_not_exists => TRUE)"))
                except Exception:
                    
                    pass
        except Exception as e:
            print('Aviso: não foi possível criar índices no Postgres:', e)

    manifest = {
        'sqlite_db': sqlite_db,
        'pg_url': pg_url,
        'rows': {
            'machines': int(len(df_machines)),
            'sensor_readings': int(len(df_readings)),
            'failures': int(len(df_failures))
        }
    }
    os.makedirs('db', exist_ok=True)
    with open('db/ingest_manifest.json', 'w', encoding='utf8') as f:
        json.dump(manifest, f, indent=2)

    print('Ingestão concluída para', pg_url)
    print('Manifest gravado em db/ingest_manifest.json')


def cli():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sqlite', default='db/data.sqlite')
    parser.add_argument('--pg', required=True, help='SQLAlchemy postgres URL, ex: postgresql+psycopg2://user:pass@host:5432/db')
    parser.add_argument('--if-exists', default='append', choices=['replace', 'append'])
    parser.add_argument('--timescale', action='store_true', help='Tenta criar hypertable TimescaleDB')
    args = parser.parse_args()
    ingest(args.sqlite, args.pg, if_exists=args.if_exists, create_timescale=args.timescale)


if __name__ == '__main__':
    cli()
