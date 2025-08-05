from flask import Blueprint, render_template_string, jsonify
from datetime import datetime
from app.config import Config
import os

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def home():
    """
    Página inicial com interface interativa para download
    """
    html_template = '''
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>YouTube Downloader</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                background: #0d1117; 
                color: #c9d1d9; 
                line-height: 1.6; 
                margin: 0;
                padding: 20px;
            }
            
            .container { 
                max-width: 800px; 
                margin: 0 auto; 
                background: #161b22; 
                border-radius: 12px; 
                padding: 30px; 
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                border: 1px solid #30363d;
            }
            
            .header { 
                background: linear-gradient(135deg, #ff0000, #cc0000); 
                color: white; 
                padding: 30px; 
                border-radius: 12px; 
                margin-bottom: 30px; 
                text-align: center;
                box-shadow: 0 4px 20px rgba(255,0,0,0.3);
            }
            
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
            
            .header p {
                font-size: 1.2em;
                opacity: 0.9;
            }
            
            .nav {
                display: flex;
                justify-content: center;
                gap: 20px;
                margin-bottom: 30px;
            }
            
            .nav a {
                color: #58a6ff;
                text-decoration: none;
                padding: 10px 20px;
                border-radius: 6px;
                border: 1px solid #30363d;
                transition: all 0.3s ease;
            }
            
            .nav a:hover {
                background: #21262d;
                border-color: #58a6ff;
                transform: translateY(-2px);
            }
            
            .download-form {
                background: #21262d;
                padding: 30px;
                border-radius: 12px;
                border: 1px solid #30363d;
                margin-bottom: 30px;
            }
            
            .form-group {
                margin-bottom: 20px;
            }
            
            .form-group label {
                display: block;
                margin-bottom: 8px;
                color: #c9d1d9;
                font-weight: 500;
            }
            
            .form-group input, .form-group select {
                width: 100%;
                padding: 12px;
                border: 1px solid #30363d;
                border-radius: 6px;
                background: #0d1117;
                color: #c9d1d9;
                font-size: 16px;
                transition: border-color 0.3s ease;
            }
            
            .form-group input:focus, .form-group select:focus {
                outline: none;
                border-color: #58a6ff;
                box-shadow: 0 0 0 3px rgba(88, 166, 255, 0.1);
            }
            
            .btn {
                background: linear-gradient(135deg, #238636, #2ea043);
                color: white;
                border: none;
                padding: 15px 30px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
                width: 100%;
            }
            
            .btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 20px rgba(35, 134, 54, 0.4);
            }
            
            .btn:disabled {
                background: #30363d;
                cursor: not-allowed;
                transform: none;
                box-shadow: none;
            }
            
            .loading {
                display: none;
                text-align: center;
                margin: 20px 0;
            }
            
            .spinner {
                border: 3px solid #30363d;
                border-top: 3px solid #58a6ff;
                border-radius: 50%;
                width: 30px;
                height: 30px;
                animation: spin 1s linear infinite;
                margin: 0 auto 10px;
            }
            
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
            
            .result {
                display: none;
                margin-top: 20px;
                padding: 20px;
                border-radius: 8px;
                border: 1px solid;
            }
            
            .result.success {
                background: rgba(46, 160, 67, 0.1);
                border-color: #2ea043;
                color: #7ee787;
            }
            
            .result.error {
                background: rgba(248, 81, 73, 0.1);
                border-color: #f85149;
                color: #f85149;
            }
            
            .download-link {
                display: inline-block;
                background: #58a6ff;
                color: white;
                padding: 10px 20px;
                border-radius: 6px;
                text-decoration: none;
                margin-top: 10px;
                transition: all 0.3s ease;
            }
            
            .download-link:hover {
                background: #1f6feb;
                transform: translateY(-2px);
            }
            
            .status-indicator {
                display: inline-block;
                width: 12px;
                height: 12px;
                background: #7ee787;
                border-radius: 50%;
                margin-right: 8px;
                animation: pulse 2s infinite;
            }
            
            @keyframes pulse {
                0% { opacity: 1; }
                50% { opacity: 0.5; }
                100% { opacity: 1; }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎵 YouTube Downloader</h1>
                <p>Baixe vídeos do YouTube nos formatos mp3, mp4 e wav</p>
                <div style="margin-top: 15px;">
                    <span class="status-indicator"></span>
                    <span style="color: #7ee787;">API Online</span>
                </div>
            </div>
            
            <div class="nav">
                <a href="/">🏠 Início</a>
                <a href="/documentacao">📖 Documentação</a>
                <a href="/api">🔧 API</a>
            </div>
            
            <div class="download-form">
                <h2 style="color: #58a6ff; margin-bottom: 20px;">📥 Download de Vídeo</h2>
                
                <form id="downloadForm">
                    <div class="form-group">
                        <label for="url">🔗 URL do YouTube ou Instagram:</label>
                        <input type="url" id="url" name="url" placeholder="https://www.youtube.com/watch?v=... ou https://www.instagram.com/p/..." required>
                    </div>
                    
                    <div class="form-group">
                        <label for="format">🎵 Formato:</label>
                        <select id="format" name="format" required onchange="updateQualityOptions()">
                            <option value="">Selecione um formato</option>
                            <option value="mp3">MP3 - Áudio</option>
                            <option value="mp4">MP4 - Vídeo</option>
                            <option value="wav">WAV - Áudio</option>
                        </select>
                    </div>
                    
                    <div class="form-group" id="qualityGroup" style="display: none;">
                        <label for="quality">🎯 Qualidade:</label>
                        <select id="quality" name="quality">
                            <option value="best">Melhor Qualidade</option>
                        </select>
                        <small id="quality-info" style="color: #8b949e; font-size: 12px; margin-top: 5px; display: none;">
                            Carregando qualidades disponíveis...
                        </small>
                    </div>
                    
                    <button type="submit" class="btn" id="downloadBtn">
                        ⬇️ Baixar Vídeo
                    </button>
                </form>
                
                <div class="loading" id="loading">
                    <div class="spinner"></div>
                    <p>Baixando vídeo... Aguarde um momento.</p>
                    <p style="font-size: 0.9em; color: #8b949e; margin-top: 10px;">
                        ⏱️ Timeout: 5 minutos | 📏 Sem limite de tamanho
                    </p>
                </div>
                
                <div class="result" id="result"></div>
            </div>
        </div>
        
        <script>
            // Configurações de qualidade
            const videoQualities = {
                '144p': '144p - Baixa Qualidade',
                '240p': '240p - Baixa Qualidade',
                '360p': '360p - Qualidade Média',
                '480p': '480p - Qualidade Média',
                '720p': '720p - HD',
                '1080p': '1080p - Full HD',
                '1440p': '1440p - 2K',
                '2160p': '2160p - 4K',
                'best': 'Melhor Qualidade Disponível'
            };
            
            const audioQualities = {
                '64k': '64k - Baixa Qualidade',
                '128k': '128k - Qualidade Média',
                '192k': '192k - Boa Qualidade',
                '256k': '256k - Alta Qualidade',
                '320k': '320k - Máxima Qualidade',
                'best': 'Melhor Qualidade Disponível'
            };
            
            async function updateQualityOptions() {
                const format = document.getElementById('format').value;
                const url = document.getElementById('url').value;
                const qualityGroup = document.getElementById('qualityGroup');
                const qualitySelect = document.getElementById('quality');
                
                // Limpa opções atuais
                qualitySelect.innerHTML = '';
                
                // Se não há URL, não faz nada
                if (!url) {
                    qualityGroup.style.display = 'none';
                    return;
                }
                
                try {
                    // Detecta qualidades disponíveis para a URL
                    const response = await fetch('/api/v1/available-qualities', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify({ url: url })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        const platform = data.platform;
                        let availableQualities = [];
                        
                        if (format === 'mp4') {
                            // Para vídeo, usa qualidades de vídeo
                            if (platform === 'instagram') {
                                availableQualities = ['best'];
                            } else {
                                availableQualities = Object.keys(videoQualities);
                            }
                        } else if (format === 'mp3' || format === 'wav') {
                            // Para áudio, usa qualidades de áudio
                            if (platform === 'instagram') {
                                availableQualities = ['best'];
                            } else {
                                availableQualities = Object.keys(audioQualities);
                            }
                        }
                        
                        // Adiciona as opções disponíveis
                        availableQualities.forEach(quality => {
                            const option = document.createElement('option');
                            option.value = quality;
                            
                            if (format === 'mp4') {
                                option.textContent = videoQualities[quality] || quality;
                            } else {
                                option.textContent = audioQualities[quality] || quality;
                            }
                            
                            qualitySelect.appendChild(option);
                        });
                        
                        qualityGroup.style.display = 'block';
                        
                        // Mostra informação sobre a plataforma
                        const qualityInfo = document.getElementById('quality-info');
                        if (qualityInfo) {
                            qualityInfo.textContent = `Plataforma detectada: ${platform.toUpperCase()}`;
                            qualityInfo.style.display = 'block';
                        }
                    } else {
                        // Em caso de erro, mostra todas as qualidades
                        if (format === 'mp4') {
                            Object.entries(videoQualities).forEach(([value, label]) => {
                                const option = document.createElement('option');
                                option.value = value;
                                option.textContent = label;
                                qualitySelect.appendChild(option);
                            });
                        } else if (format === 'mp3' || format === 'wav') {
                            Object.entries(audioQualities).forEach(([value, label]) => {
                                const option = document.createElement('option');
                                option.value = value;
                                option.textContent = label;
                                qualitySelect.appendChild(option);
                            });
                        }
                        qualityGroup.style.display = 'block';
                    }
                } catch (error) {
                    console.error('Erro ao detectar qualidades:', error);
                    // Em caso de erro, mostra todas as qualidades
                    if (format === 'mp4') {
                        Object.entries(videoQualities).forEach(([value, label]) => {
                            const option = document.createElement('option');
                            option.value = value;
                            option.textContent = label;
                            qualitySelect.appendChild(option);
                        });
                    } else if (format === 'mp3' || format === 'wav') {
                        Object.entries(audioQualities).forEach(([value, label]) => {
                            const option = document.createElement('option');
                            option.value = value;
                            option.textContent = label;
                            qualitySelect.appendChild(option);
                        });
                    }
                    qualityGroup.style.display = 'block';
                }
            }
            
            // Adiciona listeners para detectar mudanças
            document.getElementById('format').addEventListener('change', updateQualityOptions);
            document.getElementById('url').addEventListener('input', updateQualityOptions);
            
            document.getElementById('downloadForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const url = document.getElementById('url').value;
                const format = document.getElementById('format').value;
                const quality = document.getElementById('quality').value;
                const btn = document.getElementById('downloadBtn');
                const loading = document.getElementById('loading');
                const result = document.getElementById('result');
                
                if (!url || !format) {
                    showResult('Por favor, preencha todos os campos.', 'error');
                    return;
                }
                
                // Mostra loading
                btn.disabled = true;
                loading.style.display = 'block';
                result.style.display = 'none';
                
                try {
                    // Cria tarefa de download
                    const response = await fetch('/api/v1/download/file', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ url, format, quality })
                    });
                    
                    if (response.ok) {
                        const data = await response.json();
                        
                        if (data.success && data.task_id) {
                            showResult(`🔄 Download iniciado! Task ID: ${data.task_id}`, 'info');
                            
                            // Monitora o progresso
                            await monitorTaskProgress(data.task_id);
                        } else {
                            showResult(`❌ Erro: ${data.error || 'Erro desconhecido'}`, 'error');
                        }
                    } else {
                        const errorData = await response.json();
                        showResult(`❌ Erro: ${errorData.error || 'Erro desconhecido'}`, 'error');
                    }
                } catch (error) {
                    if (error.name === 'TypeError' && error.message.includes('Failed to fetch')) {
                        showResult('❌ Timeout: O download demorou muito. Tente um vídeo menor ou verifique sua conexão.', 'error');
                    } else {
                        showResult(`❌ Erro de conexão: ${error.message}`, 'error');
                    }
                } finally {
                    btn.disabled = false;
                    loading.style.display = 'none';
                }
            });
            
            async function monitorTaskProgress(taskId) {
                const maxAttempts = 60; // 5 minutos (5s * 60)
                let attempts = 0;
                
                const checkProgress = async () => {
                    try {
                        const response = await fetch(`/api/v1/queue/status/${taskId}`);
                        const data = await response.json();
                        
                        if (data.success && data.task) {
                            const task = data.task;
                            
                            if (task.status === 'completed') {
                                showResult('✅ Download concluído! Redirecionando para download...', 'success');
                                
                                // Aguarda um pouco e redireciona para download
                                setTimeout(() => {
                                    window.location.href = `/api/v1/queue/download/${taskId}`;
                                }, 1000);
                                return;
                            } else if (task.status === 'failed') {
                                showResult(`❌ Download falhou: ${task.error || 'Erro desconhecido'}`, 'error');
                                return;
                            } else {
                                // Atualiza progresso
                                const progress = task.progress || 0;
                                showResult(`🔄 Processando... ${progress}%`, 'info');
                                
                                // Continua monitorando
                                if (attempts < maxAttempts) {
                                    attempts++;
                                    setTimeout(checkProgress, 5000); // 5 segundos
                                } else {
                                    showResult('⏰ Timeout: O download demorou muito. Verifique o status manualmente.', 'error');
                                }
                            }
                        } else {
                            showResult('❌ Erro ao verificar status da tarefa', 'error');
                        }
                    } catch (error) {
                        showResult(`❌ Erro ao monitorar progresso: ${error.message}`, 'error');
                    }
                };
                
                // Inicia o monitoramento
                checkProgress();
            }
            
            function showResult(message, type) {
                const result = document.getElementById('result');
                result.textContent = message;
                result.className = `result ${type}`;
                result.style.display = 'block';
            }
            
            function copyPix() {
                const pixKey = '21969243829';
                navigator.clipboard.writeText(pixKey).then(() => {
                    showResult('✅ Chave PIX copiada: ' + pixKey, 'success');
                }).catch(() => {
                    showResult('📋 Chave PIX: ' + pixKey, 'info');
                });
            }
            
            function copyPayPal() {
                const paypalEmail = 'rodrigo81graca@gmail.com';
                navigator.clipboard.writeText(paypalEmail).then(() => {
                    showResult('✅ Email PayPal copiado: ' + paypalEmail, 'success');
                }).catch(() => {
                    showResult('📋 Email PayPal: ' + paypalEmail, 'info');
                });
            }
        </script>
        
        <!-- Botão de Doação PIX -->
        <div style="position: fixed; bottom: 20px; right: 20px; z-index: 1000;">
            <button onclick="copyPix()" style="
                background: linear-gradient(135deg, #00d4aa, #0099cc);
                color: white;
                border: none;
                padding: 15px 25px;
                border-radius: 50px;
                font-size: 14px;
                font-weight: bold;
                cursor: pointer;
                box-shadow: 0 4px 15px rgba(0,212,170,0.3);
                transition: all 0.3s ease;
                display: flex;
                align-items: center;
                gap: 8px;
            " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 6px 20px rgba(0,212,170,0.4)'" 
               onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 4px 15px rgba(0,212,170,0.3)'">
                💚 Apoie o Projeto
            </button>
        </div>
        
        <!-- Modal de Doação -->
        <div id="donationModal" style="
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.8);
            z-index: 2000;
            align-items: center;
            justify-content: center;
        ">
            <div style="
                background: #161b22;
                padding: 30px;
                border-radius: 12px;
                border: 1px solid #30363d;
                max-width: 400px;
                text-align: center;
                position: relative;
            ">
                <button onclick="document.getElementById('donationModal').style.display='none'" style="
                    position: absolute;
                    top: 10px;
                    right: 15px;
                    background: none;
                    border: none;
                    color: #8b949e;
                    font-size: 20px;
                    cursor: pointer;
                ">×</button>
                
                <h3 style="color: #00d4aa; margin-bottom: 20px;">💚 Apoie o Projeto</h3>
                <p style="margin-bottom: 20px; color: #c9d1d9;">
                    Gostou do projeto? Sinta-se livre para doar e ajudar a manter o desenvolvimento!
                </p>
                
                <div style="
                    background: #21262d;
                    padding: 20px;
                    border-radius: 8px;
                    border: 1px solid #30363d;
                    margin-bottom: 20px;
                ">
                    <div style="margin-bottom: 20px;">
                        <p style="font-weight: bold; color: #00d4aa; margin-bottom: 10px;">🇧🇷 PIX (Brasil):</p>
                        <p style="font-family: monospace; font-size: 18px; color: #c9d1d9; margin-bottom: 10px;">21969243829</p>
                        <p style="font-size: 14px; color: #8b949e;">Rodrigo Graça</p>
                    </div>
                    
                    <div style="border-top: 1px solid #30363d; padding-top: 20px;">
                        <p style="font-weight: bold; color: #00d4aa; margin-bottom: 10px;">🌍 PayPal (Internacional):</p>
                        <p style="font-family: monospace; font-size: 18px; color: #c9d1d9; margin-bottom: 10px;">rodrigo81graca@gmail.com</p>
                        <p style="font-size: 14px; color: #8b949e;">Rodrigo Graça</p>
                    </div>
                </div>
                
                <button onclick="copyPix(); document.getElementById('donationModal').style.display='none'" style="
                    background: linear-gradient(135deg, #00d4aa, #0099cc);
                    color: white;
                    border: none;
                    padding: 12px 25px;
                    border-radius: 6px;
                    font-weight: bold;
                    cursor: pointer;
                    margin-right: 10px;
                ">📋 Copiar PIX</button>
                
                <button onclick="copyPayPal(); document.getElementById('donationModal').style.display='none'" style="
                    background: linear-gradient(135deg, #0070ba, #003087);
                    color: white;
                    border: none;
                    padding: 12px 25px;
                    border-radius: 6px;
                    font-weight: bold;
                    cursor: pointer;
                    margin-right: 10px;
                ">📋 Copiar PayPal</button>
                
                <button onclick="document.getElementById('donationModal').style.display='none'" style="
                    background: #30363d;
                    color: #c9d1d9;
                    border: none;
                    padding: 12px 25px;
                    border-radius: 6px;
                    cursor: pointer;
                ">Fechar</button>
            </div>
        </div>
        
        <script>
            // Mostra modal de doação ao clicar no botão
            document.querySelector('button[onclick="copyPix()"]').onclick = function() {
                document.getElementById('donationModal').style.display = 'flex';
            };
        </script>
    </body>
    </html>
    '''
    return render_template_string(html_template)

