import os
import tempfile
import base64
from celery import current_task
from app.models.media_downloader import MediaDownloader
from app.models.task_manager import TaskManager
from app.models.file_storage import FileStorage
from app.config import Config


def download_media_async(task_id: str, url: str, format_type: str, 
                        quality: str = 'best', platform: str = 'youtube'):
    """
    Tarefa assíncrona para download de mídia
    """
    task_manager = TaskManager()
    file_storage = FileStorage()
    downloader = MediaDownloader()
    
    try:
        # Atualiza status para 'downloading'
        task_manager.update_task_progress(task_id, 10, 'downloading')
        current_task.update_state(state='DOWNLOADING', meta={'progress': 10})
        
        print(f"🚀 Iniciando download assíncrono: {url} -> {format_type}")
        
        # Valida a URL e formato
        if not downloader.is_youtube_url(url) and not downloader.is_instagram_url(url):
            raise ValueError("URL não suportada")
        
        if not downloader.validate_format(format_type, platform):
            raise ValueError(f"Formato {format_type} não suportado para {platform}")
        
        # Atualiza progresso
        task_manager.update_task_progress(task_id, 20)
        current_task.update_state(state='DOWNLOADING', meta={'progress': 20})
        
        # Configura opções do yt-dlp
        ydl_opts = downloader.get_ydl_opts(format_type, quality, platform)
        
        # Atualiza progresso
        task_manager.update_task_progress(task_id, 30)
        current_task.update_state(state='DOWNLOADING', meta={'progress': 30})
        
        # Faz o download
        with tempfile.TemporaryDirectory() as temp_dir:
            # Configura o diretório temporário
            os.chdir(temp_dir)
            
            # Atualiza progresso
            task_manager.update_task_progress(task_id, 40)
            current_task.update_state(state='DOWNLOADING', meta={'progress': 40})
            
            # Executa o download
            file_data = downloader.download_to_memory(url, format_type, quality, platform)
            
            if not file_data:
                raise Exception("Falha no download - nenhum dado retornado")
            
            # Atualiza progresso
            task_manager.update_task_progress(task_id, 80)
            current_task.update_state(state='PROCESSING', meta={'progress': 80})
            
            # Armazena o arquivo
            file_path = file_storage.store_file(task_id, file_data, format_type)
            file_size = len(file_data)
            
            # Atualiza progresso
            task_manager.update_task_progress(task_id, 90)
            current_task.update_state(state='PROCESSING', meta={'progress': 90})
            
            # Gera URL de download
            download_url = f"/api/v1/queue/download/{task_id}"
            
            # Marca como concluída
            task_manager.complete_task(task_id, file_size, download_url)
            current_task.update_state(state='COMPLETED', meta={'progress': 100})
            
            print(f"✅ Download assíncrono concluído: {task_id} - {file_size} bytes")
            
            return {
                'success': True,
                'task_id': task_id,
                'file_size': file_size,
                'download_url': download_url
            }
            
    except Exception as e:
        error_msg = f"Erro no download: {str(e)}"
        print(f"❌ {error_msg}")
        
        # Marca como falhada
        task_manager.fail_task(task_id, error_msg)
        current_task.update_state(state='FAILURE', meta={'error': error_msg})
        
        return {
            'success': False,
            'task_id': task_id,
            'error': error_msg
        } 