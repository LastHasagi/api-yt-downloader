#!/usr/bin/env python3
"""
Script para iniciar todos os serviços do YouTube Downloader
- Flask API
- Celery Worker  
- Flower Dashboard
"""

import os
import sys
import time
import signal
import subprocess
import threading
import platform
from pathlib import Path

# Configurações
API_PORT = 8000
FLOWER_PORT = 5555
WORKER_QUEUES = "downloads,maintenance"

class ServiceManager:
    def __init__(self):
        self.processes = []
        self.running = True
        
    def start_api(self):
        """Inicia a API Flask"""
        print("🚀 Iniciando API Flask...")
        try:
            # Verifica se pode usar Gunicorn
            if platform.system() != 'Windows':
                # Linux/Unix - usa Gunicorn
                process = subprocess.Popen([
                    sys.executable, '-m', 'gunicorn',
                    '--config', 'config/gunicorn.conf.py',
                    'app:create_app()'
                ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=os.getcwd())
                print(f"✅ API Flask iniciada com Gunicorn (PID: {process.pid})")
            else:
                # Windows - usa Flask dev server
                process = subprocess.Popen([
                    sys.executable, "run.py"
                ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=os.getcwd())
                print(f"✅ API Flask iniciada (PID: {process.pid})")
            
            self.processes.append(("API", process))
        except Exception as e:
            print(f"❌ Erro ao iniciar API: {e}")
    
    def start_worker(self):
        """Inicia o Celery Worker"""
        print("🔧 Iniciando Celery Worker...")
        try:
            process = subprocess.Popen([
                sys.executable, "scripts/worker.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=os.getcwd())
            self.processes.append(("Worker", process))
            print(f"✅ Celery Worker iniciado (PID: {process.pid})")
        except Exception as e:
            print(f"❌ Erro ao iniciar Worker: {e}")
    
    def start_flower(self):
        """Inicia o Flower Dashboard"""
        print("🌸 Iniciando Flower Dashboard...")
        try:
            process = subprocess.Popen([
                sys.executable, "scripts/flower.py"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=os.getcwd())
            self.processes.append(("Flower", process))
            print(f"✅ Flower Dashboard iniciado (PID: {process.pid})")
        except Exception as e:
            print(f"❌ Erro ao iniciar Flower: {e}")
    
    def monitor_processes(self):
        """Monitora os processos em background"""
        while self.running:
            for name, process in self.processes:
                if process.poll() is not None:
                    print(f"⚠️  {name} parou inesperadamente (PID: {process.pid})")
                    # Remove processo morto
                    self.processes = [(n, p) for n, p in self.processes if p.poll() is None]
            time.sleep(2)
    
    def stop_all(self):
        """Para todos os processos"""
        print("\n🛑 Parando todos os serviços...")
        self.running = False
        
        for name, process in self.processes:
            try:
                print(f"🛑 Parando {name} (PID: {process.pid})...")
                process.terminate()
                process.wait(timeout=5)
                print(f"✅ {name} parado")
            except subprocess.TimeoutExpired:
                print(f"⚠️  {name} não parou, forçando...")
                process.kill()
            except Exception as e:
                print(f"❌ Erro ao parar {name}: {e}")
    
    def signal_handler(self, signum, frame):
        """Handler para sinais de interrupção"""
        print(f"\n📡 Recebido sinal {signum}, parando serviços...")
        self.stop_all()
        sys.exit(0)

def check_dependencies():
    """Verifica se todas as dependências estão instaladas"""
    print("🔍 Verificando dependências...")
    
    required_packages = [
        'flask', 'redis', 'celery', 
        'yt_dlp', 'dotenv', 'gunicorn'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == 'flower':
                __import__('flower')
            else:
                __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Dependências faltando: {', '.join(missing_packages)}")
        print("💡 Execute: pip install -r requirements.txt")
        return False
    
    print("✅ Todas as dependências instaladas")
    return True

def check_environment():
    """Verifica o ambiente"""
    print("🔍 Verificando ambiente...")
    
    # Verifica se está no ambiente virtual
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  Ambiente virtual não detectado")
        print("💡 Ative o ambiente virtual: venv\\Scripts\\activate")
        return False
    
    print("✅ Ambiente virtual ativo")
    return True

def main():
    """Função principal"""
    print("🎬 YouTube Downloader - Iniciador Completo")
    print("=" * 50)
    
    # Verifica dependências
    if not check_dependencies():
        sys.exit(1)
    
    # Verifica ambiente
    if not check_environment():
        sys.exit(1)
    
    # Cria gerenciador de serviços
    manager = ServiceManager()
    
    # Configura handlers de sinal
    signal.signal(signal.SIGINT, manager.signal_handler)
    signal.signal(signal.SIGTERM, manager.signal_handler)
    
    try:
        # Inicia serviços
        print("\n🚀 Iniciando todos os serviços...")
        print("-" * 50)
        
        # Inicia API
        manager.start_api()
        time.sleep(2)  # Aguarda API inicializar
        
        # Inicia Worker
        manager.start_worker()
        time.sleep(2)  # Aguarda Worker inicializar
        
        # Inicia Flower
        manager.start_flower()
        time.sleep(2)  # Aguarda Flower inicializar
        
        print("\n" + "=" * 50)
        print("🎉 Todos os serviços iniciados com sucesso!")
        print("=" * 50)
        print(f"🌐 API: http://localhost:{API_PORT}")
        print(f"📖 Documentação: http://localhost:{API_PORT}")
        print(f"🌸 Flower Dashboard: http://localhost:{FLOWER_PORT}")
        print(f"🔧 Worker: Processando filas [{WORKER_QUEUES}]")
        print("=" * 50)
        print("💡 Pressione Ctrl+C para parar todos os serviços")
        print("=" * 50)
        
        # Inicia monitoramento em thread separada
        monitor_thread = threading.Thread(target=manager.monitor_processes, daemon=True)
        monitor_thread.start()
        
        # Aguarda indefinidamente
        while manager.running:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n📡 Interrupção recebida...")
    except Exception as e:
        print(f"\n❌ Erro inesperado: {e}")
    finally:
        manager.stop_all()
        print("\n👋 Serviços parados. Até logo!")

if __name__ == "__main__":
    main() 