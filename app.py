"""Inteligência de Mercado e Modelagem Preditiva de Demanda: app de apresentação do projeto.

Executar:  streamlit run app.py
Toda a lógica vem de src/analise.py, extraída de analise_preditiva.ipynb.
"""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import analise as A

st.set_page_config(page_title="Demanda prevista | Market Insights", page_icon="📈", layout="wide")

AZUL, LARANJA, CINZA, VERDE, VERMELHO = "#2E5C8A", "#E07B39", "#8C8C8C", "#3A8F5C", "#C0504D"
CORES_MODELO = {"Baseline (persistência)": CINZA, "Ridge v1": AZUL,
                "Ridge v2 (+atend., receita)": "#7FA7CF", "Gradient Boosting": LARANJA}


# --------------------------------------------------------------------------- cache
@st.cache_data(show_spinner=False)
def dados():
    return A.carregar_dados()


@st.cache_resource(show_spinner="Treinando e avaliando os modelos…")
def modelagem():
    return A.executar_modelagem(dados()[0])


@st.cache_data(show_spinner="Gerando previsões para 2026…")
def previsoes_2026():
    h, c = dados()
    return A.prever_cenario(h, c)


def fmt_tabela(df, fmt):
    return df.style.format(fmt)


def etapa(titulo, subtitulo, rotulo):
    st.caption(rotulo)
    st.title(titulo)
    st.markdown(subtitulo)
    st.divider()


def achado(texto, tipo="info"):
    {"info": st.info, "ok": st.success, "alerta": st.warning}[tipo](texto)


# =========================================================================== páginas
def pg_inicio():
    etapa("Inteligência de Mercado e Modelagem Preditiva de Demanda",
          "**Prova Técnica: Especialista em IA e Market Insights.** Da pergunta de negócio à previsão de 2026, passo a passo.",
          "APRESENTAÇÃO DO PROJETO")
    st.markdown("""
> **Pergunta da Diretoria:** quais unidades/Regionais apresentam **maior demanda prevista** para o próximo período e,
> portanto, merecem maior atenção para avaliação de oportunidades de expansão?
""")
    pred, apoio, _ = previsoes_2026()
    r = modelagem()["resultados"].query("período == '2024–2025'").set_index("modelo")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Unidades analisadas", "216", "27 Regionais × 8")
    c2.metric("Histórico", "2020–2025", "1.296 registros")
    c3.metric("Erro do modelo (WAPE)", f"{r.loc['Ridge v1', 'WAPE']:.1%}",
              f"{(r.loc['Ridge v1', 'WAPE'] - r.loc['Baseline (persistência)', 'WAPE']) * 100:+.1f} p.p. vs. baseline", delta_color="inverse")
    c4.metric("Maior demanda prevista 2026", pred.iloc[0]["unidade"], f"{pred.iloc[0]['demanda_prevista']:,}".replace(",", "."))

    st.subheader("Três níveis do problema")
    st.table(pd.DataFrame({
        "Formulação": ["Direcionar a atenção da Diretoria para as unidades mais promissoras.",
                       "Estimar a demanda do próximo período por unidade e identificar os fatores associados.",
                       "Regressão supervisionada sobre painel (unidade × ano); alvo `demanda`; previsão de 1 passo (2026)."]},
        index=["Negócio", "Analítico", "Modelagem"]))
    achado("**Demanda prevista ≠ decisão de investimento.** O resultado é uma *fila de investigação*: "
           "a decisão depende também de capacidade, viabilidade e estratégia.", "alerta")

    st.subheader("Roteiro do projeto")
    st.markdown("""
| Etapa | O que foi feito | Página |
|---|---|---|
| **Etapa 1: Uso de IA** | Prompt inicial → 2 iterações → prompt final → avaliação crítica | *Uso de IA (prompts)* |
| **Etapa 1: Dados** | Estrutura (2.1) → Qualidade (2.2) → Correlação (2.3) → respostas às 8 atividades | *Estrutura*, *Qualidade*, *Correlação*, *Respostas da Etapa 1* |
| **Etapa 2: Modelagem** | Baseline → Ridge v1 → Ridge v2 → Gradient Boosting → escolha | *Modelagem* |
| **Etapa 2: Avaliação** | MAE, WAPE, ranking e overfitting; o modelo é suficiente? | *Avaliação* |
| **Etapa 2: Resultados** | Fatores, previsões 2026 (`predicoes.csv`) e conclusões | *Interpretação*, *Previsões 2026*, *Conclusões* |
| **Encerramento** | Previsto × entregue | *Entregáveis* |
""")
    st.caption("Use o menu lateral para navegar pelas etapas na ordem em que o projeto evoluiu.")


