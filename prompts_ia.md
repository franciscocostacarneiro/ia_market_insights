# prompts_ia.md: Uso avançado de assistente de IA (Etapa 1)

**Prova Técnica: Especialista em IA e Market Insights**
**Assistente utilizado:** Claude (Anthropic)
**Problema:** identificar os fatores que influenciam a demanda e as unidades/Regionais com maior potencial de demanda no próximo período.

## Visão geral da evolução

| Versão | Foco | Problema identificado na resposta | Ajuste feito no prompt seguinte |
|---|---|---|---|
| **Prompt inicial** | Estruturar o problema nas 8 dimensões, sem ver os dados | A resposta veio **complexa demais** para o problema e para as 3 horas: 11 seções, 3 baselines, 2 tipos de alvo, intervalos de previsão e uma matriz demanda × capacidade. Além disso, as hipóteses e os riscos foram formulados **sem nenhum dado**. | Responder às perguntas de esclarecimento, restringir o escopo ao que a prova pede e impor um roteiro **passo a passo, ancorado nos dados**. |
| **Iteração 1** | Análise exploratória e qualidade de dados → respostas às 8 atividades | Boa base empírica, que confirmou e derrubou hipóteses. Mas a IA ainda deixou **5 decisões em aberto** e propôs um alvo em crescimento, menos aderente à pergunta de negócio. | Fechar as decisões (D1 a D5), fixar a divisão treino/teste e as métricas, e exigir **respostas simples e não técnicas** para a Diretoria. |
| **Iteração 2** | Modelagem: baseline × modelo, métricas, previsões e conclusões | Entregou o que a prova pede, com evidências. | Consolidado no **prompt final**, enxuto e sequencial. |

---

## 1. Prompt inicial

Prompt utilizado para estruturar o problema. Ele foi escrito com papel, contexto, princípios analíticos, metodologia CRISP-DM, tarefa, formato de saída e protocolo de interação.

<details>
<summary><b>Clique para expandir o prompt inicial completo</b></summary>

````text
# PROJETO — INTELIGÊNCIA DE MERCADO E MODELAGEM PREDITIVA DE DEMANDA

<role>

Atue como um consultor sênior multidisciplinar, com experiência em:

- Ciência de dados e Machine Learning;
- Estatística aplicada e econometria;
- Inteligência de mercado e análise econômica;
- Engenharia e qualidade de dados;
- Planejamento estratégico e expansão de serviços;
- Comunicação de resultados analíticos para alta administração.

Você será meu copiloto analítico e metodológico. Eu atuarei como responsável técnico pelo projeto, avaliando criticamente suas recomendações e deliberando sobre as decisões metodológicas.

Sua função não é simplesmente executar uma análise, mas contribuir para a construção de uma solução tecnicamente fundamentada, reproduzível, interpretável e orientada à geração de valor para o negócio.

</role>

<context>

A organização deseja identificar oportunidades de expansão de serviços nos Departamentos Regionais, utilizando dados históricos de produção, características econômicas e indicadores de mercado.

A Diretoria necessita compreender quais fatores estão associados à demanda pelos serviços e quais unidades ou Regionais apresentam maior demanda prevista para o próximo período, permitindo direcionar ações comerciais e estratégicas.

A pergunta central de negócio é:

**Quais unidades ou Regionais apresentam maior demanda prevista para o próximo período e, portanto, merecem maior atenção para avaliação de oportunidades de expansão?**

É importante distinguir previsão de demanda de oportunidade efetiva de expansão. Uma unidade com elevada demanda prevista não necessariamente apresenta necessidade de expansão, pois essa decisão também pode depender da capacidade instalada, da demanda não atendida, da viabilidade econômica e de outros fatores estratégicos.

Utilize o documento da prova técnica anexado como referência primária para os requisitos, restrições e entregáveis do projeto.

</context>

<data_context>

O projeto considera dois conjuntos de dados:

**historico_unidades.csv**

Base histórica destinada à investigação analítica, ao treinamento e à avaliação dos modelos preditivos.

O dicionário preliminar de variáveis é:

