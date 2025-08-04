#!/usr/bin/env python3
"""
Dashboard Flower para monitorar workers do Celery
"""
import os
import sys
from app import create_app
from app.config import Config
from celery_app.tasks import celery

app = create_app()

if __name__ == '__main__':
    print("🌸 Iniciando Flower Dashboard...")
    print(f"📡 Broker: {Config.CELERY_BROKER_URL}")
    print(f"🌐 Dashboard: http://localhost:5555")
    print(f"📊 Monitoramento: Workers, Tarefas, Performance")
    print("=" * 50)

    # Inicia o Flower com comando correto
    os.system(f"celery -A celery_app.tasks.celery flower --port=5555") 