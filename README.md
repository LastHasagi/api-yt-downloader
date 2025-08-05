# 🎬 YouTube & Instagram Downloader API

Uma API REST completa para baixar vídeos do YouTube e Instagram em diferentes formatos e qualidades, construída com Flask e yt-dlp.

## ✨ Características

- **🎯 Qualidades Múltiplas**: 144p até 4K (2160p)
- **🎵 Formatos de Áudio**: MP3, WAV com qualidades de 64k até 320k
- **📹 Formatos de Vídeo**: MP4 com qualidades de 144p até 4K
- **🌙 Tema Escuro**: Interface moderna e amigável aos olhos
- **⚡ Performance**: Downloads otimizados e sem limitações de tamanho
- **🔄 Sistema de Fila**: Downloads assíncronos com Redis + Celery
- **📊 Monitoramento**: Dashboard Flower para acompanhar workers
- **🧪 Testes Organizados**: Estrutura de testes completa
- **🔧 API REST**: Endpoints completos para integração
- **📖 Documentação**: Interface interativa com exemplos

## 📁 Estrutura do Projeto

```
api-yt-downloader/
├── 📁 app/                    # Aplicação Flask (MVC)
│   ├── 📁 controllers/        # Controllers da API
│   ├── 📁 models/            # Modelos de dados
│   └── 📄 config.py          # Configurações da aplicação
├── 📁 celery_app/            # Sistema de Fila (Celery)
│   └── 📁 tasks/             # Tarefas assíncronas
│       ├── 📄 download_tasks.py      # Downloads
│       └── 📄 maintenance_tasks.py   # Manutenção
├── 📁 redis_manager/         # Gerenciamento Redis
│   └── 📄 connection.py      # Conexão e operações Redis
├── 📁 scripts/               # Scripts de execução
│   ├── 📄 run_all.py         # Iniciar todos os serviços
│   ├── 📄 run_production.py  # Modo produção
│   ├── 📄 worker.py          # Celery Worker
│   ├── 📄 flower.py          # Flower Dashboard
│   └── 📄 install.py         # Instalador automático
├── 📁 config/                # Configurações
│   └── 📄 gunicorn.conf.py   # Configuração Gunicorn
├── 📁 tests/                 # Testes organizados
│   └── 📄 test_redis.py      # Testes de Redis e Celery
├── 📁 docs/                  # Documentação
│   └── 📄 STRUCTURE.md       # Documentação da estrutura
├── 📄 run.py                 # Entrada principal (desenvolvimento)
├── 📄 requirements.txt       # Dependências Python
├── 📄 Procfile              # Configuração Railway
├── 📄 Dockerfile            # Containerização
└── 📄 README.md             # Documentação principal
```

📖 **Documentação detalhada**: [docs/STRUCTURE.md](docs/STRUCTURE.md)
📖 **Guia Railway**: [docs/RAILWAY_SETUP.md](docs/RAILWAY_SETUP.md)

## 🚀 Instalação Rápida

### Opção 1: Instalador Automático (Recomendado)

```bash
# Clone o repositório
git clone https://github.com/LastHasagi/api-yt-downloader.git
cd api-yt-downloader

# Execute o instalador
python install.py
```

O instalador irá:
- ✅ Detectar seu sistema operacional e arquitetura
- ✅ Criar ambiente virtual Python
- ✅ Instalar dependências no ambiente virtual
- ✅ Baixar e configurar FFmpeg
- ✅ Criar scripts de inicialização
- ✅ Verificar se tudo está funcionando

### Opção 2: Instalação Manual

#### Pré-requisitos
- Python 3.8 ou superior
- FFmpeg instalado
- Redis (para sistema de fila)

#### Passos

1. **Clone o repositório**
```bash
git clone https://github.com/seu-usuario/api-yt-downloader.git
cd api-yt-downloader
```

2. **Crie e ative o ambiente virtual**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

3. **Instale as dependências**
```bash
pip install -r requirements.txt
```

4. **Configure as variáveis de ambiente**
```bash
# Copie o arquivo de exemplo
cp env.example .env

# Edite o arquivo .env com suas configurações
# Especialmente a REDIS_URL
```

5. **Instale o FFmpeg**

**Windows:**
- Baixe de: https://ffmpeg.org/download.html
- Adicione ao PATH

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install ffmpeg
```

## 🔧 Configuração do Sistema de Fila

### Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```bash
# Configurações do Redis (obrigatório)
REDIS_URL=redis://localhost:6379/0

# Configurações do Celery (opcional)
CELERY_WORKER_CONCURRENCY=2

# Configurações do Download (opcional)
DOWNLOAD_TIMEOUT=300
MAX_FILE_SIZE=524288000
```

### Testando a Configuração

```bash
# Teste rápido do sistema
python test_system.py

