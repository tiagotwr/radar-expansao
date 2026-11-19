-- Operação: registro das execuções automáticas (n8n). Fora das camadas de dados.
-- Schema próprio, não exposto na API pública do Supabase.
-- Idempotente: pode rodar mais de uma vez.

create schema if not exists ops;

-- Uma linha por execução de um workflow. Serve ao ping diário agora e à
-- atualização semanal depois.
create table if not exists ops.log_execucoes (
    id                bigserial   primary key,
    executado_em      timestamptz not null default now(),
    workflow          text        not null,   -- ex.: 'ping_diario', 'atualizacao_semanal'
    status            text        not null check (status in ('sucesso', 'erro')),
    mensagem          text,                   -- resumo do resultado ou texto do erro
    n8n_execution_id  text                    -- para achar a execução no n8n
);

create index if not exists ix_log_execucoes_workflow
    on ops.log_execucoes (workflow, executado_em desc);
