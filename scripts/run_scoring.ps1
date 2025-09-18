Set-StrictMode -Version Latest
try {
    Set-Location "D:\Cursor - Github\Solução de Imóveis\predictive-maintenance"
    Write-Output "Ativando venv e rodando scoring..."
    . .\.venv\Scripts\Activate.ps1
    python -m src.score --db db/data.sqlite --model models/rf_model.joblib
    Write-Output "scoring finalizado"
} catch {
    Write-Error "Erro ao rodar scoring: $_"
    exit 1
}
