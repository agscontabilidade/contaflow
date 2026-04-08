# ContaFlow — Plataforma RPA Contábil

Plataforma inteligente de orquestração de robôs RPA em Python para escritórios contábeis.

## Stack
- **Frontend**: Next.js 15 + TypeScript + Tailwind CSS + Framer Motion
- **Backend**: FastAPI (Python 3.12)
- **Banco de dados**: Supabase (PostgreSQL + Auth + Storage + Realtime)
- **Fila**: Celery + Redis
- **Robôs**: Playwright + CapSolver + Claude API

## Início rápido

### 1. Copie as variáveis de ambiente
```bash
cp .env.example .env
# Edite .env com suas credenciais do Supabase e APIs
```

### 2. Execute o schema no Supabase
Abra o arquivo `supabase/migrations/001_initial_schema.sql` e execute no SQL Editor do Supabase.

### 3. Suba os serviços com Docker
```bash
docker compose up -d
```

### 4. Frontend (desenvolvimento local)
```bash
cd frontend
npm install
npm run dev
```

## Acesso
- **Plataforma**: http://localhost:3000
- **API**: http://localhost:8000/api/docs
- **Monitor Celery**: http://localhost:5555
