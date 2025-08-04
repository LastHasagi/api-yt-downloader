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
    required_packages = ['flask', 'yt_dlp', 'requests', 'redis', 'celery']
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

def setup_environment():
    """Configura o ambiente automaticamente"""
    # Detecta se está no Railway
    is_railway = os.environ.get('RAILWAY_ENVIRONMENT') is not None
    is_production = os.environ.get('PORT') is not None or is_railway
    
    # Configurações automáticas para Railway
    if is_railway:
        print("🚂 Detectado ambiente Railway")
        # Railway fornece PORT automaticamente
        if not os.environ.get('PORT'):
            os.environ['PORT'] = '8000'
        
        # Configura debug baseado no ambiente
        if not os.environ.get('DEBUG'):
            os.environ['DEBUG'] = 'False'
        
        # Configura secret key se não existir
        if not os.environ.get('SECRET_KEY'):
            os.environ['SECRET_KEY'] = 'railway-secret-key-2024'
    
    return is_production

def main():
    """Função principal com verificações"""
    print("🔍 Verificando ambiente...")
    
    # Configura ambiente
    is_production = setup_environment()
    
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
    
    # Configura porta
    port = int(os.environ.get('PORT', 8000))
    debug = app.config['DEBUG']
    
    if not debug:
        print("🚀 Iniciando YouTube Downloader API em modo produção")
        print(f"📡 Porta: {port}")
    else:
        print("🚀 Iniciando YouTube Downloader API em modo desenvolvimento")
        print("📡 API disponível em: http://localhost:{}".format(port))
        print("📖 Documentação: http://localhost:{}".format(port))
        print("🔧 Endpoints:")
        print("   - GET /health - Status da API")
        print("   - GET /api/v1/formats - Formatos suportados")
        print("   - POST /api/v1/download - Criar tarefa de download (JSON)")
        print("   - POST /api/v1/download/file - Criar tarefa de download (arquivo)")
        print("🔄 Sistema de Fila:")
        print("   - POST /api/v1/queue/download - Criar tarefa assíncrona")
        print("   - GET /api/v1/queue/status/{task_id} - Status da tarefa")
        print("   - GET /api/v1/queue/download/{task_id} - Baixar arquivo concluído")
        print("   - GET /api/v1/queue/tasks - Listar tarefas ativas")
        print("   - GET /api/v1/queue/stats - Estatísticas da fila")
        print("   - POST /api/v1/queue/cleanup - Limpar dados antigos")
        print("🌸 Flower Dashboard: http://localhost:5555")
        print("=" * 50)
    
    # Executa a aplicação
    if is_production:
        print("💡 Para melhor performance em produção, use: python scripts/run_production.py")
        # Em produção, usa Gunicorn se disponível
        try:
            import gunicorn
            print("🚀 Usando Gunicorn para produção...")
            import subprocess
            subprocess.run([
                sys.executable, '-m', 'gunicorn',
                '--config', 'config/gunicorn.conf.py',
                'app:create_app()'
            ])
            return
        except ImportError:
            print("⚠️ Gunicorn não disponível, usando Flask dev server")
    
    app.run(
        debug=debug,
        host='0.0.0.0',
        port=port
    )

if __name__ == '__main__':
    main() 