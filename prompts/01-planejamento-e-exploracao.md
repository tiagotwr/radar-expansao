# 01. Planejamento, exploração das APIs, banco e automação

- Data: 18/11/2026
- Ferramenta: Claude Code (Sonnet 5.5)

## 1. Arquivos iniciais

### Prompt
>   Analise o documento Descricao-do-Desafio.md, localizado na pasta Desafio, identificando os objetivos, requisitos, restrições e entregáveis do projeto. 
>   Revise a formatação do arquivo para melhorar sua organização e legibilidade, preservando integralmente o conteúdo original.
>   Com base nas instruções do desafio, estruture o repositório e crie os arquivos de documentação, planejamento, configuração e implementação necessários.
>   Sinalize as decisões que ainda dependem de definição, evitando assumir requisitos ou escolhas de negócio prematuramente.

### O que a IA entregou
O desafio reformatado e o esqueleto do repositório: prd.md, spec.md, agents.md, README, prompts/, pastas de src, .gitignore, .env.example e requirements.txt, com os pontos dependentes do cliente marcados como `[DEFINIR]`.

### O que foi ajustado
O cliente não foi escolhido de imediato. A decisão foi adiada até ver os dados.

## 2. Limite da API do IBGE

### Prompt
>   Investigue a viabilidade de consultar os dados de todos os municípios brasileiros, considerando todos os anos disponíveis, em uma única requisição à API do IBGE.
>   Realize testes com diferentes divisões geográficas e temporais, incluindo consultas por região e por unidade federativa.
>   Avalie os limites da API, o volume de dados retornados, a integridade dos resultados e a ocorrência de duplicidades.
>   Com base nas evidências, proponha uma estratégia de coleta eficiente e confiável, atualizando a especificação técnica conforme necessário.

### O que a IA entregou
Testes de volume. O limite é de 100.000 valores por chamada, e por região passam todos os anos. A chamada por região do Centro-Oeste devolveu 63 municípios duplicados do Norte, então a IA recomendou a chamada por UF.

### O que foi ajustado
A ideia de testar por porções veio da pessoa e corrigiu o desenho inicial do spec, que previa uma chamada por estado e por ano. O spec passou a usar uma chamada por UF com todos os anos.

## 3. Janela de crescimento

### Prompt
>   Justifique a escolha da janela temporal utilizada para calcular o crescimento populacional.
>   Avalie se o período adotado é suficientemente representativo para os objetivos do projeto e identifique as limitações metodológicas dessa escolha.
>   Investigue a possibilidade de utilizar períodos mais longos, considerando a disponibilidade dos dados históricos, as mudanças metodológicas do IBGE e a comparabilidade entre as séries.
>   Compare os resultados das diferentes janelas temporais e recomende a abordagem mais adequada para a análise.

### O que a IA entregou
A IA admitiu que a janela de 4 anos foi uma escolha dela para evitar a quebra de série das estimativas, e que existia uma alternativa: o crescimento Censo 2010 a 2022 do próprio IBGE. Testou e encontrou correlação de 0,80 com a janela recente.

### O que foi ajustado
O projeto passou a guardar as duas janelas em colunas separadas. A regra de "nunca usar anos até 2021" foi suavizada para "nunca atravessar a mudança de base".

## 4. Concorrência

### Prompt
>   Investigue fontes de dados públicos que permitam mensurar a presença de concorrentes por município e segmento de atividade econômica, priorizando fontes oficiais, gratuitas e acessíveis por API.
>   Avalie a cobertura geográfica, a granularidade, a periodicidade de atualização, a disponibilidade histórica e a compatibilidade dessas fontes com os dados já utilizados no projeto.
>   Realize consultas exploratórias para validar os resultados, identificando eventuais limitações metodológicas e inconsistências.
>   Proponha uma estratégia para incorporar o indicador de concorrência ao projeto.

### O que a IA entregou
O CEMPRE, do próprio IBGE, na mesma API, com unidades locais por município e por CNAE. Testou com farmácias e depois com academias.

### O que foi ajustado
A IA corrigiu dois erros próprios depois de analisar as academias: as tabelas 6450 e 9528 do CEMPRE não se emendam (salto de 31% a 65% em 2022), e o `-` significa zero, não sigilo. Os documentos foram corrigidos.

## 5. Hospedagem e capacidade

### Prompt
>   Realize uma simulação local das cargas de dados previstas para o projeto, reproduzindo, na medida do possível, as condições do ambiente de produção.
>   Execute o fluxo completo de ingestão, transformação e armazenamento dos dados, contemplando todas as camadas da arquitetura.
>   Mensure o espaço ocupado no banco, o tempo de execução das cargas e a integridade dos dados processados.
>   Compare os resultados com os limites do plano de hospedagem previsto, considerando também a margem para crescimento.
>   Caso a capacidade seja insuficiente ou apresente riscos, avalie alternativas de infraestrutura compatíveis com os requisitos do desafio.

### O que a IA entregou
Os SQL das camadas, uma carga completa em Postgres local e as medidas: 78 MB de 500 MB e 5 minutos, sem registros órfãos na rastreabilidade.

### O que foi ajustado
A pessoa propôs um frontend próprio com API. A IA apontou que o desafio exige o dashboard em Streamlit, a pessoa tinha esquecido isso, e o plano manteve o Streamlit como entrega principal, com o frontend próprio como extra.

## 6. Registro das execuções do n8n

### Prompt
>   Crie um novo workflow no n8n e uma tabela dedicada no Supabase para registrar e monitorar as execuções das consultas realizadas pela automação.
>   Cada registro deve conter informações suficientes para identificar a execução, a data e hora, a consulta realizada, o status de sucesso ou falha e, quando aplicável, a mensagem de erro.
>   Implemente o tratamento de exceções e valide os fluxos de sucesso e de falha, garantindo que os registros sejam armazenados corretamente e permitam a rastreabilidade e o diagnóstico de problemas.

### O que a IA entregou
A tabela `ops.log_execucoes` e o workflow `radar-expansao-ping-registrado`, com teste dos caminhos de sucesso e de erro.

### O que foi ajustado
O teste de erro mostrou que a mensagem era gravada como `[object Object]`. A expressão foi corrigida e testada de novo. A execução de apagar as linhas de teste foi recusada pela pessoa e ficou pendente.
