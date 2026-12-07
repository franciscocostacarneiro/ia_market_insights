# ETAPA 2: Análise preditiva da demanda

**Prova Técnica: Especialista em IA e Market Insights**
**Projeto:** Inteligência de Mercado e Modelagem Preditiva de Demanda

> Este documento registra o que foi desenvolvido nas 4 atividades da Etapa 2, dando continuidade ao `ETAPA1.md`. Todos os números vêm da execução do notebook `analise_preditiva.ipynb` (seções 3 a 8) e são reproduzidos pelo app Streamlit. As afirmações marcadas com **[evidência]** foram medidas nos dados. As marcadas com **[ressalva]** indicam limites de interpretação.

---

## Resumo dos resultados

| # | Resultado [evidência] | Consequência |
|---|---|---|
| 1 | Divisão **70/30 por ano**: 2020–2023 para treino (864 registros, 66,7%) e 2024–2025 para teste (432 registros, 33,3%). | O modelo foi avaliado em anos que **nunca viu**, sem vazamento do futuro. |
| 2 | **Baseline** de persistência: MAE de **167,3** e WAPE de **6,6%**, com viés de +112 (sempre subestima). | É a régua a ser superada. |
| 3 | **Ridge v1** (modelo escolhido): MAE de **120,9** e WAPE de **4,8%**, ou seja, **28% menos erro** que o baseline. | O modelo agrega valor sobre a regra simples. |
| 4 | Erro no treino (108,9) próximo do erro no teste (120,9), e também próximo entre 2024 (122,2) e 2025 (119,7). | **Sem overfitting** e estável ao longo do tempo. |
| 5 | **D3 rejeitada:** incluir atendimentos e receita piorou o MAE para 123,1. **D5 rejeitada:** o Gradient Boosting teve MAE de 139,1. | O modelo mais simples e interpretável é também o mais preciso. |
| 6 | O Ridge acertou **18 das 20** maiores unidades de 2025, com correlação de ranking de Spearman = 0,987. | Adequado para **priorizar** unidades. |
| 7 | O **histórico de demanda** domina a previsão, seguido do **porte do mercado industrial** (empregos industriais e número de empresas). | Responde à pergunta sobre os fatores associados. |
| 8 | Para 2026, lideram **RO-U08, RO-U05, PB-U03, PB-U02 e MG-U07**, e entre as Regionais **RO, PB e MG**. A demanda agregada prevista é de 577.590, **+3,4%** sobre 2025. | É a fila de investigação para a Diretoria. |

---

## Ligação com a Etapa 1: decisões aprovadas e como foram aplicadas

| # | Decisão do responsável técnico | Aplicação | Resultado |
|---|---|---|---|
| D1 | Alvo = **maior potencial de demanda** no próximo período | `demanda` em nível, modelada em `log(demanda)` e convertida de volta com `exp()` | O alvo em crescimento, proposto na Etapa 1, foi descartado |
| D2 | **Manter** 2020–2021 no treino | Todos os anos históricos são usados | O regime atípico vira **limitação declarada** |
| D3 | Só a demanda defasada; atendimentos e receita **apenas se ajudarem** | Testado no Ridge v2 | **Piorou** o erro (MAE 120,9 → 123,1), então ficam fora |
| D4 | Tratar os extremos de marketing | Limite no **P99 do treino** (R$ 406.417): 9 valores ajustados no treino e 10 no teste | Incluído no pipeline |
| D5 | Testar o Gradient Boosting | Busca de hiperparâmetros com validação temporal | **Pior** que o Ridge (MAE 139,1), então não é adotado |

Também foram confirmadas ou superadas premissas da Etapa 1:

| Premissa da Etapa 1 | O que a Etapa 2 mostrou |
|---|---|
| A persistência é um baseline forte | Confirmado: WAPE de 6,6%, só superável com modelo [evidência] |
| A multicolinearidade pede regularização | Confirmado: as variáveis redundantes pioraram o Ridge [evidência] |
| Árvores não extrapolam uma demanda crescente | Confirmado: o erro do Gradient Boosting **piorou** de 2024 para 2025 (134,5 → 143,7) [evidência] |
| Alvo em crescimento log | Substituído pelo alvo em nível (D1) |

---

## Atividade 1: Construção do modelo preditivo