@main_bp.route('/health')
def health():
    """
    Endpoint de saúde da API
    """
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'YouTube Downloader API',
        'version': '1.0.0',
        'supported_formats': Config.SUPPORTED_FORMATS
    })

@main_bp.route('/documentacao')
def documentacao():
    """
    Página de documentação da API
    """
    html_template = '''
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Documentação - YouTube Downloader API</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                background: #0d1117; 
                color: #c9d1d9; 
                line-height: 1.6; 
                margin: 0;
                padding: 20px;
            }
            
            .container { 
                max-width: 900px; 
                margin: 0 auto; 
                background: #161b22; 
                border-radius: 12px; 
                padding: 30px; 
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                border: 1px solid #30363d;
            }
            
            .header { 
                background: linear-gradient(135deg, #ff0000, #cc0000); 
                color: white; 
                padding: 30px; 
                border-radius: 12px; 
                margin-bottom: 30px; 
                text-align: center;
                box-shadow: 0 4px 20px rgba(255,0,0,0.3);
            }
            
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
            
            .header p {
                font-size: 1.2em;
                opacity: 0.9;
            }
            
            .nav {
                display: flex;
                justify-content: center;
                gap: 20px;
                margin-bottom: 30px;
            }
            
            .nav a {
                color: #58a6ff;
                text-decoration: none;
                padding: 10px 20px;
                border-radius: 6px;
                border: 1px solid #30363d;
                transition: all 0.3s ease;
            }
            
            .nav a:hover {
                background: #21262d;
                border-color: #58a6ff;
                transform: translateY(-2px);
            }
            
            h2 {
                color: #58a6ff;
                margin: 30px 0 20px 0;
                font-size: 1.8em;
                border-bottom: 2px solid #30363d;
                padding-bottom: 10px;
            }
            
            h3 {
                color: #f78166;
                margin: 15px 0 10px 0;
                font-size: 1.3em;
            }
            
            .endpoint { 
                background: #21262d; 
                padding: 20px; 
                margin: 15px 0; 
                border-radius: 8px; 
                border: 1px solid #30363d;
                transition: all 0.3s ease;
            }
            
            .endpoint:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 20px rgba(0,0,0,0.4);
                border-color: #58a6ff;
            }
            
            .method { 
                font-weight: bold; 
                color: #7ee787; 
                background: #238636;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 0.9em;
            }
            
            .code { 
                background: #0d1117; 
                padding: 15px; 
                border-radius: 6px; 
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
                border: 1px solid #30363d;
                color: #c9d1d9;
                overflow-x: auto;
                margin: 10px 0;
            }
            
            .success { color: #7ee787; }
            .error { color: #f85149; }
            
            ul {
                margin: 15px 0;
                padding-left: 20px;
            }
            
            li {
                margin: 8px 0;
                color: #c9d1d9;
            }
            
            strong {
                color: #58a6ff;
            }
            
            .info-box {
                margin-top: 40px; 
                padding: 25px; 
                background: #21262d; 
                border-radius: 8px;
                border: 1px solid #30363d;
                border-left: 4px solid #58a6ff;
            }
            
            .info-box h3 {
                color: #58a6ff;
                margin-bottom: 15px;
            }
            
            .info-box p {
                margin: 10px 0;
                color: #c9d1d9;
            }
            
            .url-list {
                background: #0d1117;
                padding: 15px;
                border-radius: 6px;
                border: 1px solid #30363d;
                margin: 15px 0;
            }
            
            .url-list li {
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
                color: #7ee787;
                margin: 5px 0;
            }
            
            .status-indicator {
                display: inline-block;
                width: 12px;
                height: 12px;
                background: #7ee787;
                border-radius: 50%;
                margin-right: 8px;
                animation: pulse 2s infinite;
            }
            
            @keyframes pulse {
                0% { opacity: 1; }
                50% { opacity: 0.5; }
                100% { opacity: 1; }
            }
            
            .feature-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin: 20px 0;
            }
            
            .feature-card {
                background: #21262d;
                padding: 20px;
                border-radius: 8px;
                border: 1px solid #30363d;
                text-align: center;
                transition: all 0.3s ease;
            }
            
            .feature-card:hover {
                transform: translateY(-3px);
                box-shadow: 0 6px 25px rgba(0,0,0,0.4);
                border-color: #58a6ff;
            }
            
            .feature-card h4 {
                color: #58a6ff;
                margin-bottom: 10px;
            }
            
            .feature-card p {
                color: #c9d1d9;
                font-size: 0.9em;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📖 Documentação da API</h1>
                <p>Guia completo para usar a YouTube Downloader API</p>
                <div style="margin-top: 15px;">
                    <span class="status-indicator"></span>
                    <span style="color: #7ee787;">API Online</span>
                </div>
            </div>
            
            <div class="nav">
                <a href="/">🏠 Início</a>
                <a href="/documentacao">📖 Documentação</a>
                <a href="/api">🔧 API</a>
            </div>
            
            <h2>📡 Endpoints Disponíveis</h2>
            
            <div class="endpoint">
                <h3><span class="method">GET</span> /health</h3>
                <p>Verifica o status da API</p>
                <div class="code">
                    GET /health
                </div>
            </div>
            
            <div class="endpoint">
                <h3><span class="method">POST</span> /api/v1/download</h3>
                <p>Download de vídeo com resposta JSON</p>
                <div class="code">
                    POST /api/v1/download
                    Content-Type: application/json
                    
                    {
                        "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                        "format": "mp3",
                        "quality": "320k"
                    }
                </div>
            </div>
            
            <div class="endpoint">
                <h3><span class="method">POST</span> /api/v1/download/file</h3>
                <p>Download direto do arquivo</p>
                <div class="code">
                    POST /api/v1/download/file
                    Content-Type: application/json
                    
                    {
                        "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
                        "format": "mp3",
                        "quality": "320k"
                    }
                </div>
            </div>
            
            <h2>✨ Funcionalidades</h2>
            <div class="feature-grid">
                <div class="feature-card">
                    <h4>🎵 Formatos Suportados</h4>
                    <p><strong>mp3</strong> - Áudio MP3</p>
                    <p><strong>mp4</strong> - Vídeo MP4</p>
                    <p><strong>wav</strong> - Áudio WAV</p>
                </div>
                <div class="feature-card">
                    <h4>🎯 Qualidades Disponíveis</h4>
                    <p><strong>Vídeo:</strong> 144p até 4K</p>
                    <p><strong>Áudio:</strong> 64k até 320k</p>
                    <p><strong>Auto:</strong> Melhor qualidade</p>
                </div>
                <div class="feature-card">
                    <h4>🔒 Segurança</h4>
                    <p>Validação de URLs</p>
                    <p>Limite de tamanho</p>
                    <p>Tratamento de erros</p>
                </div>
                <div class="feature-card">
                    <h4>⚡ Performance</h4>
                    <p>Download em memória</p>
                    <p>Sem arquivos temporários</p>
                    <p>Resposta base64</p>
                </div>
            </div>
            
            <h2>📝 Exemplo de Resposta de Sucesso</h2>
            <div class="code">
{
    "success": true,
    "format": "mp3",
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "file_data": "base64_encoded_file_data",
    "file_size": 1234567,
    "message": "Arquivo baixado com sucesso no formato mp3"
}
            </div>
            
            <h2>❌ Exemplo de Resposta de Erro</h2>
            <div class="code">
{
    "success": false,
    "error": "URL não é uma URL válida do YouTube"
}
            </div>
            
            <h2>🎯 Qualidades Suportadas</h2>
            <div class="feature-grid">
                <div class="feature-card">
                    <h4>📹 Qualidades de Vídeo (MP4)</h4>
                    <p><strong>144p</strong> - Baixa Qualidade</p>
                    <p><strong>240p</strong> - Baixa Qualidade</p>
                    <p><strong>360p</strong> - Qualidade Média</p>
                    <p><strong>480p</strong> - Qualidade Média</p>
                    <p><strong>720p</strong> - HD</p>
                    <p><strong>1080p</strong> - Full HD</p>
                    <p><strong>1440p</strong> - 2K</p>
                    <p><strong>2160p</strong> - 4K</p>
                    <p><strong>best</strong> - Melhor Disponível</p>
                </div>
                <div class="feature-card">
                    <h4>🎵 Qualidades de Áudio (MP3/WAV)</h4>
                    <p><strong>64k</strong> - Baixa Qualidade</p>
                    <p><strong>128k</strong> - Qualidade Média</p>
                    <p><strong>192k</strong> - Boa Qualidade</p>
                    <p><strong>256k</strong> - Alta Qualidade</p>
                    <p><strong>320k</strong> - Máxima Qualidade</p>
                    <p><strong>best</strong> - Melhor Disponível</p>
                </div>
            </div>
            
            <h2>🔗 URLs Suportadas</h2>
            <div class="url-list">
                <h3>📺 YouTube</h3>
                <ul>
                    <li>https://www.youtube.com/watch?v=VIDEO_ID</li>
                    <li>https://youtu.be/VIDEO_ID</li>
                    <li>https://www.youtube.com/embed/VIDEO_ID</li>
                    <li>https://www.youtube.com/v/VIDEO_ID</li>
                    <li><strong>🎬 YouTube Shorts:</strong></li>
                    <li>https://www.youtube.com/shorts/VIDEO_ID</li>
                    <li>https://www.youtube.com/shorts/VIDEO_ID?si=abc123</li>
                    <li>https://www.youtube.com/shorts/VIDEO_ID?feature=share</li>
                </ul>
                
                <h3>📷 Instagram</h3>
                <ul>
                    <li><strong>📱 Posts:</strong> https://www.instagram.com/p/POST_ID/</li>
                    <li><strong>🎬 Reels:</strong> https://www.instagram.com/reel/REEL_ID/</li>
                    <li><strong>📖 Stories:</strong> https://www.instagram.com/stories/USERNAME/STORY_ID/</li>
                    <li><strong>📺 IGTV:</strong> https://www.instagram.com/tv/TV_ID/</li>
                </ul>
            </div>
            
            <div class="info-box">
                <h3>🚀 Como Usar</h3>
                <p>1. Faça uma requisição POST para <code>/api/v1/download</code></p>
                <p>2. Envie um JSON com <code>"url"</code> e <code>"format"</code></p>
                <p>3. Receba o arquivo em base64 ou faça download direto</p>
                <p>4. Para download direto, use <code>/api/v1/download/file</code></p>
            </div>
        </div>
        
        <!-- Botão de Doação PIX -->
        <div style="position: fixed; bottom: 20px; right: 20px; z-index: 1000;">
            <button onclick="showDonationModal()" style="
                background: linear-gradient(135deg, #00d4aa, #0099cc);
                color: white;
                border: none;
                padding: 15px 25px;
                border-radius: 50px;
                font-size: 14px;
                font-weight: bold;
                cursor: pointer;
                box-shadow: 0 4px 15px rgba(0,212,170,0.3);
                transition: all 0.3s ease;
                display: flex;
                align-items: center;
                gap: 8px;
            " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 6px 20px rgba(0,212,170,0.4)'" 
               onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 4px 15px rgba(0,212,170,0.3)'">
                💚 Apoie o Projeto
            </button>
        </div>
        
        <!-- Modal de Doação -->
        <div id="donationModal" style="
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.8);
            z-index: 2000;
            align-items: center;
            justify-content: center;
        ">
            <div style="
                background: #161b22;
                padding: 30px;
                border-radius: 12px;
                border: 1px solid #30363d;
                max-width: 400px;
                text-align: center;
                position: relative;
            ">
                <button onclick="hideDonationModal()" style="
                    position: absolute;
                    top: 10px;
                    right: 15px;
                    background: none;
                    border: none;
                    color: #8b949e;
                    font-size: 20px;
                    cursor: pointer;
                ">×</button>
                
                <h3 style="color: #00d4aa; margin-bottom: 20px;">💚 Apoie o Projeto</h3>
                <p style="margin-bottom: 20px; color: #c9d1d9;">
                    Gostou do projeto? Sinta-se livre para doar e ajudar a manter o desenvolvimento!
                </p>
                
                <div style="
                    background: #21262d;
                    padding: 20px;
                    border-radius: 8px;
                    border: 1px solid #30363d;
                    margin-bottom: 20px;
                ">
                    <p style="font-weight: bold; color: #00d4aa; margin-bottom: 10px;">Chave PIX:</p>
                    <p style="font-family: monospace; font-size: 18px; color: #c9d1d9; margin-bottom: 10px;">21969243829</p>
                    <p style="font-size: 14px; color: #8b949e;">Rodrigo Graça</p>
                </div>
                
                <button onclick="copyPix(); hideDonationModal()" style="
                    background: linear-gradient(135deg, #00d4aa, #0099cc);
                    color: white;
                    border: none;
                    padding: 12px 25px;
                    border-radius: 6px;
                    font-weight: bold;
                    cursor: pointer;
                    margin-right: 10px;
                ">📋 Copiar PIX</button>
                
                <button onclick="hideDonationModal()" style="
                    background: #30363d;
                    color: #c9d1d9;
                    border: none;
                    padding: 12px 25px;
                    border-radius: 6px;
                    cursor: pointer;
                ">Fechar</button>
            </div>
        </div>
        
        <script>
            function showDonationModal() {
                document.getElementById('donationModal').style.display = 'flex';
            }
            
            function hideDonationModal() {
                document.getElementById('donationModal').style.display = 'none';
            }
            
            function copyPix() {
                const pixKey = '21969243829';
                navigator.clipboard.writeText(pixKey).then(() => {
                    alert('✅ Chave PIX copiada: ' + pixKey);
                }).catch(() => {
                    alert('📋 Chave PIX: ' + pixKey);
                });
            }
            
            function copyPayPal() {
                const paypalEmail = 'rodrigo81graca@gmail.com';
                navigator.clipboard.writeText(paypalEmail).then(() => {
                    alert('✅ Email PayPal copiado: ' + paypalEmail);
                }).catch(() => {
                    alert('📋 Email PayPal: ' + paypalEmail);
                });
            }
        </script>
    </body>
    </html>
    '''
    return render_template_string(html_template)

