# ETAPA 1: Estruturação analítica do problema com apoio de IA

**Prova Técnica: Especialista em IA e Market Insights**
**Projeto:** Inteligência de Mercado e Modelagem Preditiva de Demanda

> Este documento responde às 8 atividades da Etapa 1. Diferente de uma resposta genérica de LLM, cada item foi **confrontado com os dados reais** na análise exploratória do notebook `analise_preditiva.ipynb` (seções 1 a 2.3). As afirmações marcadas com **[evidência]** foram verificadas nos dados. As marcadas com **[hipótese]** ainda dependem da modelagem.

---

## Resumo dos achados que orientam a estratégia

| # | Achado [evidência] | Consequência |
|---|---|---|
| 1 | Painel **balanceado**: 27 Regionais × 8 unidades (uma por segmento) = 216 unidades, de 2020 a 2025 (1.296 registros). Cenário = mesmas 216 unidades em **2026**. | Horizonte de previsão de 1 ano. Validação temporal com múltiplas janelas é viável. Não há unidades novas. |
| 2 | `demanda_ano_anterior` coincide **100%** com a demanda do ano anterior, e o cenário traz a demanda real de 2025. | A defasagem é legítima. O baseline de persistência é válido. |
| 3 | A demanda cresce todo ano, mas **desacelera**: crescimento médio de 38% (2020) → 30% → 16% → 8% → 6% → **4% (2025)**. | Há mudança de regime. Os anos 2020–2021 são atípicos e podem distorcer a previsão de 2026. |
| 4 | A persistência ("demanda de 2026 = demanda de 2025") tem MAE de **158** e WAPE de **6,1%** em 2025, com **viés positivo em todos os anos**, ou seja, sempre subestima. | É um baseline forte. O modelo precisa superá-lo além de apenas corrigir a tendência média. |
| 5 | No nível, a demanda é explicada sobretudo pela **própria história** (ρ ≈ 0,95) e pela **escala do mercado** (ρ ≈ 0,82–0,85). No **crescimento**, a escala do mercado tem correlação ≈ 0. | O porte já está "embutido" na defasagem. O que diferencia unidades é o crescimento. |
| 6 | O crescimento é **maior em unidades menores** (ρ ≈ −0,4 com o porte anterior). Nos anos recentes, ele se associa positivamente a marketing e a `crescimento_pib_pct` (ρ ≈ +0,2) e negativamente a desemprego e maturidade digital. | Há sinais fracos, mas existentes, para um modelo de crescimento. |
| 7 | `crescimento_pib_pct` **não é coerente** com a variação do `pib_industrial` (correlação ≈ 0). | Não interpretar economicamente essa variável sem esclarecer sua fonte. |
| 8 | A demanda **supera a capacidade em 62%** dos registros, e os atendimentos superam a capacidade em 58%. | A capacidade **não limita** a demanda e não parece estar na mesma unidade de medida. Não há evidência de censura. |
| 9 | Há **60 valores ausentes** em 4 variáveis (59 linhas, 4,6%), dispersos. Sem duplicatas. Sem violações de domínio, exceto 1 caso de marketing maior que a receita do ano anterior. | Imputação dentro do pipeline. Investigar os extremos de marketing. |
| 10 | Há **multicolinearidade severa**: VIF ≈ 114 (demanda defasada), ≈ 104 (atendimentos), ≈ 24 (empregos), ≈ 12 (PIB). | Usar regularização e interpretar as variáveis em blocos. |
| 11 | Competição, maturidade digital e crescimento do PIB variam **quase só entre Regionais** (87–93% da variância). | Os efeitos dessas variáveis se confundem com o efeito Regional. |

---

## 1. Compreensão do problema de negócio

