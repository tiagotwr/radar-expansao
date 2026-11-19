-- Camadas do Lakehouse e tabelas da bronze (dado exatamente como veio da API).
-- Idempotente: pode rodar mais de uma vez.

create schema if not exists bronze;
create schema if not exists silver;
create schema if not exists gold;

create table if not exists bronze.ibge_raw (
    id           bigserial primary key,
    fonte        text        not null default 'IBGE' check (fonte = 'IBGE'),
    endpoint     text        not null,
    parametros   jsonb       not null default '{}'::jsonb,
    resposta     jsonb       not null,
    ingerido_em  timestamptz not null default now()
);

create table if not exists bronze.bcb_raw (
    id           bigserial primary key,
    fonte        text        not null default 'BCB' check (fonte = 'BCB'),
    endpoint     text        not null,
    parametros   jsonb       not null default '{}'::jsonb,
    resposta     jsonb       not null,
    ingerido_em  timestamptz not null default now()
);

create index if not exists ix_ibge_raw_endpoint on bronze.ibge_raw (endpoint, ingerido_em desc);
create index if not exists ix_bcb_raw_endpoint  on bronze.bcb_raw  (endpoint, ingerido_em desc);
