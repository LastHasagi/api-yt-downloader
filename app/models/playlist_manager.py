import re
import json
from typing import List, Dict, Any
from urllib.parse import urlparse, parse_qs
from app.models.task_manager import TaskManager
from app.models.media_downloader import MediaDownloader
from app.config import Config


class PlaylistManager:
    """
    Gerenciador de playlists para downloads em lote
    """
    
    def __init__(self):
        self.task_manager = TaskManager()
        self.downloader = MediaDownloader()
    
    def is_youtube_playlist(self, url: str) -> bool:
        """
        Verifica se a URL é uma playlist do YouTube
        """
        patterns = [
            r'youtube\.com/playlist\?list=',
            r'youtube\.com/watch\?.*list=',
            r'youtube\.com/.*list='
        ]
        
        for pattern in patterns:
            if re.search(pattern, url):
                return True
        return False
    
    def extract_playlist_id(self, url: str) -> str:
        """
        Extrai o ID da playlist da URL
        """
        if 'list=' in url:
            # Extrai o parâmetro list da URL
            parsed = urlparse(url)
            query_params = parse_qs(parsed.query)
            return query_params.get('list', [None])[0]
        return None
    
    def get_playlist_videos(self, playlist_url: str) -> List[Dict[str, Any]]:
        """
        Obtém lista de vídeos da playlist
        """
        try:
            import yt_dlp
            
            # Configura yt-dlp para extrair informações da playlist
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': True,  # Extrai apenas metadados
                'ignoreerrors': True
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Extrai informações da playlist
                playlist_info = ydl.extract_info(playlist_url, download=False)
                
                if not playlist_info or 'entries' not in playlist_info:
                    return []
                
                videos = []
                for entry in playlist_info['entries']:
                    if entry:
                        videos.append({
                            'id': entry.get('id'),
                            'title': entry.get('title'),
                            'url': entry.get('url') or f"https://www.youtube.com/watch?v={entry.get('id')}",
                            'duration': entry.get('duration'),
                            'thumbnail': entry.get('thumbnail')
                        })
                
                return videos
                
        except Exception as e:
            print(f"❌ Erro ao extrair playlist: {e}")
            return []
    
    def create_playlist_task(self, playlist_url: str, format_type: str, 
                           quality: str = 'best', platform: str = 'youtube') -> Dict[str, Any]:
        """
        Cria uma tarefa de playlist com múltiplos vídeos
        """
        try:
            # Verifica se é uma playlist válida
            if not self.is_youtube_playlist(playlist_url):
                return {
                    'success': False,
                    'error': 'URL não é uma playlist válida do YouTube'
                }
            
            # Obtém vídeos da playlist
            videos = self.get_playlist_videos(playlist_url)
            
            if not videos:
                return {
                    'success': False,
                    'error': 'Não foi possível extrair vídeos da playlist'
                }
            
            # Cria tarefa principal da playlist
            playlist_id = self.extract_playlist_id(playlist_url)
            playlist_task_id = f"playlist_{playlist_id}_{format_type}"
            
            playlist_data = {
                'id': playlist_task_id,
                'type': 'playlist',
                'playlist_url': playlist_url,
                'playlist_id': playlist_id,
                'format': format_type,
                'quality': quality,
                'platform': platform,
                'status': 'processing',
                'total_videos': len(videos),
                'completed_videos': 0,
                'failed_videos': 0,
                'videos': videos,
                'created_at': self.task_manager._get_timestamp() if hasattr(self.task_manager, '_get_timestamp') else '2025-08-04T01:00:00'
            }
            
            # Salva no Redis
            self.task_manager.redis_client.hset(
                f"playlist:{playlist_task_id}", 
                mapping=playlist_data
            )
            
            # Cria tarefas individuais para cada vídeo
            video_tasks = []
            for i, video in enumerate(videos):
                video_task_id = f"{playlist_task_id}_video_{i+1}"
                
                # Cria tarefa individual
                self.task_manager.create_task(
                    video['url'], 
                    format_type, 
                    quality, 
                    platform
                )
                
                video_tasks.append({
                    'task_id': video_task_id,
                    'video_id': video['id'],
                    'title': video['title'],
                    'url': video['url'],
                    'status': 'pending'
                })
            
            return {
                'success': True,
                'playlist_task_id': playlist_task_id,
                'total_videos': len(videos),
                'video_tasks': video_tasks,
                'message': f'Playlist processada: {len(videos)} vídeos encontrados'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao processar playlist: {str(e)}'
            }
    
    def get_playlist_status(self, playlist_task_id: str) -> Dict[str, Any]:
        """
        Obtém status da playlist e seus vídeos
        """
        try:
            playlist_data = self.task_manager.redis_client.hgetall(f"playlist:{playlist_task_id}")
            
            if not playlist_data:
                return {
                    'success': False,
                    'error': 'Playlist não encontrada'
                }
            
            # Calcula progresso
            total_videos = int(playlist_data.get('total_videos', 0))
            completed_videos = int(playlist_data.get('completed_videos', 0))
            failed_videos = int(playlist_data.get('failed_videos', 0))
            
            progress = 0
            if total_videos > 0:
                progress = int((completed_videos + failed_videos) / total_videos * 100)
            
            return {
                'success': True,
                'playlist': {
                    'id': playlist_task_id,
                    'status': playlist_data.get('status'),
                    'progress': progress,
                    'total_videos': total_videos,
                    'completed_videos': completed_videos,
                    'failed_videos': failed_videos,
                    'remaining_videos': total_videos - completed_videos - failed_videos
                }
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': f'Erro ao obter status: {str(e)}'
            }
    
    def update_playlist_progress(self, playlist_task_id: str, video_task_id: str, 
                               status: str, error: str = None):
        """
        Atualiza progresso da playlist quando um vídeo é concluído
        """
        try:
            playlist_key = f"playlist:{playlist_task_id}"
            
            if status == 'completed':
                # Incrementa vídeos completados
                self.task_manager.redis_client.hincrby(playlist_key, 'completed_videos', 1)
            elif status == 'failed':
                # Incrementa vídeos falhados
                self.task_manager.redis_client.hincrby(playlist_key, 'failed_videos', 1)
            
            # Atualiza status geral
            total_videos = int(self.task_manager.redis_client.hget(playlist_key, 'total_videos') or 0)
            completed_videos = int(self.task_manager.redis_client.hget(playlist_key, 'completed_videos') or 0)
            failed_videos = int(self.task_manager.redis_client.hget(playlist_key, 'failed_videos') or 0)
            
            if completed_videos + failed_videos >= total_videos:
                self.task_manager.redis_client.hset(playlist_key, 'status', 'completed')
            
        except Exception as e:
            print(f"❌ Erro ao atualizar progresso da playlist: {e}") 