import argparse
import sqlite3
import pandas as pd
import os
from sqlalchemy import create_engine
from src.utils import aggregate_features


def compute_and_save(sqlite_db='db/data.sqlite', out_csv='db/aggregates.csv', to_sqlite=True, pg_url=None):
    conn = sqlite3.connect(sqlite_db)
    df_readings = pd.read_sql_query('SELECT * FROM sensor_readings', conn)
    conn.close()

    df_agg = aggregate_features(df_readings)
    os.makedirs(os.path.dirname(out_csv), exist_ok=True)
    df_agg.to_csv(out_csv, index=False)
    print('Aggregates salvo em', out_csv)

    if to_sqlite:
        conn = sqlite3.connect(sqlite_db)
        df_agg.to_sql('machine_aggregates', conn, if_exists='replace', index=False)
        conn.close()
        print('machine_aggregates salvo em', sqlite_db)

    if pg_url:
        engine = create_engine(pg_url)
        df_agg.to_sql('machine_aggregates', engine, if_exists='replace', index=False)
        print('machine_aggregates salvo em Postgres')


def cli():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sqlite', default='db/data.sqlite')
    parser.add_argument('--out', default='db/aggregates.csv')
    parser.add_argument('--no-sqlite', action='store_true', help='Não gravar tabela machine_aggregates no SQLite')
    parser.add_argument('--pg', default=None, help='SQLAlchemy Postgres URL para gravar aggregates (opcional)')
    args = parser.parse_args()
    compute_and_save(sqlite_db=args.sqlite, out_csv=args.out, to_sqlite=(not args.no_sqlite), pg_url=args.pg)


if __name__ == '__main__':
    cli()
