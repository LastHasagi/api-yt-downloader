#!/usr/bin/env python3
"""
Worker do Celery para processar downloads
"""
import os
import sys
from app import create_app
from app.config import Config
from celery_app.tasks import celery, download_media_async, cleanup_old_tasks_async, health_check_async, optimize_storage_async

app = create_app()

if __name__ == '__main__':
    print("🔧 Iniciando Celery Worker...")
    print(f"📡 Broker: {Config.CELERY_BROKER_URL}")
    print(f"🔧 Queues: downloads, maintenance")
    print(f"💻 Sistema: {os.name}")
    print("=" * 50)
    
    # Inicia o worker com configurações específicas para Windows
    celery.worker_main([
        'worker',
        '--loglevel=info',
        '--queues=downloads,maintenance',
        '--pool=solo',  # Pool solo para Windows
        '--concurrency=1'  # Concorrência reduzida
    ]) 