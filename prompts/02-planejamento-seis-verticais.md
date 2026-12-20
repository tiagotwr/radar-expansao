# 02. Planejamento: mudança de escopo para seis verticais

- Data: 13/12/2026
- Ferramenta: Claude Code (Opus 5.5 e Fable 5.2)

## 1. Retomada do projeto em outra máquina

### Prompt
>   Clone o repositório disponível em [link do GitHub] neste ambiente e analise sua estrutura, documentação e histórico de desenvolvimento.
>   Consulte os arquivos de planejamento e acompanhamento do projeto para identificar o estágio atual, as decisões já tomadas e as pendências existentes.
>   Apresente um resumo do estado do projeto e dos próximos passos previstos.
>   Aguarde a validação do escopo antes de iniciar qualquer implementação.

### O que a IA entregou
O repositório clonado, um resumo do estado a partir do PROGRESSO.md e a sugestão de começar pela ingestão da bronze.

### O que foi ajustado
A pessoa interrompeu a sugestão: o escopo tinha mudado, e nada deveria ser construído antes de atualizar o planejamento.

## 2. Comparação com a descrição do desafio

### Prompt
>   Adicionei à pasta desafio o arquivo desafio.md, contendo a descrição atualizada do desafio.
>   Analise seu conteúdo e compare-o com os requisitos, decisões e especificações registrados no repositório.
>   Identifique divergências, alterações de escopo e possíveis impactos na arquitetura, na modelagem dos dados e nos entregáveis.
>   Atualize toda a documentação do projeto para refletir as novas definições, garantindo a consistência entre os arquivos.
>   Caso existam informações insuficientes ou decisões que dependam de confirmação, sinalize-as antes de prosseguir.

### O que a IA entregou
A IA comparou o arquivo com os documentos do repositório e respondeu que não havia mudança de escopo no texto: o repositório já refletia aquela descrição. Não alterou nada e perguntou o que tinha mudado.

### O que foi ajustado
A mudança não estava no arquivo, e sim em duas decisões da pessoa: o projeto passou a ser individual, e em vez de escolher uma vertical o Radar atende as seis, com a pessoa escolhendo a vertical na tela e recebendo 5 cidades com as justificativas. A base parte das perguntas guia do desafio.

## 3. O banco aguenta o novo escopo?

### Prompt
>   Verifique se o banco de dados do projeto está acessível e operacional.
>   Confirme o funcionamento da conexão, a estrutura existente, o espaço utilizado e a capacidade disponível no plano contratado.
>   Considerando a ampliação do escopo para as seis verticais, estime o volume de dados necessário para as cargas iniciais e incrementais, incluindo o armazenamento das diferentes camadas da arquitetura.
>   Avalie se a infraestrutura atual comporta o novo cenário, indicando eventuais riscos, limitações e alternativas.

### O que a IA entregou
A confirmação, pelo histórico do n8n, de que o ping diário vinha consultando o banco com sucesso, e uma estimativa de 57 MB a 155 MB para seis verticais, contra 500 MB do plano. A conexão direta demorou: o conector do Supabase estava em outra organização, o Windows bloqueava o Python (Controle de Aplicativo) e o `.env` foi preenchido primeiro com a chave da API no lugar da string do Postgres. Depois de resolvido, o banco mostrou 11 MB usados, as tabelas vazias e 27 pings com sucesso.

### O que foi ajustado
A IA parou no bloqueio do Windows em vez de contorná-lo, e a pessoa decidiu desativar a política. A IA apontou que as variáveis coladas no `.env` eram da API pública, que não enxerga os schemas do projeto.

## 4. As verticais novas existem no CEMPRE?