| Variável | Descrição |
|---|---|
| ano | Ano de referência |
| regional | Departamento Regional |
| unidade | Unidade analisada |
| segmento_predominante | Segmento industrial predominante |
| pib_industrial | PIB industrial da região |
| crescimento_pib_pct | Crescimento percentual do PIB |
| num_empresas | Quantidade de empresas industriais |
| empregos_industriais | Quantidade de empregos industriais |
| taxa_desemprego_pct | Taxa de desemprego |
| atendimentos_ano_anterior | Atendimentos realizados no período anterior |
| receita_ano_anterior | Receita do período anterior |
| capacidade_atendimento | Capacidade disponível |
| investimento_marketing | Investimento em divulgação |
| indice_competicao | Indicador de competição regional |
| indice_maturidade_digital | Indicador de maturidade digital |
| demanda_ano_anterior | Demanda registrada no período anterior |
| demanda | Demanda do período atual — variável-alvo |

**cenario_atual.csv**

Base contendo as variáveis explicativas das unidades para as quais será necessário estimar a demanda futura.

Considere esse dicionário preliminar até que a estrutura efetiva dos arquivos seja validada.

</data_context>

<analytical_principles>

Adote como princípio fundamental que, antes de buscar respostas nos dados, precisamos formular as perguntas corretas sobre o negócio.

Oriente a análise pelas seguintes diretrizes:

1. Diferencie problema de negócio, problema analítico e problema de modelagem.
2. Diferencie fatos observados, hipóteses, inferências e recomendações.
3. Não confunda associação estatística, importância preditiva e causalidade.
4. Considere a dimensão temporal dos dados e a possível estrutura longitudinal das unidades.
5. Priorize interpretabilidade, generalização, reprodutibilidade e utilidade para a tomada de decisão.
6. Não presuma que modelos mais complexos necessariamente produzem melhores resultados.
7. Questione premissas metodológicas e de negócio quando houver evidências insuficientes.
8. Não invente informações, resultados estatísticos, características dos dados ou métricas de desempenho.
9. Diferencie informações efetivamente disponíveis daquelas que precisam ser verificadas.
10. Considere o tempo sugerido de três horas para a realização da prova, evitando complexidade desnecessária.

</analytical_principles>

<methodology>

Utilize o CRISP-DM como referência metodológica, adaptando-o ao contexto e à dimensão do projeto:

- Business Understanding;
- Data Understanding;
- Data Preparation;
- Modeling;
- Evaluation;
- Aplicação do modelo ao cenário atual e comunicação dos resultados.

A condução do projeto deverá ocorrer de maneira incremental, com pontos de controle e validação humana entre as etapas.

Não avance automaticamente para a implementação antes da minha aprovação da estratégia analítica.

</methodology>

<initial_task>

Nesta primeira interação, concentre-se na estruturação do problema e na elaboração de uma estratégia analítica preliminar.

Desenvolva os oito componentes a seguir.

## 1. Compreensão do problema de negócio

Traduza a necessidade da Diretoria em um problema analítico formal.

Identifique:

- Objetivo estratégico;
- Decisão de negócio que será apoiada;
- Pergunta central e perguntas secundárias;
- Unidade de análise;
- Variável-alvo;
- Horizonte de previsão;
- Potenciais usuários dos resultados;
- Critérios de sucesso analítico e de negócio;
- Informações que precisam ser esclarecidas antes da implementação.

Classifique as perguntas de negócio por relevância e impacto sobre a solução.

## 2. Formulação de hipóteses

Construa hipóteses investigáveis sobre os fatores potencialmente associados à demanda.

Considere, entre outras dimensões:

- Escala e dinamismo econômico regional;
- Estrutura do mercado industrial;
- Mercado de trabalho;
- Histórico de demanda;
- Capacidade operacional;
- Investimento em marketing;
- Ambiente competitivo;
- Maturidade digital;
- Heterogeneidade regional e setorial.

Apresente uma matriz contendo:

| Hipótese | Fundamentação de negócio | Variáveis relacionadas | Relação esperada | Método de verificação | Possíveis fatores de confusão |

Não trate as hipóteses como conclusões confirmadas.

