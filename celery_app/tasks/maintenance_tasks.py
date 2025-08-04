from celery import current_task
from app.models.task_manager import TaskManager
from app.models.file_storage import FileStorage


def cleanup_old_tasks_async():
    """
    Tarefa assíncrona para limpeza de tarefas antigas
    """
    try:
        task_manager = TaskManager()
        file_storage = FileStorage()
        
        # Limpa tarefas antigas
        task_manager.cleanup_old_tasks(days=7)
        
        # Limpa arquivos expirados
        file_storage.cleanup_expired_files()
        
        print("🧹 Limpeza de tarefas antigas concluída")
        return {'success': True}
    except Exception as e:
        print(f"❌ Erro na limpeza: {e}")
        return {'success': False, 'error': str(e)}


def health_check_async():
    """
    Tarefa assíncrona para verificação de saúde do sistema
    """
    try:
        task_manager = TaskManager()
        file_storage = FileStorage()
        
        # Obtém estatísticas
        task_stats = task_manager.get_stats()
        storage_stats = file_storage.get_storage_stats()
        
        health_status = {
            'redis_connected': True,
            'task_stats': task_stats,
            'storage_stats': storage_stats,
            'timestamp': '2024-01-15T10:30:00'
        }
        
        print("💚 Health check concluído")
        return health_status
        
    except Exception as e:
        print(f"❌ Erro no health check: {e}")
        return {
            'redis_connected': False,
            'error': str(e),
            'timestamp': '2024-01-15T10:30:00'
        }


def optimize_storage_async():
    """
    Tarefa assíncrona para otimização de armazenamento
    """
    try:
        file_storage = FileStorage()
        
        # Limpa arquivos expirados
        file_storage.cleanup_expired_files()
        
        # Obtém estatísticas após limpeza
        stats = file_storage.get_storage_stats()
        
        print(f"🔧 Otimização de armazenamento concluída: {stats['file_count']} arquivos, {stats['total_size_mb']:.2f}MB")
        return {
            'success': True,
            'stats': stats
        }
        
    except Exception as e:
        print(f"❌ Erro na otimização: {e}")
        return {'success': False, 'error': str(e)} 