### Prompt
>   Antes de prosseguir com a atualização do projeto, analise os novos arquivos adicionados à pasta desafio, incluindo o conteúdo do Datacast.
>   Identifique orientações, requisitos de negócio e informações complementares relevantes para o planejamento das seis verticais.
>   Verifique a disponibilidade dos dados necessários para cada vertical, especialmente os indicadores de concorrência no CEMPRE e sua correspondência com as classificações da CNAE.
>   Realize consultas exploratórias para validar a granularidade e a representatividade dos dados.
>   Caso alguma vertical não possua uma classificação específica, avalie alternativas de aproximação, documentando suas limitações e os possíveis impactos no ranking.
>   Atualize os documentos do projeto, distinguindo as decisões confirmadas das propostas que ainda precisam de validação.

### O que a IA entregou
A comparação entre a descrição antiga e a nova (iguais no conteúdo, diferentes só na formatação), a leitura da transcrição do podcast e um teste na API do IBGE. O CEMPRE só chega à classe do CNAE: alimentação e idiomas têm classe própria, clínica odontológica vem junto com consultório médico e pet shop não tem classe. A IA propôs usar a classe de veterinárias para pet shop e marcar as duas medidas como aproximadas, com peso menor no ranking.

Em seguida reescreveu o prd.md e atualizou spec.md, agents.md, README.md e PROGRESSO.md para o novo escopo.

### O que foi ajustado
A revisar. Os pesos das quatro verticais novas, os portes mínimos, o teto do PIB per capita no percentil 95 e a regra do sinal de momento são propostas da IA, marcadas com `[PROPOSTA]` no PRD.

## 5. Stack e atualização só pelo n8n

### Prompt
>   Considerando os requisitos do desafio, o novo escopo de seis verticais e as limitações da infraestrutura disponível, recomende a stack tecnológica mais adequada para o projeto.
>   Avalie as tecnologias necessárias para ingestão, armazenamento, transformação, automação e visualização dos dados.
>   Justifique cada escolha com base em critérios como custo, desempenho, simplicidade de implementação, manutenção e escalabilidade.
>   Apresente também como os componentes devem se integrar na arquitetura proposta.

>   Considerando que a carga inicial será realizada em Python, avalie a viabilidade de executar as atualizações incrementais exclusivamente pelo n8n, eliminando a necessidade de um ambiente externo para a execução recorrente de scripts Python.
>   Analise como essa abordagem afetaria a arquitetura, a reutilização das regras de transformação, a consistência dos dados e o tratamento de falhas.
>   Caso seja viável, proponha os ajustes necessários para garantir que as cargas iniciais e incrementais utilizem as mesmas regras de negócio e atualize a especificação técnica.

### O que a IA entregou
Na primeira resposta, a IA recomendou que o n8n agendasse a atualização e disparasse o pipeline em Python pelo GitHub Actions. Depois da segunda pergunta, reconheceu que a atualização só pelo n8n era melhor, com uma condição: a transformação precisava ser SQL dentro do banco, para que o Python e o n8n chamassem a mesma regra.

### O que foi ajustado
A ideia de fazer a atualização só com o n8n foi da pessoa e mudou a arquitetura proposta pela IA. O spec.md passou a prever funções SQL de transformação, e o `pandas` saiu do pipeline.

## 6. Modelo novo e carga inicial da bronze

### Prompt
>   Faça o commit e o push das alterações de planejamento aprovadas. 
>   Em seguida, desenvolva os scripts SQL necessários para implementar o novo modelo de dados, contemplando as seis verticais, seus respectivos critérios, pesos e relacionamentos.
>   Aplique as alterações no Supabase e valide a estrutura criada, verificando a integridade dos relacionamentos, as restrições e a consistência das configurações de cada vertical.

>   Atualize os arquivos spec.md e agents.md para refletir as alterações realizadas na arquitetura e na modelagem do banco.
>   Em seguida, desenvolva o processo de ingestão inicial em Python para carregar os dados brutos na camada Bronze.
>   Implemente mecanismos de identificação dos lotes, prevenção de duplicidades, tratamento de falhas e retomada de cargas interrompidas.
>   Execute a ingestão no Supabase e apresente um resumo dos resultados, incluindo os volumes processados, os erros encontrados e as eventuais pendências.

