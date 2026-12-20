# 03. Revisão da entrega

13/12/2026 · Codex

## Prompt

>   Realize uma revisão completa do projeto, considerando os requisitos solicitados, a arquitetura, a qualidade do código, as regras de negócio, a integridade dos dados e o funcionamento da aplicação. 
>   Utilize agentes especializados para avaliar cada etapa da entrega de forma independente e crítica. 
>   Identifique inconsistências, falhas, riscos e oportunidades de melhoria. 
>   Ao final, consolide os resultados em um relatório com evidências, recomendações e prioridades de correção, sem realizar alterações no produto.

## O que a IA entregou

Três agentes dividiram os pareceres por etapa. O agente principal conferiu o Git, consultou o banco em modo somente leitura, testou a aplicação localmente e consolidou o [relatório](../docs/avaliacao.md). Foi criada uma configuração reutilizável de revisor para o Codex.

## O que eu ajustei

Revisão do autor pendente. As recomendações ainda não foram aplicadas ao produto.

## Segunda rodada em 13/12/2026

>   Repita a revisão completa do projeto, utilizando os mesmos critérios e agentes da avaliação anterior. 
>   Verifique se as correções implementadas resolveram os problemas identificados, execute os testes necessários e investigue possíveis regressões.
>   Gere um novo relatório destacando os itens resolvidos, parcialmente resolvidos, pendentes e eventuais novos problemas.

Após as correções até b0f407f, o Codex repetiu a revisão com três agentes, testes do Streamlit e consultas somente leitura. A [segunda avaliação](../docs/reavaliacao.md) registra os resultados e as pendências. Não foram aplicadas novas mudanças ao produto nesta rodada.

## Terceira rodada em 13/12/2026

>   As correções apontadas na segunda avaliação foram implementadas. 
>   Realize uma nova rodada de revisão com os agentes especializados, validando individualmente cada ajuste com testes e evidências. 
>   Verifique se ainda existem inconsistências ou regressões e consolide os resultados em um relatório com um parecer final sobre a conformidade da entrega com os requisitos originais.

O Codex e três agentes revisaram as mudanças de 5d7fb31. A [terceira avaliação](../docs/terceira-revisao.md) reúne os testes, os resultados no banco e uma consulta que reproduz a falha restante na Bronze. Ajustes do autor pendentes.