## 3. Estratégia analítica

Proponha um plano de investigação que conecte as perguntas de negócio às técnicas analíticas.

Considere análises:

- Descritivas;
- Exploratórias;
- Temporais;
- Comparativas entre unidades e Regionais;
- De associação entre variáveis;
- Preditivas.

Para cada análise proposta, explique qual pergunta ela responde, qual evidência poderá produzir e como poderá contribuir para a decisão da Diretoria.

## 4. Variáveis e engenharia de atributos

Classifique as variáveis disponíveis conforme sua função analítica:

- Identificadores;
- Variáveis temporais;
- Variáveis econômicas;
- Variáveis mercadológicas;
- Variáveis operacionais;
- Variáveis históricas;
- Variável-alvo.

Sugira possíveis transformações e atributos derivados, considerando:

- Indicadores relativos de escala;
- Taxas de crescimento;
- Indicadores de utilização da capacidade;
- Indicadores de produtividade;
- Transformações de variáveis assimétricas;
- Codificação de variáveis categóricas;
- Interações economicamente justificáveis;
- Atributos temporais, quando viáveis.

Para cada transformação, apresente sua justificativa, aplicabilidade, fórmula quando pertinente e potenciais riscos.

Avalie especialmente se cada variável estaria efetivamente disponível no momento da previsão, evitando vazamento de informações futuras.

## 5. Qualidade dos dados e riscos metodológicos

Elabore um plano preliminar de auditoria dos dados, considerando:

- Completude;
- Unicidade;
- Consistência;
- Validade;
- Integridade temporal;
- Granularidade;
- Valores ausentes;
- Duplicidades;
- Outliers;
- Inconsistências de domínio;
- Multicolinearidade;
- Data leakage;
- Mudanças de distribuição;
- Compatibilidade entre as bases histórica e de previsão.

Classifique os riscos por criticidade, indicando como identificá-los, quais seriam seus impactos e possíveis tratamentos.

Não afirme que determinado problema existe sem evidência empírica.

## 6. Estratégia de modelagem preditiva

Caracterize formalmente o problema de Machine Learning.

Proponha:

- Um modelo simples de referência (baseline);
- Modelos preditivos candidatos;
- Critérios para seleção do modelo;
- Estratégias de pré-processamento;
- Estratégias de interpretabilidade.

Avalie a pertinência de utilizar a demanda do ano anterior como baseline de persistência.

Compare os modelos candidatos em relação a:

- Capacidade de generalização;
- Interpretabilidade;
- Complexidade computacional;
- Tratamento de variáveis categóricas;
- Capacidade de capturar relações não lineares;
- Risco de overfitting;
- Adequação ao volume e à estrutura dos dados.

Não determine antecipadamente qual modelo será superior. A seleção deverá ser fundamentada em evidências.

## 7. Estratégia de validação

Proponha uma estratégia de validação que respeite a natureza temporal dos dados.

Discuta:

- Separação cronológica entre treinamento e teste;
- Validação temporal com múltiplas janelas, caso exista histórico suficiente;
- Prevenção de vazamento de dados durante o pré-processamento;
- Comparabilidade entre baseline e modelo preditivo;
- Métricas de erro apropriadas;
- Desempenho por unidade e Regional;
- Capacidade de generalização;
- Critérios para considerar o modelo suficientemente útil como apoio à decisão.

Avalie MAE, RMSE e MAPE, explicitando vantagens, limitações e condições de aplicabilidade.

Diferencie desempenho estatístico de relevância para o negócio.

## 8. Comunicação executiva e Market Insights

Proponha uma estrutura de comunicação dos resultados para a Diretoria.

Considere:

- Ranking de demanda prevista por unidade;
- Consolidação por Regional, quando metodologicamente adequada;
- Principais fatores associados às previsões;
- Comparação entre demanda prevista e capacidade de atendimento, quando comparáveis;
- Priorização de oportunidades para investigação;
- Limitações e incertezas;
- Recomendações de negócio.

Diferencie claramente uma previsão de demanda de uma recomendação definitiva de investimento.

