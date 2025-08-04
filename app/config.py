import os

class Config:
    """Configurações base da aplicação"""
    
    # Configurações gerais
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('DEBUG', 'True').lower() == 'true'
    
    # Configurações do YouTube Downloader
    DOWNLOAD_TIMEOUT = int(os.environ.get('DOWNLOAD_TIMEOUT', 300))  # 5 minutos
    MAX_FILE_SIZE = int(os.environ.get('MAX_FILE_SIZE', 500 * 1024 * 1024))  # 500MB
    
    # Formatos suportados
    SUPPORTED_FORMATS = ['mp3', 'mp4', 'wav']
    
    # Plataformas suportadas
    SUPPORTED_PLATFORMS = ['youtube', 'instagram']
    
    # Formatos específicos por plataforma
    YOUTUBE_FORMATS = ['mp3', 'mp4', 'wav']
    INSTAGRAM_FORMATS = ['mp3', 'mp4']  # Instagram não suporta WAV
    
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
    
    # Configurações de logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    
    # Configurações de CORS (se necessário)
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',') 