import os
from app import create_app

# Cria a aplicação Flask
app = create_app()
port = 8000
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    debug = app.config['DEBUG']
    
    if not debug:
        print("🚀 Iniciando YouTube Downloader API em modo produção")
    else:
        print("🚀 Iniciando YouTube Downloader API em modo desenvolvimento")
        print("📡 API disponível em: http://localhost:{}".format(port))
        print("📖 Documentação: http://localhost:{}".format(port))
        print("🔧 Endpoints:")
        print("   - GET /health - Status da API")
        print("   - GET /api/v1/formats - Formatos suportados")
        print("   - POST /api/v1/download - Download com resposta JSON")
        print("   - POST /api/v1/download/file - Download direto do arquivo")
        print("=" * 50)
    
    # Executa a aplicação
    app.run(
        debug=debug,
        host='0.0.0.0',
        port=port
    ) 