### O que a IA entregou
O SQL do modelo de seis verticais, com as verticais e os pesos carregados por arquivo e uma trava que falha se os pesos não somarem 100. Depois a carga inicial em `src/ingestao/`, com uma chave única por lote, e a execução no Supabase: 171 lotes na bronze.

### O que foi ajustado
A carga precisou de três execuções. A API do Banco Central devolveu erros 502 e 503 por cerca de 15 minutos, e os lotes que falharam foram buscados nas execuções seguintes, sem repetir os que já estavam gravados. A IA também encontrou datas futuras na série da Selic, que ficaram anotadas para a transformação.

## 7. Transformação em SQL e primeiro ranking

### Prompt
>   Com a carga inicial da camada Bronze concluída, implemente as funções SQL responsáveis pela transformação dos dados nas camadas Silver e Gold, seguindo a arquitetura e as regras de negócio definidas na documentação do projeto.
>   Execute o processo completo de transformação no Supabase e valide a qualidade dos dados, a integridade dos relacionamentos, a rastreabilidade entre as camadas e o desempenho das consultas.
>   Gere o primeiro ranking de municípios para as seis verticais e analise criticamente os resultados. Identifique possíveis distorções nos indicadores, nos critérios de classificação e nos pesos utilizados, apresentando sugestões de melhoria para a metodologia.

### O que a IA entregou
As funções `silver.atualizar()` e `gold.atualizar()`, o script que as chama e a primeira execução no Supabase: as três camadas carregadas em 9 segundos, sem fato órfão na rastreabilidade e com o ranking das seis verticais.

### O que foi ajustado
A primeira execução falhou: a função que achata o JSON do IBGE era fundida pelo Postgres com a consulta do CEMPRE, cada linha carregava o JSON inteiro e o banco ficou sem espaço temporário. A IA reescreveu a função em `plpgsql` e a carga passou.

A IA também apontou um problema no próprio ranking que tinha proposto: cidades de mineração, refino e royalties dominam o topo das seis verticais, porque o PIB per capita não mede a renda do morador. A decisão sobre o indicador de renda ficou em aberto.

A coautoria da IA foi retirada das mensagens de commit a pedido da pessoa.

## 8. Ranking com sete critérios

### Prompt
>   Reavalie a metodologia de classificação dos municípios, considerando fatores adicionais que possam influenciar a atratividade de cada mercado, como a saturação da concorrência, o histórico de crescimento da cidade e a estabilidade econômica.
>   Revise também a representatividade do indicador de renda e avalie a possibilidade de atribuir pesos diferentes a esse indicador conforme as características de cada vertical.
>   Investigue a disponibilidade de dados oficiais para mensurar esses fatores, valide os indicadores por meio de consultas exploratórias e proponha uma nova composição do ranking.
>   Justifique os critérios, os pesos e as regras de cálculo sugeridas, apresentando os possíveis impactos nos resultados antes da implementação.

>   Aprovo a metodologia apresentada, incluindo os sete critérios de avaliação e a distribuição dos pesos por vertical. 
>   Prossiga com a implementação conforme a proposta, sem alterações adicionais nos pesos.
>   Atualize a ingestão dos dados, as funções de transformação, as configurações e a documentação do projeto.
>   Recalcule o ranking das seis verticais e compare os resultados com a versão anterior, destacando as principais mudanças e eventuais inconsistências.

### O que a IA entregou
Antes de propor, a IA procurou no IBGE o que existia para medir cada ponto. Achou o rendimento domiciliar por pessoa do Censo 2022 (agregado 10295) e comparou com o PIB per capita em dez cidades: Parauapebas tem PIB per capita maior que o de Florianópolis e renda quase três vezes menor. Propôs sete critérios em três grupos (mercado, histórico e saturação), com a renda do Censo no lugar do PIB per capita, a oscilação do PIB em 10 anos como estabilidade econômica e o ritmo de abertura de concorrentes entre 2022 e 2024. Depois do aceite, ingeriu a renda (27 lotes), ajustou as funções SQL e os pesos e refez o ranking.