@main_bp.route('/api')
def api_info():
    """
    Página de informações da API
    """
    html_template = '''
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>API - YouTube Downloader</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body { 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                background: #0d1117; 
                color: #c9d1d9; 
                line-height: 1.6; 
                margin: 0;
                padding: 20px;
            }
            
            .container { 
                max-width: 900px; 
                margin: 0 auto; 
                background: #161b22; 
                border-radius: 12px; 
                padding: 30px; 
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                border: 1px solid #30363d;
            }
            
            .header { 
                background: linear-gradient(135deg, #ff0000, #cc0000); 
                color: white; 
                padding: 30px; 
                border-radius: 12px; 
                margin-bottom: 30px; 
                text-align: center;
                box-shadow: 0 4px 20px rgba(255,0,0,0.3);
            }
            
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            }
            
            .header p {
                font-size: 1.2em;
                opacity: 0.9;
            }
            
            .nav {
                display: flex;
                justify-content: center;
                gap: 20px;
                margin-bottom: 30px;
            }
            
            .nav a {
                color: #58a6ff;
                text-decoration: none;
                padding: 10px 20px;
                border-radius: 6px;
                border: 1px solid #30363d;
                transition: all 0.3s ease;
            }
            
            .nav a:hover {
                background: #21262d;
                border-color: #58a6ff;
                transform: translateY(-2px);
            }
            
            h2 {
                color: #58a6ff;
                margin: 30px 0 20px 0;
                font-size: 1.8em;
                border-bottom: 2px solid #30363d;
                padding-bottom: 10px;
            }
            
            .api-card {
                background: #21262d;
                padding: 25px;
                border-radius: 12px;
                border: 1px solid #30363d;
                margin: 20px 0;
                transition: all 0.3s ease;
            }
            
            .api-card:hover {
                transform: translateY(-3px);
                box-shadow: 0 6px 25px rgba(0,0,0,0.4);
                border-color: #58a6ff;
            }
            
            .api-card h3 {
                color: #f78166;
                margin-bottom: 15px;
                font-size: 1.4em;
            }
            
            .method { 
                font-weight: bold; 
                color: #7ee787; 
                background: #238636;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 0.9em;
            }
            
            .code { 
                background: #0d1117; 
                padding: 15px; 
                border-radius: 6px; 
                font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
                border: 1px solid #30363d;
                color: #c9d1d9;
                overflow-x: auto;
                margin: 10px 0;
            }
            
            .status-indicator {
                display: inline-block;
                width: 12px;
                height: 12px;
                background: #7ee787;
                border-radius: 50%;
                margin-right: 8px;
                animation: pulse 2s infinite;
            }
            
            @keyframes pulse {
                0% { opacity: 1; }
                50% { opacity: 0.5; }
                100% { opacity: 1; }
            }
            
            .test-section {
                background: #21262d;
                padding: 25px;
                border-radius: 12px;
                border: 1px solid #30363d;
                margin: 20px 0;
            }
            
            .test-form {
                display: grid;
                gap: 15px;
                margin-top: 20px;
            }
            
            .form-group {
                display: grid;
                gap: 8px;
            }
            
            .form-group label {
                color: #c9d1d9;
                font-weight: 500;
            }
            
            .form-group input, .form-group select {
                padding: 10px;
                border: 1px solid #30363d;
                border-radius: 6px;
                background: #0d1117;
                color: #c9d1d9;
                font-size: 14px;
            }
            
            .btn {
                background: linear-gradient(135deg, #238636, #2ea043);
                color: white;
                border: none;
                padding: 12px 20px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.3s ease;
            }
            
            .btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 20px rgba(35, 134, 54, 0.4);
            }
            
            .response {
                margin-top: 20px;
                padding: 15px;
                border-radius: 6px;
                border: 1px solid;
                display: none;
            }
            
            .response.success {
                background: rgba(46, 160, 67, 0.1);
                border-color: #2ea043;
                color: #7ee787;
            }
            
            .response.error {
                background: rgba(248, 81, 73, 0.1);
                border-color: #f85149;
                color: #f85149;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔧 API Integration</h1>
                <p>Teste e integre a YouTube Downloader API</p>
                <div style="margin-top: 15px;">
                    <span class="status-indicator"></span>
                    <span style="color: #7ee787;">API Online</span>
                </div>
            </div>
            
            <div class="nav">
                <a href="/">🏠 Início</a>
                <a href="/documentacao">📖 Documentação</a>
                <a href="/api">🔧 API</a>
            </div>
            
            <h2>📡 Endpoints da API</h2>
            
            <div class="api-card">
                <h3><span class="method">GET</span> /health</h3>
                <p>Verifica o status da API</p>
                <div class="code">
                    GET /health
                </div>
                <button class="btn" onclick="testHealth()">Testar Health Check</button>
            </div>
            
            <div class="api-card">
                <h3><span class="method">GET</span> /api/v1/formats</h3>
                <p>Lista os formatos suportados</p>
                <div class="code">
                    GET /api/v1/formats
                </div>
                <button class="btn" onclick="testFormats()">Testar Formatos</button>
            </div>
            
            <div class="api-card">
                <h3><span class="method">POST</span> /api/v1/download</h3>
                <p>Download com resposta JSON</p>
                <div class="code">
                    POST /api/v1/download
                    Content-Type: application/json
                </div>
                <div class="test-section">
                    <h4>Teste o Endpoint:</h4>
                    <form class="test-form" id="downloadTestForm">
                        <div class="form-group">
                                                          <label>URL do YouTube ou Instagram:</label>
                            <input type="url" id="testUrl" placeholder="https://www.youtube.com/watch?v=... ou https://www.instagram.com/p/..." required>
                        </div>
                        <div class="form-group">
                            <label>Formato:</label>
                            <select id="testFormat" required onchange="updateTestQuality()">
                                <option value="">Selecione</option>
                                <option value="mp3">MP3</option>
                                <option value="mp4">MP4</option>
                                <option value="wav">WAV</option>
                            </select>
                        </div>
                        <div class="form-group" id="testQualityGroup" style="display: none;">
                            <label>Qualidade:</label>
                            <select id="testQuality">
                                <option value="best">Melhor Qualidade</option>
                            </select>
                        </div>
                        <button type="submit" class="btn">Testar Download</button>
                    </form>
                    <div id="downloadResponse" class="response"></div>
                </div>
            </div>
            
            <div class="api-card">
                <h3><span class="method">POST</span> /api/v1/download/file</h3>
                <p>Download direto do arquivo</p>
                <div class="code">
                    POST /api/v1/download/file
                    Content-Type: application/json
                </div>
                <p><em>Este endpoint retorna o arquivo diretamente para download.</em></p>
            </div>
        </div>
        
        <script>
            // Configurações de qualidade para testes
            const testVideoQualities = {
                '144p': '144p - Baixa Qualidade',
                '240p': '240p - Baixa Qualidade',
                '360p': '360p - Qualidade Média',
                '480p': '480p - Qualidade Média',
                '720p': '720p - HD',
                '1080p': '1080p - Full HD',
                '1440p': '1440p - 2K',
                '2160p': '2160p - 4K',
                'best': 'Melhor Qualidade Disponível'
            };
            
            const testAudioQualities = {
                '64k': '64k - Baixa Qualidade',
                '128k': '128k - Qualidade Média',
                '192k': '192k - Boa Qualidade',
                '256k': '256k - Alta Qualidade',
                '320k': '320k - Máxima Qualidade',
                'best': 'Melhor Qualidade Disponível'
            };
            
            function updateTestQuality() {
                const format = document.getElementById('testFormat').value;
                const qualityGroup = document.getElementById('testQualityGroup');
                const qualitySelect = document.getElementById('testQuality');
                
                // Limpa opções atuais
                qualitySelect.innerHTML = '';
                
                if (format === 'mp4') {
                    // Qualidades de vídeo
                    Object.entries(testVideoQualities).forEach(([value, label]) => {
                        const option = document.createElement('option');
                        option.value = value;
                        option.textContent = label;
                        qualitySelect.appendChild(option);
                    });
                    qualityGroup.style.display = 'block';
                } else if (format === 'mp3' || format === 'wav') {
                    // Qualidades de áudio
                    Object.entries(testAudioQualities).forEach(([value, label]) => {
                        const option = document.createElement('option');
                        option.value = value;
                        option.textContent = label;
                        qualitySelect.appendChild(option);
                    });
                    qualityGroup.style.display = 'block';
                } else {
                    qualityGroup.style.display = 'none';
                }
            }
            
            async function testHealth() {
                try {
                    const response = await fetch('/health');
                    const data = await response.json();
                    alert('Health Check: ' + JSON.stringify(data, null, 2));
                } catch (error) {
                    alert('Erro: ' + error.message);
                }
            }
            
            async function testFormats() {
                try {
                    const response = await fetch('/api/v1/formats');
                    const data = await response.json();
                    alert('Formatos: ' + JSON.stringify(data, null, 2));
                } catch (error) {
                    alert('Erro: ' + error.message);
                }
            }
            
            async function monitorTaskProgressAPI(taskId, responseDiv) {
                const maxAttempts = 60; // 5 minutos
                let attempts = 0;
                
                const checkProgress = async () => {
                    try {
                        const response = await fetch(`/api/v1/queue/status/${taskId}`);
                        const data = await response.json();
                        
                        if (data.success && data.task) {
                            const task = data.task;
                            
                            if (task.status === 'completed') {
                                responseDiv.textContent += '\n✅ Download concluído!';
                                responseDiv.textContent += `\n📁 Tamanho: ${(task.file_size / 1024 / 1024).toFixed(2)} MB`;
                                responseDiv.textContent += `\n🔗 Download: /api/v1/queue/download/${taskId}`;
                                return;
                            } else if (task.status === 'failed') {
                                responseDiv.textContent += `\n❌ Download falhou: ${task.error || 'Erro desconhecido'}`;
                                return;
                            } else {
                                const progress = task.progress || 0;
                                responseDiv.textContent += `\n🔄 Progresso: ${progress}%`;
                                
                                if (attempts < maxAttempts) {
                                    attempts++;
                                    setTimeout(checkProgress, 3000);
                                } else {
                                    responseDiv.textContent += '\n⏰ Timeout: Download demorou muito';
                                }
                            }
                        } else {
                            responseDiv.textContent += '\n❌ Erro ao verificar status';
                        }
                    } catch (error) {
                        responseDiv.textContent += `\n❌ Erro: ${error.message}`;
                    }
                };
                
                checkProgress();
            }
            
            document.getElementById('downloadTestForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const url = document.getElementById('testUrl').value;
                const format = document.getElementById('testFormat').value;
                const quality = document.getElementById('testQuality').value;
                const responseDiv = document.getElementById('downloadResponse');
                
                try {
                    const response = await fetch('/api/v1/download', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ url, format, quality })
                    });
                    
                    const data = await response.json();
                    
                    if (response.ok && data.success) {
                        responseDiv.textContent = '🔄 Tarefa criada: ' + JSON.stringify(data, null, 2);
                        responseDiv.className = 'response success';
                        
                        // Monitora o progresso se houver task_id
                        if (data.task_id) {
                            responseDiv.textContent += '\n\n🔄 Monitorando progresso...';
                            await monitorTaskProgressAPI(data.task_id, responseDiv);
                        }
                    } else {
                        responseDiv.textContent = '❌ Erro: ' + JSON.stringify(data, null, 2);
                        responseDiv.className = 'response error';
                    }
                } catch (error) {
                    responseDiv.textContent = '❌ Erro de conexão: ' + error.message;
                    responseDiv.className = 'response error';
                }
                
                responseDiv.style.display = 'block';
            });
        </script>
        
        <!-- Botão de Doação PIX -->
        <div style="position: fixed; bottom: 20px; right: 20px; z-index: 1000;">
            <button onclick="showDonationModal()" style="
                background: linear-gradient(135deg, #00d4aa, #0099cc);
                color: white;
                border: none;
                padding: 15px 25px;
                border-radius: 50px;
                font-size: 14px;
                font-weight: bold;
                cursor: pointer;
                box-shadow: 0 4px 15px rgba(0,212,170,0.3);
                transition: all 0.3s ease;
                display: flex;
                align-items: center;
                gap: 8px;
            " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 6px 20px rgba(0,212,170,0.4)'" 
               onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 4px 15px rgba(0,212,170,0.3)'">
                💚 Apoie o Projeto
            </button>
        </div>
        
        <!-- Modal de Doação -->
        <div id="donationModal" style="
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.8);
            z-index: 2000;
            align-items: center;
            justify-content: center;
        ">
            <div style="
                background: #161b22;
                padding: 30px;
                border-radius: 12px;
                border: 1px solid #30363d;
                max-width: 400px;
                text-align: center;
                position: relative;
            ">
                <button onclick="hideDonationModal()" style="
                    position: absolute;
                    top: 10px;
                    right: 15px;
                    background: none;
                    border: none;
                    color: #8b949e;
                    font-size: 20px;
                    cursor: pointer;
                ">×</button>
                
                <h3 style="color: #00d4aa; margin-bottom: 20px;">💚 Apoie o Projeto</h3>
                <p style="margin-bottom: 20px; color: #c9d1d9;">
                    Gostou do projeto? Sinta-se livre para doar e ajudar a manter o desenvolvimento!
                </p>
                
                <div style="
                    background: #21262d;
                    padding: 20px;
                    border-radius: 8px;
                    border: 1px solid #30363d;
                    margin-bottom: 20px;
                ">
                    <p style="font-weight: bold; color: #00d4aa; margin-bottom: 10px;">Chave PIX:</p>
                    <p style="font-family: monospace; font-size: 18px; color: #c9d1d9; margin-bottom: 10px;">21969243829</p>
                    <p style="font-size: 14px; color: #8b949e;">Rodrigo Graça</p>
                </div>
                
                <button onclick="copyPix(); hideDonationModal()" style="
                    background: linear-gradient(135deg, #00d4aa, #0099cc);
                    color: white;
                    border: none;
                    padding: 12px 25px;
                    border-radius: 6px;
                    font-weight: bold;
                    cursor: pointer;
                    margin-right: 10px;
                ">📋 Copiar PIX</button>
                
                <button onclick="hideDonationModal()" style="
                    background: #30363d;
                    color: #c9d1d9;
                    border: none;
                    padding: 12px 25px;
                    border-radius: 6px;
                    cursor: pointer;
                ">Fechar</button>
            </div>
        </div>
        
        <script>
            function showDonationModal() {
                document.getElementById('donationModal').style.display = 'flex';
            }
            
            function hideDonationModal() {
                document.getElementById('donationModal').style.display = 'none';
            }
            
            function copyPix() {
                const pixKey = '21969243829';
                navigator.clipboard.writeText(pixKey).then(() => {
                    alert('✅ Chave PIX copiada: ' + pixKey);
                }).catch(() => {
                    alert('📋 Chave PIX: ' + pixKey);
                });
            }
            
            function copyPayPal() {
                const paypalEmail = 'rodrigo81graca@gmail.com';
                navigator.clipboard.writeText(paypalEmail).then(() => {
                    alert('✅ Email PayPal copiado: ' + paypalEmail);
                }).catch(() => {
                    alert('📋 Email PayPal: ' + paypalEmail);
                });
            }
        </script>
    </body>
    </html>
    '''
    return render_template_string(html_template) 

@main_bp.route('/debug/config', methods=['GET'])
def debug_config():
    """Endpoint para debug das configurações"""
    try:
        from app.config import Config
        from app.models.task_manager import TaskManager
        
        # Testa conexão Redis
        redis_status = "❌ Falha"
        try:
            task_manager = TaskManager()
            redis_info = task_manager.redis_client.info()
            redis_status = "✅ Conectado"
        except Exception as e:
            redis_status = f"❌ Erro: {str(e)}"
        
        return jsonify({
            'success': True,
            'config': {
                'environment': Config.ENVIRONMENT,
                'debug': Config.DEBUG,
                'is_production': Config.IS_PRODUCTION,
                'redis_url': Config.REDIS_URL,
                'redis_status': redis_status,
                'celery_broker': Config.CELERY_BROKER_URL,
                'celery_backend': Config.CELERY_RESULT_BACKEND,
                'port': Config.PORT,
                'railway_env': os.environ.get('RAILWAY_ENVIRONMENT')
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500 