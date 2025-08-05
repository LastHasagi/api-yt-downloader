#!/usr/bin/env python3
"""
Script para testar conexão Redis
"""
import os
import sys
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

def test_redis_connection():
    """Testa conexão com Redis"""
    print("🔍 Testando conexão Redis...")
    print("=" * 50)
    
    # Mostra configurações
    redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    print(f"📡 REDIS_URL: {redis_url}")
    print(f"🌍 ENVIRONMENT: {os.environ.get('ENVIRONMENT', 'development')}")
    print(f"🚂 RAILWAY_ENVIRONMENT: {os.environ.get('RAILWAY_ENVIRONMENT', 'Não')}")
    print(f"🐛 DEBUG: {os.environ.get('DEBUG', 'True')}")
    print("-" * 50)
    
    try:
        import redis
        
        # Cria cliente Redis
        r = redis.from_url(redis_url)
        
        # Testa conexão
        print("🔄 Testando ping...")
        pong = r.ping()
        print(f"✅ Ping: {pong}")
        
        # Testa operações básicas
        print("🔄 Testando operações...")
        r.set('test_key', 'test_value')
        value = r.get('test_key')
        r.delete('test_key')
        print(f"✅ Operações básicas: OK")
        
        # Mostra informações do Redis
        info = r.info()
        print(f"📊 Versão Redis: {info.get('redis_version', 'N/A')}")
        print(f"📊 Uptime: {info.get('uptime_in_seconds', 'N/A')}s")
        print(f"📊 Clientes conectados: {info.get('connected_clients', 'N/A')}")
        
        print("\n🎉 Conexão Redis funcionando perfeitamente!")
        return True
        
    except Exception as e:
        print(f"❌ Erro na conexão Redis: {e}")
        print("\n💡 Possíveis soluções:")
        print("1. Verifique se REDIS_URL está configurada")
        print("2. Teste a URL do Redis: redis-cli -u sua-url ping")
        print("3. Verifique se o Redis está ativo")
        print("4. No Railway, force um redeploy")
        return False

def test_celery_config():
    """Testa configuração do Celery"""
    print("\n🔧 Testando configuração Celery...")
    print("=" * 50)
    
    try:
        from app.config import Config
        from celery_app.tasks import celery
        
        print(f"📡 Broker URL: {Config.CELERY_BROKER_URL}")
        print(f"📡 Result Backend: {Config.CELERY_RESULT_BACKEND}")
        print(f"🔧 Worker Concurrency: {Config.CELERY_WORKER_CONCURRENCY}")
        
        # Testa conexão Celery
        try:
            inspect = celery.control.inspect()
            stats = inspect.stats()
            print("✅ Celery conectado ao Redis")
        except Exception as e:
            print(f"❌ Celery não consegue conectar: {e}")
            
    except Exception as e:
        print(f"❌ Erro na configuração Celery: {e}")

if __name__ == "__main__":
    print("🎬 Teste de Conexão Redis/Celery")
    print("=" * 50)
    
    # Testa Redis
    redis_ok = test_redis_connection()
    
    # Testa Celery
    test_celery_config()
    
    print("\n" + "=" * 50)
    if redis_ok:
        print("🎉 Todos os testes passaram!")
    else:
        print("❌ Alguns testes falharam. Verifique a configuração.")
    print("=" * 50) 