### O que foi ajustado
A direção veio da pessoa: considerar saturação e histórico da cidade, e variar o peso da renda por ramo. A IA tinha proposto antes só a troca do indicador de renda. Os pesos propostos foram aceitos sem mudança.

Dois pontos a IA decidiu na implementação e avisou: o ritmo de abertura é medido em unidades por 100 mil habitantes, e não em porcentagem, porque muitas cidades não tinham nenhuma unidade em 2022. E o teto no percentil 95 saiu, porque só existia para conter o PIB per capita.

O topo deixou de ser dominado por cidades de mineração e royalties. A IA apontou um caso a olhar: em academias, Boa Vista e Manaus aparecem no top 5 com renda baixa.

## 9. Histórico da renda

### Prompt
>   Apresente um levantamento da cobertura temporal dos dados utilizados no projeto. Para cada indicador, informe a fonte, o período disponível, o intervalo efetivamente coletado e os anos considerados no cálculo do ranking.
>   Identifique também eventuais limitações históricas, lacunas de informação e mudanças metodológicas que possam comprometer a comparação entre períodos.

>   Investigue a disponibilidade de dados históricos de rendimento domiciliar por pessoa em nível municipal, anteriores ao período atualmente utilizado no projeto.
>   Verifique se existem informações comparáveis em levantamentos anteriores do IBGE e avalie a possibilidade de analisar a evolução da renda dos municípios ao longo do tempo.
>   Considere as diferenças metodológicas entre as fontes, os efeitos da inflação e as limitações de interpretação dos resultados.

>   Inclua o histórico da renda por pessoa como informação complementar à análise dos municípios, permitindo visualizar sua evolução entre os períodos disponíveis.
>   Apresente também a inflação acumulada no mesmo intervalo, possibilitando a comparação entre o crescimento nominal e o crescimento real da renda.
>   Mantenha essas informações exclusivamente como referência para a tomada de decisão, preservando os sete critérios e os pesos atuais do ranking.

### O que a IA entregou
A IA listou o período de cada dado e o que a nota de fato usa. Sobre a renda, encontrou a mesma medida no Censo 2010 (tabela 3578), testou em oito estados e mostrou que os valores são nominais e que cidades de renda baixa crescem mais em porcentagem. Recomendou usar o dado só como referência. Depois do aceite, carregou a renda de 2010, trocou a fonte do IPCA pela série histórica (tabela 1737, desde 2000) e calculou a inflação entre os dois Censos (106,1%) e a variação real da renda de cada município.

### O que foi ajustado
A ideia de olhar o histórico da renda e de mostrar a inflação ao lado foi da pessoa. A decisão de não criar um oitavo critério foi tomada em conjunto.

## 10. Atualização semanal no n8n

### Prompt
>   Faça o commit e o push das alterações concluídas e prossiga com a implementação do workflow de atualização semanal dos dados no n8n, conforme a arquitetura definida na especificação técnica.
>   O processo deve identificar os dados disponíveis nas fontes externas, buscar os registros pendentes, atualizar a camada Bronze, executar as transformações das camadas Silver e Gold e registrar o resultado de cada execução.
>   Garanta que o fluxo permita recuperar cargas incompletas, evite duplicidades e minimize o processamento desnecessário.
>   Realize uma execução manual de validação antes de ativar o agendamento semanal e documente os cenários testados e as eventuais limitações.

### O que a IA entregou
O workflow `radar-expansao-atualizacao-semanal`, criado pelo conector do n8n: lê as chaves de lote da bronze, consulta os períodos do IBGE, busca só o que falta, grava o JSON bruto, chama `silver.atualizar()` e `gold.atualizar()` e registra o resultado. Rodou uma vez em modo manual, com sucesso, e foi publicado. Antes disso, a IA corrigiu a transformação da silver, que regravava todas as linhas a cada execução e tinha feito o banco crescer de 68 MB para 95 MB.

