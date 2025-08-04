import redis
from app.config import Config


class RedisConnection:
    """
    Gerenciador de conexão com Redis
    """
    
    def __init__(self):
        self.client = None
        self._connect()
    
    def _connect(self):
        """Estabelece conexão com Redis"""
        try:
            self.client = redis.from_url(Config.REDIS_URL)
            self.client.ping()
            print("✅ Conexão com Redis estabelecida")
        except Exception as e:
            print(f"❌ Erro ao conectar com Redis: {e}")
            raise
    
    def get_client(self):
        """Retorna o cliente Redis"""
        if not self.client:
            self._connect()
        return self.client
    
    def test_connection(self):
        """Testa a conexão com Redis"""
        try:
            client = self.get_client()
            client.ping()
            
            # Testa operações básicas
            client.set('test_key', 'test_value')
            value = client.get('test_key')
            client.delete('test_key')
            
            return value == b'test_value'
        except Exception as e:
            print(f"❌ Erro no teste de conexão: {e}")
            return False
    
    def get_info(self):
        """Obtém informações do Redis"""
        try:
            client = self.get_client()
            info = client.info()
            return {
                'connected_clients': info.get('connected_clients', 0),
                'used_memory_human': info.get('used_memory_human', '0B'),
                'total_commands_processed': info.get('total_commands_processed', 0),
                'keyspace_hits': info.get('keyspace_hits', 0),
                'keyspace_misses': info.get('keyspace_misses', 0)
            }
        except Exception as e:
            print(f"❌ Erro ao obter informações do Redis: {e}")
            return {}


# Instância global
redis_connection = RedisConnection() 