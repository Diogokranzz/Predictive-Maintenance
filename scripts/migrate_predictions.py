import argparse
import sqlite3


def migrate(sqlite_db: str):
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

   
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='predictions'")
    if cur.fetchone():
        print('Tabela antiga `predictions` encontrada — copiando dados para `predictions_v2`')
      
        cur.execute('''
        INSERT OR IGNORE INTO predictions_v2 (machine_id,predicted_ttf,risk_score,model_version,created_at,score_date)
        SELECT machine_id, predicted_ttf, risk_score, model_version, created_at, substr(created_at,1,10)
        FROM predictions
        ''')
        conn.commit()
        print('Cópia concluída.')
    else:
        print('Nenhuma tabela `predictions` antiga encontrada; nada a copiar.')

    conn.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='db/data.sqlite')
    args = parser.parse_args()
    migrate(args.db)