### O que foi ajustado
A IA mudou dois pontos do desenho que estava no spec. A comparação passou a ser com os lotes da bronze, e não com o último período da silver, para que um lote que falhou seja buscado de novo na semana seguinte. E a consulta ao Banco Central passou a incluir a última data salva, porque na segunda-feira cedo o intervalo ficaria sem cotação e a API devolveria erro.

Limite do teste: o caminho do IBGE não gravou lote, porque não havia período novo no dia.

## 11. Dashboard em Streamlit

### Prompt
>   Faça o commit e o push das alterações concluídas e prossiga com o desenvolvimento do dashboard em Streamlit, seguindo os requisitos funcionais e de apresentação definidos no PRD.
>   A interface deve permitir a seleção da vertical e do recorte geográfico, apresentar os cinco municípios mais recomendados e explicar os principais fatores que sustentam cada recomendação, incluindo os pontos de atenção.
>   Disponibilize também a metodologia de cálculo das notas, a consulta individual por município e a visualização dos indicadores macroeconômicos.
>   Utilize os dados consolidados na camada Gold, preservando a centralização das regras de negócio no banco.
>   Execute a aplicação localmente e valide o funcionamento das abas, dos filtros, dos gráficos e das informações apresentadas.

### O que a IA entregou
O app em `src/app/main.py`, seguindo a seção 5.6 do PRD: escolha do ramo e do recorte, cinco cidades com os três motivos mais fortes e um ponto de atenção, sinal de momento no topo, e abas com o cálculo da nota, a consulta por cidade e a evolução de Selic, inflação e dólar. A IA abriu o app no navegador e conferiu as abas.

### O que foi ajustado
Para a tela ler só a gold, a IA criou a visão `gold.verticais`. As frases dos motivos são montadas na tela com os valores e as notas já gravados, sem recalcular nada. Os textos da tela são da IA e ainda não foram revisados pela pessoa.

## 12. Correções depois da revisão externa

### Prompt
>   Solicitei uma revisão independente do projeto ao Codex, e o parecer está disponível em docs/avaliacao.md.
>   Analise integralmente o relatório e classifique as pendências conforme sua natureza, prioridade e responsabilidade.
>   Identifique os pontos que dependem de decisões minhas e prossiga com a resolução das pendências técnicas sob sua responsabilidade.
>   Sempre que possível, reproduza os problemas identificados antes de implementar as correções.
>   Execute testes para validar cada ajuste, verifique possíveis regressões e atualize a documentação correspondente.
>   Ao final, apresente um resumo das correções realizadas, das evidências de validação e dos itens que permanecerem pendentes.

### O que a IA entregou
A IA leu o parecer em [docs/avaliacao.md](../docs/avaliacao.md), feito por outra ferramenta (registro em [03-revisao-entrega.md](03-revisao-entrega.md)), e corrigiu os pontos técnicos: a gold passou a usar só anos com as 27 UFs completas, a bronze passou a recusar resposta vazia ou fora do formato (no Python e no n8n, pela mesma função SQL), a renda deixou de poder recuar para o Censo anterior, e a consulta por cidade ganhou busca, a lista completa e o PIB total. Cada correção teve um teste de aceite, descrito no spec.

### O que foi ajustado
A revisão cruzada foi ideia da pessoa. A IA concordou com os dois riscos principais e os reproduziu em simulação antes de corrigir. Ficaram abertos, por escolha da IA, a contagem de linhas rejeitadas na silver, a instalação do zero num banco isolado e o teste de leitura da tela com uma pessoa de fora.

## 13. Ajustes depois da revisão de UX

### Prompt
>   Adicionei à pasta docs uma nova avaliação independente, voltada à experiência do usuário e à interface do dashboard.
>   Analise o arquivo revisao-ui-ux.md e compare as recomendações com a versão atual da aplicação.
>   Identifique os pontos já resolvidos e implemente as melhorias pertinentes que ainda estiverem pendentes, considerando aspectos como hierarquia visual, clareza das informações, navegação, legibilidade, disposição dos elementos e facilidade de interpretação dos resultados.
>   Preserve os requisitos funcionais e as regras de negócio do projeto.
>   Valide as alterações diretamente no navegador e sinalize os textos ou decisões de experiência do usuário que ainda dependam da minha revisão.