| Elemento | Definição |
|---|---|
| **Objetivo estratégico** | Direcionar ações comerciais e a avaliação de expansão para onde a demanda futura tende a ser maior. |
| **Decisão apoiada** | Quais unidades e Regionais entram na **fila de avaliação aprofundada**. Não se trata de onde investir. |
| **Pergunta central** | Quais unidades e Regionais terão a maior demanda em **2026**? |
| **Perguntas secundárias** | (a) Quais fatores se associam à demanda? (b) Onde a demanda cresce mais, e não apenas onde ela é grande? (c) A previsão é confiável o bastante para ordenar as unidades? |
| **Unidade de análise** | Unidade × ano (216 unidades). A Regional é uma agregação. |
| **Variável-alvo** | `demanda` (inteira, positiva, mínimo de 381; sem zeros). |
| **Horizonte** | 1 passo: 2026, com base no histórico de 2020 a 2025. |
| **Usuários** | Diretoria, áreas comerciais e de planejamento, Departamentos Regionais. |
| **Sucesso analítico** | Superar a persistência fora da amostra, em validação cronológica, com ranking estável. |
| **Sucesso de negócio** | Uma lista priorizada, defensável e com as limitações explícitas. |

**Distinção crítica:** uma demanda prevista alta é um **sinal para investigar**. Ela não é uma recomendação de investimento, que depende também de capacidade, viabilidade e estratégia, informações que a base não traz de forma comparável (achado 8).

**Relevância das perguntas:** (1) a pergunta central gera o entregável `predicoes.csv`; (2) a confiabilidade do ranking define o uso; (3) os fatores associados são exigidos na interpretação; (4) o crescimento versus o nível qualifica a recomendação.

---

## 2. Hipóteses relevantes

| Hipótese | Fundamentação | Variáveis | Relação esperada | Evidência preliminar (EDA) | Confusores |
|---|---|---|---|---|---|
| H1. A demanda é persistente | A base de clientes muda devagar | `demanda_ano_anterior`, `atendimentos_ano_anterior`, `receita_ano_anterior` | Forte, positiva | **Suportada** (ρ ≈ 0,94–0,95) [evidência] | Porte da unidade |
| H2. Mercados maiores geram mais demanda | Mais empresas e empregos significam mais clientes | `pib_industrial`, `num_empresas`, `empregos_industriais` | Positiva no nível | **Suportada no nível, nula no crescimento** [evidência] | Colinearidade com a defasagem |
| H3. Unidades menores crescem proporcionalmente mais | Convergência ou espaço para crescer | Porte anterior × crescimento | Negativa | **Sinal presente** (ρ ≈ −0,4) [evidência]; pode ser parcialmente regressão à média | Ruído na defasagem |
| H4. Dinamismo econômico acelera a demanda | A indústria em expansão contrata serviços | `crescimento_pib_pct` | Positiva no crescimento | **Fraca e ambígua**: ρ ≈ +0,2 em 2022–25, mas a variável é incoerente com o PIB (achado 7) [hipótese] | Efeito Regional |
| H5. O desemprego reduz a demanda | Menos atividade | `taxa_desemprego_pct` | Negativa | **Fraca** (ρ ≈ −0,1) [hipótese] | Ciclo regional |
| H6. Marketing aumenta a demanda | A divulgação gera procura | `investimento_marketing` | Positiva | **Fraca** (ρ ≈ +0,2 com o crescimento) [hipótese] | **Endogeneidade:** o orçamento pode ir para unidades promissoras |
| H7. A competição reduz a demanda | Concorrentes dividem o mercado | `indice_competicao` | Negativa | **Não suportada** (ρ ≈ 0) [evidência] | Efeito Regional (92% da variância) |
| H8. A maturidade digital amplia a demanda | Canais digitais | `indice_maturidade_digital` | Positiva | **Sinal contrário** ao esperado (ρ ≈ −0,2 com o crescimento) [hipótese] | Efeito Regional (93%); tendência temporal |
| H9. A capacidade limita a demanda | Não se registra o que não se atende | `capacidade_atendimento` | Teto | **Não suportada:** a demanda supera a capacidade em 62% dos casos [evidência] | Unidades de medida distintas |
| H10. Há heterogeneidade regional | Estruturas produtivas distintas | `regional`, `segmento_predominante` | Níveis e tendências diferentes | **Suportada para Regional** (crescimento recente de ~1% em PE a ~9% em MA); menor entre segmentos (4,6%–6,5%) [evidência] | Poucas unidades por célula |

