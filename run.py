import os
import sys
import subprocess
import importlib.util
from pathlib import Path

def check_virtual_environment():
    """Verifica se o ambiente virtual está ativo"""
    return hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)

def check_dependencies():
    """Verifica se as dependências estão instaladas"""
    required_packages = ['flask', 'yt_dlp', 'requests']
    missing_packages = []
    
    for package in required_packages:
        if importlib.util.find_spec(package) is None:
            missing_packages.append(package)
    
    return missing_packages

def check_ffmpeg():
    """Verifica se o FFmpeg está disponível"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def main():
    """Função principal com verificações"""
    print("🔍 Verificando ambiente...")
    
    # Verifica se está em produção (Railway)
    is_production = os.environ.get('RAILWAY_ENVIRONMENT') is not None or os.environ.get('PORT') is not None
    
    if not is_production:
        # Verificações apenas em desenvolvimento
        print("📋 Verificando ambiente virtual...")
        if not check_virtual_environment():
            print("❌ Ambiente virtual não está ativo!")
            print("💡 Execute: source venv/bin/activate (Linux/Mac) ou venv\\Scripts\\activate (Windows)")
            print("💡 Ou execute: ./start.sh (Linux/Mac) ou start.bat (Windows)")
            sys.exit(1)
        print("✅ Ambiente virtual ativo")
        
        print("📦 Verificando dependências...")
        missing_packages = check_dependencies()
        if missing_packages:
            print(f"❌ Dependências faltando: {', '.join(missing_packages)}")
            print("💡 Execute: pip install -r requirements.txt")
            sys.exit(1)
        print("✅ Todas as dependências instaladas")
        
        print("🎬 Verificando FFmpeg...")
        if not check_ffmpeg():
            print("⚠️ FFmpeg não encontrado. Alguns formatos podem não funcionar.")
        else:
            print("✅ FFmpeg encontrado")
    
    # Importa e cria a aplicação
    from app import create_app
    app = create_app()
    port = int(os.environ.get('PORT', 8000))
    debug = app.config['DEBUG']
    
    if not debug:
        print("🚀 Iniciando YouTube Downloader API em modo produção")
    else:
        print("🚀 Iniciando YouTube Downloader API em modo desenvolvimento")
        print("📡 API disponível em: http://localhost:{}".format(port))
        print("📖 Documentação: http://localhost:{}".format(port))
        print("🔧 Endpoints:")
        print("   - GET /health - Status da API")
        print("   - GET /api/v1/formats - Formatos suportados")
        print("   - POST /api/v1/download - Download com resposta JSON")
        print("   - POST /api/v1/download/file - Download direto do arquivo")
        print("=" * 50)
    
    # Executa a aplicação
    app.run(
        debug=debug,
        host='0.0.0.0',
        port=port
    )

if __name__ == '__main__':
    main()
    
    if not debug:
        print("🚀 Iniciando YouTube Downloader API em modo produção")
    else:
        print("🚀 Iniciando YouTube Downloader API em modo desenvolvimento")
        print("📡 API disponível em: http://localhost:{}".format(port))
        print("📖 Documentação: http://localhost:{}".format(port))
        print("🔧 Endpoints:")
        print("   - GET /health - Status da API")
        print("   - GET /api/v1/formats - Formatos suportados")
        print("   - POST /api/v1/download - Download com resposta JSON")
        print("   - POST /api/v1/download/file - Download direto do arquivo")
        print("=" * 50)
    
    # Executa a aplicação
    app.run(
        debug=debug,
        host='0.0.0.0',
        port=port
    ) 