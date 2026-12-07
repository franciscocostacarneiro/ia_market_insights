"""Lógica analítica do projeto, extraída de analise_preditiva.ipynb.

Mesmas regras do notebook: divisão por ano (2020–2023 treino / 2024–2025 teste),
pré-processamento dentro de Pipeline ajustado só no treino, alvo em log(demanda).
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler
from statsmodels.stats.outliers_influence import variance_inflation_factor

RAIZ = Path(__file__).resolve().parents[1]
SEMENTE = 42
ANO_CORTE = 2023
ALVO = "demanda"

VAR_LOG = ["demanda_ano_anterior", "pib_industrial", "num_empresas", "empregos_industriais",
           "investimento_marketing", "capacidade_atendimento"]
VAR_LIN = ["crescimento_pib_pct", "taxa_desemprego_pct", "indice_competicao", "indice_maturidade_digital"]
VAR_EXTRA_D3 = ["atendimentos_ano_anterior", "receita_ano_anterior"]
VAR_CAT = ["regional", "segmento_predominante"]
NUMERICAS = ["pib_industrial", "crescimento_pib_pct", "num_empresas", "empregos_industriais",
             "taxa_desemprego_pct", "atendimentos_ano_anterior", "receita_ano_anterior",
             "capacidade_atendimento", "investimento_marketing", "indice_competicao",
             "indice_maturidade_digital", "demanda_ano_anterior"]

DICIONARIO = {
    "ano": "Ano de referência", "regional": "Departamento Regional", "unidade": "Unidade analisada",
    "segmento_predominante": "Segmento industrial predominante", "pib_industrial": "PIB industrial da região",
    "crescimento_pib_pct": "Crescimento percentual do PIB", "num_empresas": "Quantidade de empresas industriais",
    "empregos_industriais": "Quantidade de empregos industriais", "taxa_desemprego_pct": "Taxa de desemprego",
    "atendimentos_ano_anterior": "Atendimentos no período anterior", "receita_ano_anterior": "Receita do período anterior",
    "capacidade_atendimento": "Capacidade disponível", "investimento_marketing": "Investimento em divulgação",
    "indice_competicao": "Índice de competição regional", "indice_maturidade_digital": "Índice de maturidade digital",
    "demanda_ano_anterior": "Demanda do período anterior", "demanda": "Demanda do período atual (ALVO)",
}

NOMES_AMIGAVEIS = {
    "demanda_ano_anterior": "Histórico de demanda", "empregos_industriais": "Empregos industriais",
    "num_empresas": "Número de empresas", "pib_industrial": "PIB industrial",
    "capacidade_atendimento": "Capacidade de atendimento", "investimento_marketing": "Investimento em marketing",
    "crescimento_pib_pct": "Crescimento do PIB (%)", "taxa_desemprego_pct": "Taxa de desemprego",
    "indice_competicao": "Competição regional", "indice_maturidade_digital": "Maturidade digital",
    "regional": "Regional", "segmento_predominante": "Segmento",
}


# --------------------------------------------------------------------------- dados
def carregar_dados():
    hist = pd.read_csv(RAIZ / "dados" / "historico_unidades.csv")
    cen = pd.read_csv(RAIZ / "dados" / "cenario_atual.csv")
    return hist, cen


def volumetria(hist, cen):
    return pd.DataFrame({
        "linhas": [hist.shape[0], cen.shape[0]], "colunas": [hist.shape[1], cen.shape[1]],
        "anos": [f"{hist.ano.min()}–{hist.ano.max()}", str(cen.ano.min())],
        "regionais": [hist.regional.nunique(), cen.regional.nunique()],
        "unidades": [hist.unidade.nunique(), cen.unidade.nunique()],
    }, index=["histórico", "cenário"])


def info_colunas(hist, cen):
    return pd.DataFrame({
        "descrição": pd.Series(DICIONARIO), "tipo": hist.dtypes.astype(str),
        "não nulos": hist.notna().sum(), "no cenário": [c in cen.columns for c in hist.columns],
    })


# --------------------------------------------------------------------------- qualidade
def ausentes(df):
    n = df.isna().sum()
    return pd.DataFrame({"ausentes": n, "pct": n / len(df)}).query("ausentes > 0")


def com_derivadas(hist):
    h = hist.sort_values(["unidade", "ano"]).copy()
    g = h.groupby("unidade")
    h["demanda_t_menos_1"] = g["demanda"].shift(1)
    h["pib_var_calc"] = g["pib_industrial"].pct_change() * 100
    h["crescimento_demanda"] = h["demanda"] / h["demanda_ano_anterior"] - 1
    return h


def checagens_qualidade(hist, cen):
    h = com_derivadas(hist)
    v = h.dropna(subset=["demanda_t_menos_1"])
    x = h.dropna(subset=["pib_var_calc", "crescimento_pib_pct"])
    d25 = hist.query("ano == 2025").set_index("unidade")["demanda"]
    return {
        "linhas_duplicadas": int(hist.duplicated().sum()),
        "chave_duplicada": int(hist.duplicated(["unidade", "ano"]).sum()),
        "linhas_com_ausente": int(hist.isna().any(axis=1).sum()),
        "ausentes_cenario": int(cen.isna().sum().sum()),
        "lag_integro": float((v["demanda_ano_anterior"] == v["demanda_t_menos_1"]).mean()),
        "cenario_lag_2025": float((cen.set_index("unidade")["demanda_ano_anterior"] == d25).mean()),
        "corr_pib": float(x["pib_var_calc"].corr(x["crescimento_pib_pct"])),
        "demanda_acima_capacidade": float((hist["demanda"] > hist["capacidade_atendimento"]).mean()),
        "mkt_maior_receita": int((hist["investimento_marketing"] > hist["receita_ano_anterior"]).sum()),
        "unidades_novas": len(set(cen.unidade) - set(hist.unidade)),
    }


def contar_outliers_iqr(serie, k=1.5):
    q1, q3 = serie.quantile([0.25, 0.75]); iqr = q3 - q1
    return int(((serie < q1 - k * iqr) | (serie > q3 + k * iqr)).sum())


def tabela_outliers(hist):
    cols = NUMERICAS + [ALVO]
    return pd.DataFrame({
        "assimetria": hist[cols].skew(),
        "outliers (IQR)": [contar_outliers_iqr(hist[c].dropna()) for c in cols],
        "outliers (IQR em log)": [contar_outliers_iqr(np.log1p(hist[c].dropna().clip(lower=0))) for c in cols],
    }).sort_values("assimetria", ascending=False)


def evolucao_anual(hist):
    h = com_derivadas(hist)
    return h.groupby("ano").agg(
        demanda_media=("demanda", "mean"), crescimento_medio=("crescimento_demanda", "mean"),
        crescimento_mediano=("crescimento_demanda", "median"), pib_cresc_medio=("crescimento_pib_pct", "mean"))


def compatibilidade(hist, cen):
    comp = pd.DataFrame({"hist_min": hist[NUMERICAS].min(), "hist_max": hist[NUMERICAS].max(),
                         "cen_min": cen[NUMERICAS].min(), "cen_max": cen[NUMERICAS].max()})
    comp["cenário acima do máx. histórico"] = [(cen[c] > hist[c].max()).sum() for c in NUMERICAS]
    return comp


# --------------------------------------------------------------------------- correlação
def correlacoes(hist):
    h = com_derivadas(hist)
    h["cresc_log"] = np.log(h["demanda"]) - np.log(h["demanda_ano_anterior"])
    matriz = h[NUMERICAS + [ALVO]].corr(method="spearman")
    rec = h.query("ano >= 2022")
    assoc = pd.DataFrame({
        "com demanda (nível)": h[NUMERICAS].corrwith(h["demanda"], method="spearman"),
        "com crescimento (todos os anos)": h[NUMERICAS].corrwith(h["cresc_log"], method="spearman"),
        "com crescimento (2022–2025)": rec[NUMERICAS].corrwith(rec["cresc_log"], method="spearman"),
    }).sort_values("com demanda (nível)", ascending=False)
    return matriz, assoc


def vif(hist):
    cols = ["pib_industrial", "num_empresas", "empregos_industriais", "receita_ano_anterior",
            "atendimentos_ano_anterior", "demanda_ano_anterior", "investimento_marketing", "capacidade_atendimento"]
    X = np.log1p(hist[cols].dropna()); X = (X - X.mean()) / X.std(); X["const"] = 1.0
    return pd.Series([variance_inflation_factor(X.values, i) for i in range(len(cols))],
                     index=cols, name="VIF").sort_values(ascending=False)


# --------------------------------------------------------------------------- modelagem
def winsorizar_marketing(df, limite):
    df = df.copy()
    df["investimento_marketing"] = df["investimento_marketing"].clip(upper=limite)
    return df


def montar_pipeline(modelo, var_log=VAR_LOG):
    log_pipe = Pipeline([("imp", SimpleImputer(strategy="median")),
                         ("log", FunctionTransformer(np.log1p, feature_names_out="one-to-one")),
                         ("esc", StandardScaler())])
    lin_pipe = Pipeline([("imp", SimpleImputer(strategy="median")), ("esc", StandardScaler())])
    pre = ColumnTransformer([
        ("log", log_pipe, var_log), ("lin", lin_pipe, VAR_LIN),
        ("cat", OneHotEncoder(drop="first", handle_unknown="ignore", sparse_output=False), VAR_CAT),
    ])
    return Pipeline([("pre", pre), ("modelo", modelo)])


def folds_temporais(df, anos_validacao):
    idx = np.arange(len(df))
    return [(idx[df["ano"].values < a], idx[df["ano"].values == a]) for a in anos_validacao]


def avaliar(nome, real, previsto, rotulo):
    erro = np.asarray(real) - np.asarray(previsto)
    return {"modelo": nome, "período": rotulo, "MAE": np.abs(erro).mean(),
            "WAPE": np.abs(erro).sum() / np.sum(real), "viés": erro.mean()}


def qualidade_ranking(df, previsto, ano=2025, top=20):
    m = (df["ano"] == ano).values
    real, prev = df.loc[m, "demanda"].values, np.asarray(previsto)[m]
    acerto = len(set(np.argsort(-real)[:top]) & set(np.argsort(-prev)[:top])) / top
    return spearmanr(real, prev).statistic, acerto


def importancia_permutacao(modelo, df, colunas, repeticoes=20):
    rng = np.random.default_rng(SEMENTE)
    mae_base = np.abs(df["demanda"] - np.exp(modelo.predict(df))).mean()
    res = {}
    for col in colunas:
        aum = []
        for _ in range(repeticoes):
            emb = df.copy(); emb[col] = rng.permutation(emb[col].values)
            aum.append(np.abs(df["demanda"] - np.exp(modelo.predict(emb))).mean() - mae_base)
        res[col] = np.mean(aum)
    return pd.Series(res).sort_values(ascending=False)


def executar_modelagem(hist):
    """Reproduz as seções 3 a 6 do notebook. Retorna um dicionário com tudo que o app exibe."""
    treino = hist[hist["ano"] <= ANO_CORTE].copy()
    teste = hist[hist["ano"] > ANO_CORTE].copy()
    limite = treino["investimento_marketing"].quantile(0.99)
    ajustes = (int((treino.investimento_marketing > limite).sum()), int((teste.investimento_marketing > limite).sum()))
    treino, teste = winsorizar_marketing(treino, limite), winsorizar_marketing(teste, limite)
    cv = folds_temporais(treino, (2022, 2023))
    y = np.log(treino["demanda"])
    alphas = {"modelo__alpha": np.logspace(-3, 3, 25)}

    modelos, previsoes, linhas = {}, {}, []

    def registrar(nome, prev):
        previsoes[nome] = prev
        linhas.append(avaliar(nome, teste["demanda"], prev, "2024–2025"))
        for a in (2024, 2025):
            m = (teste["ano"] == a).values
            linhas.append(avaliar(nome, teste.loc[m, "demanda"], prev[m], str(a)))

    registrar("Baseline (persistência)", teste["demanda_ano_anterior"].values.astype(float))

    b1 = GridSearchCV(montar_pipeline(Ridge()), alphas, cv=cv, scoring="neg_mean_absolute_error").fit(treino, y)
    modelos["Ridge v1"] = b1.best_estimator_
    registrar("Ridge v1", np.exp(b1.best_estimator_.predict(teste)))

    b2 = GridSearchCV(montar_pipeline(Ridge(), VAR_LOG + VAR_EXTRA_D3), alphas, cv=cv,
                      scoring="neg_mean_absolute_error").fit(treino, y)
    registrar("Ridge v2 (+atend., receita)", np.exp(b2.best_estimator_.predict(teste)))

    bg = GridSearchCV(montar_pipeline(HistGradientBoostingRegressor(random_state=SEMENTE)),
                      {"modelo__max_depth": [2, 3, 4], "modelo__learning_rate": [0.03, 0.1],
                       "modelo__max_iter": [200, 400]}, cv=cv, scoring="neg_mean_absolute_error").fit(treino, y)
    registrar("Gradient Boosting", np.exp(bg.best_estimator_.predict(teste)))

    ridge = modelos["Ridge v1"]
    treino_vs_teste = pd.DataFrame([
        avaliar("Ridge v1", treino["demanda"], np.exp(ridge.predict(treino)), "treino 2020–2023"),
        avaliar("Ridge v1", teste["demanda"], previsoes["Ridge v1"], "teste 2024–2025")])

    ranking = pd.DataFrame([(n, *qualidade_ranking(teste, p)) for n, p in previsoes.items()],
                           columns=["modelo", "Spearman 2025", "acerto top-20 2025"]).set_index("modelo")

    nomes = ridge.named_steps["pre"].get_feature_names_out()
    coef = pd.Series(ridge.named_steps["modelo"].coef_, index=nomes)

    return {
        "treino": treino, "teste": teste, "limite_mkt": limite, "ajustes_mkt": ajustes,
        "alpha_v1": b1.best_params_["modelo__alpha"], "params_gb": bg.best_params_,
        "resultados": pd.DataFrame(linhas), "previsoes": previsoes, "treino_vs_teste": treino_vs_teste,
        "ranking": ranking, "modelo": ridge, "coef": coef,
        "importancia": importancia_permutacao(ridge, teste, VAR_LOG + VAR_LIN + VAR_CAT),
    }


def prever_cenario(hist, cen):
    """Seção 7 do notebook: retreina com 2020–2025 e prevê 2026."""
    limite = hist["investimento_marketing"].quantile(0.99)
    h, c = winsorizar_marketing(hist, limite), winsorizar_marketing(cen, limite)
    busca = GridSearchCV(montar_pipeline(Ridge()), {"modelo__alpha": np.logspace(-3, 3, 25)},
                         cv=folds_temporais(h, (2024, 2025)), scoring="neg_mean_absolute_error")
    busca.fit(h, np.log(h["demanda"]))
    pred = (c[["regional", "unidade"]]
            .assign(demanda_prevista=np.exp(busca.best_estimator_.predict(c)).round().astype(int))
            .sort_values("demanda_prevista", ascending=False).reset_index(drop=True))
    apoio = pred.merge(cen[["unidade", "segmento_predominante", "demanda_ano_anterior"]], on="unidade")
    apoio["crescimento_previsto"] = apoio["demanda_prevista"] / apoio["demanda_ano_anterior"] - 1
    return pred, apoio, busca.best_params_["modelo__alpha"]