> As evidências acima são **correlações bivariadas**. Só a modelagem multivariada, com validação temporal, dirá se esses sinais têm valor **preditivo**. Nenhuma delas autoriza conclusão **causal**.

---

## 3. Estratégia analítica

| Análise | Pergunta que responde | Evidência produzida | Contribuição à decisão | Status |
|---|---|---|---|---|
| Auditoria estrutural e de qualidade | A base sustenta um painel confiável? | Volumetria, ausentes, duplicatas, integridade da defasagem | Valida a base e o baseline | **Concluída** |
| Temporal | Há tendência ou regime? | Crescimento por ano | Define a janela de treino e o tratamento de 2020–21 | **Concluída** |
| Comparativa Regional e segmento | Onde está a heterogeneidade? | Crescimento médio por grupo | Justifica as variáveis categóricas | **Concluída** |
| Associação | Quais fatores se associam ao nível e ao crescimento? | Spearman, VIF | Seleciona as variáveis e antecipa a interpretação | **Concluída** |
| Compatibilidade histórico × cenário | O cenário está no domínio do treino? | Faixas e categorias | Escolha de modelo (risco de extrapolação) | **Concluída** |
| Baseline de persistência | Qual o erro de "repetir o ano anterior"? | MAE e WAPE por ano | Régua mínima de desempenho | Diagnóstico feito; formalizar na Etapa 2 |
| Modelo preditivo + backtest | Dá para prever melhor que a persistência? | MAE, WAPE, Spearman por janela | Base da previsão e da confiança | Etapa 2 |
| Interpretação | Quais variáveis mais pesam na previsão? | Coeficientes padronizados e permutation importance | Responde aos "fatores" pedidos | Etapa 2 |
| Previsão do cenário 2026 | Quem terá mais demanda? | `predicoes.csv` ordenado | Entregável principal | Etapa 2 |

---

## 4. Variáveis e transformações

### 4.1 Classificação e disponibilidade no momento da previsão

| Variável | Função | Disponível ao prever 2026? | Tratamento proposto |
|---|---|---|---|
| `ano` | Temporal | Sim | Usada para ordenar e validar. **Não** entra como feature, porque o ano de 2026 não foi observado no treino. |
| `unidade` | Identificador | Sim | **Não** entra como feature, para evitar memorização; a defasagem já carrega a identidade. |
| `regional`, `segmento_predominante` | Categóricas | Sim | One-hot encoding. |
| `pib_industrial`, `num_empresas`, `empregos_industriais` | Econômicas (escala) | Sim, fornecidas no cenário | Log. Como bloco, são altamente colineares. |
| `crescimento_pib_pct`, `taxa_desemprego_pct` | Econômicas (dinâmica) | Sim, fornecidas no cenário | Usar como estão. `crescimento_pib_pct` com ressalva (achado 7). |
| `investimento_marketing` | Mercadológica | Sim | Log, com tratamento dos extremos. |
| `indice_competicao`, `indice_maturidade_digital` | Mercadológicas | Sim | Usar como estão. Efeito confundido com Regional. |
| `capacidade_atendimento` | Operacional | Sim | Log. **Não** derivar a utilização da capacidade (achado 8). |
| `demanda_ano_anterior`, `atendimentos_ano_anterior`, `receita_ano_anterior` | Históricas defasadas | Sim, íntegras | Log. Avaliar se usar só a demanda defasada, já que VIF > 100 com os atendimentos. |
| `demanda` | Alvo | — | Ver 4.2. |

**Vazamento:** as variáveis econômicas e de mercado são do **próprio ano** previsto e vêm fornecidas no cenário. A previsão é, portanto, **condicional ao cenário fornecido**: se ele for uma projeção, o erro dela se soma ao erro do modelo. Isso deve constar como limitação.

### 4.2 Transformações e atributos derivados

