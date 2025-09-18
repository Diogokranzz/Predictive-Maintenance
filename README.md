
Projeto: Predictive Maintenance — Exemplo prático e didático

Visão geral

Este projeto é um MVP completo para previsão de falhas em máquinas industriais, pensado para ser didático, explorável e fácil de adaptar. Ele cobre todo o ciclo de ciência de dados aplicado a manutenção preditiva, desde a geração de dados sintéticos até a análise, modelagem, automação e visualização dos resultados.

**O que é e para que serve?**
- O objetivo é mostrar, na prática, como construir um pipeline de manutenção preditiva: começando pela simulação de sensores, passando pela criação de features (aggregates), análise exploratória, treino de modelos (RandomForest, LSTM/GRU), geração de previsões e automação de rotinas diárias.
- O projeto serve tanto para aprendizado quanto para prototipagem rápida: você pode rodar tudo localmente, entender cada etapa, adaptar para seu cenário real e até migrar para bancos de dados mais robustos (Postgres/TimescaleDB) quando quiser escalar.

**Fluxo do projeto**
1. **Geração de dados sintéticos**: simula leituras de sensores e eventos de falha para várias máquinas, criando um banco SQLite (`db/data.sqlite`).
2. **Criação de features agregadas**: calcula estatísticas por máquina (média, desvio, máximos etc.) e salva em CSV e no banco.
3. **Análise exploratória (EDA)**: notebooks prontos para visualizar distribuições, correlações, timelines de falha e preparar dados para modelos sequenciais.
4. **Treinamento de modelos**: inclui baseline (RandomForest) e modelos de sequência (LSTM/GRU/Transformer) para prever tempo até falha.
5. **Scoring e previsões**: gera previsões diárias, calcula score de risco e grava resultados em tabela `predictions_v2` e CSV.
6. **Automação**: scripts e tarefas agendadas para rodar aggregates e scoring diariamente, simulando um ambiente real de produção.
7. **Migração e integração**: utilitários para migrar dados para Postgres/TimescaleDB e exemplos de integração via SQLAlchemy.

**Diferenciais do projeto**
- Código limpo, comentado e modular, fácil de adaptar.
- Pronto para rodar em Windows (PowerShell), sem dependências externas além do Python e pacotes listados.
- Inclui automação via Task Scheduler do Windows para simular rotinas reais.
- Notebooks ricos em visualizações e exemplos de uso real.
- Permite simular todo o ciclo de manutenção preditiva sem precisar de dados reais.
- Estrutura de banco e scripts prontos para migração para ambientes maiores.

**Resultados que você pode obter**
- Lista diária das máquinas com maior risco de falha e tempo estimado até falha.
- Features agregadas por máquina para análise e dashboards.
- Gráficos de distribuição, correlação e timelines de falha.
- Modelos salvos e prontos para reuso ou deploy.
- Tabela de previsões (`predictions_v2`) e CSVs para integração com outros sistemas.

**Para quem é**
- Estudantes, engenheiros, analistas de dados e times de manutenção que querem entender, testar e evoluir soluções de manutenção preditiva.
- Equipes que desejam prototipar rapidamente usando SQLite e depois migrar para Postgres/TimescaleDB quando necessário.

Para quem é este repositório
- Estudantes e engenheiros que querem entender o pipeline end-to-end (dados → features → treino → ingestão).
- Equipes que querem prototipar rapidamente usando SQLite e depois migrar para Postgres/TimescaleDB quando necessário.

Principais arquivos
- `db/schema.sql` — esquema do banco para leituras de sensores e eventos de falha.
- `src/generate_data.py` — gerador de dados sintéticos e populador do SQLite (`db/data.sqlite`).
- `src/compute_aggregates.py` — calcula aggregates por máquina e salva `db/aggregates.csv` e a tabela `machine_aggregates` no DB.
- `src/train.py` — baseline RandomForest (treino, avaliação e salvamento em `models/`).
- `src/train_sequence.py`, `src/train_lstm.py` — exemplos de treino de modelos de sequência (LSTM/GRU/Transformer).
- `src/ingest_to_postgres.py` — utilitário para migrar dados do SQLite para Postgres/TimescaleDB via SQLAlchemy.
- `src/run_pipeline.py` — orquestrador simples (gera dados → calcula aggregates → injeta em Postgres opcional).
- `notebooks/eda_and_lstm_enhanced.ipynb` — notebook de EDA com visualizações e preparação de janelas para treino.

Instalação rápida (Windows, PowerShell)
- Crie e ative um ambiente virtual e instale dependências:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Primeiros passos (exemplos rápidos)
- Gerar dados sintéticos e calcular aggregates:

```powershell
python -m src.generate_data --db db/data.sqlite --n_machines 50 --n_cycles 200
python -m src.compute_aggregates --sqlite db/data.sqlite --out db/aggregates.csv
```

- Treinar o baseline (RandomForest):

```powershell
python -m src.train --db db/data.sqlite --model models/rf_model.joblib
```

- Treinar um modelo de sequência (exemplo GRU):

```powershell
python -m src.train_sequence --db db/data.sqlite --model models/seq_gru.pt --model-type gru --window 20 --hidden-size 64 --epochs 10
```

Executar pipeline completo (opcional: enviar para Postgres/TimescaleDB)

```powershell

python -m src.run_pipeline --db db/data.sqlite --n-machines 50 --n-cycles 200 --pg postgresql+psycopg2://user:pass@host:5432/pm_db
```

Observações sobre TimescaleDB
- Se for usar TimescaleDB, habilite a extensão no servidor Postgres e use a flag `--timescale` em `src/ingest_to_postgres` para tentar criar a hypertable automaticamente.

Migração rápida para Postgres (exemplo usando SQLAlchemy)

```python
from sqlalchemy import create_engine
engine = create_engine('postgresql+psycopg2://user:password@host:5432/dbname')
```

Sugestões de evolução
- Comparar o baseline com XGBoost/LightGBM.
- Implementar avaliação temporal (backtesting) com janelas deslizantes.
- Treinar modelos de sequência por máquina com validação por folds temporais.
- Adicionar um endpoint de inferência (FastAPI) e controle de artefatos (MLflow).

Notebooks
- Abra `notebooks/eda_and_lstm_enhanced.ipynb` no JupyterLab para explorar as análises e preparar janelas de treino.
- Existe também uma versão executada `notebooks/eda_and_lstm_enhanced_ran.ipynb` gerada automaticamente.

Como contribuir
- Abra uma issue com a sugestão ou bug.
- Para PRs: teste localmente e descreva as mudanças no PR.
