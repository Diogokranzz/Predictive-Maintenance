Set-StrictMode -Version Latest
try {
    Set-Location "D:\Cursor - Github\Solução de Imóveis\predictive-maintenance"
    Write-Output "Ativando venv e rodando compute_aggregates..."
    . .\.venv\Scripts\Activate.ps1
    python -m src.compute_aggregates --sqlite db/data.sqlite --out db/aggregates.csv
    Write-Output "compute_aggregates finalizado"
} catch {
    Write-Error "Erro ao rodar compute_aggregates: $_"
    exit 1
}
