# 🚂 Guia de Configuração Railway

## 🎯 Visão Geral

Este guia explica como configurar e fazer deploy do YouTube Downloader no Railway, incluindo a configuração do Redis.

## 📋 Pré-requisitos

- Conta no Railway
- Projeto no GitHub
- Redis Cloud ou Railway Redis

## 🚀 Passo a Passo

### **1. Preparar o Projeto**

```bash
# Clone o repositório
git clone <seu-repositorio>
cd api-yt-downloader

# Verifique se todos os arquivos estão presentes
ls -la
```

### **2. Configurar Redis**

#### **Opção A: Railway Redis (Recomendado)**
1. No Railway Dashboard, crie um novo projeto
2. Adicione um serviço Redis
3. Copie a URL do Redis fornecida

#### **Opção B: Redis Cloud**
1. Acesse [Redis Cloud](https://redis.com/try-free/)
2. Crie uma conta gratuita
3. Crie um banco de dados
4. Copie a URL de conexão

### **3. Configurar Variáveis de Ambiente**

No Railway Dashboard, vá em **Variables** e adicione:

```bash
# Redis (OBRIGATÓRIO)
REDIS_URL=redis://seu-redis-url:porta

# Ambiente
ENVIRONMENT=production
DEBUG=False

# Segurança
SECRET_KEY=sua-chave-secreta-muito-segura

# Celery (opcional)
CELERY_WORKER_CONCURRENCY=2
ENABLE_FLOWER=True

# Downloads
DOWNLOAD_TIMEOUT=300
MAX_FILE_SIZE=524288000
```

### **4. Exemplo de Configuração Completa**

```bash
# Redis (substitua pela sua URL)
REDIS_URL=redis://default:password@redis-12345.railway.app:12345

# Ambiente
ENVIRONMENT=production
DEBUG=False
RAILWAY_ENVIRONMENT=true

# Segurança
SECRET_KEY=minha-chave-super-secreta-2024

# Celery
CELERY_WORKER_CONCURRENCY=2
ENABLE_FLOWER=True
FLOWER_PORT=5555

# Downloads
DOWNLOAD_TIMEOUT=300
MAX_FILE_SIZE=524288000

# Logs
LOG_LEVEL=INFO
```

### **5. Deploy no Railway**

1. **Conecte o GitHub:**
   - No Railway, clique em "New Project"
   - Selecione "Deploy from GitHub repo"
   - Escolha seu repositório

2. **Configure o Build:**
   - Railway detectará automaticamente o Python
   - O `requirements.txt` será usado

3. **Configure o Start Command:**
   - Railway usará o `Procfile` automaticamente
   - Se não funcionar, configure manualmente:
   ```
   web: gunicorn --config config/gunicorn.conf.py "app:create_app()"
   worker: python scripts/worker.py
   flower: python scripts/flower.py
   ```

### **6. Verificar o Deploy**

Após o deploy, verifique:

1. **Logs do Railway:**
   ```
   🚂 Detectado ambiente Railway
   🚀 Usando Gunicorn para produção...
   ```

2. **Teste a API:**
   ```bash
   curl https://seu-app.railway.app/health
   ```

3. **Verifique o Redis:**
   - Os logs devem mostrar conexão com Redis
   - Não deve aparecer "Connection refused"

## 🔧 Troubleshooting

### **Erro: Connection refused to Redis**

**Causa:** `REDIS_URL` não configurada ou inválida

**Solução:**
1. Verifique se `REDIS_URL` está configurada no Railway
2. Teste a URL do Redis:
   ```bash
   redis-cli -u sua-redis-url ping
   ```
3. Verifique se o Redis está ativo

### **Erro: Gunicorn não encontrado**

**Causa:** Dependência não instalada

**Solução:**
1. Verifique se `gunicorn` está no `requirements.txt`
2. Force um rebuild no Railway

### **Erro: Worker não inicia**

**Causa:** Celery não consegue conectar no Redis

**Solução:**
1. Verifique `CELERY_BROKER_URL` e `CELERY_RESULT_BACKEND`
2. Teste a conexão Redis
3. Verifique os logs do worker

## 📊 Monitoramento

### **Logs Importantes**

```bash
# Sucesso - Gunicorn
🚀 YouTube Downloader API iniciada com Gunicorn
📡 Servidor rodando em: 0.0.0.0:8080
🔧 Workers: 3

# Sucesso - Redis
✅ Conectado ao Redis: redis://seu-redis-url

# Sucesso - Celery
🔧 Celery Worker iniciado
📋 Processando filas: downloads, maintenance
```

### **Verificar Status**

```bash
# Health Check
curl https://seu-app.railway.app/health

# Queue Status
curl https://seu-app.railway.app/api/v1/queue/stats

# Flower Dashboard (se habilitado)
https://seu-app.railway.app:5555
```

## 🎯 Configuração Recomendada

### **Para Produção:**

```bash
# Redis (Railway Redis)
REDIS_URL=redis://default:password@redis-12345.railway.app:12345

# Ambiente
ENVIRONMENT=production
DEBUG=False
RAILWAY_ENVIRONMENT=true

# Segurança
SECRET_KEY=chave-super-secreta-2024

# Performance
CELERY_WORKER_CONCURRENCY=2
DOWNLOAD_TIMEOUT=300
MAX_FILE_SIZE=524288000

# Monitoramento
ENABLE_FLOWER=True
LOG_LEVEL=INFO
```

### **Para Desenvolvimento:**

```bash
# Redis Local
REDIS_URL=redis://localhost:6379/0

# Ambiente
ENVIRONMENT=development
DEBUG=True

# Segurança
SECRET_KEY=dev-secret-key

# Performance
CELERY_WORKER_CONCURRENCY=1
DOWNLOAD_TIMEOUT=300
MAX_FILE_SIZE=104857600

# Monitoramento
ENABLE_FLOWER=True
LOG_LEVEL=DEBUG
```

## 🚀 Próximos Passos

Após configurar:

1. **Teste os Downloads:**
   - Faça um download de teste
   - Verifique se aparece no Flower Dashboard

2. **Configure Domínio:**
   - Adicione um domínio customizado no Railway

3. **Monitoramento:**
   - Configure alertas no Railway
   - Monitore logs regularmente

---

**🎉 Seu YouTube Downloader está pronto para produção no Railway!** 🚀 