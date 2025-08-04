#!/usr/bin/env python3
"""
Script para executar a aplicação em produção
- Windows: Flask dev server
- Linux/Unix: Gunicorn
"""

import os
import sys
import platform
import subprocess
from app import create_app

def setup_environment():
    """Configura o ambiente de produção"""
    # Configura variáveis de ambiente padrão se não existirem
    if not os.environ.get('PORT'):
        os.environ['PORT'] = '8000'
    
    if not os.environ.get('FLASK_ENV'):
        os.environ['FLASK_ENV'] = 'production'
    
    if not os.environ.get('SECRET_KEY'):
        os.environ['SECRET_KEY'] = 'production-secret-key-change-this'
    
    print("🔧 Configurando ambiente de produção...")
    print(f"📡 Porta: {os.environ.get('PORT')}")
    print(f"🌍 Ambiente: {os.environ.get('FLASK_ENV')}")
    print(f"💻 Sistema: {platform.system()}")

def check_dependencies():
    """Verifica dependências de produção"""
    print("🔍 Verificando dependências de produção...")
    
    required_packages = ['flask', 'redis', 'celery']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Dependências faltando: {', '.join(missing_packages)}")
        print("💡 Execute: pip install -r requirements.txt")
        return False
    
    print("✅ Todas as dependências instaladas")
    return True

def can_use_gunicorn():
    """Verifica se pode usar Gunicorn"""
    if platform.system() == 'Windows':
        return False
    
    try:
        import gunicorn
        return True
    except ImportError:
        return False

def main():
    """Função principal"""
    print("🎬 YouTube Downloader - Modo Produção")
    print("=" * 50)
    
    # Verifica dependências
    if not check_dependencies():
        sys.exit(1)
    
    # Configura ambiente
    setup_environment()
    
    # Determina servidor baseado no sistema
    use_gunicorn = can_use_gunicorn() and os.environ.get('USE_GUNICORN', 'true').lower() == 'true'
    
    if use_gunicorn:
        print("\n🚀 Iniciando com Gunicorn (Produção - Linux/Unix)...")
        print("-" * 50)
        
        # Comando Gunicorn
        cmd = [
            sys.executable, '-m', 'gunicorn',
            '--config', 'config/gunicorn.conf.py',
            'app:create_app()'
        ]
        
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            print(f"❌ Erro ao executar Gunicorn: {e}")
            print("🔄 Fallback para Flask dev server...")
            run_flask_server()
        except KeyboardInterrupt:
            print("\n👋 Servidor parado pelo usuário")
    else:
        print("\n🚀 Iniciando com Flask (Produção - Windows)...")
        print("-" * 50)
        run_flask_server()

def run_flask_server():
    """Executa servidor Flask"""
    app = create_app()
    port = int(os.environ.get('PORT', 8000))
    
    print(f"📡 Servidor rodando em: http://0.0.0.0:{port}")
    print("💡 Pressione Ctrl+C para parar")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=False
    )

if __name__ == "__main__":
    main() 