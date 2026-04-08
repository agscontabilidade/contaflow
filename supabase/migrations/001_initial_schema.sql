-- ContaFlow - Schema inicial
-- Executar no Supabase SQL Editor

-- ================================
-- EXTENSÕES
-- ================================
create extension if not exists "uuid-ossp";
create extension if not exists "pgcrypto";

-- ================================
-- ROBÔS
-- ================================
create table if not exists public.robots (
    id uuid primary key default uuid_generate_v4(),
    user_id uuid references auth.users(id) on delete cascade,
    name text not null,
    description text,
    category text not null default 'other',
    avatar text not null default 'bot_blue',
    personality text,
    status text not null default 'idle',
    libraries jsonb not null default '[]',
    script text,
    total_executions integer not null default 0,
    successful_executions integer not null default 0,
    failed_executions integer not null default 0,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

-- Coluna calculada: taxa de sucesso
create or replace function public.robot_success_rate(r public.robots)
returns float as $$
  select case when r.total_executions = 0 then 0
    else round((r.successful_executions::float / r.total_executions) * 100, 1)
  end;
$$ language sql stable;

-- ================================
-- EXECUÇÕES
-- ================================
create table if not exists public.executions (
    id uuid primary key default uuid_generate_v4(),
    robot_id uuid references public.robots(id) on delete cascade,
    status text not null default 'queued', -- queued, running, success, error
    params jsonb not null default '{}',
    result jsonb,
    error_message text,
    error_traceback text,
    celery_task_id text,
    started_at timestamptz not null default now(),
    finished_at timestamptz,
    duration_seconds float generated always as (
        extract(epoch from (finished_at - started_at))
    ) stored
);

-- ================================
-- LOGS DE EXECUÇÃO
-- ================================
create table if not exists public.execution_logs (
    id uuid primary key default uuid_generate_v4(),
    execution_id uuid references public.executions(id) on delete cascade,
    step text not null,
    status text not null default 'info', -- info, success, error, warning
    data jsonb default '{}',
    timestamp timestamptz not null default now()
);

-- ================================
-- SCREENSHOTS
-- ================================
create table if not exists public.execution_screenshots (
    id uuid primary key default uuid_generate_v4(),
    execution_id uuid references public.executions(id) on delete cascade,
    storage_path text not null,
    step_name text,
    taken_at timestamptz not null default now()
);

-- ================================
-- AGENDAMENTOS
-- ================================
create table if not exists public.schedules (
    id uuid primary key default uuid_generate_v4(),
    robot_id uuid references public.robots(id) on delete cascade,
    name text not null,
    description text,
    cron_expression text not null,
    params jsonb not null default '{}',
    is_active boolean not null default true,
    last_run_at timestamptz,
    next_run_at timestamptz,
    created_at timestamptz not null default now()
);

-- ================================
-- WEBHOOKS
-- ================================
create table if not exists public.webhooks (
    id uuid primary key default uuid_generate_v4(),
    robot_id uuid references public.robots(id) on delete cascade,
    name text not null,
    description text,
    token text not null unique default encode(gen_random_bytes(32), 'hex'),
    is_active boolean not null default true,
    total_received integer not null default 0,
    created_at timestamptz not null default now()
);

create table if not exists public.webhook_events (
    id uuid primary key default uuid_generate_v4(),
    webhook_id uuid references public.webhooks(id) on delete cascade,
    robot_id uuid references public.robots(id) on delete set null,
    payload jsonb not null default '{}',
    received_at timestamptz not null default now()
);

-- ================================
-- SESSÕES DE GRAVAÇÃO
-- ================================
create table if not exists public.recording_sessions (
    id uuid primary key default uuid_generate_v4(),
    robot_id uuid references public.robots(id) on delete set null,
    robot_name text not null default 'Novo Robô',
    target_url text not null,
    status text not null default 'recording', -- recording, processing, completed, error
    recorded_actions jsonb default '[]',
    final_url text,
    generated_code text,
    created_at timestamptz not null default now(),
    completed_at timestamptz
);

-- ================================
-- CREDENCIAIS DOS CLIENTES (criptografadas)
-- ================================
create table if not exists public.client_credentials (
    id uuid primary key default uuid_generate_v4(),
    user_id uuid references auth.users(id) on delete cascade,
    client_name text not null,
    service text not null, -- 'ecac', 'nfse_sp', 'dominio', 'banco_itau', etc.
    credentials_encrypted jsonb not null, -- AES-256 encrypted
    notes text,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

-- ================================
-- TRIGGERS - atualiza updated_at
-- ================================
create or replace function public.update_updated_at()
returns trigger as $$
begin
  new.updated_at = now();
  return new;
end;
$$ language plpgsql;

create trigger robots_updated_at before update on public.robots
    for each row execute function public.update_updated_at();

create trigger credentials_updated_at before update on public.client_credentials
    for each row execute function public.update_updated_at();

-- Atualiza contadores do robô após cada execução
create or replace function public.update_robot_counters()
returns trigger as $$
begin
  if new.status = 'success' then
    update public.robots
    set total_executions = total_executions + 1,
        successful_executions = successful_executions + 1,
        updated_at = now()
    where id = new.robot_id;
  elsif new.status = 'error' then
    update public.robots
    set total_executions = total_executions + 1,
        failed_executions = failed_executions + 1,
        updated_at = now()
    where id = new.robot_id;
  end if;
  return new;
end;
$$ language plpgsql;

create trigger execution_completed after update on public.executions
    for each row
    when (old.status = 'running' and new.status in ('success', 'error'))
    execute function public.update_robot_counters();

-- ================================
-- ROW LEVEL SECURITY (RLS)
-- ================================
alter table public.robots enable row level security;
alter table public.executions enable row level security;
alter table public.execution_logs enable row level security;
alter table public.execution_screenshots enable row level security;
alter table public.schedules enable row level security;
alter table public.webhooks enable row level security;
alter table public.webhook_events enable row level security;
alter table public.recording_sessions enable row level security;
alter table public.client_credentials enable row level security;

-- Políticas: usuário só vê seus próprios dados
create policy "user_robots" on public.robots for all using (auth.uid() = user_id);
create policy "user_executions" on public.executions for all using (
    robot_id in (select id from public.robots where user_id = auth.uid())
);
create policy "user_logs" on public.execution_logs for all using (
    execution_id in (select e.id from public.executions e
        join public.robots r on r.id = e.robot_id where r.user_id = auth.uid())
);
create policy "user_schedules" on public.schedules for all using (
    robot_id in (select id from public.robots where user_id = auth.uid())
);
create policy "user_webhooks" on public.webhooks for all using (
    robot_id in (select id from public.robots where user_id = auth.uid())
);
create policy "user_credentials" on public.client_credentials for all using (auth.uid() = user_id);

-- Webhook público (sem auth) para recebimento externo
create policy "public_webhook_receive" on public.webhooks
    for select using (is_active = true);

-- ================================
-- ÍNDICES DE PERFORMANCE
-- ================================
create index if not exists idx_executions_robot_id on public.executions(robot_id);
create index if not exists idx_executions_status on public.executions(status);
create index if not exists idx_executions_started_at on public.executions(started_at desc);
create index if not exists idx_logs_execution_id on public.execution_logs(execution_id);
create index if not exists idx_logs_timestamp on public.execution_logs(timestamp desc);
create index if not exists idx_webhooks_token on public.webhooks(token);
