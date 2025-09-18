import argparse
import subprocess
import os


def run_cmd(cmd, desc=None):
    if desc:
        print(desc)
    r = subprocess.run(cmd, shell=True)
    if r.returncode != 0:
        raise SystemExit(f'Comando falhou: {cmd}')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='db/data.sqlite')
    parser.add_argument('--n-machines', type=int, default=50)
    parser.add_argument('--n-cycles', type=int, default=200)
    parser.add_argument('--pg', default=None, help='SQLAlchemy Postgres URL (opcional)')
    args = parser.parse_args()

  
    run_cmd(f'python -m src.generate_data --db {args.db} --n_machines {args.n_machines} --n_cycles {args.n_cycles}', 'Gerando dados sintéticos...')

   
    run_cmd(f'python -m src.compute_aggregates --sqlite {args.db} --out db/aggregates.csv', 'Computando aggregates...')

   
    if args.pg:
        run_cmd(f'python -m src.ingest_to_postgres --sqlite {args.db} --pg {args.pg} --timescale', 'Ingerindo dados para Postgres/TimescaleDB...')

    print('Pipeline concluído.')


if __name__ == '__main__':
    main()