### 1.1 Preparação dos dados

**Divisão treino/teste:** foi pedido 70/30. Como os dados são temporais, o corte foi feito **por ano inteiro**, o mais próximo possível de 70/30.

| Conjunto | Anos | Registros | Proporção |
|---|---|---|---|
| Treino | 2020–2023 | 864 | 66,7% |
| Teste | 2024–2025 | 432 | 33,3% |

- **Por que não aleatório:** misturar anos colocaria informação do futuro no treino e inflaria as métricas.
- **Por que não exatamente 70%:** o corte partiria 2024 ao meio, com parte das unidades no treino e parte no teste.

**Pré-processamento:** tudo dentro de um `Pipeline` do scikit-learn, **ajustado só no treino**.

| Bloco | Variáveis | Transformação |
|---|---|---|
| Histórico | `demanda_ano_anterior` | mediana → log → padronização |
| Escala de mercado | `pib_industrial`, `num_empresas`, `empregos_industriais` | mediana → log → padronização |
| Operacional e comercial | `investimento_marketing` (limitado ao P99), `capacidade_atendimento` | mediana → log → padronização |
| Dinâmica e mercado | `crescimento_pib_pct`, `taxa_desemprego_pct`, `indice_competicao`, `indice_maturidade_digital` | mediana → padronização |
| Categóricas | `regional`, `segmento_predominante` | one-hot (primeira categoria como referência) |
| Excluídas | `ano`, `unidade` | O ano de 2026 não existe no treino; incluir a unidade levaria a memorização |

**Escolha de hiperparâmetros:** validação cruzada **temporal** dentro do treino. O fold 1 treina em 2020–2021 e valida em 2022; o fold 2 treina em 2020–2022 e valida em 2023. Os dados de teste não foram usados nessa escolha.

### 1.2 Modelos desenvolvidos (evolução)

| Passo | Modelo | Descrição | Hiperparâmetros |
|---|---|---|---|
| 1 | **Baseline: persistência** | `demanda prevista = demanda do ano anterior` | — |
| 2 | **Ridge v1 (escolhido)** | Regressão linear regularizada sobre `log(demanda)` | α = 10 |
| 3 | Ridge v2 (teste da D3) | Ridge v1 + `atendimentos_ano_anterior` + `receita_ano_anterior` | α escolhido por CV |
| 4 | Gradient Boosting (teste da D5) | `HistGradientBoostingRegressor` sobre `log(demanda)` | profundidade 2, taxa 0,03, 400 iterações |

### 1.3 Por que a Regressão Ridge

| Critério | Evidência |
|---|---|
| **Interpretabilidade** (prioridade definida na Etapa 1) | Cada variável tem um coeficiente com sinal e magnitude, e permite explicar a previsão à Diretoria |
| **Multicolinearidade** (VIF de até 114 na EDA) | A penalização L2 estabiliza os coeficientes |
| **Extrapolação** | Algumas unidades do cenário 2026 superam o máximo histórico. A Ridge extrapola de forma suave; árvores não |
| **Desempenho** | Menor MAE entre os quatro modelos [evidência] |

### 1.4 Métricas utilizadas

| Métrica | Fórmula | Por que usar |
|---|---|---|
| **MAE** (principal) | média de \|real − previsto\| | Na unidade da demanda: "erra em média X atendimentos por unidade" |
| **WAPE** | Σ\|real − previsto\| ÷ Σ real | Erro percentual sobre o total, estável e comparável entre anos |
| Viés | média de (real − previsto) | Mostra se o modelo subestima (positivo) ou superestima |
| Ranking | Spearman e acerto do top-20 | Mede o que importa para **priorizar** unidades |

---

## Atividade 2: Avaliação do modelo

### 2.1 Comparação no teste (2024–2025)

| Modelo | MAE | WAPE | Viés | Ganho no MAE vs. baseline |
|---|---|---|---|---|
| **Ridge v1** | **120,9** | **4,77%** | +34,8 | **−28%** |
| Ridge v2 (+atend., receita) | 123,1 | 4,85% | +33,4 | −26% |
| Gradient Boosting | 139,1 | 5,48% | +25,1 | −17% |
| Baseline (persistência) | 167,3 | 6,59% | +112,1 | — |

### 2.2 Estabilidade por ano de teste

