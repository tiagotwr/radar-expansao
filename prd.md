# PRD: Radar de Expansão

> Status: rascunho. O cliente ainda está em decisão entre rede de farmácias (inclinação atual) e rede de academias, com comparativo em [docs/comparativo-verticais.md](docs/comparativo-verticais.md). Itens marcados com `[DEFINIR]` dependem dessa escolha.
> Os achados da exploração das APIs que moldam os critérios estão em [docs/exploracao-apis.md](docs/exploracao-apis.md).
> Este documento diz **o que** o cliente precisa. O **como** fica no [spec.md](spec.md).

## 1. Contexto

A Bússola Pública lançou o Radar de Expansão: um sistema que cruza dados oficiais do IBGE e do Banco Central para indicar onde uma rede deve abrir as próximas unidades. Hoje a decisão costuma ser tomada por intuição.

## 2. Cliente e vertical

- **Vertical escolhida:** `[DEFINIR]` (ex.: rede de academias, farmácias, pet shops, clínicas odontológicas, escolas de idiomas, franquia de alimentação)
- **Perfil do cliente:** `[DEFINIR]` (porte, presença atual, região de atuação)
- **Quem decide:** diretor(a) de expansão. Precisa entender em 30 segundos quais cidades priorizar e por quê.

## 3. Problema

`[DEFINIR]` Descrever, em poucas linhas, como o cliente decide hoje onde abrir unidades e qual o custo de errar essa decisão.

## 4. Perguntas de negócio

O projeto precisa responder, no mínimo:

1. `[DEFINIR]` Quais N municípios (do estado/região de interesse) têm maior potencial para uma nova unidade?
2. `[DEFINIR]` Quais municípios mais cresceram em população nos últimos anos?
3. `[DEFINIR]` O momento macroeconômico (Selic, câmbio, IPCA) favorece expandir agora ou esperar?
4. `[DEFINIR]` Outras perguntas específicas da vertical.

## 5. Critérios do ranking

| Critério | Fonte | Indicador | Peso | Justificativa |
| --- | --- | --- | --- | --- |
| `[DEFINIR]` População | IBGE 6579 / 9324 | População estimada | `[DEFINIR]` % | `[DEFINIR]` |
| `[DEFINIR]` Renda | IBGE 5938 / 37 | PIB per capita | `[DEFINIR]` % | `[DEFINIR]` |
| `[DEFINIR]` Crescimento estrutural | IBGE 4709 / 10605 | Crescimento anual da população, Censo 2010 a 2022 (12 anos, contagem real) | `[DEFINIR]` % | `[DEFINIR]` |
| `[DEFINIR]` Crescimento recente | IBGE 4714 e 6579 | Crescimento anual, Censo 2022 a estimativa mais recente (4 anos, estimativa) | `[DEFINIR]` % | `[DEFINIR]` |
| `[DEFINIR]` Concorrência | IBGE CEMPRE 9528 / 706 | Unidades locais do CNAE do cliente por 100 mil habitantes (menos é melhor) | `[DEFINIR]` % | `[DEFINIR]` |

Regras a definir:

- Método de normalização das notas (ex.: min-max de 0 a 100).
- Filtros de elegibilidade (ex.: faixa de população mínima e máxima).
- Tratamento de municípios com dado ausente.
- Como o contexto macro entra: no ranking ou como sinal separado de "momento".

Os pesos devem somar 100% e ficar visíveis no Streamlit.

## 6. Escopo

### **Dentro do escopo**

- Ingestão das APIs do IBGE e do Banco Central em camadas bronze, silver e gold.
- Ranking de municípios para o cliente escolhido.
- Contexto macroeconômico mensal (Selic, câmbio, IPCA).
- Concorrência medida pelo número de unidades locais da atividade do cliente por 100 mil habitantes (CEMPRE, IBGE).
- Atualização automática via n8n.
- Dashboard público no Streamlit Cloud.

### **Fora do escopo**

- Concorrência além da contagem de unidades por CNAE do CEMPRE: porte da loja, rede ou independente, alvarás.
- `[DEFINIR]` Aluguel, logística ou outras fontes que não sejam IBGE e BCB.
- `[DEFINIR]` Previsões com modelos de machine learning.
- `[DEFINIR]` Recorte geográfico não coberto (ex.: estados fora do filtro).

## 7. Critérios de sucesso

- [ ] Pipeline roda do início ao fim, com as duas APIs, sem intervenção manual.
- [ ] Dado da gold rastreável até a bronze.
- [ ] Ranking publicado, com critérios e pesos explicados na tela.
- [ ] n8n atualiza os dados sozinho, com ao menos uma execução bem-sucedida registrada.
- [ ] Um(a) diretor(a) de expansão entende a recomendação em até 30 segundos.
- [ ] `[DEFINIR]` Métrica adicional de sucesso para o cliente.

## 8. Premissas e riscos

| Item | Descrição | Mitigação |
| --- | --- | --- |
| Defasagem do PIB | PIB municipal sai com cerca de 2 anos de atraso | Usar o último ano disponível e explicitar o ano na tela |
| Anos da população | Estimativa não existe para todos os anos | Consultar `/periodos` antes de ingerir |
| Limite do IBGE | Chamadas grandes derrubam a resposta | Lotes por estado e por ano |
| Valores ausentes | `"-"` e `"..."` no lugar de número | Converter para nulo na silver |
| Quebra de série da população | Estimativas até 2021 e de 2024 em diante têm bases diferentes, e o ano de 2022 é Censo | Não calcular crescimento atravessando a quebra. Usar Censo 2010 a 2022 e Censo 2022 a estimativa mais recente |
| Crescimento recente é estimado | Os 4 anos depois do Censo 2022 são projeção do IBGE, não contagem | Mostrar também o crescimento estrutural (12 anos, contagem real) e dizer na tela qual é qual |
| Concorrência é aproximada | A contagem do CEMPRE não distingue tamanho de loja, rede nem padrão (a classe de academias inclui de estúdio a rede grande) | Tratar como indicador de saturação, e não de participação de mercado. Dizer isso na tela |
| Quebra de série do CEMPRE | As tabelas 6450 (até 2021) e 9528 (2022 em diante) não se emendam: o salto de 2021 para 2022 é de 31% a 65% | Medir crescimento de unidades só dentro de cada série. A tendência recente tem só 3 pontos (2022 a 2024) |
| PIB per capita distorcido | Cidades industriais e de royalties têm PIB per capita muito acima da renda do morador | Tratar valores extremos antes de pontuar (regra no spec.md) |
