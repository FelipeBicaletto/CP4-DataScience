"""
Aba "Análise de Dados" — parte principal do trabalho.

Análise das métricas operacionais dos 10 agentes de IA. A base é tratada como
um conjunto único: os agrupamentos (categoria, modo de operação) existem como
filtros e como cor, para que o próprio usuário chegue às suas conclusões, e não
como comparação imposta pelo autor.

Conceitos aplicados, por aula:
  * Aula 01 — tipos de variável, média, mediana, moda
  * Aula 03 — boxplot e outliers pela regra do DIQ
  * Aula 04 — amplitude, desvio médio, variância, desvio padrão, CV%, histograma
  * Aula 05 — medidas de associação e data storytelling
  * Aula 07 — estimação pontual e intervalar (intervalos de confiança)
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import charts
from utils.config import DATASET, DIMENSOES, METRICAS, PERGUNTAS_ANALISE
from utils.data import (
    NOTAS_QUALIDADE,
    carregar_dados,
    classificar_variaveis,
    formatar,
    metricas_numericas,
    numero,
    percentual,
    resumo_qualidade,
    rotulo,
    unidade,
)
from utils.stats import (
    detectar_outliers,
    forca_correlacao,
    ic_correlacao,
    ic_media,
    ic_proporcao,
    limites_outliers,
    medidas_centrais,
    medidas_dispersao,
    tabela_resumo,
)
from utils.style import cabecalho, interpretacao

cabecalho("Análise de Dados", DATASET["nome"])

df_completo = carregar_dados()

if df_completo.empty:
    st.warning(
        f"Base de dados não encontrada em `{DATASET['caminho']}`. "
        "Adicione o arquivo para habilitar a análise."
    )
    st.stop()


# ---------------------------------------------------------------------------
# Filtros — a mesma seleção vale para todas as sub-abas
# ---------------------------------------------------------------------------
def aplicar_filtros(df: pd.DataFrame) -> pd.DataFrame:
    """Filtros na barra lateral. Nenhum filtro pré-selecionado exclui agentes:
    a visão inicial é sempre a base completa."""
    with st.sidebar:
        st.subheader("Filtros da análise")

        selecionados = {}
        for coluna, nome in DIMENSOES.items():
            if coluna not in df or df[coluna].nunique() < 2:
                continue
            opcoes = sorted(df[coluna].dropna().unique())
            selecionados[coluna] = st.multiselect(nome, opcoes, default=opcoes)

        filtrado = df.copy()
        for coluna, escolhidos in selecionados.items():
            filtrado = filtrado[filtrado[coluna].isin(escolhidos)]

        # Recorte por confiabilidade do feedback: quantos votos o agente tem.
        max_votos = int(df["votos"].max())
        minimo = st.slider(
            "Mínimo de votos",
            0, max_votos, 0,
            help="Filtra agentes com pouca evidência de feedback. Útil para "
                 "checar se as conclusões sobrevivem sem as notas frágeis.",
        )
        filtrado = filtrado[filtrado["votos"] >= minimo]

        st.caption(f"**{len(filtrado)} de {len(df)}** agentes selecionados")

        if st.button("Limpar filtros", width="stretch"):
            st.rerun()

    return filtrado


df = aplicar_filtros(df_completo)

if df.empty:
    st.warning("Nenhum agente atende aos filtros selecionados. Ajuste os filtros na barra lateral.")
    st.stop()

NUMERICAS = metricas_numericas(df)


# ---------------------------------------------------------------------------
aba_visao, aba_desc, aba_dist, aba_rel, aba_ic, aba_conc = st.tabs(
    [
        "Visão geral",
        "Descritiva",
        "Distribuições",
        "Relações",
        "Intervalos de confiança",
        "Conclusões",
    ]
)


# ===========================================================================
# 1. VISÃO GERAL
# ===========================================================================
with aba_visao:
    st.subheader("Sobre a base")
    st.write(DATASET["descricao"])
    st.caption(f"Fonte: {DATASET['fonte']}")

    # Empilhado, não em colunas: os dois blocos têm alturas muito diferentes e
    # lado a lado deixariam um vazio grande sob o texto mais curto.
    st.markdown("**Por que essa base**")
    st.write(DATASET["contexto_profissional"])

    st.markdown("**Perguntas que a análise responde**")
    for pergunta in PERGUNTAS_ANALISE:
        st.markdown(f"- {pergunta}")

    st.divider()

    # KPIs no topo: o que o leitor precisa saber em 5 segundos.
    st.subheader("Visão geral do conjunto")
    k1, k2, k3, k4, k5 = st.columns(5, gap="small")
    k1.metric("Agentes", len(df))
    k2.metric("Tarefas entregues", formatar(df["tarefas"].sum(), "tarefas"))
    k3.metric("Custo real total", formatar(df["custo_real"].sum(), "custo_real"))
    k4.metric("Economia de cache", formatar(
        (1 - df["custo_real"].sum() / df["custo_estimado"].sum()) * 100, "economia_cache"))
    k5.metric("Aprovação média", formatar(df["aprovacao_ponderada"].mean(), "aprovacao_ponderada"))

    interpretacao(
        f"Os {len(df)} agentes entregaram **{formatar(df['tarefas'].sum(), 'tarefas')} tarefas** "
        f"por **{formatar(df['custo_real'].sum(), 'custo_real')}**, o que dá "
        f"**{formatar(df['tarefas'].sum() / df['custo_real'].sum(), 'tarefas_por_dolar')} tarefas por dólar** "
        f"no agregado. O reaproveitamento de cache respondeu por "
        f"{formatar((1 - df['custo_real'].sum() / df['custo_estimado'].sum()) * 100, 'economia_cache')} "
        "de economia sobre o preço de tabela — sem ele, a operação custaria "
        f"{formatar(df['custo_estimado'].sum(), 'custo_estimado')}."
    )

    st.divider()

    st.subheader("Tipos de variável")
    st.caption(
        "Cada tipo de dado exige tratamento e gráfico diferentes — esta tabela "
        "justifica as escolhas feitas nas abas seguintes."
    )
    st.dataframe(classificar_variaveis(df), hide_index=True, width="stretch")

    st.divider()

    st.subheader("Qualidade dos dados")
    col_q1, col_q2 = st.columns([1.2, 1])
    with col_q1:
        st.dataframe(resumo_qualidade(df), width="stretch")
    with col_q2:
        st.markdown("**Ressalvas da coleta**")
        for nota in NOTAS_QUALIDADE:
            st.markdown(f"- {nota}")

    with st.expander("Ver base completa"):
        st.dataframe(df, hide_index=True, width="stretch")


# ===========================================================================
# 2. ESTATÍSTICA DESCRITIVA
# ===========================================================================
with aba_desc:
    st.subheader("Medidas de posição central e dispersão")

    metrica = st.selectbox(
        "Métrica em análise",
        NUMERICAS,
        format_func=rotulo,
        index=NUMERICAS.index("tarefas") if "tarefas" in NUMERICAS else 0,
        help="Todas as medidas abaixo se referem à métrica escolhida.",
    )
    st.caption(METRICAS.get(metrica, {}).get("ajuda", ""))

    centrais = medidas_centrais(df[metrica])
    dispersao_ = medidas_dispersao(df[metrica])

    if not centrais:
        st.info("Sem dados suficientes para esta métrica com os filtros atuais.")
    else:
        c1, c2, c3 = st.columns(3, gap="small")
        c1.metric("Média", formatar(centrais["Média"], metrica))
        c2.metric("Mediana", formatar(centrais["Mediana"], metrica))
        c3.metric("Moda", formatar(centrais["Moda"], metrica))

        d1, d2, d3, d4 = st.columns(4, gap="small")
        d1.metric("Desvio padrão", formatar(dispersao_["Desvio padrão"], metrica))
        d2.metric("CV (%)", percentual(dispersao_["CV (%)"]),
                  help="Desvio padrão como % da média — permite comparar dispersão entre métricas de escalas diferentes")
        d3.metric("Amplitude", formatar(dispersao_["Amplitude"], metrica))
        d4.metric("DIQ", formatar(dispersao_["DIQ"], metrica),
                  help="Distância entre Q1 e Q3 — o tamanho da caixa do boxplot")

        # Leitura automática de assimetria a partir de média vs. mediana.
        media, mediana = centrais["Média"], centrais["Mediana"]
        cv = dispersao_["CV (%)"]
        if mediana and abs(media - mediana) / max(abs(mediana), 1e-9) > 0.15:
            direcao = "acima" if media > mediana else "abaixo"
            assimetria = (
                f"A média está bem **{direcao}** da mediana "
                f"({formatar(media, metrica)} contra {formatar(mediana, metrica)}), "
                f"sinal de distribuição assimétrica: poucos agentes com valores "
                f"{'muito altos' if media > mediana else 'muito baixos'} puxam a média. "
                "Nesse caso a **mediana representa melhor** o agente típico."
            )
        else:
            assimetria = (
                f"Média ({formatar(media, metrica)}) e mediana "
                f"({formatar(mediana, metrica)}) estão próximas — distribuição "
                "razoavelmente simétrica, e a média é uma boa representante do conjunto."
            )

        leitura_cv = (
            "dispersão altíssima: os agentes são muito heterogêneos nesta métrica"
            if cv > 100 else
            "dispersão alta: há diferenças relevantes entre os agentes"
            if cv > 50 else
            "dispersão moderada"
            if cv > 20 else
            "dispersão baixa: os agentes se comportam de forma parecida"
        )
        interpretacao(f"{assimetria} O CV de **{percentual(cv)}** indica {leitura_cv}.")

        st.markdown("**Todas as medidas**")
        tabela = pd.DataFrame(
            {"Valor": {**centrais, **dispersao_}}
        ).drop(index=["n"], errors="ignore")
        tabela["Valor"] = [
            formatar(v, metrica) if k not in ("CV (%)",) else percentual(v)
            for k, v in zip(tabela.index, tabela["Valor"])
        ]
        st.dataframe(tabela, width="stretch")

    st.divider()

    # Ranking por CV%: qual agente é mais previsível não se responde com média.
    st.subheader("Consistência entre métricas (CV%)")
    st.caption(
        "O coeficiente de variação é adimensional, então permite comparar a "
        "dispersão de métricas com escalas completamente diferentes."
    )

    cvs = []
    for coluna in NUMERICAS:
        medidas = medidas_dispersao(df[coluna])
        centro = medidas_centrais(df[coluna])
        if medidas and not pd.isna(medidas.get("CV (%)")):
            cvs.append({
                "Métrica": rotulo(coluna),
                "Média": formatar(centro["Média"], coluna),
                "Desvio padrão": formatar(medidas["Desvio padrão"], coluna),
                "CV (%)": round(medidas["CV (%)"], 1),
            })

    cv_df = pd.DataFrame(cvs).sort_values("CV (%)", ascending=False)
    col_cv1, col_cv2 = st.columns([1, 1])
    with col_cv1:
        st.dataframe(cv_df, hide_index=True, width="stretch", height=420)
    with col_cv2:
        if not cv_df.empty:
            fig = go.Figure(
                go.Bar(
                    x=cv_df["CV (%)"],
                    y=cv_df["Métrica"],
                    orientation="h",
                    marker=dict(color=charts.AZUL, cornerradius=4),
                    text=[percentual(v, 0) for v in cv_df["CV (%)"]],
                    textposition="outside",
                    textfont=dict(color=charts.TEXTO_SECUNDARIO, size=11),
                    hovertemplate="<b>%{y}</b><br>CV: %{x:.1f}%<extra></extra>",
                )
            )
            fig.update_layout(title="Variabilidade por métrica", xaxis_title="CV (%)", bargap=0.3)
            fig.update_xaxes(range=[0, cv_df["CV (%)"].max() * 1.2])
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(charts.aplicar_tema(fig, altura=420, legenda=False), width="stretch")

    if not cv_df.empty:
        mais, menos = cv_df.iloc[0], cv_df.iloc[-1]
        interpretacao(
            f"**{mais['Métrica']}** é a métrica mais desigual do conjunto "
            f"(CV {percentual(mais['CV (%)'], 0)}) e **{menos['Métrica']}** a mais homogênea "
            f"(CV {percentual(menos['CV (%)'], 0)}). Métricas com CV muito alto não devem ser "
            "resumidas por uma média — ela esconde justamente a diferença que importa."
        )

    st.divider()

    st.subheader("Variáveis qualitativas")
    st.caption("Frequência e proporção das categorias — Aula 01.")
    cols = st.columns(len([c for c in DIMENSOES if c in df]))
    for col, (coluna, nome) in zip(cols, [(c, n) for c, n in DIMENSOES.items() if c in df]):
        with col:
            freq = df[coluna].value_counts()
            tabela_freq = pd.DataFrame({
                nome: freq.index,
                "Freq.": freq.values,
                "%": (freq.values / len(df) * 100).round(1),
            })
            st.dataframe(tabela_freq, hide_index=True, width="stretch")


# ===========================================================================
# 3. DISTRIBUIÇÕES
# ===========================================================================
with aba_dist:
    st.subheader("Como os valores se distribuem")

    metrica_d = st.selectbox(
        "Métrica",
        NUMERICAS,
        format_func=rotulo,
        index=NUMERICAS.index("custo_real") if "custo_real" in NUMERICAS else 0,
        key="metrica_dist",
    )
    st.caption(METRICAS.get(metrica_d, {}).get("ajuda", ""))

    serie = df[metrica_d].dropna()

    if len(serie) < 3:
        st.info("Poucos dados para analisar a distribuição com os filtros atuais.")
    else:
        col_h, col_b = st.columns(2)

        # Histograma: formato da distribuição (Aula 04).
        with col_h:
            fig_h = go.Figure(
                go.Histogram(
                    x=serie,
                    nbinsx=min(8, max(4, len(serie) // 2)),
                    marker=dict(color=charts.AZUL, line=dict(width=2, color=charts.SUPERFICIE)),
                    hovertemplate="faixa: %{x}<br>agentes: %{y}<extra></extra>",
                )
            )
            fig_h.add_vline(x=serie.mean(), line=dict(color=charts.LARANJA, width=2),
                            annotation_text="média", annotation_position="top right",
                            annotation_font=dict(color=charts.LARANJA, size=11))
            fig_h.add_vline(x=serie.median(), line=dict(color=charts.CINZA, width=2, dash="dot"),
                            annotation_text="mediana", annotation_position="top left",
                            annotation_font=dict(color=charts.TEXTO_SECUNDARIO, size=11))
            fig_h.update_layout(title=f"Histograma — {rotulo(metrica_d)}",
                                xaxis_title=f"{rotulo(metrica_d)} ({unidade(metrica_d)})",
                                yaxis_title="agentes")
            st.plotly_chart(charts.aplicar_tema(fig_h, legenda=False), width="stretch")

        # Boxplot: cinco números e outliers pela regra do DIQ (Aula 03).
        with col_b:
            fig_b = go.Figure(
                go.Box(
                    x=serie,
                    name="",
                    boxpoints="all",
                    jitter=0.4,
                    pointpos=-1.6,
                    marker=dict(color=charts.AZUL, size=8,
                                line=dict(width=2, color=charts.SUPERFICIE)),
                    line=dict(color=charts.AZUL, width=2),
                    fillcolor="rgba(42,120,214,0.12)",
                    customdata=df.dropna(subset=[metrica_d])["agente"],
                    hovertemplate="<b>%{customdata}</b><br>%{x}<extra></extra>",
                )
            )
            fig_b.update_layout(title=f"Boxplot — {rotulo(metrica_d)}",
                                xaxis_title=f"{rotulo(metrica_d)} ({unidade(metrica_d)})")
            fig_b.update_yaxes(showticklabels=False, showgrid=False)
            st.plotly_chart(charts.aplicar_tema(fig_b, legenda=False), width="stretch")

        # Leitura do formato a partir do posicionamento dos quartis.
        medidas_d = medidas_dispersao(df[metrica_d])
        q1, q3, mediana_d = medidas_d["Q1"], medidas_d["Q3"], serie.median()
        cauda_esq, cauda_dir = mediana_d - q1, q3 - mediana_d
        if cauda_dir > cauda_esq * 1.5:
            formato = "**assimétrica à direita**: a metade superior dos agentes está muito mais espalhada que a inferior"
        elif cauda_esq > cauda_dir * 1.5:
            formato = "**assimétrica à esquerda**: a metade inferior é a mais dispersa"
        else:
            formato = "**aproximadamente simétrica** em torno da mediana"

        inf, sup = limites_outliers(df[metrica_d])
        interpretacao(
            f"A distribuição é {formato}. A caixa (DIQ = "
            f"{formatar(medidas_d['DIQ'], metrica_d)}) concentra os 50% centrais, "
            f"entre {formatar(q1, metrica_d)} e {formatar(q3, metrica_d)}. "
            f"Pela regra de 1,5×DIQ, valores fora do intervalo "
            f"[{formatar(inf, metrica_d)} — {formatar(sup, metrica_d)}] são outliers."
        )

        st.divider()

        # Outliers com hipótese de causa, não apenas apontados.
        st.subheader("Outliers")
        outliers = detectar_outliers(df, metrica_d)

        if outliers.empty:
            st.success(
                f"Nenhum outlier em **{rotulo(metrica_d)}** pela regra do DIQ — "
                "todos os agentes estão dentro dos limites do boxplot."
            )
        else:
            st.dataframe(
                outliers.rename(columns={metrica_d: rotulo(metrica_d)}),
                hide_index=True, width="stretch",
            )
            st.warning(
                "**Outlier não é erro a descartar.** Cada ponto fora da caixa "
                "precisa de uma hipótese de causa antes de qualquer decisão — "
                "remover um agente da análise só porque ele se destaca é "
                "justamente o erro que apaga o achado mais interessante.",
                icon="⚠️",
            )
            for _, linha in outliers.iterrows():
                agente = linha["agente"]
                dados_agente = df[df["agente"] == agente].iloc[0]
                st.markdown(
                    f"- **{agente}** ({dados_agente['categoria']} · "
                    f"{dados_agente['modo_operacao']}): "
                    f"{formatar(linha[metrica_d], metrica_d)}, "
                    f"{linha['x mediana']}× a mediana do conjunto."
                )

        st.divider()

        # Distribuição por grupo: disponível, não imposta.
        st.subheader("Distribuição por grupo")
        st.caption(
            "Os grupos aparecem como recorte opcional. Compare-os para verificar "
            "se o padrão do conjunto se mantém dentro de cada grupo."
        )
        dimensao = st.radio(
            "Agrupar por", [c for c in DIMENSOES if c in df],
            format_func=lambda c: DIMENSOES[c], horizontal=True, key="dim_dist",
        )

        fig_g = go.Figure()
        grupos = df.dropna(subset=[metrica_d]).groupby(dimensao, observed=True)
        for i, (grupo, dados) in enumerate(grupos):
            cor = charts.CORES_MODO.get(
                str(grupo), charts.CATEGORICA[i % len(charts.CATEGORICA)]
            )
            fig_g.add_trace(
                go.Box(
                    x=dados[metrica_d],
                    name=str(grupo),
                    boxpoints="all",
                    jitter=0.4,
                    marker=dict(color=cor, size=8, line=dict(width=2, color=charts.SUPERFICIE)),
                    line=dict(color=cor, width=2),
                    fillcolor="rgba(0,0,0,0)",
                    customdata=dados["agente"],
                    hovertemplate="<b>%{customdata}</b><br>%{x}<extra></extra>",
                )
            )
        fig_g.update_layout(
            title=f"{rotulo(metrica_d)} por {DIMENSOES[dimensao].lower()}",
            xaxis_title=f"{rotulo(metrica_d)} ({unidade(metrica_d)})",
        )
        st.plotly_chart(
            charts.aplicar_tema(fig_g, altura=max(300, 70 * df[dimensao].nunique() + 120)),
            width="stretch",
        )

        # Tabela ao lado do gráfico: cobre o caso de leitura sem cor.
        resumo_grupo = (
            df.groupby(dimensao, observed=True)[metrica_d]
            .agg(n="count", Média="mean", Mediana="median", **{"Desvio padrão": "std"})
            .round(2)
        )
        resumo_grupo["CV (%)"] = (
            resumo_grupo["Desvio padrão"] / resumo_grupo["Média"] * 100
        ).round(1)
        st.dataframe(resumo_grupo, width="stretch")


# ===========================================================================
# 4. RELAÇÕES ENTRE VARIÁVEIS
# ===========================================================================
with aba_rel:
    st.subheader("Medidas de associação")
    st.caption(
        "Correlação de Pearson entre as métricas. Correlação mede associação "
        "linear, não causalidade."
    )

    # Matriz de correlação — escala sequencial de uma cor por sinal, nunca arco-íris.
    metricas_corr = st.multiselect(
        "Métricas na matriz",
        NUMERICAS,
        default=[m for m in ["interacoes", "usuarios_unicos", "intensidade", "tarefas",
                             "custo_real", "aprovacao_ponderada", "votos"] if m in NUMERICAS],
        format_func=rotulo,
    )

    if len(metricas_corr) < 2:
        st.info("Selecione ao menos duas métricas para calcular a correlação.")
    else:
        corr = df[metricas_corr].corr(numeric_only=True)
        rotulos_corr = [rotulo(c) for c in corr.columns]

        fig_c = go.Figure(
            go.Heatmap(
                z=corr.values,
                x=rotulos_corr,
                y=rotulos_corr,
                zmin=-1, zmax=1,
                # Diverging: dois polos + cinza neutro no meio (sem hue no zero).
                colorscale=[
                    [0.0, "#0d366b"], [0.25, "#6da7ec"], [0.5, "#f0efec"],
                    [0.75, "#ef8b8a"], [1.0, "#a11f1e"],
                ],
                # %{z} em vez de text: respeita o separador decimal do layout.
                texttemplate="%{z:.2f}",
                textfont=dict(size=11),
                hovertemplate="%{y} × %{x}<br>r = %{z:.2f}<extra></extra>",
                colorbar=dict(title="r", thickness=12, len=0.7),
            )
        )
        fig_c.update_layout(title="Matriz de correlação")
        fig_c.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
        st.plotly_chart(charts.aplicar_tema(fig_c, altura=90 + 46 * len(corr), legenda=False),
                        width="stretch")

        # Pares mais fortes, sem repetir a diagonal nem espelhar.
        pares = (
            corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))
            .stack()
            .reset_index()
        )
        pares.columns = ["Métrica A", "Métrica B", "r"]
        pares["|r|"] = pares["r"].abs()
        pares = pares.sort_values("|r|", ascending=False)

        if not pares.empty:
            topo = pares.head(5).copy()
            topo["Métrica A"] = topo["Métrica A"].map(rotulo)
            topo["Métrica B"] = topo["Métrica B"].map(rotulo)
            topo["Força"] = topo["r"].map(forca_correlacao)
            topo["Sentido"] = np.where(topo["r"] > 0, "Direta", "Inversa")

            st.markdown("**Associações mais fortes**")
            st.dataframe(
                topo[["Métrica A", "Métrica B", "r", "Força", "Sentido"]].round(2),
                hide_index=True, width="stretch",
            )

            mais_forte = pares.iloc[0]
            ic_r = ic_correlacao(df[mais_forte["Métrica A"]], df[mais_forte["Métrica B"]])
            texto_ic = (
                f" O IC 95% do coeficiente vai de {ic_r['inferior']:.2f} a "
                f"{ic_r['superior']:.2f}"
                + (
                    " — como não inclui zero, a associação se sustenta apesar da amostra pequena."
                    if ic_r and (ic_r["inferior"] > 0 or ic_r["superior"] < 0)
                    else " — como inclui zero, a associação **não** se sustenta: "
                         "com apenas 10 agentes, esse r pode ser fruto do acaso."
                )
                if ic_r else ""
            )
            interpretacao(
                f"A associação mais forte é entre **{rotulo(mais_forte['Métrica A'])}** e "
                f"**{rotulo(mais_forte['Métrica B'])}** (r = {mais_forte['r']:.2f}, "
                f"{forca_correlacao(mais_forte['r'])}, "
                f"{'direta' if mais_forte['r'] > 0 else 'inversa'}).{texto_ic}"
            )

    st.divider()

    st.subheader("Dispersão entre duas métricas")
    col_x, col_y = st.columns(2)
    with col_x:
        eixo_x = st.selectbox("Eixo X", NUMERICAS, format_func=rotulo,
                              index=NUMERICAS.index("custo_real") if "custo_real" in NUMERICAS else 0)
    with col_y:
        eixo_y = st.selectbox("Eixo Y", NUMERICAS, format_func=rotulo,
                              index=NUMERICAS.index("tarefas") if "tarefas" in NUMERICAS else 1)

    if eixo_x == eixo_y:
        st.info("Escolha duas métricas diferentes.")
    else:
        fig_s = charts.dispersao(
            df.dropna(subset=[eixo_x, eixo_y]),
            eixo_x, eixo_y,
            rotulo(eixo_x), rotulo(eixo_y),
            f"{rotulo(eixo_y)} × {rotulo(eixo_x)}",
        )
        st.plotly_chart(fig_s, width="stretch")

        ic_par = ic_correlacao(df[eixo_x], df[eixo_y])
        if ic_par:
            inclui_zero = ic_par["inferior"] <= 0 <= ic_par["superior"]
            interpretacao(
                f"r = **{ic_par['r']:.2f}** ({forca_correlacao(ic_par['r'])}, "
                f"{'direta' if ic_par['r'] > 0 else 'inversa'}), n = {ic_par['n']}. "
                f"IC 95%: [{ic_par['inferior']:.2f} — {ic_par['superior']:.2f}]. "
                + (
                    "O intervalo cruza o zero, então essa relação **não é conclusiva** "
                    "nesta amostra — o sinal poderia até se inverter com mais agentes."
                    if inclui_zero else
                    "O intervalo não cruza o zero: a direção da relação é consistente "
                    "mesmo com apenas 10 agentes."
                )
            )
        st.caption(
            "Cor pelo modo de operação; passe o mouse para ver o agente e a categoria."
        )


# ===========================================================================
# 5. INTERVALOS DE CONFIANÇA
# ===========================================================================
with aba_ic:
    st.subheader("Estimação pontual e intervalar")
    st.write(
        "Uma média calculada sobre 10 agentes é uma **estimativa pontual** — a "
        "melhor aposta, não a verdade. O intervalo de confiança mostra a faixa "
        "onde o valor real provavelmente está, e sua largura revela o quanto a "
        "estimativa é confiável."
    )

    confianca = st.select_slider(
        "Nível de confiança", options=[0.90, 0.95, 0.99], value=0.95,
        format_func=lambda v: f"{v:.0%}",
    )

    st.divider()

    # --- IC para a média (t-Student) ---------------------------------------
    st.markdown("#### IC para a média do conjunto de agentes")
    metrica_ic = st.selectbox(
        "Métrica", NUMERICAS, format_func=rotulo,
        index=NUMERICAS.index("custo_por_tarefa") if "custo_por_tarefa" in NUMERICAS else 0,
        key="metrica_ic",
    )

    ic = ic_media(df[metrica_ic], confianca)
    if not ic:
        st.info("Amostra insuficiente para o intervalo com os filtros atuais.")
    else:
        c1, c2, c3, c4 = st.columns(4, gap="small")
        c1.metric("Estimativa pontual", formatar(ic["media"], metrica_ic))
        c2.metric("Limite inferior", formatar(ic["inferior"], metrica_ic))
        c3.metric("Limite superior", formatar(ic["superior"], metrica_ic))
        c4.metric("Erro padrão", formatar(ic["erro_padrao"], metrica_ic))

        interpretacao(
            f"Com **{confianca:.0%} de confiança**, a média de "
            f"**{rotulo(metrica_ic)}** dos agentes está entre "
            f"**{formatar(ic['inferior'], metrica_ic)}** e "
            f"**{formatar(ic['superior'], metrica_ic)}** "
            f"(estimativa pontual: {formatar(ic['media'], metrica_ic)}, n = {ic['n']}). "
            "Usamos a distribuição t-Student porque o desvio padrão da população "
            "é desconhecido e a amostra é pequena."
        )

        st.caption(
            "Nota: os 10 agentes são a população completa em operação hoje. O "
            "intervalo trata esse conjunto como amostra de um processo contínuo "
            "de criação de agentes — a leitura é 'onde tende a cair um próximo "
            "agente parecido', não incerteza sobre estes 10."
        )

    st.divider()

    # --- IC para proporções: o ponto forte da base -------------------------
    st.markdown("#### IC da taxa de aprovação de cada agente")
    st.write(
        "A aprovação de cada agente é uma **proporção** (votos que resolveram "
        "sobre o total). Agentes com poucos votos produzem intervalos larguíssimos: "
        "é a diferença entre uma nota medida e uma nota adivinhada."
    )

    com_votos = df[df["votos"] > 0].copy()
    if com_votos.empty:
        st.info("Nenhum agente com votos nos filtros atuais.")
    else:
        registros = []
        for _, linha in com_votos.iterrows():
            ic_p = ic_proporcao(int(linha["resolveu"]), int(linha["votos"]), confianca)
            if ic_p:
                registros.append({
                    "agente": linha["agente"],
                    "votos": int(linha["votos"]),
                    "proporcao": ic_p["proporcao"] * 100,
                    "inferior": ic_p["inferior"] * 100,
                    "superior": ic_p["superior"] * 100,
                    "amplitude": ic_p["amplitude"] * 100,
                })

        ics = pd.DataFrame(registros).sort_values("votos")

        fig_ic = charts.intervalo_confianca(
            ics["agente"].tolist(),
            ics["proporcao"].tolist(),
            ics["inferior"].tolist(),
            ics["superior"].tolist(),
            titulo=f"Aprovação com IC {confianca:.0%} (ordenado por nº de votos)",
            rotulo_x="Aprovação (%)",
            referencia=float(com_votos["aprovacao_bruta"].mean()),
            texto_referencia="média do conjunto",
        )
        st.plotly_chart(fig_ic, width="stretch")

        st.dataframe(
            ics.assign(
                Aprovação=lambda d: d["proporcao"].round(1),
                **{
                    "IC inferior": lambda d: d["inferior"].round(1),
                    "IC superior": lambda d: d["superior"].round(1),
                    "Largura do IC": lambda d: d["amplitude"].round(1),
                },
            )[["agente", "votos", "Aprovação", "IC inferior", "IC superior", "Largura do IC"]]
            .rename(columns={"agente": "Agente", "votos": "Votos"})
            .sort_values("Largura do IC", ascending=False),
            hide_index=True, width="stretch",
        )

        mais_largo = ics.loc[ics["amplitude"].idxmax()]
        mais_estreito = ics.loc[ics["amplitude"].idxmin()]
        interpretacao(
            f"**{mais_estreito['agente']}** tem {int(mais_estreito['votos'])} votos e "
            f"IC de apenas {mais_estreito['amplitude']:.0f} pontos "
            f"[{percentual(mais_estreito['inferior'], 0)} — {percentual(mais_estreito['superior'], 0)}] — "
            f"a nota é confiável. **{mais_largo['agente']}** tem "
            f"{int(mais_largo['votos'])} voto(s) e IC de {mais_largo['amplitude']:.0f} "
            f"pontos [{percentual(mais_largo['inferior'], 0)} — {percentual(mais_largo['superior'], 0)}]: "
            "a aprovação exibida no painel é praticamente **não informativa**. "
            "Comparar as duas notas de frente, como se valessem o mesmo, levaria "
            "a decisão errada — e é exatamente o que um ranking simples faria. "
            "Use o filtro *mínimo de votos* na barra lateral para ver as conclusões "
            "sem as notas frágeis."
        )

        st.caption(
            "Método de Wilson, não a aproximação normal: com n = 2 votos a "
            "aproximação normal devolveria limites fora de [0, 100]."
        )


# ===========================================================================
# 6. CONCLUSÕES
# ===========================================================================
with aba_conc:
    st.subheader("Quais agentes mais ajudam os desenvolvedores?")
    st.write(
        "A resposta depende da definição de 'ajudar mais' — e os dados apontam "
        "para agentes diferentes em cada definição. Os três recortes abaixo "
        "respondem a pergunta central por três critérios."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**Por volume entregue**")
        st.plotly_chart(
            charts.barras_ranking(df, "tarefas", "Tarefas", "tarefas"),
            width="stretch",
        )
    with col2:
        st.markdown("**Por eficiência de custo**")
        st.plotly_chart(
            charts.barras_ranking(
                df, "tarefas_por_dolar", "Tarefas por dólar", "tarefas/US$",
                formatador=lambda v: numero(v, 0),
            ),
            width="stretch",
        )
    with col3:
        st.markdown("**Por aprovação (com votos suficientes)**")
        confiaveis = df[df["votos"] >= 10]
        if confiaveis.empty:
            st.info("Nenhum agente com 10+ votos nos filtros atuais.")
        else:
            st.plotly_chart(
                charts.barras_ranking(
                    confiaveis, "aprovacao_bruta", "Aprovação bruta", "%",
                    formatador=lambda v: percentual(v, 0),
                ),
                width="stretch",
            )

    st.divider()

    st.subheader("Principais insights")
    # TODO: escrever 3 a 5 conclusões a partir do que os gráficos acima mostram,
    # amarrando cada uma a uma das perguntas da aba "Visão geral".
    st.write("...")

    st.subheader("Recomendações")
    # TODO: o que fazer com cada grupo de agentes (replicar, investigar, aposentar).
    st.write("...")

    st.subheader("Limitações e próximos passos")
    st.markdown(
        """
        - **Amostra de 10 agentes.** Suficiente para descrever o conjunto atual,
          pequena para generalizar: os intervalos de confiança são largos e
          qualquer correlação precisa ser lida com cautela.
        - **Recorte único no tempo.** A base é uma foto, não uma série. Não é
          possível dizer se a adoção de um agente está crescendo ou caindo —
          justamente a pergunta "virou hábito ou foi só novidade?".
        - **Feedback desbalanceado.** Metade dos agentes tem menos de 12 votos,
          e dois têm 2 ou menos. A aprovação desses casos é estimativa fraca.
        - **Valores arredondados na origem** para tokens e custo.
        - **Próximo passo:** acompanhar as mesmas métricas ao longo de semanas
          para separar novidade de hábito, e coletar mais feedback nos agentes
          com poucos votos antes de decidir sobre eles.
        """
    )
