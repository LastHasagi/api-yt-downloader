import os
import sys
import unittest
from dotenv import load_dotenv

# Carrega as variáveis de ambiente
load_dotenv()


class TestRedisConnection(unittest.TestCase):
    """Testes para conexão com Redis"""
    
    def test_redis_connection(self):
        """Testa a conexão com Redis"""
        try:
            import redis
            
            # Obtém a URL do Redis
            redis_url = os.environ.get('REDIS_URL')
            
            if not redis_url:
                self.fail("REDIS_URL não encontrada no arquivo .env")
            
            print(f"🔍 Testando conexão com Redis: {redis_url}")
            
            # Tenta conectar
            redis_client = redis.from_url(redis_url)
            redis_client.ping()
            
            print("✅ Conexão com Redis estabelecida com sucesso!")
            
            # Testa operações básicas
            redis_client.set('test_key', 'test_value')
            value = redis_client.get('test_key')
            redis_client.delete('test_key')
            
            self.assertEqual(value, b'test_value')
            print("✅ Operações básicas do Redis funcionando!")
            
        except Exception as e:
            self.fail(f"Erro ao conectar com Redis: {e}")
    
    def test_celery_config(self):
        """Testa a configuração do Celery"""
        try:
            from app.config import Config
            
            print(f"📡 Broker URL: {Config.CELERY_BROKER_URL}")
            print(f"📡 Result Backend: {Config.CELERY_RESULT_BACKEND}")
            print(f"🔧 Worker Concurrency: {Config.CELERY_WORKER_CONCURRENCY}")
            print(f"⏱️ Download Timeout: {Config.DOWNLOAD_TIMEOUT}s")
            
            # Verifica se as configurações estão definidas
            self.assertIsNotNone(Config.CELERY_BROKER_URL)
            self.assertIsNotNone(Config.CELERY_RESULT_BACKEND)
            self.assertGreater(Config.CELERY_WORKER_CONCURRENCY, 0)
            self.assertGreater(Config.DOWNLOAD_TIMEOUT, 0)
            
        except Exception as e:
            self.fail(f"Erro na configuração do Celery: {e}")
    
    def test_redis_manager(self):
        """Testa o gerenciador de Redis"""
        try:
            from redis_manager.connection import redis_connection
            
            # Testa conexão
            self.assertTrue(redis_connection.test_connection())
            
            # Testa informações
            info = redis_connection.get_info()
            self.assertIsInstance(info, dict)
            
            print("✅ Redis Manager funcionando corretamente!")
            
        except Exception as e:
            self.fail(f"Erro no Redis Manager: {e}")


class TestCeleryTasks(unittest.TestCase):
    """Testes para tarefas do Celery"""
    
    def test_celery_config_import(self):
        """Testa se a configuração do Celery pode ser importada"""
        try:
            from celery_app.config import make_celery
            from app import create_app
            
            app = create_app()
            celery = make_celery(app)
            
            self.assertIsNotNone(celery)
            print("✅ Configuração do Celery importada com sucesso!")
            
        except Exception as e:
            self.fail(f"Erro ao importar configuração do Celery: {e}")
    
    def test_task_imports(self):
        """Testa se as tarefas podem ser importadas"""
        try:
            from celery_app.tasks.download_tasks import download_media_async
            from celery_app.tasks.maintenance_tasks import cleanup_old_tasks_async
            
            self.assertIsNotNone(download_media_async)
            self.assertIsNotNone(cleanup_old_tasks_async)
            
            print("✅ Tarefas do Celery importadas com sucesso!")
            
        except Exception as e:
            self.fail(f"Erro ao importar tarefas do Celery: {e}")


def run_tests():
    """Executa todos os testes"""
    print("🧪 Executando testes do sistema...")
    print("=" * 50)
    
    # Cria o test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Adiciona os testes
    suite.addTests(loader.loadTestsFromTestCase(TestRedisConnection))
    suite.addTests(loader.loadTestsFromTestCase(TestCeleryTasks))
    
    # Executa os testes
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("=" * 50)
    
    if result.wasSuccessful():
        print("✅ Todos os testes passaram!")
        print("🚀 Sistema pronto para uso:")
        print("   - python run.py (API)")
        print("   - python worker.py (Worker)")
        print("   - python flower.py (Dashboard)")
        return True
    else:
        print("❌ Alguns testes falharam!")
        return False


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1) 