import os
import sys
from celery import Celery
from app import create_app
from app.config import Config
from celery_app.config import make_celery

app = create_app()

celery = make_celery(app)

# Importa as tarefas
from celery_app.tasks import download_media_async, cleanup_old_tasks_async, health_check_async, optimize_storage_async

if __name__ == '__main__':
    print("🚀 Iniciando worker do Celery...")
    print(f"📡 Broker: {Config.CELERY_BROKER_URL}")
    print(f"🔧 Workers: {Config.CELERY_WORKER_CONCURRENCY}")
    print(f"⏱️ Timeout: {Config.DOWNLOAD_TIMEOUT}s")
    print("📋 Filas disponíveis: downloads, maintenance")
    print("=" * 50)
    
    # Inicia o worker com configurações para Windows
    celery.worker_main([
        'worker', 
        '--loglevel=info', 
        '--queues=downloads,maintenance',
        '--pool=solo',  # Pool solo para Windows
        '--concurrency=1'  # Concorrência reduzida
    ]) 