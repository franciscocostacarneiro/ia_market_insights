# Inteligência de Mercado e Modelagem Preditiva de Demanda

**Prova Técnica: Especialista em IA e Market Insights**

> **Pergunta da Diretoria:** quais unidades/Regionais apresentam maior demanda prevista para o próximo período e, portanto, merecem maior atenção para avaliação de oportunidades de expansão?

---

## 1. Resultado em uma frase

As unidades **RO-U08, RO-U05, PB-U03, PB-U02 e MG-U07** e as Regionais **RO, PB e MG** concentram a maior demanda prevista para 2026. O **histórico de demanda** e o **porte do mercado industrial local** (empregos industriais e número de empresas) são os fatores mais associados às previsões. O modelo escolhido (Ridge) erra **≈ 4,8%** da demanda, contra **≈ 6,6%** da regra "repetir o ano anterior", ou seja, **28% menos erro**. Ele serve para **priorizar a análise de oportunidade**, não para decidir investimentos sozinho.

---

## 2. Previsto na prova × entregue

### Etapa 1: Uso avançado de assistente de IA

| Previsto | Entregue | Onde |
|---|---|---|
| Prompt inicial | Prompt estruturado (papel, contexto, princípios, CRISP-DM, tarefa, formato e protocolo) | `prompts_ia.md` §1 |
| Pelo menos 2 iterações relevantes | **Iteração 1** (simplificar o escopo e ancorar nos dados) e **Iteração 2** (fechar as decisões D1–D5 e simplificar a comunicação), cada uma com o diagnóstico que motivou a mudança | `prompts_ia.md` §2 |
| Prompt final | Roteiro enxuto em 6 etapas sequenciais (A–F), com pontos de controle | `prompts_ia.md` §3 |
| Avaliação crítica (≤ 300 palavras) | 294 palavras: acertos, falhas, descartes, verificação e riscos | `prompts_ia.md` §4 |
| As 8 atividades orientadas pela IA | Respostas às 8 atividades, confrontadas com a análise exploratória | `ETAPA1.md` |

### Etapa 2: Análise preditiva

| Previsto | Entregue | Onde |
|---|---|---|
| **Ativ. 1:** 1 baseline + 1 modelo, com a justificativa da escolha, da divisão e da métrica | **Baseline:** persistência. **Modelo:** Regressão Ridge em log. Divisão **por ano** (2020–2023 treino / 2024–2025 teste ≈ 67/33). Métricas **MAE** e **WAPE**. Ridge v2 e Gradient Boosting testados como comparação. | Notebook §3–4 |
| **Ativ. 2:** comparação com o baseline e suficiência para apoio à decisão | MAE de 120,9 contra 167,3 (−28%); WAPE de 4,8% contra 6,6%; 18 das 20 maiores unidades acertadas; sem overfitting. Resposta em linguagem simples. | Notebook §5 |
| **Ativ. 3:** `predicoes.csv` ordenado do maior para o menor valor | 216 unidades: `regional`, `unidade`, `demanda_prevista` | `predicoes.csv` |
| **Ativ. 4:** até 5 tópicos de conclusão | Maiores demandas, fatores, confiabilidade, recomendação e limitações | Notebook §8 |
| `analise_preditiva.ipynb` | Notebook executado: apresentação → dados → qualidade → correlação → modelagem → avaliação → interpretação → previsões → conclusões | `analise_preditiva.ipynb` |

### Extras (além do pedido)

| Item | Finalidade |
|---|---|
| **App Streamlit** (`app.py`) | Demonstra a evolução do projeto, passo a passo, até os resultados |
| `src/analise.py` | Lógica do notebook em módulo reutilizável (os mesmos números do notebook) |
| `README.md` | Este documento: mapa de entregáveis e instruções |

---

## 3. Como o projeto evoluiu

