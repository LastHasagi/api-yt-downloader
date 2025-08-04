import os
import tempfile
import base64
import time
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import redis
from app.config import Config


class FileStorage:
    """
    Gerenciador de armazenamento temporário de arquivos
    """
    
    def __init__(self):
        self.redis_client = None
        self._connect_redis()
        self.temp_dir = tempfile.mkdtemp(prefix='downloads_')
    
    def _connect_redis(self):
        """Conecta ao Redis"""
        try:
            redis_url = Config.REDIS_URL
            self.redis_client = redis.from_url(redis_url)
            self.redis_client.ping()
        except Exception as e:
            print(f"❌ Erro ao conectar ao Redis: {e}")
            self.redis_client = redis.Redis(
                host='localhost',
                port=6379,
                db=0,
                decode_responses=True
            )
    
    def store_file(self, task_id: str, file_data: bytes, format_type: str) -> str:
        """
        Armazena um arquivo temporariamente
        
        Returns:
            str: Caminho do arquivo armazenado
        """
        try:
            # Cria nome do arquivo
            filename = f"{task_id}.{format_type}"
            file_path = os.path.join(self.temp_dir, filename)
            
            # Salva o arquivo
            with open(file_path, 'wb') as f:
                f.write(file_data)
            
            # Salva metadados no Redis
            metadata = {
                'task_id': task_id,
                'file_path': file_path,
                'file_size': len(file_data),
                'format': format_type,
                'created_at': datetime.now().isoformat(),
                'expires_at': (datetime.now() + timedelta(hours=24)).isoformat()
            }
            
            self.redis_client.hset(f"file:{task_id}", mapping=metadata)
            
            print(f"💾 Arquivo armazenado: {file_path}")
            return file_path
            
        except Exception as e:
            print(f"❌ Erro ao armazenar arquivo: {e}")
            raise
    
    def get_file(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Obtém informações de um arquivo armazenado
        
        Returns:
            Dict com informações do arquivo ou None se não encontrado
        """
        try:
            metadata = self.redis_client.hgetall(f"file:{task_id}")
            
            if not metadata:
                return None
            
            # Verifica se o arquivo ainda existe
            file_path = metadata.get('file_path')
            if not file_path or not os.path.exists(file_path):
                self.remove_file(task_id)
                return None
            
            # Verifica se expirou
            expires_at = datetime.fromisoformat(metadata['expires_at'])
            if datetime.now() > expires_at:
                self.remove_file(task_id)
                return None
            
            return metadata
            
        except Exception as e:
            print(f"❌ Erro ao obter arquivo {task_id}: {e}")
            return None
    
    def remove_file(self, task_id: str):
        """
        Remove um arquivo armazenado
        """
        try:
            metadata = self.redis_client.hgetall(f"file:{task_id}")
            
            if metadata.get('file_path'):
                file_path = metadata['file_path']
                if os.path.exists(file_path):
                    os.remove(file_path)
                    print(f"🗑️ Arquivo removido: {file_path}")
            
            # Remove metadados do Redis
            self.redis_client.delete(f"file:{task_id}")
            
        except Exception as e:
            print(f"❌ Erro ao remover arquivo {task_id}: {e}")
    
    def cleanup_expired_files(self):
        """
        Remove arquivos expirados
        """
        try:
            # Busca todos os arquivos
            pattern = "file:*"
            for key in self.redis_client.scan_iter(match=pattern):
                task_id = key.replace("file:", "")
                metadata = self.get_file(task_id)
                
                if not metadata:
                    # Arquivo já foi removido ou expirou
                    self.redis_client.delete(key)
            
            print("🧹 Limpeza de arquivos expirados concluída")
            
        except Exception as e:
            print(f"❌ Erro na limpeza de arquivos: {e}")
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """
        Obtém estatísticas do armazenamento
        """
        try:
            file_count = 0
            total_size = 0
            
            pattern = "file:*"
            for key in self.redis_client.scan_iter(match=pattern):
                metadata = self.redis_client.hgetall(key)
                if metadata.get('file_size'):
                    file_count += 1
                    total_size += int(metadata['file_size'])
            
            return {
                'file_count': file_count,
                'total_size': total_size,
                'total_size_mb': total_size / (1024 * 1024)
            }
            
        except Exception as e:
            print(f"❌ Erro ao obter estatísticas: {e}")
            return {'file_count': 0, 'total_size': 0, 'total_size_mb': 0} 