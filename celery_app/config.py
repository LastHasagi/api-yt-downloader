from celery import Celery
from app.config import Config

def make_celery(app):
    """
    Cria e configura o Celery para a aplicação Flask
    """
    celery = Celery(
        app.import_name,
        backend=Config.CELERY_RESULT_BACKEND,
        broker=Config.CELERY_BROKER_URL
    )
    
    # Configurações do Celery
    celery.conf.update(
        task_serializer=Config.CELERY_TASK_SERIALIZER,
        result_serializer=Config.CELERY_RESULT_SERIALIZER,
        accept_content=Config.CELERY_ACCEPT_CONTENT,
        timezone=Config.CELERY_TIMEZONE,
        enable_utc=Config.CELERY_ENABLE_UTC,
        worker_concurrency=Config.CELERY_WORKER_CONCURRENCY,
        task_always_eager=Config.CELERY_TASK_ALWAYS_EAGER,
        task_track_started=True,
        task_time_limit=Config.DOWNLOAD_TIMEOUT,
        task_soft_time_limit=Config.DOWNLOAD_TIMEOUT - 30,
        worker_prefetch_multiplier=1,
        worker_max_tasks_per_child=1000,
        task_ignore_result=False,
        task_store_errors_even_if_ignored=True,
        worker_send_task_events=True,
        task_send_sent_event=True,
    )
    
    # Configuração de tarefas
    celery.conf.task_routes = {
        'celery_app.tasks.download_tasks.*': {'queue': 'downloads'},
        'celery_app.tasks.maintenance_tasks.*': {'queue': 'maintenance'}
    }
    
    # Configuração de filas
    celery.conf.task_default_queue = 'default'
    celery.conf.task_default_exchange = 'default'
    celery.conf.task_default_routing_key = 'default'
    
    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    
    celery.Task = ContextTask
    return celery 