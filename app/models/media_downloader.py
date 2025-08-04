import json
import re
import sys
import tempfile
import os
import base64
import threading
import time
from typing import Dict, Any, Optional
import yt_dlp
from app.config import Config


class MediaDownloader:
    """
    Modelo para download de vídeos do YouTube e Instagram
    """
    
    def __init__(self):
        self.supported_formats = Config.SUPPORTED_FORMATS
        self.supported_platforms = ['youtube', 'instagram']
        
        # Padrões do YouTube
        self.youtube_patterns = [
            r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=[\w-]+',
            r'(?:https?://)?(?:www\.)?youtu\.be/[\w-]+',
            r'(?:https?://)?(?:www\.)?youtube\.com/embed/[\w-]+',
            r'(?:https?://)?(?:www\.)?youtube\.com/v/[\w-]+',
            # YouTube Shorts
            r'(?:https?://)?(?:www\.)?youtube\.com/shorts/[\w-]+',
            r'(?:https?://)?(?:www\.)?youtube\.com/shorts/[\w-]+\?si=[\w-]+',
            r'(?:https?://)?(?:www\.)?youtube\.com/shorts/[\w-]+\?feature=share',
            r'(?:https?://)?(?:www\.)?youtube\.com/shorts/[\w-]+\?t=[\w-]+'
        ]
        
        # Padrões do Instagram
        self.instagram_patterns = [
            # Posts
            r'(?:https?://)?(?:www\.)?instagram\.com/p/[\w-]+/?',
            r'(?:https?://)?(?:www\.)?instagram\.com/p/[\w-]+/\?.*',
            # Reels
            r'(?:https?://)?(?:www\.)?instagram\.com/reel/[\w-]+/?',
            r'(?:https?://)?(?:www\.)?instagram\.com/reel/[\w-]+/\?.*',
            # Stories
            r'(?:https?://)?(?:www\.)?instagram\.com/stories/[\w.-]+/[\w-]+/?',
            r'(?:https?://)?(?:www\.)?instagram\.com/stories/[\w.-]+/[\w-]+/\?.*',
            # TV/IGTV
            r'(?:https?://)?(?:www\.)?instagram\.com/tv/[\w-]+/?',
            r'(?:https?://)?(?:www\.)?instagram\.com/tv/[\w-]+/\?.*',
            # URLs curtas do Instagram
            r'(?:https?://)?(?:www\.)?instagram\.com/[\w-]+/?',
            r'(?:https?://)?(?:www\.)?instagram\.com/[\w-]+/\?.*'
        ]
    
    def detect_platform(self, url: str) -> str:
        """
        Detecta se a URL é do YouTube ou Instagram
        """
        if self.is_youtube_url(url):
            return 'youtube'
        elif self.is_instagram_url(url):
            return 'instagram'
        return 'unknown'
    
    def is_youtube_url(self, url: str) -> bool:
        """
        Verifica se a URL é uma URL válida do YouTube
        """
        if not url:
            return False
        
        for pattern in self.youtube_patterns:
            if re.match(pattern, url):
                return True
        return False
    
    def is_instagram_url(self, url: str) -> bool:
        """
        Verifica se a URL é uma URL válida do Instagram
        """
        if not url:
            return False
        
        for pattern in self.instagram_patterns:
            if re.match(pattern, url):
                return True
        return False
    
    def validate_format(self, format_type: str, platform: str = 'youtube') -> bool:
        """
        Verifica se o formato é suportado para a plataforma
        """
        if platform == 'instagram':
            # Instagram suporta apenas MP4 e MP3
            return format_type.lower() in ['mp4', 'mp3']
        else:
            # YouTube suporta todos os formatos
            return format_type.lower() in self.supported_formats
    
    def validate_quality(self, quality: str, platform: str = 'youtube') -> bool:
        """
        Verifica se a qualidade é suportada para a plataforma
        """
        if platform == 'instagram':
            # Instagram só suporta 'best' (única qualidade disponível)
            return quality.lower() == 'best'
        else:
            # YouTube suporta todas as qualidades
            return True
    
    def get_ydl_opts(self, format_type: str, quality: str = 'best', platform: str = 'youtube') -> Dict[str, Any]:
        """
        Configura as opções do yt-dlp baseado no formato, qualidade e plataforma
        """
        base_opts = {
            'quiet': True,
            'no_warnings': True,
            'nocheckcertificate': True,
            'ignoreerrors': False,
            'no_color': True,
            'extractaudio': False,
            'audioformat': 'mp3',
            'audioquality': '0',
            'recodevideo': 'mp4',
            'merge_output_format': 'mp4',
            'writesubtitles': False,
            'writeautomaticsub': False,
            'writethumbnail': False,
            'writeinfojson': False,
            'writedescription': False,
            'writeannotations': False,
            'writecomments': False,
            'getcomments': False,
            'writeplaylistmetafiles': False,
            'extract_flat': False,
            'skip_download': False,
            'noplaylist': True,
            'playlist_items': None,
            'playlist_start': 1,
            'playlist_end': 1,
            'playlist_reverse': False,
            'playlist_random': False,
            'nocheckcertificate': True,
            'prefer_insecure': True,
            'http_headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
        }
        
        # Configurações específicas para Instagram
        if platform == 'instagram':
            base_opts.update({
                'cookiefile': None,  # Instagram pode precisar de cookies
                'extractor_args': {
                    'instagram': {
                        'login': None,  # Login opcional
                        'password': None
                    }
                }
            })
        
        if format_type.lower() == 'mp3':
            audio_quality = Config.AUDIO_QUALITIES.get(quality, '0')
            base_opts.update({
                'format': 'bestaudio[ext=m4a]/bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': audio_quality,
                }],
                'extractaudio': True,
                'audioformat': 'mp3',
                'audioquality': audio_quality
            })
        elif format_type.lower() == 'wav':
            audio_quality = Config.AUDIO_QUALITIES.get(quality, '0')
            base_opts.update({
                'format': 'bestaudio[ext=m4a]/bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'wav',
                    'preferredquality': audio_quality,
                }],
                'extractaudio': True,
                'audioformat': 'wav',
                'audioquality': audio_quality
            })
        else:  # mp4
            if quality == 'best':
                base_opts.update({
                    'format': 'best[ext=mp4]/best',
                    'merge_output_format': 'mp4'
                })
            else:
                # Para qualidades específicas, usa format mais específico
                height = quality.replace('p', '')
                if height == '2160':
                    # Para 4K, força o formato específico
                    base_opts.update({
                        'format': '401+140/401/400+140/400/313+251/313',
                        'merge_output_format': 'mp4'
                    })
                elif height == '1440':
                    # Para 2K
                    base_opts.update({
                        'format': '400+140/400/271+251/271',
                        'merge_output_format': 'mp4'
                    })
                elif height == '1080':
                    # Para Full HD
                    base_opts.update({
                        'format': '137+140/137/248+251/248',
                        'merge_output_format': 'mp4'
                    })
                elif height == '720':
                    # Para HD
                    base_opts.update({
                        'format': '136+140/136/247+251/247',
                        'merge_output_format': 'mp4'
                    })
                else:
                    # Para outras qualidades
                    base_opts.update({
                        'format': f'best[height={height}][ext=mp4]/best[height={height}]/best[height<={height}][ext=mp4]/best[ext=mp4]/best',
                        'merge_output_format': 'mp4'
                    })
        
        return base_opts
    
    def download_to_memory(self, url: str, format_type: str, quality: str = 'best', platform: str = 'youtube') -> Optional[bytes]:
        """
        Baixa o arquivo diretamente para a memória sem salvar no disco
        """
        result = [None]
        exception = [None]
        
        def download_worker():
            try:
                # Configura as opções do yt-dlp
                ydl_opts = self.get_ydl_opts(format_type, quality, platform)
                print(f"🎯 Download configurado: {platform} - {format_type} - {quality}")
                print(f"📋 Format configurado: {ydl_opts.get('format', 'N/A')}")
                print(f"📋 Platform: {platform}")
                print(f"📋 Qualidade específica aplicada: {quality}")
                
                # Cria um buffer temporário para capturar a saída
                with tempfile.TemporaryDirectory() as temp_dir:
                    ydl_opts['outtmpl'] = os.path.join(temp_dir, 'video.%(ext)s')
                    
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                        # Baixa o arquivo diretamente
                        ydl.download([url])
                        
                        # Encontra o arquivo baixado
                        downloaded_files = [f for f in os.listdir(temp_dir) if os.path.isfile(os.path.join(temp_dir, f))]
                        
                        if downloaded_files:
                            file_path = os.path.join(temp_dir, downloaded_files[0])
                            
                            # Verifica o tamanho do arquivo (apenas para logging)
                            file_size = os.path.getsize(file_path)
                            print(f"📁 Arquivo baixado: {file_size // (1024*1024)}MB")
                            
                            with open(file_path, 'rb') as f:
                                result[0] = f.read()
            except Exception as e:
                exception[0] = e
        
        # Inicia o download em uma thread separada
        download_thread = threading.Thread(target=download_worker)
        download_thread.daemon = True
        download_thread.start()
        
        # Aguarda o download com timeout
        download_thread.join(timeout=Config.DOWNLOAD_TIMEOUT)
        
        if download_thread.is_alive():
            print(f"Timeout no download após {Config.DOWNLOAD_TIMEOUT} segundos", file=sys.stderr)
            return None
        
        if exception[0]:
            print(f"Erro ao baixar o arquivo: {str(exception[0])}", file=sys.stderr)
            return None
        
        return result[0]
    
    def process_download_request(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processa uma requisição de download e retorna o resultado
        """
        try:
            # Validação dos campos obrigatórios
            if 'url' not in data:
                return {
                    'success': False,
                    'error': 'Campo "url" é obrigatório'
                }
            
            if 'format' not in data:
                return {
                    'success': False,
                    'error': 'Campo "format" é obrigatório'
                }
            
            url = data['url']
            format_type = data['format']
            
            # Detecta a plataforma
            platform = self.detect_platform(url)
            
            if platform == 'unknown':
                return {
                    'success': False,
                    'error': 'URL não é uma URL válida do YouTube ou Instagram'
                }
            
            # Validação do formato para a plataforma
            if not self.validate_format(format_type, platform):
                if platform == 'instagram':
                    return {
                        'success': False,
                        'error': f'Formato "{format_type}" não é suportado para Instagram. Formatos suportados: mp4, mp3'
                    }
                else:
                    return {
                        'success': False,
                        'error': f'Formato "{format_type}" não é suportado. Formatos suportados: {", ".join(self.supported_formats)}'
                    }
            
            # Obtém a qualidade (padrão: best)
            quality = data.get('quality', 'best')
            
            # Validação da qualidade para a plataforma
            if not self.validate_quality(quality, platform):
                if platform == 'instagram':
                    return {
                        'success': False,
                        'error': f'Qualidade "{quality}" não é suportada para Instagram. Use "best" para a melhor qualidade disponível.'
                    }
                else:
                    return {
                        'success': False,
                        'error': f'Qualidade "{quality}" não é suportada.'
                    }
            
            # Download do arquivo
            file_data = self.download_to_memory(url, format_type, quality, platform)
            
            if file_data is None:
                # Verifica se é um erro específico do Instagram
                if platform == 'instagram':
                    return {
                        'success': False,
                        'error': 'Vídeo privado ou não disponível. Verifique se o vídeo é público e está acessível.'
                    }
                else:
                    return {
                        'success': False,
                        'error': 'Falha ao baixar o arquivo'
                    }
            
            # Log do tamanho do arquivo
            print(f"📊 Tamanho final do arquivo: {len(file_data) // (1024*1024)}MB")
            
            # Retorna o arquivo em base64 para envio
            file_base64 = base64.b64encode(file_data).decode('utf-8')
            
            return {
                'success': True,
                'platform': platform,
                'format': format_type,
                'url': url,
                'file_data': file_base64,
                'file_size': len(file_data),
                'message': f'Arquivo baixado com sucesso do {platform} no formato {format_type}'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro inesperado: {str(e)}'
            }


# Mantém compatibilidade com o nome antigo
YouTubeDownloader = MediaDownloader 