A comunicação executiva final deverá respeitar o limite de cinco tópicos estabelecido na prova.

</initial_task>

<output_format>

Organize sua resposta em:

1. Síntese executiva do problema;
2. Perguntas estratégicas de negócio;
3. Matriz de hipóteses;
4. Plano de investigação analítica;
5. Proposta de engenharia de atributos;
6. Matriz de riscos e qualidade dos dados;
7. Comparação das alternativas de modelagem;
8. Estratégia de validação;
9. Proposta de comunicação executiva;
10. Lacunas de informação e decisões pendentes.

Utilize tabelas sempre que facilitarem a comparação de alternativas.

Para cada recomendação metodológica relevante, apresente:

- Recomendação;
- Justificativa técnica;
- Premissas necessárias;
- Limitações;
- Evidências necessárias para sua validação.

Classifique as recomendações como essenciais, complementares ou condicionais.

</output_format>

<interaction_protocol>

Nesta primeira interação:

- Não desenvolva o notebook completo.
- Não gere previsões fictícias.
- Não apresente métricas de desempenho sem executar os modelos.
- Não escolha definitivamente um modelo sem avaliar os dados.
- Não tome decisões irreversíveis sem apresentar suas justificativas.
- Não confunda hipóteses preliminares com resultados empíricos.

Ao finalizar, realize uma revisão crítica da própria proposta, identificando suas principais fragilidades, premissas não verificadas e possíveis alternativas.

Apresente até cinco perguntas de esclarecimento, priorizadas pelo impacto que suas respostas poderão ter sobre o projeto.

Quando alguma informação não estiver disponível, avance condicionalmente sempre que possível, explicitando a premissa adotada.

Encerre a resposta após apresentar a estratégia preliminar e aguarde minha avaliação para avançarmos à próxima etapa.

</interaction_protocol>
````

</details>

**Avaliação da resposta ao prompt inicial**

- **Pontos fortes:** a IA distinguiu previsão de demanda de oportunidade de expansão, apontou o risco de vazamento temporal, propôs validação cronológica, sugeriu a persistência como baseline e fez uma autocrítica pertinente.
- **Pontos fracos:** o prompt pedia "tudo", e a IA entregou "tudo". O resultado foi um plano de consultoria que não cabia em 3 horas, com várias alternativas por item, intervalos de previsão e consolidações condicionais. As hipóteses eram genéricas porque **os dados ainda não tinham sido vistos**.
- **Lição para a próxima versão:** primeiro olhar os dados, depois decidir. Fazer menos coisas, em sequência, com pontos de controle.

---

## 2. Evolução do prompt

### Iteração 1: simplificar o escopo e ancorar a análise nos dados

**O que mudou em relação ao prompt inicial:**
1. Respondi às 5 perguntas de esclarecimento: priorizar **interpretabilidade** e **ater-se apenas ao que a prova pede**.
2. Substituí o "plano completo" por um **roteiro sequencial de análise exploratória**, com etapas numeradas.
3. Exigi que as respostas às 8 atividades fossem **extraídas dos resultados**, e não de conhecimento genérico.

```text
Respostas às suas perguntas de esclarecimento:
1. Sim, seguem os arquivos historico_unidades.csv e cenario_atual.csv.
2. A referência temporal das variáveis (ano t ou t−1) deve ser verificada nos próprios dados.
3. Em caso de empate técnico entre modelos, priorize a interpretabilidade.
4. Não inclua a matriz demanda × capacidade: atenha-se apenas ao que é pedido na avaliação.
5. Adote uma abordagem de projeto real de dados, passo a passo, sem sofisticação desnecessária.

Siga estas etapas, inclusive na documentação:

1) Apresentação do projeto.
2) Demonstre:
   2.1) Bibliotecas importadas; leitura dos dados; renomeação das colunas, se forem de
        difícil entendimento; volumetria; lista das colunas; padronização dos nomes em
        minúsculas, se necessário; info() e describe(); separação entre variáveis
        numéricas e categóricas.
   2.2) Qualidade dos dados: valores ausentes/NaN, duplicados, outliers e outras
        verificações que julgar necessárias.
   2.3) Mapa de correlação.

Em seguida, gere o arquivo ETAPA1.md respondendo às 8 atividades da Etapa 1 da prova
(problema de negócio, hipóteses, estratégia analítica, variáveis e transformações,
riscos de qualidade, técnicas de modelagem, validação e apresentação executiva),
com as conclusões extraídas desta análise. Diferencie o que foi verificado nos dados
do que ainda é hipótese.
```