| Modelo | MAE 2024 | MAE 2025 | WAPE 2024 | WAPE 2025 |
|---|---|---|---|---|
| **Ridge v1** | 122,2 | 119,7 | 4,90% | 4,63% |
| Ridge v2 | 125,4 | 120,8 | 5,04% | 4,67% |
| Gradient Boosting | 134,5 | 143,7 | 5,40% | 5,56% |
| Baseline | 176,9 | 157,7 | 7,10% | 6,10% |

**Leitura:** o Ridge mantém o erro estável de um ano para o outro, enquanto o Gradient Boosting **piora em 2025** [evidência].

### 2.3 Checagem de overfitting (Ridge v1)

| Período | MAE | WAPE | Viés |
|---|---|---|---|
| Treino (2020–2023) | 108,9 | 5,45% | +6,1 |
| Teste (2024–2025) | 120,9 | 4,77% | +34,8 |

Os erros de treino e de teste estão próximos, então o modelo **não decorou** os dados. O WAPE de teste é até menor, porque a demanda de 2024–2025 é maior e o percentual se dilui. **[ressalva]** O viés aumenta no teste: o modelo capta a maior parte do crescimento, mas ainda **subestima levemente**.

### 2.4 Qualidade do ranking (2025)

| Modelo | Spearman | Acerto do top-20 |
|---|---|---|
| Ridge v1 | 0,987 | 90% (18 de 20) |
| Ridge v2 | 0,987 | 90% |
| Gradient Boosting | 0,985 | 95% |
| Baseline | 0,980 | 90% |

**[ressalva]** A ordem das maiores unidades muda pouco de um ano para o outro, então até o baseline acerta 18 das 20. O ganho do modelo está em **quanto** cada unidade vai demandar, não em descobrir uma lista totalmente nova. O Gradient Boosting acertou uma unidade a mais no top-20, mas erra mais na magnitude e é menos interpretável. A escolha do Ridge se mantém.

### 2.5 Erro por Regional (Ridge v1)

O viés médio por Regional varia de **−27,6 (MS)** a **+108,8 (AC)**. O modelo **subestima mais a Regional AC**, um ponto de atenção ao interpretar as previsões dessa Regional [evidência].

### 2.6 Resposta: o modelo tem desempenho suficiente para apoiar a decisão?

> **Sim, para apoiar a decisão, mas não para tomá-la sozinho.**
>
> - **Erra pouco:** em 2024 e 2025, anos que não conhecia, errou em média **121 atendimentos por unidade, cerca de 5% da demanda**.
> - **É melhor que o "achismo":** a regra "o ano que vem será igual a este" erra cerca de **7%**. O modelo erra **28% menos**.
> - **Acerta quem está no topo:** apontou **18 das 20** maiores unidades.
> - **É estável:** funcionou igualmente bem nos dois anos de teste e não "decorou" o passado.
>
> **Ressalvas:** ele ainda subestima levemente a demanda, e a lista das maiores muda pouco de um ano para o outro. Serve para **ordenar e priorizar**. A decisão de investir exige ainda análise de capacidade, custos e estratégia.

---

## Atividade 3: Geração das previsões

### 3.1 Procedimento

1. **Retreino** do Ridge v1 com **todo o histórico (2020–2025)**, para aproveitar os anos mais recentes.
2. O α foi reescolhido por validação temporal (validação em 2024 e 2025) e resultou de novo em **α = 10**.
3. O limite do marketing (P99) foi recalculado com o histórico completo e aplicado ao cenário.
4. O modelo foi aplicado ao `cenario_atual.csv`, que corresponde a **2026** e traz a demanda real de 2025 como defasagem.
5. O arquivo **`predicoes.csv`** foi gerado com as colunas `regional`, `unidade` e `demanda_prevista`, ordenado do maior para o menor valor.

### 3.2 Visão geral

| Indicador | Valor |
|---|---|
| Unidades previstas | 216 |
| Demanda total prevista 2026 | 577.590 |
| Demanda real 2025 | 558.372 |
| Crescimento agregado previsto | **+3,4%** |

O crescimento previsto de 3,4% é coerente com a desaceleração observada na EDA (38% → 4% entre 2020 e 2025) [evidência].

### 3.3 Top 10 unidades: demanda prevista 2026