# Testes completos
python tests/test_redis.py
```

## 🚀 Iniciando os Serviços

### Opção 1: Script Completo (Recomendado)
```bash
# Inicia todos os serviços de uma vez
python scripts/run_all.py
```

### Opção 2: Serviços Individuais

#### 1. API Flask (Principal)
```bash
python run.py
```

#### 2. Worker Celery (Processamento de Downloads)
```bash
python scripts/worker.py
```

#### 3. Dashboard Flower (Monitoramento - Opcional)
```bash
python scripts/flower.py
```

## 🧪 Testes

### Teste Rápido
```bash
python test_system.py
```

### Testes Completos
```bash
python tests/test_redis.py
```

### Testes Específicos
```bash
# Teste apenas Redis
python -m unittest tests.test_redis.TestRedisConnection

# Teste apenas Celery
python -m unittest tests.test_redis.TestCeleryTasks
```

## 🔧 Ambiente Virtual

O projeto usa um ambiente virtual Python para isolar as dependências. O instalador automático cria e configura o ambiente virtual automaticamente.

### Verificações Automáticas

O `run.py` verifica automaticamente:
- ✅ Se o ambiente virtual está ativo (apenas em desenvolvimento)
- ✅ Se todas as dependências estão instaladas
- ✅ Se o FFmpeg está disponível
- ✅ Se está rodando em produção (Railway)

### Comandos Úteis

```bash
# Ativar ambiente virtual
# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate

# Desativar ambiente virtual
deactivate

# Verificar se está ativo
# O prompt deve mostrar (venv) no início
```

## 🎯 Como Usar

### 1. Iniciar o Serviço

```bash
# Windows
start.bat
# ou (com ambiente virtual ativo)
python run.py

# Linux/macOS
./start.sh
# ou (com ambiente virtual ativo)
python run.py
```

**Nota:** Os scripts `start.bat` e `start.sh` ativam automaticamente o ambiente virtual. Se executar diretamente `python run.py`, certifique-se de que o ambiente virtual está ativo.

### 2. Acessar a Interface

- **Interface Principal**: http://localhost:8000
- **Documentação**: http://localhost:8000/documentacao
- **API Testing**: http://localhost:8000/api

### 3. Usar a API

#### Download Direto
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"url":"https://www.youtube.com/watch?v=dQw4w9WgXcQ","format":"mp4","quality":"1080p"}' \
  http://localhost:8000/api/v1/download/file
```

#### Resposta JSON
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"url":"https://www.youtube.com/watch?v=dQw4w9WgXcQ","format":"mp3","quality":"320k"}' \
  http://localhost:8000/api/v1/download
```

## 📋 Endpoints da API

### 🔍 Informações
- `GET /health` - Status da API
- `GET /api/v1/status` - Informações detalhadas
- `GET /api/v1/formats` - Formatos suportados

### 📥 Downloads
- `POST /api/v1/download` - Download com resposta JSON
- `POST /api/v1/download/file` - Download direto do arquivo

### 🧪 Testes
- `POST /api/v1/test-quality` - Testar configurações de qualidade
- `POST /api/v1/debug-formats` - Listar formatos disponíveis

## 🔗 URLs Suportadas

### 📺 YouTube
O sistema suporta todos os formatos de URL do YouTube:

- **Vídeos normais**: `https://www.youtube.com/watch?v=VIDEO_ID`
- **URLs curtas**: `https://youtu.be/VIDEO_ID`
- **URLs de embed**: `https://www.youtube.com/embed/VIDEO_ID`
- **URLs antigas**: `https://www.youtube.com/v/VIDEO_ID`

### 🎬 YouTube Shorts
Agora também suportamos **YouTube Shorts**:

- **Shorts básicos**: `https://www.youtube.com/shorts/VIDEO_ID`
- **Shorts com parâmetros**: `https://www.youtube.com/shorts/VIDEO_ID?si=abc123`
- **Shorts compartilhados**: `https://www.youtube.com/shorts/VIDEO_ID?feature=share`
- **Shorts com timestamp**: `https://www.youtube.com/shorts/VIDEO_ID?t=30`

### 📷 Instagram
Agora também suportamos **Instagram**:

- **Posts**: `https://www.instagram.com/p/POST_ID/`
- **Reels**: `https://www.instagram.com/reel/REEL_ID/`
- **Stories**: `https://www.instagram.com/stories/USERNAME/STORY_ID/`
- **IGTV**: `https://www.instagram.com/tv/TV_ID/`

