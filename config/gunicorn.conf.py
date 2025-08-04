# Configuração do Gunicorn para produção
import os
import multiprocessing

# Configurações básicas
bind = f"0.0.0.0:{os.environ.get('PORT', 8000)}"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 50

# Timeouts
timeout = 30
keepalive = 2
graceful_timeout = 30

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s" %(D)s'

# Process naming
proc_name = "youtube-downloader-api"

# Preload app
preload_app = True

# Worker lifecycle
max_requests_jitter = 50
worker_tmp_dir = "/dev/shm"

# Security
limit_request_line = 4094
limit_request_fields = 100
limit_request_field_size = 8190

def when_ready(server):
    """Callback executado quando o servidor está pronto"""
    server.log.info("🚀 YouTube Downloader API iniciada com Gunicorn")
    server.log.info(f"📡 Servidor rodando em: {bind}")
    server.log.info(f"🔧 Workers: {workers}")

def on_starting(server):
    """Callback executado quando o servidor está iniciando"""
    server.log.info("🎬 Iniciando YouTube Downloader API...")

def on_exit(server):
    """Callback executado quando o servidor está parando"""
    server.log.info("👋 YouTube Downloader API parando...") 