| # | Regional | Unidade | Demanda prevista |
|---|---|---|---|
| 1 | RO | RO-U08 | 5.895 |
| 2 | RO | RO-U05 | 5.588 |
| 3 | PB | PB-U03 | 5.147 |
| 4 | PB | PB-U02 | 5.138 |
| 5 | MG | MG-U07 | 5.053 |
| 6 | PB | PB-U05 | 5.026 |
| 7 | AC | AC-U08 | 5.003 |
| 8 | ES | ES-U06 | 4.917 |
| 9 | GO | GO-U04 | 4.866 |
| 10 | SC | SC-U08 | 4.590 |

### 3.4 Top 10 Regionais: demanda prevista total

| # | Regional | Demanda prevista 2026 | Demanda 2025 | Crescimento |
|---|---|---|---|---|
| 1 | RO | 31.280 | 30.603 | +2,2% |
| 2 | PB | 29.638 | 29.523 | +0,4% |
| 3 | MG | 27.903 | 26.081 | +7,0% |
| 4 | GO | 26.317 | 25.286 | +4,1% |
| 5 | AC | 26.005 | 25.393 | +2,4% |
| 6 | AP | 25.487 | 24.686 | +3,2% |
| 7 | RN | 24.993 | 25.043 | −0,2% |
| 8 | MA | 24.721 | 23.771 | +4,0% |
| 9 | SE | 23.985 | 23.274 | +3,1% |
| 10 | PI | 23.094 | 21.809 | +5,9% |

Todas as Regionais têm 8 unidades, então o ranking pela soma é igual ao ranking pela média [evidência].

### 3.5 Maior crescimento previsto (oportunidades emergentes)

| Regional | Unidade | Segmento | Demanda 2025 | Prevista 2026 | Crescimento |
|---|---|---|---|---|---|
| PE | PE-U08 | Alimentos e Bebidas | 840 | 1.042 | +24,0% |
| ES | ES-U05 | Têxtil e Vestuário | 2.378 | 2.897 | +21,8% |
| PB | PB-U04 | Metalmecânico | 992 | 1.198 | +20,8% |
| AP | AP-U05 | Logística | 2.390 | 2.819 | +17,9% |
| MS | MS-U06 | Construção | 3.212 | 3.775 | +17,5% |
| MG | MG-U06 | Metalmecânico | 2.662 | 3.120 | +17,2% |

**[ressalva]** Parte desses crescimentos pode ser **recuperação após quedas pontuais**. A PE-U08, por exemplo, teve queda de 26% em 2025. Confirmar com o histórico da unidade antes de agir.

---

## Interpretação: quais variáveis mais influenciam a previsão

### Importância por permutação (Ridge v1, teste)

Mede quanto o erro (MAE) aumenta quando a variável é embaralhada.

| # | Variável | Aumento do MAE | Bloco |
|---|---|---|---|
| 1 | Histórico de demanda (`demanda_ano_anterior`) | +305,9 | Histórico |
| 2 | Empregos industriais | +169,6 | Porte do mercado |
| 3 | Número de empresas | +101,8 | Porte do mercado |
| 4 | Capacidade de atendimento | +59,7 | Operacional |
| 5 | Investimento em marketing | +55,9 | Comercial |
| 6 | PIB industrial | +34,7 | Porte do mercado |
| 7 | Competição regional | +19,8 | Mercado |
| 8 | Crescimento do PIB | +13,8 | Dinâmica econômica |
| 9–12 | Segmento, maturidade digital, Regional, desemprego | < 11 | — |

### Direção da associação (coeficientes padronizados)

| Variável | Coeficiente | Leitura |
|---|---|---|
| Histórico de demanda | +0,196 | Quem já tem demanda alta tende a manter |
| Empregos industriais | +0,095 | Mercado de trabalho industrial maior, mais demanda |
| Número de empresas | +0,067 | Mais clientes potenciais |
| Capacidade de atendimento | +0,052 | Positiva, possivelmente reflexo de decisões passadas [ressalva] |
| Investimento em marketing | +0,048 | Positiva; pode refletir orçamento alocado onde a demanda já é alta [ressalva] |
| Crescimento do PIB | +0,047 | Positiva; a variável é inconsistente com o PIB (EDA) [ressalva] |
| PIB industrial | +0,033 | Positiva, mas colinear com empresas e empregos |
| Competição regional | −0,030 | **Mais competição, menos demanda** |
| Taxa de desemprego | −0,017 | Negativa, fraca |
| Maturidade digital | +0,016 | Fraca |