### O que a IA entregou
A IA leu [docs/revisao-ui-ux.md](../docs/revisao-ui-ux.md), feita por outra ferramenta sobre uma versão anterior da tela. Parte dos pontos já estava resolvida. Aplicou o resto: ramo e recorte acima das abas, comparação dos pesos dos seis ramos, gatilhos da regra e leitura do ramo no cartão de momento, gráficos em cartões lado a lado com datas em português, frase do ritmo de abertura como saldo e nomes de aba mais curtos.

### O que foi ajustado
Os seis textos de leitura do momento por ramo foram escritos pela IA, com conhecimento geral, e ficaram em tabela. Precisam da revisão de quem conduz o projeto.

## 14. Segunda rodada de revisões

### Prompt
>   Solicitei uma segunda rodada de avaliações independentes do projeto, contemplando a revisão técnica realizada pelo Codex e a revisão de UX/UI realizada pelo Antigravity.
>   Analise os dois pareceres e compare os resultados com as correções implementadas na rodada anterior.
>   Identifique as pendências que permaneceram abertas, os problemas corrigidos parcialmente e as novas inconsistências encontradas.
>   Reproduza os cenários de falha apresentados pelos revisores e implemente as correções técnicas e visuais necessárias.
>   Execute testes de regressão, valide a interface no navegador e confira se a documentação e as capturas de tela correspondem à versão atual da aplicação.
>   Apresente um resumo consolidado dos ajustes realizados e das pendências restantes.

### O que a IA entregou
A IA tratou os pontos das duas reavaliações. Na bronze, a validação passou a conferir se cada período pedido veio na resposta. Na gold, o ano das unidades locais só vale com as 27 UFs em todas as classes. Na tela, a aba de cidades passou a seguir o recorte do topo, o ano foi para o título das colunas e os textos ganharam singular e plural.

### O que foi ajustado
A revisão achou um erro da própria IA: o print de recomendação do README tinha sido salvo em branco, porque a IA copiou a captura sem abrir a imagem. A IA refez o print e passou a abrir cada imagem antes de copiar.

Os dois casos de validação que a revisão reproduziu (um devolvia nulo, o outro era aceito) estavam errados na versão da IA e foram corrigidos com teste.

## 15. Terceira rodada de revisões

### Prompt
>   Analise os resultados da terceira rodada de revisão, com atenção especial às inconsistências ainda existentes na validação da camada Bronze e na apresentação dos municípios excluídos do ranking.
>   Na camada Bronze, reproduza o cenário em que uma série completa mascara a ausência de dados em outra série da mesma resposta.
>   Revise a lógica de validação para garantir a verificação individual de cada série, classe e período solicitado.
>   Antes de aplicar a nova regra, avalie seu impacto sobre os dados já armazenados e confirme que os lotes válidos continuarão sendo aceitos.
>   No dashboard, implemente a identificação nominal dos municípios que atendem ao porte mínimo exigido, mas foram excluídos do ranking por insuficiência de dados, conforme previsto no PRD.
>   Execute testes específicos para os problemas reportados, valide os casos anteriores e documente as evidências de que as correções atendem aos requisitos sem introduzir regressões.

### O que a IA entregou
A validação da bronze passou a conferir cada série e cada classe pedida, em vez do conjunto da resposta. A tela passou a listar pelo nome as cidades com porte mínimo que ficam fora por falta de dado, como o PRD previa.

### O que foi ajustado
A IA tinha corrigido a validação duas vezes e nas duas deixou um caso passar, que a revisão reproduziu. Desta vez, antes de apertar a regra, conferiu nas 72.408 séries já gravadas que a regra mais rígida não recusaria nenhum lote existente.