```
Etapa 1 · IA ─────────────────────────────────────────────────────────────────────────
  Prompt inicial (plano amplo, sem dados)
      └─► Iteração 1: escopo reduzido + roteiro de EDA → análise revela os fatos dos dados
              └─► Iteração 2: decisões D1–D5 fechadas + 70/30 + MAE/WAPE + linguagem simples
                      └─► Prompt final: 6 etapas enxutas, ancoradas nos dados

Etapa 1 · Dados ──────────────────────────────────────────────────────────────────────
  2.1 Estrutura → 2.2 Qualidade → 2.3 Correlação → ETAPA1.md (8 atividades)

Etapa 2 · Modelagem ──────────────────────────────────────────────────────────────────
  Baseline (MAE 167) → Ridge v1 (MAE 121) ✔ → Ridge v2 (123, D3 rejeitada)
                                            → Gradient Boosting (139, D5 rejeitado)
  → Retreino com 2020–2025 → predicoes.csv (2026) → 5 conclusões
```

### Decisões tomadas ao longo do projeto

| # | Decisão | Evidência que a sustentou |
|---|---|---|
| D1 | Alvo = demanda em nível (modelada em log) | Pergunta de negócio: "maior potencial de demanda" |
| D2 | Manter 2020–2021 no treino | Decisão do responsável técnico; o regime atípico fica registrado como limitação |
| D3 | Só a demanda defasada (sem atendimentos e receita) | VIF > 100; incluí-las piorou o MAE (120,9 → 123,1) |
| D4 | Marketing limitado ao P99 do treino | Assimetria de 3,9; extremos próximos ou acima da receita |
| D5 | Gradient Boosting testado, não adotado | MAE pior (139,1); árvores não extrapolam uma demanda crescente |
| — | Divisão 70/30 **por ano** | Dados temporais: uma divisão aleatória vazaria o futuro para o treino |

---

## 4. Principais achados dos dados

1. Painel balanceado: **27 Regionais × 8 unidades × 6 anos** (1.296 registros), sem duplicatas.
2. `demanda_ano_anterior` é **100% íntegra**, e o cenário traz a demanda real de 2025.
3. A demanda cresce, mas **desacelera** (38% → 4% ao ano), com 2020–2021 atípicos.
4. `crescimento_pib_pct` **não bate** com a variação do próprio PIB (correlação ≈ 0).
5. A demanda supera a capacidade em **62%** dos registros: as duas não são comparáveis.
6. **Multicolinearidade severa** nas variáveis históricas e de escala (VIF de até 114).

## 5. Limitações

- A previsão depende dos indicadores econômicos de 2026 fornecidos no cenário.
- O modelo **subestima levemente** a demanda (viés médio ≈ +35).
- A base não permite comparar demanda e capacidade, então o modelo **não indica onde falta capacidade**.
- A demanda vem desacelerando: **retreinar** o modelo a cada novo ano.
- Fatores identificados são **associações**, não causas.

---

## 6. Estrutura do projeto

```
projeto/
├── app.py                     # App Streamlit (apresentação passo a passo)
├── src/
│   └── analise.py             # Lógica extraída do notebook (dados, qualidade, modelagem)
├── dados/
│   ├── historico_unidades.csv
│   └── cenario_atual.csv
├── analise_preditiva.ipynb    # ENTREGÁVEL Etapa 2: notebook completo e executado
├── predicoes.csv              # ENTREGÁVEL Etapa 2: previsões 2026 ordenadas
├── prompts_ia.md              # ENTREGÁVEL Etapa 1: prompts + avaliação crítica
├── ETAPA1.md                  # Respostas às 8 atividades da Etapa 1
├── requirements.txt
└── README.md
```

## 7. Como executar

```bash
pip install -r requirements.txt

# Notebook
jupyter notebook analise_preditiva.ipynb

# App
streamlit run app.py
```

O app abre em `http://localhost:8501`. A navegação lateral segue a ordem do projeto:
**Apresentação → Uso de IA → 2.1 Estrutura → 2.2 Qualidade → 2.3 Correlação → Respostas da Etapa 1 → Modelagem → Avaliação → Interpretação → Previsões 2026 → Conclusões → Entregáveis.**

Os modelos são treinados na primeira abertura, em cerca de 20 segundos, e ficam em cache. O `predicoes.csv` gerado pelo app é idêntico ao do notebook.
