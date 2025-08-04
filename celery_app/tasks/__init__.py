# Celery Tasks Package

from celery import Celery
from app.config import Config

# Cria instância do Celery
celery = Celery('youtube_downloader')

# Configura o Celery
celery.conf.update(
    broker_url=Config.CELERY_BROKER_URL,
    result_backend=Config.CELERY_RESULT_BACKEND,
    task_serializer=Config.CELERY_TASK_SERIALIZER,
    result_serializer=Config.CELERY_RESULT_SERIALIZER,
    accept_content=Config.CELERY_ACCEPT_CONTENT,
    timezone=Config.CELERY_TIMEZONE,
    enable_utc=Config.CELERY_ENABLE_UTC,
    worker_concurrency=Config.CELERY_WORKER_CONCURRENCY,
    task_always_eager=Config.CELERY_TASK_ALWAYS_EAGER,
    task_ignore_result=False,
    task_store_errors_even_if_ignored=True,
    worker_send_task_events=True,
    task_send_sent_event=True,
    # Configurações específicas para Windows
    worker_pool='solo',  # Usa pool solo no Windows
    worker_prefetch_multiplier=1,  # Reduz prefetch
    task_acks_late=True,  # Confirma tarefas após conclusão
    worker_disable_rate_limits=True,  # Desabilita rate limits
    worker_max_tasks_per_child=1000,  # Reinicia workers periodicamente
)

# Configura rotas de tarefas
celery.conf.task_routes = {
    'celery_app.tasks.download_tasks.*': {'queue': 'downloads'},
    'celery_app.tasks.maintenance_tasks.*': {'queue': 'maintenance'}
}

celery.conf.task_default_queue = 'default'
celery.conf.task_default_exchange = 'default'
celery.conf.task_default_routing_key = 'default'

# Importa as tarefas
from .download_tasks import download_media_async
from .maintenance_tasks import cleanup_old_tasks_async, health_check_async, optimize_storage_async

# Registra as tarefas
download_media_async = celery.task(download_media_async)
cleanup_old_tasks_async = celery.task(cleanup_old_tasks_async)
health_check_async = celery.task(health_check_async)
optimize_storage_async = celery.task(optimize_storage_async) 