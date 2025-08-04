import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

class Config:
    """Configurações base da aplicação"""
    
    # ========================================
    # CONFIGURAÇÕES GERAIS
    # ========================================
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    # ========================================
    # CONFIGURAÇÕES DE DOWNLOAD
    # ========================================
    DOWNLOAD_TIMEOUT = int(os.environ.get('DOWNLOAD_TIMEOUT', 300))  # 5 minutos
    MAX_FILE_SIZE = int(os.environ.get('MAX_FILE_SIZE', 500 * 1024 * 1024))  # 500MB
    
    # ========================================
    # CONFIGURAÇÕES DO REDIS
    # ========================================
    REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    
    # ========================================
    # CONFIGURAÇÕES DO CELERY
    # ========================================
    CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', REDIS_URL)
    CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', REDIS_URL)
    CELERY_TASK_SERIALIZER = 'json'
    CELERY_RESULT_SERIALIZER = 'json'
    CELERY_ACCEPT_CONTENT = ['json']
    CELERY_TIMEZONE = 'UTC'
    CELERY_ENABLE_UTC = True
    
    # Configurações de Workers
    CELERY_WORKER_CONCURRENCY = int(os.environ.get('CELERY_WORKER_CONCURRENCY', 2))
    CELERY_TASK_ALWAYS_EAGER = os.environ.get('CELERY_TASK_ALWAYS_EAGER', 'False').lower() == 'true'
    
    # ========================================
    # CONFIGURAÇÕES DE FORMATOS
    # ========================================
    SUPPORTED_FORMATS = ['mp3', 'mp4', 'wav']
    SUPPORTED_PLATFORMS = ['youtube', 'instagram']
    
    # Formatos específicos por plataforma
    YOUTUBE_FORMATS = ['mp3', 'mp4', 'wav']
    INSTAGRAM_FORMATS = ['mp3', 'mp4']  # Instagram não suporta WAV
    
    # ========================================
    # CONFIGURAÇÕES DE QUALIDADE
    # ========================================
    # Qualidades de vídeo suportadas
    VIDEO_QUALITIES = {
        '144p': 'worstvideo[height<=144]',
        '240p': 'worstvideo[height<=240]',
        '360p': 'worstvideo[height<=360]',
        '480p': 'worstvideo[height<=480]',
        '720p': 'worstvideo[height<=720]',
        '1080p': 'worstvideo[height<=1080]',
        '1440p': 'worstvideo[height<=1440]',
        '2160p': 'worstvideo[height<=2160]',
        'best': 'bestvideo'
    }
    
    # Qualidades de áudio suportadas
    AUDIO_QUALITIES = {
        '64k': '64',
        '128k': '128',
        '192k': '192',
        '256k': '256',
        '320k': '320',
        'best': '0'
    }
    
    # ========================================
    # CONFIGURAÇÕES DE LOGGING
    # ========================================
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    
    # ========================================
    # CONFIGURAÇÕES DE CORS
    # ========================================
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
    
    # ========================================
    # CONFIGURAÇÕES DE AMBIENTE
    # ========================================
    ENVIRONMENT = os.environ.get('ENVIRONMENT', 'development')
    IS_PRODUCTION = ENVIRONMENT == 'production' or os.environ.get('RAILWAY_ENVIRONMENT') is not None
    
    # ========================================
    # CONFIGURAÇÕES DE MONITORAMENTO
    # ========================================
    ENABLE_FLOWER = os.environ.get('ENABLE_FLOWER', 'True').lower() == 'true'
    FLOWER_PORT = int(os.environ.get('FLOWER_PORT', 5555))
    
    # ========================================
    # CONFIGURAÇÕES DE PORTA
    # ========================================
    PORT = int(os.environ.get('PORT', 8000))
    
    @classmethod
    def get_redis_info(cls):
        """Retorna informações do Redis para debug"""
        return {
            'url': cls.REDIS_URL,
            'broker': cls.CELERY_BROKER_URL,
            'backend': cls.CELERY_RESULT_BACKEND
        }
    
    @classmethod
    def get_celery_info(cls):
        """Retorna informações do Celery para debug"""
        return {
            'worker_concurrency': cls.CELERY_WORKER_CONCURRENCY,
            'task_always_eager': cls.CELERY_TASK_ALWAYS_EAGER,
            'timeout': cls.DOWNLOAD_TIMEOUT
        } 