| Atributo | Fórmula | Justificativa (com base nos dados) | Riscos | Classificação |
|---|---|---|---|---|
| **Alvo em crescimento log** | `y* = ln(demanda) − ln(demanda_ano_anterior)`; previsão final = `demanda_ano_anterior × exp(ŷ*)` | O nível é ~95% persistência (achado 5). Modelar o crescimento foca no que diferencia as unidades e evita o problema de extrapolação de modelos baseados em árvore. | Retransformação com leve viés; métricas devem ser avaliadas na escala original | **Essencial**, a confirmar no backtest contra o alvo em nível |
| Log das variáveis de escala | `ln(1 + x)` | Assimetrias de 0,85 a 3,9. Na escala log os outliers de escala desaparecem (achado de outliers). | Interpretação em elasticidade | **Essencial** |
| Padronização | `(x − μ_treino) / σ_treino` | Necessária para o Ridge e para comparar coeficientes | Ajustar só no treino | **Essencial** |
| One-hot de Regional e segmento | Dummies, com a primeira categoria como referência | Heterogeneidade regional confirmada (H10) | 33 colunas para cerca de 650 a 1.300 linhas: o Ridge controla isso | **Essencial** |
| Indicador de ausência | `x_ausente = 1{x é NaN}` | Os ausentes são poucos, mas preservar a informação é barato | Pouco ganho esperado | Complementar |
| Marketing relativo | `investimento_marketing / receita_ano_anterior` | Normaliza o esforço comercial pelo porte | Endogeneidade | Complementar |
| Crescimento passado | `ln(demanda_{t−1}) − ln(demanda_{t−2})` | Captura o momentum da unidade | Perde 1 ano de treino; o regime muda ao longo do tempo | Condicional |
| Penetração | `demanda_ano_anterior / num_empresas` | Participação capturada do mercado | Colinear com o porte | Condicional |
| ~~Utilização da capacidade~~ | ~~`demanda / capacidade`~~ | **Descartada:** a capacidade não é comparável à demanda (achado 8) | — | — |

---

## 5. Riscos de qualidade dos dados

| Risco | Status na EDA | Criticidade | Impacto | Tratamento |
|---|---|---|---|---|
| Completude | **Confirmado:** 60 ausentes em 4 variáveis (1,2% de cada), 59 linhas; cenário completo | Baixa | Pequena perda de informação | Imputação por mediana (Regional) **dentro do pipeline** + indicador |
| Unicidade | **Sem problema:** 0 duplicatas na linha e na chave unidade × ano | — | — | Manter a verificação no pipeline |
| Integridade temporal | **Sem problema:** defasagem 100% consistente | — | — | — |
| Consistência semântica | **Confirmado:** `crescimento_pib_pct` não bate com a variação do PIB | Média | Interpretação econômica enganosa | Usar com ressalva; esclarecer a fonte |
| Comparabilidade de unidades de medida | **Confirmado:** a demanda supera a capacidade em 62% dos casos | Média | Uma comparação demanda × capacidade levaria a conclusões erradas | Não usar a razão; reportar como limitação |
| Validade de domínio | 1 caso de marketing maior que a receita anterior (RR-U06, 2021); percentuais e índices dentro de 0–100 | Baixa | Pequena distorção | Winsorizar ou sinalizar |
| Outliers | Extremos de marketing (5 valores acima de R$ 750 mil, assimetria 3,9); crescimentos extremos concentrados em 2020 | Média | Distorcem um modelo linear | Log + winsorização no P99 do treino; tratar 2020 como regime |
| **Mudança de distribuição** | **Confirmado:** crescimento caiu de 38% para 4% em 6 anos | **Alta** | O modelo treinado em anos antigos superestima 2026 | Validação cronológica; testar a exclusão de 2020–21 |
| Multicolinearidade | **Confirmado:** VIF de até 114 | Média | Coeficientes instáveis | Ridge; interpretação em blocos; remover atendimentos ou receita se forem redundantes |
| Granularidade misturada | **Confirmado:** índices variam quase só por Regional | Média | Importância atribuída à variável errada | Interpretar como efeito regional |
| Data leakage | Nenhum vazamento estrutural encontrado. O risco está no **pré-processamento** e no fato de as variáveis econômicas serem do ano previsto. | **Alta** (se ignorado) | Métricas otimistas | `Pipeline` ajustado por janela; declarar a previsão condicional |
| Compatibilidade histórico × cenário | Mesmas colunas, tipos e categorias; 0 unidades novas; 1–2 unidades excedem o máximo histórico (ex.: RO-U08) | Baixa | Extrapolação pontual | Preferir modelo que extrapole bem (linear em log / alvo em crescimento) |