Os efeitos de Regional (−4,2% a +3,3%) e de segmento (−3,4% a +3,9%) são **pequenos** depois de considerar as demais variáveis.

**[ressalva] Associação ≠ causa.** PIB, empresas e empregos são colineares e devem ser lidos como um **bloco "porte do mercado industrial"**.

---

## Atividade 4: Interpretação para o negócio (5 tópicos)

1. **Onde está a maior demanda prevista:** as unidades **RO-U08 (≈ 5.895), RO-U05 (≈ 5.588), PB-U03 (≈ 5.147), PB-U02 (≈ 5.138) e MG-U07 (≈ 5.053)** lideram 2026. Entre as Regionais, **Rondônia (RO), Paraíba (PB) e Minas Gerais (MG)** somam as maiores demandas previstas. MG também é a que mais cresce entre as 10 maiores (+7%).

2. **O que mais influencia a previsão:** o **histórico de demanda** da unidade é o fator principal, seguido pelo **porte do mercado industrial local** (empregos industriais e número de empresas). Capacidade de atendimento e investimento em marketing têm influência positiva moderada, e a **competição regional**, negativa. São fatores **associados** à demanda, não necessariamente suas causas.

3. **Confiabilidade:** nos anos de teste, o modelo errou cerca de **5%** da demanda, contra cerca de **7%** da regra "repetir o ano anterior" (**28% menos erro**), e acertou **18 das 20** maiores unidades. É adequado para **priorizar**, não para dimensionar investimentos com precisão.

4. **Recomendação de negócio:** priorizar as unidades e Regionais do topo (RO, PB e MG) para **aprofundar a análise de oportunidade**, verificando capacidade real, custos e viabilidade **antes** de definir investimentos. Em paralelo, acompanhar as unidades com **maior crescimento previsto** (ES-U05, AP-U05, MS-U06, MG-U06), que podem ser oportunidades emergentes.

5. **Limitações:**
   - a previsão depende dos indicadores econômicos de 2026 informados no cenário;
   - o modelo tende a subestimar levemente a demanda, mais na Regional AC;
   - a base não permite comparar demanda e capacidade, então **não indica sozinha onde falta capacidade**;
   - os anos 2020–2021 foram atípicos e a demanda vem desacelerando, o que exige **retreinar o modelo a cada ano**.

---

## Riscos tratados na modelagem

| Risco identificado na Etapa 1 | Como foi tratado na Etapa 2 | Status |
|---|---|---|
| Vazamento temporal | Divisão por ano; pipeline ajustado só no treino; CV temporal para hiperparâmetros | ✅ Mitigado |
| Mudança de distribuição (2020–21) | Mantido por decisão (D2); avaliação nos anos mais recentes; viés monitorado | ⚠️ Declarado como limitação |
| Multicolinearidade | Regularização Ridge; variáveis redundantes testadas e removidas (D3) | ✅ Mitigado |
| Valores ausentes | Imputação pela mediana dentro do pipeline | ✅ Mitigado |
| Outliers de marketing | Winsorização no P99 do treino (D4) | ✅ Mitigado |
| Extrapolação no cenário | Modelo linear em log, em vez de árvores | ✅ Mitigado |
| Interpretação causal indevida | Comunicação como "fatores associados" e leitura em blocos | ✅ Mitigado |
| Capacidade não comparável à demanda | Não usada como teto nem em razão demanda/capacidade | ⚠️ Declarado como limitação |

---

## Entregáveis da Etapa 2

| Entregável | Conteúdo | Status |
|---|---|---|
| `analise_preditiva.ipynb` | Preparação dos dados (§3), treinamento (§4), avaliação (§5), interpretação (§6), previsões (§7) e conclusões (§8), com 104 células executadas | ✅ |
| `predicoes.csv` | 216 unidades: `regional`, `unidade`, `demanda_prevista`, ordenado do maior para o menor | ✅ |
| `ETAPA2.md` | Este documento | ✅ |
| App Streamlit (`app.py`) | Demonstração passo a passo da evolução do projeto | ➕ Extra |
