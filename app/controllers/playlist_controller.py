from flask import Blueprint, request, jsonify
import json
from app.models.playlist_manager import PlaylistManager
from app.models.task_manager import TaskManager
from app.config import Config

playlist_bp = Blueprint('playlist', __name__)

@playlist_bp.route('/playlist/download', methods=['POST'])
def create_playlist_download():
    """
    Cria uma tarefa de download de playlist
    """
    try:
        # Verifica se o conteúdo é JSON
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': 'Content-Type deve ser application/json'
            }), 400
        
        # Obtém os dados do request
        data = request.get_json()
        
        # Validação básica
        if not data:
            return jsonify({
                'success': False,
                'error': 'Dados JSON não fornecidos'
            }), 400
        
        if 'playlist_url' not in data:
            return jsonify({
                'success': False,
                'error': 'Campo "playlist_url" é obrigatório'
            }), 400
        
        if 'format' not in data:
            return jsonify({
                'success': False,
                'error': 'Campo "format" é obrigatório'
            }), 400
        
        playlist_url = data['playlist_url']
        format_type = data['format']
        quality = data.get('quality', 'best')
        platform = data.get('platform', 'youtube')
        
        print(f"📋 Processando playlist: {playlist_url} -> {format_type}")
        
        # Cria o gerenciador de playlist
        playlist_manager = PlaylistManager()
        
        # Cria a tarefa de playlist
        result = playlist_manager.create_playlist_task(
            playlist_url, format_type, quality, platform
        )
        
        if result['success']:
            print(f"✅ Playlist criada: {result['playlist_task_id']}")
            
            return jsonify({
                'success': True,
                'playlist_task_id': result['playlist_task_id'],
                'total_videos': result['total_videos'],
                'video_tasks': result['video_tasks'],
                'message': result['message'],
                'status_url': f'/api/v1/playlist/status/{result["playlist_task_id"]}'
            })
        else:
            return jsonify(result), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@playlist_bp.route('/playlist/status/<playlist_task_id>', methods=['GET'])
def get_playlist_status(playlist_task_id):
    """
    Obtém o status de uma playlist
    """
    try:
        playlist_manager = PlaylistManager()
        result = playlist_manager.get_playlist_status(playlist_task_id)
        
        if result['success']:
            return jsonify(result)
        else:
            return jsonify(result), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@playlist_bp.route('/batch/download', methods=['POST'])
def create_batch_download():
    """
    Cria tarefas de download em lote para múltiplas URLs
    """
    try:
        # Verifica se o conteúdo é JSON
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': 'Content-Type deve ser application/json'
            }), 400
        
        # Obtém os dados do request
        data = request.get_json()
        
        # Validação básica
        if not data:
            return jsonify({
                'success': False,
                'error': 'Dados JSON não fornecidos'
            }), 400
        
        if 'urls' not in data or not isinstance(data['urls'], list):
            return jsonify({
                'success': False,
                'error': 'Campo "urls" deve ser uma lista'
            }), 400
        
        if 'format' not in data:
            return jsonify({
                'success': False,
                'error': 'Campo "format" é obrigatório'
            }), 400
        
        urls = data['urls']
        format_type = data['format']
        quality = data.get('quality', 'best')
        platform = data.get('platform', 'youtube')
        
        if len(urls) > 50:  # Limite de 50 URLs por lote
            return jsonify({
                'success': False,
                'error': 'Máximo de 50 URLs por lote'
            }), 400
        
        print(f"📋 Processando lote: {len(urls)} URLs -> {format_type}")
        
        # Cria o gerenciador de tarefas
        task_manager = TaskManager()
        
        # Cria tarefas para cada URL
        batch_tasks = []
        for i, url in enumerate(urls):
            try:
                task_id = task_manager.create_task(url, format_type, quality, platform)
                batch_tasks.append({
                    'index': i + 1,
                    'url': url,
                    'task_id': task_id,
                    'status': 'pending'
                })
            except Exception as e:
                batch_tasks.append({
                    'index': i + 1,
                    'url': url,
                    'task_id': None,
                    'status': 'failed',
                    'error': str(e)
                })
        
        # Cria ID do lote
        import uuid
        batch_id = f"batch_{uuid.uuid4().hex[:8]}"
        
        # Salva informações do lote no Redis
        batch_data = {
            'id': batch_id,
            'type': 'batch',
            'format': format_type,
            'quality': quality,
            'platform': platform,
            'total_urls': str(len(urls)),
            'completed_urls': '0',
            'failed_urls': '0',
            'tasks': json.dumps(batch_tasks),
            'status': 'processing',
            'created_at': '2025-08-04T01:00:00'
        }
        
        task_manager.redis_client.hset(f"batch:{batch_id}", mapping=batch_data)
        
        print(f"✅ Lote criado: {batch_id}")
        
        return jsonify({
            'success': True,
            'batch_id': batch_id,
            'total_urls': len(urls),
            'tasks': batch_tasks,
            'message': f'Lote processado: {len(urls)} URLs',
            'status_url': f'/api/v1/batch/status/{batch_id}'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@playlist_bp.route('/batch/status/<batch_id>', methods=['GET'])
def get_batch_status(batch_id):
    """
    Obtém o status de um lote de downloads
    """
    try:
        task_manager = TaskManager()
        batch_data = task_manager.redis_client.hgetall(f"batch:{batch_id}")
        
        if not batch_data:
            return jsonify({
                'success': False,
                'error': 'Lote não encontrado'
            }), 404
        
        # Calcula progresso
        total_urls = int(batch_data.get('total_urls', '0'))
        completed_urls = int(batch_data.get('completed_urls', '0'))
        failed_urls = int(batch_data.get('failed_urls', '0'))
        
        progress = 0
        if total_urls > 0:
            progress = int((completed_urls + failed_urls) / total_urls * 100)
        
        return jsonify({
            'success': True,
            'batch': {
                'id': batch_id,
                'status': batch_data.get('status'),
                'progress': progress,
                'total_urls': total_urls,
                'completed_urls': completed_urls,
                'failed_urls': failed_urls,
                'remaining_urls': total_urls - completed_urls - failed_urls
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@playlist_bp.route('/playlist/validate', methods=['POST'])
def validate_playlist():
    """
    Valida uma URL de playlist e retorna informações
    """
    try:
        data = request.get_json()
        
        if not data or 'playlist_url' not in data:
            return jsonify({
                'success': False,
                'error': 'URL da playlist é obrigatória'
            }), 400
        
        playlist_url = data['playlist_url']
        playlist_manager = PlaylistManager()
        
        # Verifica se é uma playlist válida
        if not playlist_manager.is_youtube_playlist(playlist_url):
            return jsonify({
                'success': False,
                'error': 'URL não é uma playlist válida do YouTube'
            }), 400
        
        # Obtém informações da playlist
        videos = playlist_manager.get_playlist_videos(playlist_url)
        
        if not videos:
            return jsonify({
                'success': False,
                'error': 'Não foi possível extrair vídeos da playlist'
            }), 400
        
        return jsonify({
            'success': True,
            'playlist': {
                'url': playlist_url,
                'playlist_id': playlist_manager.extract_playlist_id(playlist_url),
                'total_videos': len(videos),
                'videos': videos[:10],  # Retorna apenas os primeiros 10 vídeos
                'message': f'Playlist válida com {len(videos)} vídeos'
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500 