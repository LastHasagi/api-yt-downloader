from flask import Blueprint, request, jsonify, send_file
import os
import base64
from app.models.task_manager import TaskManager
from app.models.file_storage import FileStorage
from app.models.media_downloader import MediaDownloader
from celery_app.tasks import download_media_async
from app.config import Config

queue_bp = Blueprint('queue', __name__)

@queue_bp.route('/download', methods=['POST'])
def create_download_task():
    """
    Cria uma nova tarefa de download assíncrono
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
        
        if 'url' not in data:
            return jsonify({
                'success': False,
                'error': 'Campo "url" é obrigatório'
            }), 400
        
        if 'format' not in data:
            return jsonify({
                'success': False,
                'error': 'Campo "format" é obrigatório'
            }), 400
        
        url = data['url']
        format_type = data['format']
        quality = data.get('quality', 'best')
        platform = data.get('platform', 'youtube')
        
        print(f"📋 Criando tarefa de download: {url} -> {format_type}")
        
        # Valida a URL e formato
        downloader = MediaDownloader()
        if not downloader.is_youtube_url(url) and not downloader.is_instagram_url(url):
            return jsonify({
                'success': False,
                'error': 'URL não suportada'
            }), 400
        
        if not downloader.validate_format(format_type, platform):
            return jsonify({
                'success': False,
                'error': f'Formato {format_type} não suportado para {platform}'
            }), 400
        
        # Cria a tarefa
        task_manager = TaskManager()
        task_id = task_manager.create_task(url, format_type, quality, platform)
        
        # Inicia o download assíncrono
        download_media_async.delay(task_id, url, format_type, quality, platform)
        
        print(f"✅ Tarefa criada: {task_id}")
        
        return jsonify({
            'success': True,
            'task_id': task_id,
            'status': 'pending',
            'message': 'Download iniciado. Use o task_id para verificar o status.',
            'status_url': f'/api/v1/queue/status/{task_id}',
            'download_url': f'/api/v1/queue/download/{task_id}'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@queue_bp.route('/status/<task_id>', methods=['GET'])
def get_task_status(task_id):
    """
    Obtém o status de uma tarefa de download
    """
    try:
        task_manager = TaskManager()
        task_data = task_manager.get_task_status(task_id)
        
        if not task_data:
            return jsonify({
                'success': False,
                'error': 'Tarefa não encontrada'
            }), 404
        
        return jsonify({
            'success': True,
            'task': task_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@queue_bp.route('/download/<task_id>', methods=['GET'])
def download_completed_file(task_id):
    """
    Baixa um arquivo concluído
    """
    try:
        task_manager = TaskManager()
        task_data = task_manager.get_task_status(task_id)
        
        if not task_data:
            return jsonify({
                'success': False,
                'error': 'Tarefa não encontrada'
            }), 404
        
        if task_data['status'] != 'completed':
            return jsonify({
                'success': False,
                'error': f'Download ainda não concluído. Status: {task_data["status"]}',
                'progress': task_data.get('progress', 0)
            }), 400
        
        # Obtém o arquivo armazenado
        file_storage = FileStorage()
        file_info = file_storage.get_file(task_id)
        
        if not file_info:
            return jsonify({
                'success': False,
                'error': 'Arquivo não encontrado ou expirado'
            }), 404
        
        # Envia o arquivo
        file_path = file_info['file_path']
        filename = f"{task_data['platform']}_download.{task_data['format']}"
        
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/octet-stream'
        )
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@queue_bp.route('/tasks', methods=['GET'])
def get_active_tasks():
    """
    Lista todas as tarefas ativas
    """
    try:
        task_manager = TaskManager()
        active_tasks = task_manager.get_active_tasks()
        
        return jsonify({
            'success': True,
            'tasks': active_tasks,
            'count': len(active_tasks)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@queue_bp.route('/stats', methods=['GET'])
def get_queue_stats():
    """
    Obtém estatísticas da fila
    """
    try:
        task_manager = TaskManager()
        file_storage = FileStorage()
        
        task_stats = task_manager.get_stats()
        storage_stats = file_storage.get_storage_stats()
        
        return jsonify({
            'success': True,
            'tasks': task_stats,
            'storage': storage_stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500

@queue_bp.route('/cleanup', methods=['POST'])
def cleanup_old_data():
    """
    Limpa dados antigos (tarefas e arquivos)
    """
    try:
        from celery_app.tasks.maintenance_tasks import cleanup_old_tasks_async
        
        # Executa a limpeza de forma assíncrona
        cleanup_old_tasks_async.delay()
        
        return jsonify({
            'success': True,
            'message': 'Limpeza iniciada em background'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro interno do servidor: {str(e)}'
        }), 500 