# 📁 Estrutura do Projeto

## 🎯 Visão Geral

O projeto foi reorganizado para ter uma estrutura mais limpa e profissional, seguindo as melhores práticas de organização de código Python.

## 📂 Estrutura de Diretórios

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
│   └── 📄 STRUCTURE.md       # Esta documentação
├── 📄 run.py                 # Entrada principal (desenvolvimento)
├── 📄 requirements.txt       # Dependências Python
├── 📄 Procfile              # Configuração Railway
├── 📄 Dockerfile            # Containerização
└── 📄 README.md             # Documentação principal
```

## 🎯 Organização por Funcionalidade

### **📁 app/** - Aplicação Principal
- **controllers/**: Endpoints da API
- **models/**: Lógica de negócio e dados
- **config.py**: Configurações centralizadas

### **📁 scripts/** - Scripts de Execução
- **run_all.py**: Inicia todos os serviços
- **run_production.py**: Modo produção (Gunicorn/Flask)
- **worker.py**: Celery Worker
- **flower.py**: Dashboard de monitoramento
- **install.py**: Instalador automático

### **📁 config/** - Configurações
- **gunicorn.conf.py**: Configuração do servidor Gunicorn

### **📁 celery_app/** - Sistema de Fila
- **tasks/**: Tarefas assíncronas organizadas

### **📁 redis_manager/** - Gerenciamento Redis
- **connection.py**: Conexão e operações Redis

### **📁 tests/** - Testes
- **test_redis.py**: Testes de Redis e Celery

## 🚀 Como Executar

### **Desenvolvimento**
```bash
# Inicia apenas a API
python run.py

# Inicia todos os serviços
python scripts/run_all.py
```

### **Produção**
```bash
# Modo produção (Gunicorn no Linux, Flask no Windows)
python scripts/run_production.py
```

### **Serviços Individuais**
```bash
# Worker
python scripts/worker.py

# Flower Dashboard
python scripts/flower.py
```

## 🎯 Benefícios da Nova Estrutura

### **✅ Organização Clara**
- Scripts separados por funcionalidade
- Configurações centralizadas
- Documentação organizada

### **✅ Manutenibilidade**
- Fácil localização de arquivos
- Separação clara de responsabilidades
- Estrutura escalável

### **✅ Deploy Otimizado**
- Procfile atualizado
- Configurações de produção separadas
- Scripts específicos para cada ambiente

### **✅ Desenvolvimento Eficiente**
- Scripts de desenvolvimento e produção
- Testes organizados
- Documentação clara

## 🔧 Configurações

### **Railway (Produção)**
- `Procfile`: Configuração para Railway com Gunicorn
- `config/gunicorn.conf.py`: Configuração Gunicorn otimizada
- `scripts/run_production.py`: Script de produção (fallback)

### **Desenvolvimento Local**
- `run.py`: Entrada principal para desenvolvimento
- `scripts/run_all.py`: Inicia todos os serviços
- Ambiente virtual e dependências

## 📊 Monitoramento

### **Flower Dashboard**
- URL: `http://localhost:5555`
- Monitoramento de workers
- Estatísticas de tarefas

### **Logs**
- Logs estruturados
- Diferentes níveis por ambiente
- Monitoramento em tempo real

## 🧪 Testes

### **Testes de Sistema**
```bash
python tests/test_redis.py
```

### **Testes Específicos**
```bash
# Teste Redis
python -m unittest tests.test_redis.TestRedisConnection

# Teste Celery
python -m unittest tests.test_redis.TestCeleryTasks
```

## 🚀 Próximos Passos

A estrutura está pronta para:
1. **Drag & Drop Interface**
2. **PWA (Progressive Web App)**
3. **Interface Web Avançada**
4. **Novos endpoints e funcionalidades**

---

**🎉 Estrutura organizada e pronta para crescimento!** 