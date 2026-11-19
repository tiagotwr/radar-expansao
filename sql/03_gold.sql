-- Gold: tabelas que respondem às perguntas do prd.md.
-- gold.ranking_expansao fica fora por enquanto: depende da vertical e dos pesos.
-- Idempotente: pode rodar mais de uma vez.

create table if not exists gold.indicadores_municipio (
    municipio_id               integer primary key,
    municipio                  text     not null,
    uf                         char(2)  not null,
    regiao                     text     not null,
    populacao                  integer,            -- estimativa mais recente
    ano_populacao              smallint,
    pib_mil_reais              numeric,
    ano_pib                    smallint,
    populacao_pib              numeric,            -- população usada no PIB per capita
    populacao_pib_interpolada  boolean,            -- true quando o ano do PIB não tem estimativa
    pib_per_capita             numeric,
    crescimento_estrutural_aa  numeric,            -- Censo 2010 a 2022, % ao ano (contagem)
    crescimento_recente_aa     numeric,            -- Censo 2022 a estimativa mais recente, % ao ano
    atualizado_em              timestamptz not null default now()
);

create table if not exists gold.contexto_macro (
    mes             date primary key,              -- 1º dia do mês
    selic_meta      numeric,                       -- último valor do mês
    cambio_medio    numeric,                       -- média do mês
    ipca_mensal     numeric,
    ipca_12m        numeric,                       -- acumulado dos últimos 12 meses
    atualizado_em   timestamptz not null default now()
);