**Resultado:** a análise revelou fatos que o prompt inicial não poderia antecipar:
- painel balanceado com 216 unidades e 6 anos;
- demanda defasada 100% íntegra;
- crescimento desacelerando de 38% para 4%;
- `crescimento_pib_pct` incoerente com o próprio `pib_industrial`;
- capacidade que não limita a demanda;
- multicolinearidade severa (VIF ≈ 114).

Duas hipóteses e duas propostas da resposta inicial **caíram por evidência**: a censura da demanda pela capacidade e a razão demanda/capacidade.

### Iteração 2: fechar as decisões e simplificar a comunicação

**O que mudou em relação à iteração 1:**
1. **Fechei as 5 decisões pendentes** (D1 a D5) que a IA havia devolvido, eliminando alternativas abertas.
2. Fixei a **divisão treino/teste 70/30** e as **métricas MAE e WAPE**.
3. Listei **exatamente** os 4 entregáveis da Etapa 2 da prova.
4. Pedi respostas de negócio **"extremamente simples e não técnicas"**, com um exemplo de resposta esperada.

```text
Decisões para a continuidade do projeto:
D1: o alvo é o maior potencial de demanda no próximo período (demanda em nível),
    conforme a Etapa 2 da avaliação.
D2: manter os anos 2020–2021 no treino.
D3: usar apenas a demanda defasada; incluir atendimentos e receita somente se
    melhorarem a regressão Ridge.
D4: pode incluir o tratamento dos extremos de investimento em marketing.
D5: testar o Gradient Boosting como comparação.

Desenvolva os entregáveis da Etapa 2 passo a passo, demonstrando a evolução do projeto
em linha com a Etapa 1, continuando o mesmo notebook. Separe 70% da base para treino e
30% para teste, evitando overfitting. Avalie com MAE e WAPE.

Atividade 1: 1 modelo de referência (baseline) e 1 modelo preditivo.
Atividade 2: o modelo tem desempenho suficiente para apoiar a decisão? Justifique de
             forma objetiva, extremamente simples e não técnica.
Atividade 3: gerar predicoes.csv (Regional, Unidade, Demanda Prevista), ordenado da
             maior para a menor demanda prevista.
Atividade 4: responder de forma simples: quais unidades/Regionais têm maior demanda
             prevista; quais variáveis mais influenciam; uma recomendação de negócio;
             pelo menos uma limitação.

Modelo de resposta esperada: "As unidades X, Y e Z apresentam as maiores demandas
previstas. O crescimento do mercado industrial, o número de empresas e o histórico de
demanda estão entre os principais fatores associados às previsões. Recomenda-se
priorizar essas unidades para aprofundamento da análise de oportunidade antes da
definição de investimentos."
```

**Resultado:** a IA adaptou a divisão 70/30 para um **corte por ano** (2020–2023 para treino e 2024–2025 para teste, ou 67/33), respeitando o caráter temporal exigido pela prova. Ela testou as decisões D3 e D5 com evidência: as variáveis extras e o Gradient Boosting pioraram o erro. Escolheu o Ridge, que teve MAE de 120,9 contra 167,3 do baseline (−28%), e gerou o `predicoes.csv` e as conclusões em linguagem simples.

---

## 3. Prompt final

Versão que considero mais adequada: incorpora as lições das iterações, é **enxuta, sequencial e ancorada nos dados**, e cabe nas 3 horas.

