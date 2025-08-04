from flask import Blueprint, request, jsonify, send_file
import base64
import io
import subprocess
import json
from app.models.media_downloader import MediaDownloader
from app.models.task_manager import TaskManager
from app.config import Config
from celery_app.tasks import download_media_async

download_bp = Blueprint('download', __name__)

@download_bp.route('/download', methods=['POST'])
def download_youtube():
    """
    Endpoint principal para download de vídeos do YouTube
    Agora usa sistema de fila assíncrono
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
        
        print(f"📥 Criando tarefa de download: {url} -> {format_type}")
        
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

@download_bp.route('/download/file', methods=['POST'])
def download_youtube_file():
    """
    Endpoint que retorna o arquivo diretamente para download
    Agora usa sistema de fila assíncrono
    """
    try:
        # Obtém os dados do request
        data = request.get_json()
        
        if not data or 'url' not in data or 'format' not in data:
            return jsonify({
                'success': False,
                'error': 'Dados inválidos'
            }), 400
        
        url = data['url']
        format_type = data['format']
        quality = data.get('quality', 'best')
        platform = data.get('platform', 'youtube')
        
        print(f"📥 Criando tarefa de download direto: {url} -> {format_type}")
        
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

@download_bp.route('/formats', methods=['GET'])
def get_supported_formats():
    """
    Endpoint para obter os formatos suportados
    """
    return jsonify({
        'success': True,
        'platforms': Config.SUPPORTED_PLATFORMS,
        'formats': Config.SUPPORTED_FORMATS,
        'platform_specific_formats': {
            'youtube': {
                'formats': Config.YOUTUBE_FORMATS,
                'description': {
                    'mp3': 'Áudio MP3',
                    'mp4': 'Vídeo MP4',
                    'wav': 'Áudio WAV'
                }
            },
            'instagram': {
                'formats': Config.INSTAGRAM_FORMATS,
                'description': {
                    'mp3': 'Áudio MP3',
                    'mp4': 'Vídeo MP4'
                }
            }
        }
    })

@download_bp.route('/status', methods=['GET'])
def get_download_status():
    """
    Retorna o status da API de download
    """
    return jsonify({
        'status': 'online',
        'timeout': Config.DOWNLOAD_TIMEOUT,
        'max_file_size': Config.MAX_FILE_SIZE // (1024*1024),  # Em MB
        'supported_platforms': Config.SUPPORTED_PLATFORMS,
        'supported_formats': Config.SUPPORTED_FORMATS,
        'youtube_formats': Config.YOUTUBE_FORMATS,
        'instagram_formats': Config.INSTAGRAM_FORMATS,
        'video_qualities': list(Config.VIDEO_QUALITIES.keys()),
        'audio_qualities': list(Config.AUDIO_QUALITIES.keys()),
        'message': 'API de download funcionando normalmente'
    })

@download_bp.route('/test-quality', methods=['POST'])
def test_quality():
    """
    Endpoint para testar configurações de qualidade
    """
    try:
        data = request.get_json()
        if not data or 'format' not in data or 'quality' not in data:
            return jsonify({
                'success': False,
                'error': 'Dados inválidos'
            }), 400
        
        format_type = data['format']
        quality = data['quality']
        
        # Cria uma instância do downloader para testar
        downloader = MediaDownloader()
        ydl_opts = downloader.get_ydl_opts(format_type, quality)
        
        return jsonify({
            'success': True,
            'format': format_type,
            'quality': quality,
            'ydl_opts': ydl_opts,
            'message': 'Configuração de qualidade testada'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro: {str(e)}'
        }), 500

@download_bp.route('/debug-formats', methods=['POST'])
def debug_formats():
    """
    Endpoint para debugar formatos disponíveis
    """
    try:
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({
                'success': False,
                'error': 'URL é obrigatória'
            }), 400
        
        url = data['url']
        
        # Configura yt-dlp para listar formatos
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'listformats': True
        }
        
        import tempfile
        import os
        import yt_dlp
        
        with tempfile.TemporaryDirectory() as temp_dir:
            ydl_opts['outtmpl'] = os.path.join(temp_dir, 'video.%(ext)s')
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Captura a saída para analisar formatos
                import io
                import sys
                
                # Redireciona stdout para capturar a saída
                old_stdout = sys.stdout
                sys.stdout = io.StringIO()
                
                try:
                    ydl.download([url])
                    output = sys.stdout.getvalue()
                finally:
                    sys.stdout = old_stdout
                
                # Analisa a saída para extrair formatos
                formats = []
                for line in output.split('\n'):
                    if 'ID' in line and 'EXT' in line and 'RESOLUTION' in line:
                        continue
                    if line.strip() and ' ' in line and any(char.isdigit() for char in line):
                        parts = line.split()
                        if len(parts) >= 3:
                            format_id = parts[0]
                            ext = parts[1] if parts[1] != 'N/A' else 'unknown'
                            resolution = parts[2] if parts[2] != 'N/A' else 'unknown'
                            formats.append({
                                'id': format_id,
                                'ext': ext,
                                'resolution': resolution
                            })
                
                return jsonify({
                    'success': True,
                    'url': url,
                    'formats': formats,
                    'raw_output': output,
                    'message': 'Formatos disponíveis listados'
                })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro: {str(e)}'
        }), 500

@download_bp.route('/available-qualities', methods=['POST'])
def get_available_qualities():
    """
    Endpoint para obter qualidades disponíveis para uma URL específica
    """
    try:
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({
                'success': False,
                'error': 'URL é obrigatória'
            }), 400
        
        url = data['url']
        
        # Detecta a plataforma
        downloader = MediaDownloader()
        platform = downloader.detect_platform(url)
        
        if platform == 'unknown':
            return jsonify({
                'success': False,
                'error': 'URL não é uma URL válida do YouTube ou Instagram'
            }), 400
        
        # Para Instagram, retorna apenas 'best' (única qualidade disponível)
        if platform == 'instagram':
            return jsonify({
                'success': True,
                'platform': platform,
                'available_qualities': ['best'],
                'recommended_quality': 'best',
                'message': 'Instagram suporta apenas a melhor qualidade disponível'
            })
        
        # Para YouTube, retorna todas as qualidades disponíveis
        elif platform == 'youtube':
            return jsonify({
                'success': True,
                'platform': platform,
                'available_qualities': list(Config.VIDEO_QUALITIES.keys()) + list(Config.AUDIO_QUALITIES.keys()),
                'video_qualities': list(Config.VIDEO_QUALITIES.keys()),
                'audio_qualities': list(Config.AUDIO_QUALITIES.keys()),
                'recommended_quality': 'best',
                'message': 'YouTube suporta múltiplas qualidades'
            })
        
        else:
            return jsonify({
                'success': False,
                'error': 'Plataforma não suportada'
            }), 400
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Erro: {str(e)}'
        }), 500 