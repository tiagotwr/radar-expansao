# Progresso do projeto

Mapa para retomar o trabalho. Atualize este arquivo ao fim de cada sessão.

Última atualização: 18/11/2026.

## Onde estamos

A fundação está pronta: documentação, exploração das APIs, banco no Supabase com as camadas criadas, teste de capacidade e automação de ping. Falta o que depende da escolha do cliente (ranking e critérios) e o que depende de escrever o código da pipeline (ingestão e transformação), o workflow semanal e o dashboard.

## Por etapa do desafio

| Etapa | Estado | Observação |
| --- | --- | --- |
| 1. Planejamento com IA | Parcial | agents.md pronto. spec.md avançado. prd.md em rascunho, falta fechar o cliente, critérios e pesos. prompts/ tem a primeira entrada |
| 2. Exploração das APIs | Concluída | [docs/exploracao-apis.md](docs/exploracao-apis.md) |
| 3. Bronze | Parcial | DDL criado e aplicado no Supabase. Falta o script de ingestão definitivo em `src/ingestao/` |
| 4. Silver | Parcial | DDL criado e aplicado. Transformação validada no teste local, falta o código definitivo em `src/transformacao/` |
| 5. Gold | Parcial | `indicadores_municipio` e `contexto_macro` criadas. Falta `ranking_expansao` (depende do cliente e dos pesos) |
| 6. n8n | Parcial | Ping registrado publicado e testado. Falta o workflow semanal de atualização e o print de uma execução |
| 7. Streamlit | Não iniciada | Exigência do desafio: dashboard publicado no Streamlit Cloud |
| 8. GitHub e README | Em andamento | Repositório privado criado, README com a primeira versão |
| Apresentação (6 slides) | Não iniciada | |

## O que já foi feito

- Descrição do desafio reformatada e estrutura do repositório criada.
- Podcast do Datacast transcrito e resumido (a transcrição fica fora do git).
- Exploração das APIs do IBGE e do Banco Central, com limites medidos e armadilhas documentadas.
- Comparativo entre farmácia e academia: [docs/comparativo-verticais.md](docs/comparativo-verticais.md).
- DDL das camadas e do schema `ops` em [sql/](sql/), aplicado no Supabase.
- Teste de carga completo em Postgres local: 78 MB de 500 MB, 5 minutos, rastreabilidade sem órfãos. Script em [exploracao/teste_carga.py](exploracao/teste_carga.py).
- Projeto `radar-expansao` criado no Supabase (organização `xperiun`, região `sa-east-1`, plano gratuito).
- Credencial Postgres criada no n8n com o nome `radar de expansao`, conectada pelo session pooler com certificado.
- Workflows no n8n: `radar-expansao-ping-registrado` (publicado) e `radar-expansao-ping-diario` (publicado, redundante).

## Decisões tomadas

- Hospedagem no Supabase, conexão pelo session pooler com SSL e o certificado do Supabase. O nó "Supabase" do n8n não serve, usa-se o nó Postgres.
- Ingestão por UF, com todos os anos juntos. O filtro por região do IBGE duplica 63 municípios no Centro-Oeste, então não é usado.
- Crescimento populacional em duas janelas (estrutural, Censo 2010 a 2022, e recente, Censo 2022 a estimativa mais recente), guardadas em colunas separadas.
- População de 2023 interpolada pela média geométrica entre o Censo 2022 e a estimativa de 2024, com a marcação de que é interpolada.
- Concorrência medida pelo CEMPRE (tabela 9528, 2022 a 2024), com crescimento comparado só dentro de cada série.
- Registro das execuções do n8n em `ops.log_execucoes`, schema fora da API pública.
- O dashboard será em Streamlit, que é a exigência do desafio. Um frontend próprio, se houver, é extra.
- O GitHub não será conectado ao Supabase: um banco só e SQL já versionados em `sql/` não justificam a integração, e as branches de preview são um recurso pago. Se um dia fizer falta, basta reorganizar `sql/` em `supabase/migrations`.

## Decisões pendentes

- [ ] Cliente: farmácia (inclinação atual) ou academia. Falta conversar com a dupla.
- [ ] Critérios e pesos do ranking (as propostas estão no comparativo de verticais).
- [ ] Como combinar as duas janelas de crescimento no ranking.
- [ ] Como tratar o PIB per capita extremo (percentil ou limite no P95 ou P99).
- [ ] Concorrência como critério do ranking ou como filtro.
- [ ] Ativar RLS nas 13 tabelas das camadas (defesa extra, hoje a chave pública não tem acesso aos schemas).
- [ ] Desativar o workflow `radar-expansao-ping-diario`, já coberto pelo registrado.
- [ ] Limpar as 4 linhas de teste de `ops.log_execucoes` (ids 1 a 4).

## Próximos passos, em ordem

1. Fechar o cliente com a dupla e preencher prd.md e spec.md para a vertical escolhida.
2. Escrever a ingestão definitiva em `src/ingestao/` (idempotente, por UF, com retentativas) e carregar o Supabase.
3. Escrever a transformação em `src/transformacao/` (bronze para silver e gold) e criar `gold.ranking_expansao`.
4. Testar a conexão do n8n e do Streamlit Cloud com o banco, e confirmar que o ping diário evita a pausa.
5. Montar o workflow semanal de atualização no n8n (só períodos novos) e tirar o print de uma execução.
6. Construir o dashboard em `src/app/` e publicá-lo no Streamlit Cloud.
7. Completar o README (prints, link, seção de IA), registrar os prompts e montar os 6 slides.

## Recursos

| Recurso | Onde |
| --- | --- |
| Banco | Supabase, projeto `radar-expansao`, schemas bronze, silver, gold e ops |
| Credencial no n8n | `radar de expansao` (tipo Postgres) |
| Workflows no n8n | `radar-expansao-ping-registrado`, `radar-expansao-ping-diario` |
| Senha do banco | Só no `.env` local e na credencial do n8n. Nunca no repositório |
| Contêiner de teste | `radar-pg-teste` no Docker local, parado, com os dados da carga de teste |
| Exploração | [docs/exploracao-apis.md](docs/exploracao-apis.md) e [exploracao/](exploracao/) |

## Para retomar

1. Ler este arquivo, o [prd.md](prd.md) e o [spec.md](spec.md).
2. Conferir no Supabase se o projeto `radar-expansao` continua ativo (não pausado) e a tabela `ops.log_execucoes`, que deve ter uma linha por dia a partir de 19/11/2026.
3. Seguir pelo primeiro item dos próximos passos que ainda estiver aberto.