---

## 6. Técnicas de modelagem

**Caracterização:** regressão supervisionada em dados de painel, previsão de um passo, com prioridade para **interpretabilidade**.

### 6.1 Baseline

- **Principal: persistência**, `ŷ₂₀₂₆ = demanda₂₀₂₅`. É legítima (achado 2) e forte (WAPE de 6% em 2025), mas tem viés de subestimação (achado 4).
- **Referência adicional: persistência com tendência**, `ŷ = demanda_ano_anterior × (1 + g)`, com `g` igual ao crescimento mediano do último ano de treino. Separa o ganho que vem só da tendência do ganho que vem do modelo.

### 6.2 Modelo proposto: Regressão Ridge sobre o crescimento log da demanda

| Critério | Ridge (crescimento log) | Random Forest / Gradient Boosting |
|---|---|---|
| Interpretabilidade (prioridade definida) | **Alta:** coeficientes padronizados, com sinal e magnitude | Média; depende de SHAP |
| Multicolinearidade (VIF até 114) | **Tratada** pela penalização L2 | Não prejudica a previsão, mas divide a importância entre variáveis |
| Extrapolação no cenário | **Extrapola** de forma suave | **Não extrapola** além da faixa de treino |
| Não-linearidades | Só as especificadas (o log já cobre as principais) | Captura automaticamente |
| Risco de overfitting com cerca de 650 a 1.300 linhas e cerca de 45 colunas | Baixo | Médio, exige tuning |
| Custo e tempo (3 horas) | Mínimo | Moderado |

**Justificativa da escolha:** o sinal no crescimento é fraco (ρ ≤ 0,4), o que favorece um modelo de baixa variância. A interpretabilidade é requisito do projeto. A colinearidade pede regularização. E o cenário tem pontos acima da faixa de treino.

**Critério de seleção:** o hiperparâmetro α do Ridge e a decisão de incluir ou não os anos de 2020–21 são escolhidos pelo **MAE médio no backtest temporal**. Um Gradient Boosting pode entrar como **teste de robustez opcional**. Ele só substitui o Ridge se superá-lo de forma consistente em todas as janelas, e mesmo assim ao custo de interpretabilidade, decisão a ser deliberada.

### 6.3 Pré-processamento (`Pipeline` do scikit-learn)

`ColumnTransformer` com: imputação pela mediana → log1p → padronização (numéricas); one-hot (categóricas). Tudo **ajustado só no treino de cada janela**.

### 6.4 Interpretabilidade

- Coeficientes padronizados do Ridge, interpretados como efeito sobre o crescimento log, *ceteris paribus*, e lidos **em blocos** (história, escala, dinâmica econômica, mercado, Regional).
- Permutation importance calculada **na janela de teste**.
- Comunicação como "fatores **associados** à previsão", nunca como causa.

---

## 7. Validação do modelo

### 7.1 Esquema: janela expansiva (*expanding window*)

| Janela | Treino | Teste |
|---|---|---|
| 1 | 2020–2022 | 2023 |
| 2 | 2020–2023 | 2024 |
| 3 | 2020–2024 | **2025** (janela mais próxima do cenário) |

- Variante a testar: o mesmo esquema **sem 2020–2021** (regime atípico, achado 3).
- **Nunca** split aleatório: misturaria anos e vazaria a tendência.
- Baseline e modelo avaliados **nas mesmas linhas**.
- Modelo final: retreinado com todos os anos selecionados (até 2025) para prever 2026.

