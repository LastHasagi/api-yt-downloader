# YouTube Downloader - Iniciador Completo (PowerShell)
Write-Host "🎬 YouTube Downloader - Iniciador Completo" -ForegroundColor Cyan
Write-Host "===============================================" -ForegroundColor Cyan

# Verifica se o ambiente virtual existe
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "❌ Ambiente virtual não encontrado!" -ForegroundColor Red
    Write-Host "💡 Execute: python -m venv venv" -ForegroundColor Yellow
    Read-Host "Pressione Enter para sair"
    exit 1
}

# Ativa o ambiente virtual
Write-Host "🔧 Ativando ambiente virtual..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"

# Verifica dependências
Write-Host "🔍 Verificando dependências..." -ForegroundColor Yellow
try {
    python -c "import flask, redis, celery, flower, yt_dlp, dotenv" 2>$null
    if ($LASTEXITCODE -ne 0) {
        throw "Dependências faltando"
    }
} catch {
    Write-Host "❌ Dependências faltando!" -ForegroundColor Red
    Write-Host "💡 Execute: pip install -r requirements.txt" -ForegroundColor Yellow
    Read-Host "Pressione Enter para sair"
    exit 1
}

Write-Host "✅ Todas as dependências instaladas" -ForegroundColor Green

# Para processos Python existentes
Write-Host "🛑 Parando processos Python existentes..." -ForegroundColor Yellow
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue

# Inicia todos os serviços
Write-Host ""
Write-Host "🚀 Iniciando todos os serviços..." -ForegroundColor Cyan
Write-Host "------------------------------------------------" -ForegroundColor Cyan

# Inicia API
Write-Host "🚀 Iniciando API Flask..." -ForegroundColor Yellow
$apiJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    & "venv\Scripts\Activate.ps1"
    python run.py
} -Name "API"

# Aguarda um pouco
Start-Sleep -Seconds 3

# Inicia Worker
Write-Host "🔧 Iniciando Celery Worker..." -ForegroundColor Yellow
$workerJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    & "venv\Scripts\Activate.ps1"
    python worker.py
} -Name "Worker"

# Aguarda um pouco
Start-Sleep -Seconds 3

# Inicia Flower
Write-Host "🌸 Iniciando Flower Dashboard..." -ForegroundColor Yellow
$flowerJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    & "venv\Scripts\Activate.ps1"
    python flower.py
} -Name "Flower"

# Aguarda um pouco
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "==============================================" -ForegroundColor Green
Write-Host "🎉 Todos os serviços iniciados com sucesso!" -ForegroundColor Green
Write-Host "==============================================" -ForegroundColor Green
Write-Host "🌐 API: http://localhost:8000" -ForegroundColor White
Write-Host "📖 Documentação: http://localhost:8000" -ForegroundColor White
Write-Host "🌸 Flower Dashboard: http://localhost:5555" -ForegroundColor White
Write-Host "🔧 Worker: Processando filas [downloads,maintenance]" -ForegroundColor White
Write-Host "==============================================" -ForegroundColor Green
Write-Host "💡 Pressione Ctrl+C para parar todos os serviços" -ForegroundColor Yellow
Write-Host "==============================================" -ForegroundColor Green

# Monitora os jobs
try {
    while ($true) {
        $jobs = @($apiJob, $workerJob, $flowerJob)
        $runningJobs = $jobs | Where-Object { $_.State -eq "Running" }
        
        if ($runningJobs.Count -eq 0) {
            Write-Host "⚠️  Todos os serviços pararam!" -ForegroundColor Red
            break
        }
        
        Start-Sleep -Seconds 2
    }
} catch {
    Write-Host ""
    Write-Host "📡 Interrupção recebida..." -ForegroundColor Yellow
} finally {
    # Para todos os jobs
    Write-Host ""
    Write-Host "🛑 Parando todos os serviços..." -ForegroundColor Yellow
    
    @($apiJob, $workerJob, $flowerJob) | ForEach-Object {
        if ($_.State -eq "Running") {
            Write-Host "🛑 Parando $($_.Name)..." -ForegroundColor Yellow
            Stop-Job $_
        }
    }
    
    # Remove jobs
    @($apiJob, $workerJob, $flowerJob) | Remove-Job -Force -ErrorAction SilentlyContinue
    
    # Para processos Python
    Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    
    Write-Host "✅ Serviços parados. Até logo!" -ForegroundColor Green
} 