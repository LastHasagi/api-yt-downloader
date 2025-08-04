import json
import uuid
import time
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import redis
from app.config import Config


class TaskManager:
    """
    Gerenciador de tarefas para downloads assíncronos
    """
    
    def __init__(self):
        self.redis_client = None
        self._connect_redis()
    
    def _connect_redis(self):
        """Conecta ao Redis usando as configurações do ambiente"""
        try:
            # Configurações do Redis (serão definidas via env vars)
            redis_url = Config.REDIS_URL
            self.redis_client = redis.from_url(redis_url)
            
            # Testa a conexão
            self.redis_client.ping()
            print("✅ Conectado ao Redis com sucesso")
            
        except Exception as e:
            print(f"❌ Erro ao conectar ao Redis: {e}")
            # Fallback para desenvolvimento local
            self.redis_client = redis.Redis(
                host='localhost',
                port=6379,
                db=0,
                decode_responses=True
            )
    
    def create_task(self, url: str, format_type: str, quality: str = 'best', 
                   platform: str = 'youtube') -> str:
        """
        Cria uma nova tarefa de download
        
        Returns:
            str: ID da tarefa
        """
        task_id = str(uuid.uuid4())
        
        task_data = {
            'id': task_id,
            'url': url,
            'format': format_type,
            'quality': quality,
            'platform': platform,
            'status': 'pending',
            'progress': '0',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'error': '',
            'file_size': '0',
            'download_url': ''
        }
        
        # Salva a tarefa no Redis
        self.redis_client.hset(f"task:{task_id}", mapping=task_data)
        
        # Adiciona à lista de tarefas ativas
        self.redis_client.sadd("active_tasks", task_id)
        
        print(f"📋 Tarefa criada: {task_id}")
        return task_id
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Obtém o status de uma tarefa
        
        Returns:
            Dict com informações da tarefa ou None se não encontrada
        """
        try:
            task_data = self.redis_client.hgetall(f"task:{task_id}")
            
            if not task_data:
                return None
            
            # Converte valores para tipos apropriados
            if task_data.get('progress'):
                task_data['progress'] = int(task_data['progress'])
            
            if task_data.get('file_size'):
                task_data['file_size'] = int(task_data['file_size'])
            
            return task_data
            
        except Exception as e:
            print(f"❌ Erro ao obter status da tarefa {task_id}: {e}")
            return None
    
    def update_task_progress(self, task_id: str, progress: int, 
                           status: str = None, error: str = None):
        """
        Atualiza o progresso de uma tarefa
        """
        try:
            updates = {
                'progress': str(progress),
                'updated_at': datetime.now().isoformat()
            }
            
            if status:
                updates['status'] = status
            
            if error:
                updates['error'] = error
            
            self.redis_client.hset(f"task:{task_id}", mapping=updates)
            
        except Exception as e:
            print(f"❌ Erro ao atualizar progresso da tarefa {task_id}: {e}")
    
    def complete_task(self, task_id: str, file_size: int, download_url: str):
        """
        Marca uma tarefa como concluída
        """
        try:
            updates = {
                'status': 'completed',
                'progress': '100',
                'file_size': str(file_size),
                'download_url': download_url,
                'updated_at': datetime.now().isoformat()
            }
            
            self.redis_client.hset(f"task:{task_id}", mapping=updates)
            
            # Remove da lista de tarefas ativas
            self.redis_client.srem("active_tasks", task_id)
            
            # Adiciona à lista de tarefas concluídas
            self.redis_client.sadd("completed_tasks", task_id)
            
            print(f"✅ Tarefa concluída: {task_id}")
            
        except Exception as e:
            print(f"❌ Erro ao completar tarefa {task_id}: {e}")
    
    def fail_task(self, task_id: str, error: str):
        """
        Marca uma tarefa como falhada
        """
        try:
            updates = {
                'status': 'failed',
                'error': error,
                'updated_at': datetime.now().isoformat()
            }
            
            self.redis_client.hset(f"task:{task_id}", mapping=updates)
            
            # Remove da lista de tarefas ativas
            self.redis_client.srem("active_tasks", task_id)
            
            # Adiciona à lista de tarefas falhadas
            self.redis_client.sadd("failed_tasks", task_id)
            
            print(f"❌ Tarefa falhou: {task_id} - {error}")
            
        except Exception as e:
            print(f"❌ Erro ao marcar tarefa como falhada {task_id}: {e}")
    
    def get_active_tasks(self) -> list:
        """
        Obtém lista de tarefas ativas
        """
        try:
            task_ids = self.redis_client.smembers("active_tasks")
            tasks = []
            
            for task_id in task_ids:
                task_data = self.get_task_status(task_id)
                if task_data:
                    tasks.append(task_data)
            
            return tasks
            
        except Exception as e:
            print(f"❌ Erro ao obter tarefas ativas: {e}")
            return []
    
    def cleanup_old_tasks(self, days: int = 7):
        """
        Remove tarefas antigas do Redis
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            # Busca todas as tarefas
            pattern = "task:*"
            for key in self.redis_client.scan_iter(match=pattern):
                task_data = self.redis_client.hgetall(key)
                
                if task_data.get('created_at'):
                    created_at = datetime.fromisoformat(task_data['created_at'])
                    
                    if created_at < cutoff_date:
                        self.redis_client.delete(key)
                        print(f"🗑️ Tarefa antiga removida: {key}")
            
        except Exception as e:
            print(f"❌ Erro ao limpar tarefas antigas: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Obtém estatísticas das tarefas
        """
        try:
            active_count = self.redis_client.scard("active_tasks")
            completed_count = self.redis_client.scard("completed_tasks")
            failed_count = self.redis_client.scard("failed_tasks")
            
            return {
                'active': active_count,
                'completed': completed_count,
                'failed': failed_count,
                'total': active_count + completed_count + failed_count
            }
            
        except Exception as e:
            print(f"❌ Erro ao obter estatísticas: {e}")
            return {'active': 0, 'completed': 0, 'failed': 0, 'total': 0} 