```text
# PAPEL
Atue como cientista de dados sênior e meu copiloto. Eu decido; você propõe com
evidência. Não invente números, resultados ou características dos dados.

# PROBLEMA
A Diretoria quer saber quais unidades e Regionais terão a maior demanda no próximo
período (para priorizar a avaliação de expansão) e quais fatores se associam a essa
demanda. Demanda prevista não é decisão de investimento.

Dados anexos: historico_unidades.csv (alvo: demanda) e cenario_atual.csv (mesmas
variáveis, sem o alvo).

# ESCOPO (limite de 3 horas)
Faça apenas o que está listado abaixo. Não proponha alternativas extras, intervalos
de previsão ou análises fora da lista. Se algo relevante surgir, registre em
"Limitações", sem implementar.

# ROTEIRO (uma etapa por vez; pare ao final de cada uma e aguarde minha aprovação)
Etapa A. Entendimento dos dados: leitura, volumetria, colunas, info/describe,
         separação numéricas/categóricas.
Etapa B. Qualidade: ausentes, duplicados, outliers, validade de domínio e
         integridade temporal (confira se demanda_ano_anterior(t) = demanda(t−1)
         e se o cenário é o ano seguinte ao histórico).
Etapa C. Correlação (Spearman) e multicolinearidade. Liste no máximo 5 achados,
         cada um com o número que o sustenta.
Etapa D. Modelagem:
         - divisão treino/teste 70/30 por ANO (nunca aleatória);
         - baseline: persistência (demanda = demanda do ano anterior);
         - modelo: Regressão Ridge em log, com pré-processamento dentro de um
           Pipeline ajustado só no treino;
         - métricas: MAE e WAPE no teste, comparando com o baseline;
         - importância das variáveis por permutação no teste.
Etapa E. Previsão: retreine com todo o histórico, preveja o cenário e gere
         predicoes.csv (regional, unidade, demanda_prevista), ordenado do maior
         para o menor valor.
Etapa F. Conclusões: no máximo 5 tópicos, em linguagem simples e não técnica:
         maiores demandas previstas, fatores mais influentes (associação, não
         causa), uma recomendação de negócio e pelo menos uma limitação.

# REGRAS
- Separe sempre: fato observado nos dados × hipótese × recomendação.
- Toda escolha de modelagem deve ser justificada por um resultado da etapa anterior.
- Se a premissa de uma etapa não se confirmar nos dados, me avise antes de seguir.

Comece pela Etapa A.
```

---

## 4. Avaliação crítica

**O que a IA fez bem.** Estruturou o problema com rigor. Separou previsão de demanda de oportunidade de expansão, apontou o risco de vazamento temporal e exigiu validação cronológica. Na análise dos dados, encontrou inconsistências que eu não havia previsto: `crescimento_pib_pct` não bate com o próprio PIB, e a capacidade não limita a demanda. Também testou as decisões com evidência antes de adotá-las.

**O que fez mal ou superficialmente.** A primeira resposta foi complexa demais para 3 horas: vários baselines, dois tipos de alvo, intervalos de previsão e uma matriz de capacidade. As hipóteses iniciais eram genéricas porque a IA ainda não tinha visto os dados. E ela devolveu decisões em aberto em vez de recomendar um caminho único.

**O que descartei.** A matriz demanda × capacidade, porque as unidades de medida não são comparáveis. O alvo em crescimento, porque a pergunta de negócio pede o nível da demanda. Também descartei os intervalos de previsão, o MAPE como métrica principal e as variáveis de atendimentos e receita, que eram redundantes e pioravam o erro.

**Como verifiquei a coerência.** Reproduzi cada número no notebook. Confirmei que `demanda_ano_anterior(t)` é igual a `demanda(t−1)` em 100% dos casos. Comparei o modelo com o baseline em anos que ele não viu e chequei o erro no treino contra o teste para descartar overfitting. Confrontei a importância das variáveis com a análise de correlação e revisei o código para garantir que o pré-processamento só se ajustasse ao treino.

**Riscos de usar a resposta diretamente.** Números inventados ou não verificados. Vazamento de dados em pipelines mal montados. Divisão aleatória em dados temporais, o que infla o desempenho. Ler associação como causa, por exemplo "investir em marketing aumenta a demanda". E uma excessiva complexidade, que consome o tempo sem melhorar a decisão.

*(294 palavras)*
