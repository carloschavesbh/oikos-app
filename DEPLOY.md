# Deploy do Oikos (Docker / Coolify)

## 1. Build Local
```bash
docker build -t oikos-app .
```

## 2. Teste Local com Docker Compose
```bash
docker compose up --build
```
Acesse `http://localhost:8000` (ou `/healthz`).

## 3. Variáveis de Ambiente Obrigatórias
- `APP_ENV=production`
- `DATABASE_URL` (string PostgreSQL Neon)
- `DATABASE_URL_POOLED` (string Neon pooler)
- `OIKOS_USER` (usuário de login)
- `OIKOS_PASSWORD_HASH` (ou `OIKOS_PASSWORD`)
- `OIKOS_SESSION_SECRET` (chave longa aleatória)
- `GEMINI_API_KEY` (opcional, para o chat `/api/chat`)

## 4. Configuração no Coolify
- **Build Pack**: `Dockerfile`
- **Porta exposta**: `8000`
- **Healthcheck Path**: `/healthz`
- **Timezone**: `America/Sao_Paulo` (já fixada no `Dockerfile`)