### 7.2 Métricas

| Métrica | Uso | Vantagens | Limitações nesta base |
|---|---|---|---|
| **MAE** | **Principal** | Na unidade da demanda; robusta; comunicável ("erra em média X atendimentos") | Dominada pelas unidades grandes |
| **WAPE** | Complementar | Percentual estável; comparável entre anos | Ponderada pelo porte |
| RMSE | Diagnóstico | Penaliza erros grandes | Sensível aos extremos de 2020 |
| MAPE | Opcional | Intuitivo | Aplicável aqui (demanda mínima de 381, sem zeros), mas assimétrico e infla o peso das unidades pequenas, que são as que mais crescem (H3) |
| **Spearman e sobreposição do top-20** | **Negócio** | Mede diretamente a qualidade da **priorização** | Não mede magnitude |

### 7.3 Critério de suficiência para apoio à decisão

O modelo é considerado útil se cumprir as quatro condições:

1. MAE **menor que o da persistência** em todas as janelas, com destaque para 2025.
2. MAE menor ou igual ao da persistência com tendência. Caso contrário, o ganho vem só da média e o modelo não agrega.
3. Ausência de viés sistemático por Regional nos resíduos.
4. Ranking estável: alto Spearman e boa sobreposição do top-20.

Se não cumprir, a recomendação honesta é usar a **persistência com tendência** e declarar isso.

**Estatística × negócio:** uma redução de MAE só tem relevância de negócio se **mudar quais unidades entram na lista prioritária**.

---

## 8. Apresentação executiva

**Entregável de dados (`predicoes.csv`):** `regional`, `unidade`, `demanda_prevista`, ordenado do maior para o menor valor. Opcionalmente, incluir `demanda_2025` e `crescimento_previsto_pct`, que permitem distinguir unidades grandes de unidades que crescem.

**Consolidação por Regional:** como todas as Regionais têm exatamente 8 unidades [evidência], a soma e a média por Regional produzem **o mesmo ranking**, sem o viés de "mais unidades, mais demanda".

**Estrutura em até 5 tópicos (a preencher com os resultados da Etapa 2):**

1. **Onde está a maior demanda prevista:** as unidades e Regionais do topo do ranking de 2026.
2. **Onde a demanda mais cresce:** unidades com maior crescimento previsto, que podem não estar no topo em volume.
3. **Fatores associados:** blocos de variáveis com maior peso na previsão, apresentados como associação e não como causa.
4. **Recomendação:** priorizar as unidades do topo para **análise de viabilidade e capacidade**, antes de qualquer decisão de investimento.
5. **Limitações:** desempenho versus persistência, dependência do cenário econômico fornecido, regime atípico de 2020–21, `crescimento_pib_pct` inconsistente e capacidade não comparável à demanda.

---

## Decisões pendentes para aprovação antes da Etapa 2

| # | Decisão | Recomendação |
|---|---|---|
| D1 | Alvo em crescimento log ou em nível | Crescimento log, confirmado no backtest |
| D2 | Incluir ou excluir 2020–2021 do treino | Testar as duas opções e decidir pelo MAE nas janelas 2024 e 2025 |
| D3 | Manter `atendimentos_ano_anterior` e `receita_ano_anterior` (VIF > 100 com a demanda defasada) | Testar o modelo só com a demanda defasada; manter as outras se não piorar o desempenho |
| D4 | Tratamento dos extremos de marketing | Winsorização no P99 do treino |
| D5 | Incluir o Gradient Boosting como teste de robustez | Opcional, somente se o tempo permitir |

## Nota sobre o entregável formal

A prova pede, para a Etapa 1, o arquivo `prompts_ia.md` contendo o prompt inicial, pelo menos duas iterações, o prompt final e uma avaliação crítica de até 300 palavras. Este `ETAPA1.md` reúne as **respostas** às 8 atividades, fundamentadas nos dados. O histórico de prompts desta interação deve ser consolidado naquele arquivo.