def pg_prompts():
    etapa("Uso avançado de IA: evolução dos prompts",
          "Como o LLM foi usado como **instrumento de análise**, com refinamento progressivo das instruções.",
          "ETAPA 1 · ENGENHARIA DE PROMPTS")
    passos = pd.DataFrame({
        "Versão": ["Prompt inicial", "Iteração 1", "Iteração 2", "Prompt final"],
        "Foco": ["Estruturar o problema nas 8 dimensões, sem dados",
                 "Análise exploratória e qualidade → respostas às 8 atividades",
                 "Fechar decisões D1–D5 → modelagem e entregáveis",
                 "Roteiro enxuto, sequencial, ancorado nos dados"],
        "O que motivou a mudança": ["—",
                                    "Resposta complexa demais para 3 h; hipóteses sem ver os dados",
                                    "IA devolveu 5 decisões em aberto; alvo pouco aderente ao negócio",
                                    "Consolidar as lições: menos opções, etapas com pontos de controle"],
    })
    st.dataframe(passos, hide_index=True, width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("##### Do prompt inicial…")
        st.markdown("- 11 seções de saída\n- 3 baselines e 2 tipos de alvo\n- Intervalos de previsão, matriz demanda × capacidade\n- Hipóteses formuladas **antes** de ver os dados")
    with c2:
        st.markdown("##### …ao prompt final")
        st.markdown("- 6 etapas sequenciais (A–F), uma por vez\n- 1 baseline + 1 modelo, MAE e WAPE\n- Divisão 70/30 **por ano**\n- Conclusões em até 5 tópicos, em linguagem simples")

    try:
        texto = (A.RAIZ / "prompts_ia.md").read_text(encoding="utf-8")
        with st.expander("Ler o documento completo prompts_ia.md"):
            st.markdown(texto, unsafe_allow_html=True)
        st.download_button("Baixar prompts_ia.md", texto, "prompts_ia.md", "text/markdown")
    except FileNotFoundError:
        st.warning("prompts_ia.md não encontrado na pasta do projeto.")


def pg_estrutura():
    hist, cen = dados()
    etapa("2.1 Estrutura dos dados", "Leitura, volumetria, colunas, tipos e separação das variáveis.",
          "ETAPA 1 · ENTENDIMENTO DOS DADOS")
    st.subheader("Volumetria")
    st.dataframe(A.volumetria(hist, cen), width="stretch")
    achado("**Painel perfeitamente balanceado:** 27 Regionais × 8 unidades (uma por segmento) = 216 unidades, "
           "observadas em 6 anos. O cenário traz as **mesmas 216 unidades para 2026**.", "ok")

    t1, t2, t3, t4 = st.tabs(["Colunas e tipos", "Amostra dos dados", "describe()", "Numéricas × categóricas"])
    with t1:
        st.dataframe(A.info_colunas(hist, cen), width="stretch")
        st.caption("Os nomes já estão em snake_case/minúsculas e são autoexplicativos: nenhuma renomeação foi necessária. "
                   "O cenário tem as mesmas colunas, exceto o alvo `demanda`.")
    with t2:
        base = st.radio("Base", ["histórico", "cenário"], horizontal=True)
        st.dataframe((hist if base == "histórico" else cen).head(20), width="stretch")
    with t3:
        st.dataframe(hist.describe().T.style.format("{:,.2f}"), width="stretch")
    with t4:
        grupos = {"Categóricas": A.VAR_CAT, "Econômicas": ["pib_industrial", "crescimento_pib_pct", "num_empresas",
                                                          "empregos_industriais", "taxa_desemprego_pct"],
                  "Mercadológicas": ["investimento_marketing", "indice_competicao", "indice_maturidade_digital"],
                  "Operacionais": ["capacidade_atendimento"],
                  "Históricas (defasadas)": ["atendimentos_ano_anterior", "receita_ano_anterior", "demanda_ano_anterior"],
                  "Identificador / temporal / alvo": ["unidade", "ano", "demanda"]}
        for g, cols in grupos.items():
            st.markdown(f"**{g}:** " + ", ".join(f"`{c}`" for c in cols))


def pg_qualidade():
    hist, cen = dados()
    q = A.checagens_qualidade(hist, cen)
    etapa("2.2 Qualidade dos dados", "Ausentes, duplicidades, validade, integridade temporal, outliers e compatibilidade com o cenário.",
          "ETAPA 1 · DATA QUALITY")
    c = st.columns(5)
    c[0].metric("Linhas duplicadas", q["linhas_duplicadas"])
    c[1].metric("Linhas com ausente", q["linhas_com_ausente"], f"{q['linhas_com_ausente'] / len(hist):.1%}", delta_color="off")
    c[2].metric("Defasagem íntegra", f"{q['lag_integro']:.0%}")
    c[3].metric("Demanda > capacidade", f"{q['demanda_acima_capacidade']:.0%}")
    c[4].metric("Unidades novas no cenário", q["unidades_novas"])

    t1, t2, t3, t4, t5 = st.tabs(["Ausentes", "Integridade temporal", "Tendência do alvo", "Outliers", "Histórico × cenário"])
    with t1:
        aus = A.ausentes(hist)
        st.dataframe(aus.style.format({"pct": "{:.2%}"}), width="stretch")
        por_ano = hist.groupby("ano")[aus.index.tolist()].apply(lambda d: d.isna().sum()).reset_index().melt("ano")
        st.plotly_chart(px.bar(por_ano, x="ano", y="value", color="variable", title="Ausentes por ano",
                               labels={"value": "ausentes", "variable": ""}), width="stretch")
        achado(f"60 ausentes em 4 variáveis (15 cada), espalhados entre anos e Regionais. O cenário tem "
               f"{q['ausentes_cenario']} ausentes. **Tratamento:** imputação pela mediana dentro do pipeline, sem descartar linhas.")
    with t2:
        st.markdown(f"""
| Verificação | Resultado | Leitura |
|---|---|---|
| `demanda_ano_anterior(t)` = `demanda(t−1)` | **{q['lag_integro']:.0%}** | Defasagem legítima: o baseline de persistência é válido |
| Cenário traz a demanda real de 2025 | **{q['cenario_lag_2025']:.0%}** | O cenário é 2026, um passo à frente |
| corr(`crescimento_pib_pct`, variação do `pib_industrial`) | **{q['corr_pib']:.3f}** | ⚠️ A variável não mede o que o nome sugere |
| Demanda acima da capacidade | **{q['demanda_acima_capacidade']:.0%}** | ⚠️ A capacidade não é um teto nem está na mesma unidade da demanda |
| Marketing > receita do ano anterior | **{q['mkt_maior_receita']}** caso | Candidato a erro de registro |
""")
    with t3:
        ev = A.evolucao_anual(hist).reset_index()
        fig = go.Figure(go.Bar(x=ev["ano"], y=ev["crescimento_medio"], marker_color=AZUL,
                               text=[f"{v:.0%}" for v in ev["crescimento_medio"]], textposition="outside"))
        fig.update_layout(title="Crescimento médio anual da demanda por unidade", yaxis_tickformat=".0%")
        st.plotly_chart(fig, width="stretch")
        achado("A demanda cresce todo ano, mas **desacelera fortemente** (38% → 4%). 2020–2021 formam um regime atípico, "
               "com crescimento alto mesmo com o PIB médio de 2020 negativo: há **mudança de distribuição** ao longo do tempo.", "alerta")
    with t4:
        st.dataframe(A.tabela_outliers(hist).style.format({"assimetria": "{:.2f}"}), width="stretch")
        col = st.selectbox("Distribuição", A.NUMERICAS + ["demanda"], index=8)
        log = st.toggle("Escala log", value=True)
        st.plotly_chart(px.histogram(np.log1p(hist[col]) if log else hist[col], nbins=40,
                                     title=f"{'log1p(' + col + ')' if log else col}").update_layout(showlegend=False),
                        width="stretch")
        achado("As variáveis de escala são assimétricas, mas os outliers somem em log: são **unidades grandes, não erros**. "
               "Exceção: ~5 investimentos em marketing extremos (> R$ 750 mil), tratados com winsorização no P99.")
    with t5:
        st.dataframe(A.compatibilidade(hist, cen).style.format("{:,.2f}", subset=["hist_min", "hist_max", "cen_min", "cen_max"]),
                     width="stretch")
        achado("Mesmas colunas, tipos e categorias, sem unidades novas. Poucas unidades do cenário passam do máximo histórico, "
               "o que favorece modelos que **extrapolam** (linear em log) em vez de árvores.")


def pg_correlacao():
    hist, _ = dados()
    matriz, assoc = A.correlacoes(hist)
    etapa("2.3 Mapa de correlação", "Associações (Spearman) com a demanda e com o seu crescimento, e multicolinearidade (VIF).",
          "ETAPA 1 · CORRELAÇÃO")
    mask = np.triu(np.ones_like(matriz, dtype=bool), k=1)
    z = matriz.where(~mask)
    fig = px.imshow(z, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1, aspect="auto")
    fig.update_layout(height=650, title="Correlação de Spearman: histórico 2020–2025")
    st.plotly_chart(fig, width="stretch")

    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown("##### Associação com o nível e com o crescimento da demanda")
        st.dataframe(assoc.style.background_gradient(cmap="RdBu_r", vmin=-1, vmax=1).format("{:.2f}"), width="stretch")
    with c2:
        st.markdown("##### Multicolinearidade (VIF, escala log)")
        v = A.vif(hist)
        st.plotly_chart(px.bar(v.iloc[::-1], orientation="h", color_discrete_sequence=[LARANJA])
                        .add_vline(x=10, line_dash="dash").update_layout(showlegend=False, height=380), width="stretch")
    st.markdown("""
**Leitura:**
1. **A persistência domina o nível:** a demanda defasada tem ρ ≈ 0,95 com a demanda atual.
2. **A escala do mercado** (empregos, empresas, PIB; ρ ≈ 0,82–0,85) se associa ao nível, mas **≈ 0 ao crescimento**: essa informação já está na defasagem.
3. **O crescimento** é maior em unidades menores (ρ ≈ −0,4) e, nos anos recentes, acompanha marketing e o crescimento do PIB (ρ ≈ +0,2).
4. **Multicolinearidade severa** (VIF > 100 nas defasagens) → regularização (Ridge) e leitura em blocos.

> Correlação ≠ causalidade.
""")


def pg_etapa1():
    etapa("Respostas da Etapa 1: as 8 atividades", "Cada resposta foi confrontada com os dados (documento `ETAPA1.md`).",
          "ETAPA 1 · SÍNTESE")
    resumo = pd.DataFrame({
        "Atividade": ["1. Problema de negócio", "2. Hipóteses", "3. Estratégia analítica", "4. Variáveis e transformações",
                      "5. Riscos de qualidade", "6. Técnicas de modelagem", "7. Validação", "8. Apresentação executiva"],
        "Resposta-chave": [
            "Prever a demanda de 2026 por unidade e criar uma fila de investigação (não uma decisão de investimento)",
            "10 hipóteses: persistência e porte confirmados; capacidade como teto e competição como freio não sustentados",
            "Auditoria → temporal → associação → baseline → modelo → interpretação → previsão",
            "Log nas variáveis de escala, one-hot em Regional/segmento; razão demanda/capacidade descartada",
            "Mudança de regime e vazamento no pré-processamento (altos); ausentes e outliers (baixos)",
            "Baseline de persistência + Ridge (interpretável, robusto à colinearidade, extrapola)",
            "Corte cronológico, MAE como métrica principal e WAPE como complementar",
            "Ranking + fatores + recomendação + limitações em até 5 tópicos",
        ]})
    st.dataframe(resumo, hide_index=True, width="stretch")
    try:
        texto = (A.RAIZ / "ETAPA1.md").read_text(encoding="utf-8")
        with st.expander("Ler o documento completo ETAPA1.md"):
            st.markdown(texto)
        st.download_button("Baixar ETAPA1.md", texto, "ETAPA1.md", "text/markdown")
    except FileNotFoundError:
        st.warning("ETAPA1.md não encontrado na pasta do projeto.")


def pg_modelagem():
    r = modelagem()
    res = r["resultados"].query("período == '2024–2025'").set_index("modelo")
    etapa("Atividade 1: Construção dos modelos",
          "Evolução: **baseline → Ridge v1 → Ridge v2 (D3) → Gradient Boosting (D5) → escolha.**",
          "ETAPA 2 · MODELAGEM")

    st.subheader("Preparação")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Divisão treino/teste ≈ 70/30 por ano** (nunca aleatória)")
        split = pd.DataFrame({"anos": ["2020–2023", "2024–2025"], "registros": [len(r["treino"]), len(r["teste"])]},
                             index=["treino", "teste"])
        split["proporção"] = split["registros"] / split["registros"].sum()
        st.dataframe(split.style.format({"proporção": "{:.1%}"}), width="stretch")
        st.caption("É o corte por ano inteiro mais próximo de 70/30. Um corte exato partiria 2024 ao meio e misturaria o mesmo período no treino e no teste.")
    with c2:
        st.markdown("**Decisões aprovadas na Etapa 1**")
        st.markdown(f"""
- **D1:** alvo = demanda (nível), modelada em log
- **D2:** 2020–2021 mantidos no treino
- **D3:** atendimentos/receita só se ajudarem → testado na v2
- **D4:** marketing limitado ao P99 do treino (R$ {r['limite_mkt']:,.0f}; {r['ajustes_mkt'][0]} valores ajustados no treino)
- **D5:** Gradient Boosting como comparação
""".replace(",", "."))

    passos = [
        ("1 · Baseline: persistência", "Baseline (persistência)",
         "*\"A demanda do próximo ano será igual à deste ano.\"* Não exige modelo. É a régua que qualquer modelo precisa superar.",
         f"Erra em média **{res.loc['Baseline (persistência)', 'MAE']:.0f}** e **sempre subestima** (viés de "
         f"+{res.loc['Baseline (persistência)', 'viés']:.0f}), porque a demanda vem crescendo."),
        ("2 · Ridge v1: modelo escolhido", "Ridge v1",
         f"Regressão linear regularizada sobre `log(demanda)`. **Interpretável**, robusta à multicolinearidade e capaz de extrapolar. "
         f"α = {r['alpha_v1']:.0f}, escolhido por validação cruzada temporal (treino 2020–21 → valida 2022; 2020–22 → valida 2023).",
         f"**{1 - res.loc['Ridge v1', 'MAE'] / res.loc['Baseline (persistência)', 'MAE']:.0%} menos erro** que o baseline. "
         f"O viés cai para +{res.loc['Ridge v1', 'viés']:.0f}."),
        ("3 · Ridge v2: teste da D3", "Ridge v2 (+atend., receita)",
         "Inclui atendimentos e receita do ano anterior. Elas só ficam se reduzirem o erro.",
         f"MAE **piora** ({res.loc['Ridge v2 (+atend., receita)', 'MAE']:.1f} vs {res.loc['Ridge v1', 'MAE']:.1f}): "
         f"as variáveis são redundantes com a demanda defasada, então **ficam fora**."),
        ("4 · Gradient Boosting: teste da D5", "Gradient Boosting",
         f"Árvores com relações não lineares. Hiperparâmetros: {r['params_gb']}.",
         f"MAE de {res.loc['Gradient Boosting', 'MAE']:.1f}: melhor que o baseline, **pior que o Ridge**. Árvores não extrapolam "
         f"uma demanda que cresce, além de serem menos interpretáveis."),
    ]
    for titulo, nome, como, resultado in passos:
        with st.container(border=True):
            st.markdown(f"#### {titulo}")
            a, b, c = st.columns([3, 1, 1])
            a.markdown(como)
            b.metric("MAE (teste)", f"{res.loc[nome, 'MAE']:.1f}")
            c.metric("WAPE (teste)", f"{res.loc[nome, 'WAPE']:.2%}")
            st.markdown(f"➡️ {resultado}")

    st.success(f"**Modelo escolhido: Ridge v1.** Tem o menor erro (MAE {res.loc['Ridge v1', 'MAE']:.1f}; "
               f"WAPE {res.loc['Ridge v1', 'WAPE']:.1%}) e é o mais interpretável.")


def pg_avaliacao():
    r = modelagem()
    res = r["resultados"]
    etapa("Atividade 2: Avaliação dos modelos", "MAE e WAPE no teste (2024–2025), por ano, ranking e overfitting.",
          "ETAPA 2 · AVALIAÇÃO")
    tot = res.query("período == '2024–2025'").sort_values("MAE")
    ordem = tot["modelo"].tolist()
    c1, c2 = st.columns(2)
    for col, met, fmt in [(c1, "MAE", ".1f"), (c2, "WAPE", ".2%")]:
        fig = px.bar(tot, y="modelo", x=met, orientation="h", color="modelo", color_discrete_map=CORES_MODELO,
                     text=tot[met].map(lambda v: format(v, fmt)), category_orders={"modelo": ordem})
        fig.update_layout(showlegend=False, title=f"{met} no teste (menor = melhor)", yaxis_title="", height=320)
        if met == "WAPE":
            fig.update_xaxes(tickformat=".0%")
        col.plotly_chart(fig, width="stretch")

    por_ano = res.query("período != '2024–2025'")
    st.plotly_chart(px.bar(por_ano, x="período", y="MAE", color="modelo", barmode="group", color_discrete_map=CORES_MODELO,
                           title="MAE por ano de teste: estabilidade ao longo do tempo"), width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("##### Overfitting? Erro no treino × teste (Ridge v1)")
        st.dataframe(r["treino_vs_teste"].set_index("período")[["MAE", "WAPE", "viés"]]
                     .style.format({"MAE": "{:.1f}", "WAPE": "{:.2%}", "viés": "{:+.1f}"}), width="stretch")
        st.caption("Erros próximos: o modelo não decorou o treino.")
    with c2:
        st.markdown("##### Acerta a ordem das unidades? (2025)")
        st.dataframe(r["ranking"].style.format({"Spearman 2025": "{:.3f}", "acerto top-20 2025": "{:.0%}"}), width="stretch")

    diag = r["teste"][["ano", "regional", "unidade", "demanda"]].assign(previsto=r["previsoes"]["Ridge v1"])
    fig = px.scatter(diag, x="demanda", y="previsto", color=diag["ano"].astype(str), hover_data=["unidade"], opacity=0.7,
                     title="Real × previsto: Ridge v1 (teste)", labels={"color": "ano"})
    lim = [diag[["demanda", "previsto"]].min().min(), diag[["demanda", "previsto"]].max().max()]
    fig.add_trace(go.Scatter(x=lim, y=lim, mode="lines", line=dict(dash="dash", color="black"), name="acerto perfeito"))
    st.plotly_chart(fig, width="stretch")

    rv = tot.set_index("modelo")
    ganho = 1 - rv.loc["Ridge v1", "MAE"] / rv.loc["Baseline (persistência)", "MAE"]
    spear, top = r["ranking"].loc["Ridge v1"]
    st.subheader("O modelo tem desempenho suficiente para apoiar a decisão?")
    st.success(f"""
**Sim, para apoiar a decisão, não para tomá-la sozinho.**

- **Erra pouco:** em 2024 e 2025, anos que ele não conhecia, errou em média **{rv.loc['Ridge v1', 'MAE']:.0f} atendimentos por unidade (≈ {rv.loc['Ridge v1', 'WAPE']:.0%} da demanda)**.
- **É melhor que o \"achismo\":** repetir o ano anterior erra ≈ {rv.loc['Baseline (persistência)', 'WAPE']:.0%}. O modelo reduz o erro em **{ganho:.0%}**.
- **Acerta quem está no topo:** apontou **{top * 20:.0f} das 20** maiores unidades de 2025.
- **É estável:** funcionou igualmente bem nos dois anos de teste e não decorou o passado.
""")
    st.warning("**Ressalvas:** a lista das maiores muda pouco de um ano para o outro (até a regra simples acerta boa parte dela). "
               "O ganho principal está em estimar **quanto cada unidade vai crescer**. O modelo ainda subestima levemente a demanda.")


def pg_interpretacao():
    r = modelagem()
    etapa("Quais variáveis mais influenciam a previsão?",
          "Importância por permutação (quanto o erro piora ao embaralhar a variável) e coeficientes do Ridge (sinal e intensidade).",
          "ETAPA 2 · INTERPRETAÇÃO")
    imp = r["importancia"].rename(A.NOMES_AMIGAVEIS).iloc[::-1]
    fig = px.bar(imp, orientation="h", log_x=True, color_discrete_sequence=[AZUL], text=imp.map(lambda v: f"+{v:.0f}"))
    fig.update_layout(showlegend=False, title="Aumento do MAE ao embaralhar cada variável (escala log)", height=480,
                      xaxis_title="aumento do MAE", yaxis_title="")
    st.plotly_chart(fig, width="stretch")

    coef = r["coef"]
    num = coef[[n for n in coef.index if not n.startswith("cat__")]].rename(lambda n: A.NOMES_AMIGAVEIS.get(n.split("__")[1], n))
    num = num.reindex(num.abs().sort_values().index)
    fig = go.Figure(go.Bar(x=num.values, y=num.index, orientation="h",
                           marker_color=[VERDE if v > 0 else VERMELHO for v in num.values]))
    fig.update_layout(title="Coeficientes padronizados (verde = associação positiva; vermelho = negativa)", height=420)
    st.plotly_chart(fig, width="stretch")

    st.markdown("""
1. **Histórico de demanda** é de longe o fator principal: quem já tem demanda alta tende a continuar tendo.
2. **Porte do mercado industrial** (empregos industriais e número de empresas) vem em seguida, com efeito positivo.
3. **Capacidade** e **marketing** têm efeito positivo moderado. Ambos podem refletir decisões tomadas *por causa* da demanda esperada.
4. **Competição regional** é o principal fator negativo.
5. **Regional** e **segmento** pesam pouco depois de considerar as demais variáveis.
""")
    st.warning("**Associação ≠ causa.** Um peso positivo indica que a variável anda junto com uma demanda maior, não que aumentá-la cause mais demanda.")


def pg_previsoes():
    pred, apoio, alpha = previsoes_2026()
    etapa("Atividade 3: Previsões para 2026", f"Ridge v1 retreinado com **todo o histórico (2020–2025)** (α = {alpha:.0f}) "
          "e aplicado ao `cenario_atual.csv`.", "ETAPA 2 · PREVISÕES")
    c1, c2, c3 = st.columns(3)
    c1.metric("Demanda total prevista 2026", f"{apoio.demanda_prevista.sum():,.0f}".replace(",", "."))
    c2.metric("Demanda real 2025", f"{apoio.demanda_ano_anterior.sum():,.0f}".replace(",", "."))
    c3.metric("Crescimento agregado", f"{apoio.demanda_prevista.sum() / apoio.demanda_ano_anterior.sum() - 1:+.1%}")

    st.download_button("⬇️ Baixar predicoes.csv", pred.to_csv(index=False).encode("utf-8"), "predicoes.csv", "text/csv",
                       type="primary")

    t1, t2, t3 = st.tabs(["Ranking por unidade", "Por Regional", "Maior crescimento previsto"])
    with t1:
        n = st.slider("Quantas unidades exibir", 10, 216, 20)
        top = apoio.head(n)
        fig = px.bar(top.iloc[::-1], x="demanda_prevista", y="unidade", orientation="h", color="regional",
                     hover_data=["segmento_predominante", "demanda_ano_anterior"], height=max(400, n * 22))
        fig.update_layout(title=f"Top {n} unidades: demanda prevista 2026", yaxis_title="")
        fig.update_yaxes(categoryorder="total ascending")
        st.plotly_chart(fig, width="stretch")
        filtro = st.multiselect("Filtrar Regionais", sorted(pred.regional.unique()))
        tabela = pred[pred.regional.isin(filtro)] if filtro else pred
        st.dataframe(tabela, hide_index=True, width="stretch")
    with t2:
        reg = (apoio.groupby("regional").agg(demanda_prevista=("demanda_prevista", "sum"), demanda_2025=("demanda_ano_anterior", "sum"))
               .assign(crescimento=lambda d: d.demanda_prevista / d.demanda_2025 - 1).sort_values("demanda_prevista", ascending=False))
        fig = px.bar(reg.reset_index(), x="regional", y="demanda_prevista", color="crescimento",
                     color_continuous_scale="RdYlGn", title="Demanda prevista 2026 por Regional (cor = crescimento vs 2025)")
        st.plotly_chart(fig, width="stretch")
        st.caption("Todas as Regionais têm 8 unidades, então o ranking pela soma é igual ao ranking pela média.")
        st.dataframe(reg.style.format({"demanda_prevista": "{:,.0f}", "demanda_2025": "{:,.0f}", "crescimento": "{:+.1%}"}),
                     width="stretch")
    with t3:
        cres = apoio.sort_values("crescimento_previsto", ascending=False).head(15)
        st.dataframe(cres[["regional", "unidade", "segmento_predominante", "demanda_ano_anterior", "demanda_prevista",
                           "crescimento_previsto"]].style.format({"crescimento_previsto": "{:+.1%}"}),
                     hide_index=True, width="stretch")
        st.caption("Unidades fora do topo em volume, mas com maior crescimento previsto: possíveis oportunidades emergentes.")


def pg_conclusoes():
    pred, apoio, _ = previsoes_2026()
    r = modelagem()["resultados"].query("período == '2024–2025'").set_index("modelo")
    reg = apoio.groupby("regional")["demanda_prevista"].sum().sort_values(ascending=False)
    t5 = pred.head(5)
    etapa("Atividade 4: Conclusões para o negócio", "Em até 5 tópicos, em linguagem simples.", "ETAPA 2 · CONCLUSÕES")
    unidades = ", ".join(f"**{u}** (≈ {d:,})".replace(",", ".") for u, d in zip(t5.unidade, t5.demanda_prevista))
    topicos = [
        ("📍 Onde está a maior demanda prevista",
         f"As unidades {unidades} lideram 2026. Entre as Regionais, **{reg.index[0]}, {reg.index[1]} e {reg.index[2]}** somam as maiores demandas previstas."),
        ("🔎 O que mais influencia a previsão",
         "O **histórico de demanda** da unidade é o fator principal, seguido pelo **porte do mercado industrial** (empregos industriais e "
         "número de empresas). Capacidade e marketing têm influência positiva moderada; a **competição regional**, negativa. São fatores "
         "*associados*, não necessariamente causas."),
        ("✅ Confiabilidade",
         f"Nos anos de teste, o modelo errou ≈ {r.loc['Ridge v1', 'WAPE']:.0%} da demanda, contra ≈ {r.loc['Baseline (persistência)', 'WAPE']:.0%} "
         f"da regra \"repetir o ano anterior\" (**{1 - r.loc['Ridge v1', 'MAE'] / r.loc['Baseline (persistência)', 'MAE']:.0%} menos erro**), e "
         "acertou 18 das 20 maiores unidades. Serve para **priorizar**, não para dimensionar investimentos com precisão."),
        ("💡 Recomendação de negócio",
         f"Priorizar as unidades e Regionais do topo ({reg.index[0]}, {reg.index[1]}, {reg.index[2]}) para **aprofundamento da análise de "
         "oportunidade** (capacidade real, custos e viabilidade) **antes** de definir investimentos. Acompanhar também as unidades de "
         "maior crescimento previsto, como oportunidades emergentes."),
        ("⚠️ Limitações",
         "(a) a previsão depende dos indicadores econômicos de 2026 informados no cenário; (b) o modelo subestima levemente a demanda; "
         "(c) a base não permite comparar demanda e capacidade, então **não indica sozinha onde falta capacidade**; (d) a demanda vem "
         "desacelerando e o modelo deve ser retreinado a cada ano."),
    ]
    for titulo, texto in topicos:
        with st.container(border=True):
            st.markdown(f"#### {titulo}")
            st.markdown(texto)


def pg_entregaveis():
    etapa("Entregáveis: previsto × entregue", "Tudo o que a prova pedia e o que foi desenvolvido.", "ENCERRAMENTO")
    st.markdown("""
| Etapa | Previsto na prova | Entregue | Status |
|---|---|---|---|
| **1: Uso de IA** | `prompts_ia.md`: prompt inicial | Seção 1 do `prompts_ia.md` | ✅ |
| | Pelo menos 2 iterações relevantes | Iterações 1 e 2, com diagnóstico do que motivou cada mudança | ✅ |
| | Prompt final | Seção 3: roteiro enxuto em 6 etapas | ✅ |
| | Avaliação crítica (≤ 300 palavras) | Seção 4 (294 palavras) | ✅ |
| | Orientar a IA nas 8 atividades | `ETAPA1.md` com as 8 respostas ancoradas nos dados | ✅ |
| **2: Atividade 1** | 1 baseline + 1 modelo, com justificativa, divisão e métrica | Persistência + Ridge (seções 3–4 do notebook) | ✅ |
| **2: Atividade 2** | Comparação com o baseline e resposta sobre a suficiência | MAE/WAPE, ranking, overfitting e resposta simples (seção 5) | ✅ |
| **2: Atividade 3** | `predicoes.csv` ordenado (maior → menor) | 216 unidades: `regional`, `unidade`, `demanda_prevista` | ✅ |
| **2: Atividade 4** | Até 5 tópicos de conclusão | Seção 8 do notebook e página *Conclusões* | ✅ |
| **2: Documentação** | — | `ETAPA2.md` com o registro das 4 atividades (mesmo formato do `ETAPA1.md`) | ✅ |
| **2: Notebook** | `analise_preditiva.ipynb`: preparação, treino, avaliação, interpretação | Notebook executado, 104 células, do entendimento dos dados às previsões | ✅ |
| **Extra** | — | Este app Streamlit, que demonstra a evolução do projeto | ➕ |
| **Extra** | — | `README.md` com estrutura, execução e mapa de entregáveis | ➕ |
""")
    arquivos = ["prompts_ia.md", "ETAPA1.md", "ETAPA2.md", "analise_preditiva.ipynb", "predicoes.csv", "README.md"]
    cols = st.columns(len(arquivos))
    for col, nome in zip(cols, arquivos):
        caminho = A.RAIZ / nome
        if caminho.exists():
            col.download_button(nome, caminho.read_bytes(), nome, width="stretch")


# =========================================================================== navegação
PAGINAS = {
    "Projeto": [st.Page(pg_inicio, title="Apresentação", icon="🏠", default=True)],
    "Etapa 1: IA e dados": [
        st.Page(pg_prompts, title="Uso de IA (prompts)", icon="🤖", url_path="prompts"),
        st.Page(pg_estrutura, title="2.1 Estrutura dos dados", icon="🗂️", url_path="estrutura"),
        st.Page(pg_qualidade, title="2.2 Qualidade dos dados", icon="🧹", url_path="qualidade"),
        st.Page(pg_correlacao, title="2.3 Correlação", icon="🔗", url_path="correlacao"),
        st.Page(pg_etapa1, title="Respostas da Etapa 1", icon="📝", url_path="etapa1"),
    ],
    "Etapa 2: Modelagem": [
        st.Page(pg_modelagem, title="Modelagem (Ativ. 1)", icon="⚙️", url_path="modelagem"),
        st.Page(pg_avaliacao, title="Avaliação (Ativ. 2)", icon="📏", url_path="avaliacao"),
        st.Page(pg_interpretacao, title="Interpretação", icon="🔎", url_path="interpretacao"),
        st.Page(pg_previsoes, title="Previsões 2026 (Ativ. 3)", icon="📈", url_path="previsoes"),
        st.Page(pg_conclusoes, title="Conclusões (Ativ. 4)", icon="💡", url_path="conclusoes"),
    ],
    "Encerramento": [st.Page(pg_entregaveis, title="Entregáveis", icon="📦", url_path="entregaveis")],
}
if __name__ == "__main__":
    st.logo(str(A.RAIZ / "assets" / "logo_sesi.png"), size="large")
    st.sidebar.markdown("### 📈 Market Insights\nPrevisão de demanda por unidade")
    st.markdown("## Avaliação Técnica Francisco Costa Carneiro")
    st.navigation(PAGINAS).run()
    st.sidebar.caption("Modelo: Ridge (log) · Teste: 2024–2025 · Fonte: analise_preditiva.ipynb")