### 📝 Exemplos de URLs Válidas
```bash
# YouTube - Vídeo normal
https://www.youtube.com/watch?v=dQw4w9WgXcQ

# YouTube - Short
https://www.youtube.com/shorts/dQw4w9WgXcQ

# Instagram - Post
https://www.instagram.com/p/ABC123/

# Instagram - Reel
https://www.instagram.com/reel/XYZ789/

# Instagram - Story
https://www.instagram.com/stories/username/123456/
```

### ⚠️ Limitações do Instagram

- **Vídeos privados**: Não é possível baixar vídeos de contas privadas
- **Stories expirados**: Stories só podem ser baixados dentro de 24 horas
- **Formatos limitados**: Instagram suporta apenas MP4 e MP3
- **Autenticação**: Alguns vídeos podem requerer login no Instagram

## 🎨 Qualidades Suportadas

### 📹 Vídeo (MP4)
| Qualidade | Resolução | Tamanho Aproximado |
|-----------|-----------|-------------------|
| 144p | 256x144 | ~2MB |
| 240p | 426x240 | ~4MB |
| 360p | 640x360 | ~8MB |
| 480p | 854x480 | ~13MB |
| 720p | 1280x720 | ~25MB |
| 1080p | 1920x1080 | ~76MB |
| 1440p | 2560x1440 | ~144MB |
| 2160p | 3840x2160 | ~227MB |

### 🎵 Áudio (MP3/WAV)
| Qualidade | Bitrate | Tamanho Aproximado |
|-----------|---------|-------------------|
| 64k | 64 kbps | ~1MB |
| 128k | 128 kbps | ~2MB |
| 192k | 192 kbps | ~3MB |
| 256k | 256 kbps | ~4MB |
| 320k | 320 kbps | ~5MB |

## 🏗️ Arquitetura

```
api-yt-downloader/
├── app/
│   ├── config.py              # Configurações da aplicação
│   ├── models/
│   │   └── youtube_downloader.py  # Lógica de download
│   └── controllers/
│       ├── main_controller.py      # Rotas principais
│       └── download_controller.py  # Endpoints de download
├── run.py                    # Ponto de entrada
├── install.py                # Instalador automático
├── requirements.txt          # Dependências Python
├── Dockerfile               # Containerização
├── Procfile                 # Deploy Railway
└── README.md               # Documentação
```

## 🔧 Configurações

### Variáveis de Ambiente
```bash
# Configurações gerais
SECRET_KEY=your-secret-key
DEBUG=True
LOG_LEVEL=INFO

# Configurações de download
DOWNLOAD_TIMEOUT=300  # 5 minutos
MAX_FILE_SIZE=500     # 500MB
```

### Configurações Avançadas
- **Timeout**: 5 minutos por download
- **Tamanho máximo**: Sem limite (500MB configurável)
- **Qualidades**: Automáticas baseadas no vídeo
- **Formatos**: MP3, MP4, WAV

## 🚀 Deploy

### Railway
```bash
# O projeto já está configurado para Railway
# Apenas conecte seu repositório
```

### Docker
```bash
# Construir imagem
docker build -t youtube-downloader .

# Executar container
docker run -p 8000:8000 youtube-downloader
```

## 🐛 Troubleshooting

### Problemas Comuns

1. **FFmpeg não encontrado**
   ```bash
   # Windows: Verifique se está no PATH
   # Linux/macOS: Reinstale com o instalador
   python install.py
   ```

2. **Erro de timeout**
   - Aumente `DOWNLOAD_TIMEOUT` no config.py
   - Verifique sua conexão com a internet

3. **Qualidade não aplicada**
   - Verifique os logs no terminal
   - Alguns vídeos podem não ter todas as qualidades

4. **Erro 404**
   - Verifique se a porta 8000 está livre
   - Reinicie o serviço: `python run.py`

## 📝 Logs

O sistema gera logs detalhados:
```
🎯 Download configurado: mp4 - 2160p
📋 Format configurado: 401+140/401/400+140/400/313+251/313
📁 Arquivo baixado: 227MB
✅ Download direto concluído: 200196340 bytes
```

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 💚 Apoie o Projeto

Gostou do projeto? Sinta-se livre para doar e ajudar a manter o desenvolvimento!

### 🇧🇷 PIX (Brasil)
**Chave PIX:** `21969243829`  
**Nome:** Rodrigo Graça

### 🌍 PayPal (Internacional)
**Email:** `rodrigo81graca@gmail.com`  
**Nome:** Rodrigo Graça

O botão de doação está disponível em todas as páginas da interface web. Sua contribuição ajuda a manter o projeto ativo e com melhorias constantes!

## 🙏 Agradecimentos

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) - Biblioteca de download
- [Flask](https://flask.palletsprojects.com/) - Framework web
- [FFmpeg](https://ffmpeg.org/) - Processamento de mídia

---

**🎉 Divirta-se baixando vídeos em alta qualidade! 🎉** 
