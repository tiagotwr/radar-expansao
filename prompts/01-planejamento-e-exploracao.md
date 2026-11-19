# 01. Planejamento, exploração das APIs, banco e automação

- Data: 18/11/2026
- Ferramenta: Claude Code (Sonnet 5.5)

Rascunho escrito pela IA a partir da conversa. Os prompts são os textos enviados, na ordem. Revise os ajustes antes da entrega, porque são o registro do seu processo.

## 1. Arquivos iniciais

### Prompt
> Quero que vc analise o documento na pasta Desafio, o arquivo Descricao-do-Desafio.md [...] Arrume a formatação do arquivo para ficar melhor. Crie os arquivos conforme solicitado nas instruções.

### O que a IA entregou
O desafio reformatado e o esqueleto do repositório: prd.md, spec.md, agents.md, README, prompts/, pastas de src, .gitignore, .env.example e requirements.txt, com os pontos dependentes do cliente marcados como `[DEFINIR]`.

### O que foi ajustado
O cliente não foi escolhido de imediato. A decisão foi adiada até ver os dados.

## 2. Limite da API do IBGE

### Prompt
> Não dá pra pegar do brasil inteiro de uma vez, imagino, ainda mais todos os anos. Faz um teste por porções menores, talvez por região.

### O que a IA entregou
Testes de volume. O limite é de 100.000 valores por chamada, e por região passam todos os anos. A chamada por região do Centro-Oeste devolveu 63 municípios duplicados do Norte, então a IA recomendou a chamada por UF.

### O que foi ajustado
A ideia de testar por porções veio da pessoa e corrigiu o desenho inicial do spec, que previa uma chamada por estado e por ano. O spec passou a usar uma chamada por UF com todos os anos.

## 3. Janela de crescimento

### Prompt
> porque estamos usando uma janela tão curta?

### O que a IA entregou
A IA admitiu que a janela de 4 anos foi uma escolha dela para evitar a quebra de série das estimativas, e que existia uma alternativa: o crescimento Censo 2010 a 2022 do próprio IBGE. Testou e encontrou correlação de 0,80 com a janela recente.

### O que foi ajustado
O projeto passou a guardar as duas janelas em colunas separadas. A regra de "nunca usar anos até 2021" foi suavizada para "nunca atravessar a mudança de base".

## 4. Concorrência

### Prompt
> sabe de alguma fonte que a gente poderia usar pra saber da concorrência?

### O que a IA entregou
O CEMPRE, do próprio IBGE, na mesma API, com unidades locais por município e por CNAE. Testou com farmácias e depois com academias.

### O que foi ajustado
A IA corrigiu dois erros próprios depois de analisar as academias: as tabelas 6450 e 9528 do CEMPRE não se emendam (salto de 31% a 65% em 2022), e o `-` significa zero, não sigilo. Os documentos foram corrigidos.

## 5. Hospedagem e capacidade

### Prompt
> a gente consegue testar as cargas localmente pra ver se a capacidade dá mesmo? que se não der melhor já pensar em alternativa

### O que a IA entregou
Os SQL das camadas, uma carga completa em Postgres local e as medidas: 78 MB de 500 MB e 5 minutos, sem registros órfãos na rastreabilidade.

### O que foi ajustado
A pessoa propôs um frontend próprio com API. A IA apontou que o desafio exige o dashboard em Streamlit, a pessoa tinha esquecido isso, e o plano manteve o Streamlit como entrega principal, com o frontend próprio como extra.

## 6. Registro das execuções do n8n

### Prompt
> cria um outro workflow e uma outra tabela no Supabase, onde a gente vai registrar as consultas e gravar nela que foi com sucesso ou não.

### O que a IA entregou
A tabela `ops.log_execucoes` e o workflow `radar-expansao-ping-registrado`, com teste dos caminhos de sucesso e de erro.

### O que foi ajustado
O teste de erro mostrou que a mensagem era gravada como `[object Object]`. A expressão foi corrigida e testada de novo. A execução de apagar as linhas de teste foi recusada pela pessoa e ficou pendente.
