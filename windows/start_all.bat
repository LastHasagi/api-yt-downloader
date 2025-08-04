@echo off
echo 🎬 YouTube Downloader - Iniciador Completo
echo ================================================

REM Verifica se o ambiente virtual existe
if not exist "venv\Scripts\activate.bat" (
    echo ❌ Ambiente virtual não encontrado!
    echo 💡 Execute: python -m venv venv
    pause
    exit /b 1
)

REM Ativa o ambiente virtual
echo 🔧 Ativando ambiente virtual...
call venv\Scripts\activate.bat

REM Verifica dependências
echo 🔍 Verificando dependências...
python -c "import flask, redis, celery, flower, yt_dlp, dotenv" 2>nul
if errorlevel 1 (
    echo ❌ Dependências faltando!
    echo 💡 Execute: pip install -r requirements.txt
    pause
    exit /b 1
)

echo ✅ Todas as dependências instaladas

REM Inicia todos os serviços
echo.
echo 🚀 Iniciando todos os serviços...
echo ------------------------------------------------

REM Inicia API em background
echo 🚀 Iniciando API Flask...
start "API Flask" cmd /c "python run.py"

REM Aguarda um pouco
timeout /t 3 /nobreak >nul

REM Inicia Worker em background  
echo 🔧 Iniciando Celery Worker...
start "Celery Worker" cmd /c "python worker.py"

REM Aguarda um pouco
timeout /t 3 /nobreak >nul

REM Inicia Flower em background
echo 🌸 Iniciando Flower Dashboard...
start "Flower Dashboard" cmd /c "python flower.py"

REM Aguarda um pouco
timeout /t 3 /nobreak >nul

echo.
echo ===============================================
echo 🎉 Todos os serviços iniciados com sucesso!
echo ===============================================
echo 🌐 API: http://localhost:8000
echo 📖 Documentação: http://localhost:8000
echo 🌸 Flower Dashboard: http://localhost:5555
echo 🔧 Worker: Processando filas [downloads,maintenance]
echo ===============================================
echo 💡 Pressione qualquer tecla para parar todos os serviços
echo ===============================================

REM Aguarda usuário pressionar tecla
pause >nul

REM Para todos os processos Python
echo.
echo 🛑 Parando todos os serviços...
taskkill /f /im python.exe 2>nul
taskkill /f /im pythonw.exe 2>nul

echo ✅ Serviços parados. Até logo!
pause 