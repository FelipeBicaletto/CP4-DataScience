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
from utils.layout import slot_filtros
from utils.stats import (
    detectar_outliers,
    forca_correlacao,
    ic_correlacao,
    ic_media,
    ic_proporcao,
    medidas_centrais,
    medidas_dispersao,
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
    a visão inicial é sempre a base completa.

    Desenhados no espaço que o `app.py` reservou entre a navegação e os links.
    """
    with slot_filtros():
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

        # Fecha o bloco de filtros, separando-o dos links do rodapé.
        st.divider()

    return filtrado


df = aplicar_filtros(df_completo)

if df.empty:
    st.warning("Nenhum agente atende aos filtros selecionados. Ajuste os filtros na barra lateral.")
    st.stop()

NUMERICAS = metricas_numericas(df)


# ---------------------------------------------------------------------------
# Quatro abas: as duas primeiras descrevem a base, as duas últimas respondem
# às perguntas da análise. Cada gráfico existe para responder uma pergunta.
aba_visao, aba_desc, aba_ajuda, aba_confianca = st.tabs(
    [
        "Visão geral",
        "Descritiva",
        "Quem mais ajuda",
        "O quanto confiar",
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
# 3. QUEM MAIS AJUDA
# Responde as perguntas 1, 2 e 3 da aba "Visão geral".
# ===========================================================================
with aba_ajuda:
    st.subheader("Quais agentes mais ajudam os desenvolvedores?")
    st.write(
        'Não existe uma resposta única: **"ajudar mais" pode ser volume '
        "entregue, custo-benefício ou aprovação de quem usou** — e cada "
        "critério aponta para agentes diferentes. Os três rankings abaixo "
        "respondem a mesma pergunta pelos três critérios."
    )

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.markdown("**Volume entregue**")
        st.plotly_chart(
            charts.barras_ranking(df, "tarefas", "Tarefas entregues", "tarefas"),
            width="stretch",
        )
    with col2:
        st.markdown("**Custo-benefício**")
        st.plotly_chart(
            charts.barras_ranking(
                df, "tarefas_por_dolar", "Tarefas por dólar", "tarefas/US$",
                formatador=lambda v: numero(v, 0),
            ),
            width="stretch",
        )
    with col3:
        st.markdown("**Aprovação de quem usou**")
        st.caption("Somente agentes com 10+ votos — ver a aba seguinte.")
        confiaveis = df[df["votos"] >= 10]
        if confiaveis.empty:
            st.info("Nenhum agente com 10+ votos nos filtros atuais.")
        else:
            st.plotly_chart(
                charts.barras_ranking(
                    confiaveis, "aprovacao_bruta", "Aprovação", "%",
                    formatador=lambda v: percentual(v, 0),
                ),
                width="stretch",
            )

    # Leitura automática: quem lidera cada critério e se é o mesmo agente.
    lider_volume = df.loc[df["tarefas"].idxmax()]
    lider_custo = (
        df.loc[df["tarefas_por_dolar"].idxmax()]
        if df["tarefas_por_dolar"].notna().any() else None
    )
    confiaveis = df[df["votos"] >= 10]
    lider_aprov = (
        confiaveis.loc[confiaveis["aprovacao_bruta"].idxmax()]
        if not confiaveis.empty and confiaveis["aprovacao_bruta"].notna().any() else None
    )

    partes = [
        f"Em volume, **{lider_volume['agente']}** lidera com "
        f"{formatar(lider_volume['tarefas'], 'tarefas')} tarefas."
    ]
    if lider_custo is not None:
        partes.append(
            f"Em custo-benefício, **{lider_custo['agente']}** entrega "
            f"{formatar(lider_custo['tarefas_por_dolar'], 'tarefas_por_dolar')} "
            "tarefas por dólar."
        )
    if lider_aprov is not None:
        partes.append(
            f"Em aprovação, **{lider_aprov['agente']}** tem "
            f"{formatar(lider_aprov['aprovacao_bruta'], 'aprovacao_bruta')} "
            f"com {int(lider_aprov['votos'])} votos."
        )

    mesmo_lider = (
        lider_custo is not None and lider_aprov is not None
        and lider_volume["agente"] == lider_custo["agente"] == lider_aprov["agente"]
    )
    partes.append(
        "O mesmo agente lidera os três critérios — caso raro, e o melhor "
        "candidato a referência."
        if mesmo_lider else
        "**Nenhum agente lidera os três critérios ao mesmo tempo**: a escolha "
        "depende do que o time precisa — escala, economia ou confiança."
    )
    interpretacao(" ".join(partes))

    st.divider()

    # ---- Pergunta 2: adoção alta anda junto com aprovação alta? -----------
    st.subheader("Os agentes mais usados são os mais bem avaliados?")

    st.plotly_chart(
        charts.dispersao(
            df.dropna(subset=["interacoes", "aprovacao_ponderada"]),
            "interacoes", "aprovacao_ponderada",
            "Interações", "Aprovação ponderada (%)",
            "Aprovação × adoção",
        ),
        width="stretch",
    )

    ic_adocao = ic_correlacao(df["interacoes"], df["aprovacao_ponderada"])
    if ic_adocao:
        cruza_zero = ic_adocao["inferior"] <= 0 <= ic_adocao["superior"]
        interpretacao(
            "A correlação entre adoção e aprovação é "
            f"**{forca_correlacao(ic_adocao['r'])}** "
            f"(r = {numero(ic_adocao['r'], 2)}), com IC 95% de "
            f"[{numero(ic_adocao['inferior'], 2)}; {numero(ic_adocao['superior'], 2)}]. "
            + (
                "O intervalo cruza o zero, então **não há evidência de que ser mais "
                "usado signifique ser mais bem avaliado**. São dimensões "
                "independentes: popularidade não é qualidade, e um agente de nicho "
                "pode agradar mais que um de uso amplo."
                if cruza_zero else
                "O intervalo não cruza o zero, então a relação é consistente "
                "nesta amostra."
            )
        )

    st.divider()

    # ---- Pergunta 3: quanto custa cada tarefa entregue? -------------------
    st.subheader("Quanto custa cada tarefa entregue?")

    col_a, col_b = st.columns([1.15, 1], gap="medium")
    with col_a:
        st.plotly_chart(
            charts.barras_ranking(
                df, "custo_por_tarefa", "Custo por tarefa", "US$/tarefa",
                formatador=lambda v: "US$ " + numero(v, 2),
                crescente=True,
            ),
            width="stretch",
        )
    with col_b:
        st.plotly_chart(
            charts.dispersao(
                df.dropna(subset=["custo_real", "tarefas"]),
                "custo_real", "tarefas", "Custo real (US$)", "Tarefas",
                "Entrega × custo",
            ),
            width="stretch",
        )

    ic_custo = ic_correlacao(df["custo_real"], df["tarefas"])
    validos = df.dropna(subset=["custo_por_tarefa"])
    if not validos.empty:
        mais_barato = validos.loc[validos["custo_por_tarefa"].idxmin()]
        mais_caro = validos.loc[validos["custo_por_tarefa"].idxmax()]
        texto_corr = ""
        if ic_custo:
            texto_corr = (
                f"Custo e entrega têm correlação {forca_correlacao(ic_custo['r'])} "
                f"(r = {numero(ic_custo['r'], 2)}): "
                + (
                    "gastar mais tende a entregar mais, mas não na mesma proporção — "
                    "por isso o custo por tarefa varia tanto."
                    if ic_custo["r"] > 0 else
                    "gastar mais não se traduz em entregar mais."
                )
            )
        interpretacao(
            f"**{mais_barato['agente']}** entrega ao menor custo unitário "
            f"({formatar(mais_barato['custo_por_tarefa'], 'custo_por_tarefa')} por "
            f"tarefa) e **{mais_caro['agente']}** ao maior "
            f"({formatar(mais_caro['custo_por_tarefa'], 'custo_por_tarefa')}) — "
            f"{numero(mais_caro['custo_por_tarefa'] / mais_barato['custo_por_tarefa'], 1)}× "
            f"de diferença para o mesmo tipo de trabalho. {texto_corr}"
        )

    # Detalhe disponível sem poluir a leitura principal.
    with st.expander("Ver matriz de correlação entre todas as métricas"):
        st.caption("Correlação de Pearson. Mede associação linear, não causalidade.")

        metricas_corr = [
            m for m in ["interacoes", "usuarios_unicos", "intensidade", "tarefas",
                        "custo_real", "aprovacao_ponderada", "votos"]
            if m in NUMERICAS
        ]
        corr = df[metricas_corr].corr(numeric_only=True)
        rotulos_corr = [rotulo(c) for c in corr.columns]

        fig_c = go.Figure(
            go.Heatmap(
                z=corr.values,
                x=rotulos_corr,
                y=rotulos_corr,
                zmin=-1, zmax=1,
                # Divergente: dois polos com cinza neutro no meio.
                colorscale=[
                    [0.0, "#0d366b"], [0.25, "#6da7ec"], [0.5, "#f0efec"],
                    [0.75, "#ef8b8a"], [1.0, "#a11f1e"],
                ],
                texttemplate="%{z:.2f}",
                textfont=dict(size=11),
                hovertemplate="%{y} × %{x}<br>r = %{z:.2f}<extra></extra>",
                colorbar=dict(title="r", thickness=12, len=0.7),
            )
        )
        fig_c.update_layout(title="Matriz de correlação")
        fig_c.update_yaxes(autorange="reversed", gridcolor="rgba(0,0,0,0)")
        st.plotly_chart(
            charts.aplicar_tema(fig_c, altura=90 + 46 * len(corr), legenda=False),
            width="stretch",
        )


# ===========================================================================
# 4. O QUANTO CONFIAR
# Responde as perguntas 4 e 5, e fecha com conclusões e limitações.
# ===========================================================================
with aba_confianca:
    st.subheader("O quanto confiar nesses números?")
    st.write(
        "Duas ressalvas mudam a leitura dos rankings: notas apoiadas em "
        "**pouquíssimos votos** e agentes que **fogem do padrão** do conjunto."
    )

    # ---- Pergunta 5: a nota de aprovação é confiável? ---------------------
    st.markdown("#### A nota de aprovação é confiável?")
    st.write(
        "A aprovação é uma **proporção** (votos que resolveram sobre o total). "
        "Com poucos votos o intervalo de confiança fica largo: o ponto é a "
        "estimativa, a barra é a incerteza real."
    )

    com_votos = df[df["votos"] > 0].copy()
    if com_votos.empty:
        st.info("Nenhum agente com votos nos filtros atuais.")
    else:
        registros = []
        for _, linha in com_votos.iterrows():
            ic_p = ic_proporcao(int(linha["resolveu"]), int(linha["votos"]))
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

        st.plotly_chart(
            charts.intervalo_confianca(
                ics["agente"].tolist(),
                ics["proporcao"].tolist(),
                ics["inferior"].tolist(),
                ics["superior"].tolist(),
                titulo="Aprovação com intervalo de confiança de 95%",
                rotulo_x="Aprovação (%)",
                referencia=float(com_votos["aprovacao_bruta"].mean()),
                texto_referencia="média do conjunto",
            ),
            width="stretch",
        )

        mais_largo = ics.loc[ics["amplitude"].idxmax()]
        mais_estreito = ics.loc[ics["amplitude"].idxmin()]
        interpretacao(
            f"**{mais_estreito['agente']}** tem {int(mais_estreito['votos'])} votos e "
            f"um intervalo estreito, de {percentual(mais_estreito['amplitude'], 0)} de "
            f"largura [{percentual(mais_estreito['inferior'], 0)} — "
            f"{percentual(mais_estreito['superior'], 0)}]: a nota é confiável. "
            f"**{mais_largo['agente']}** tem apenas {int(mais_largo['votos'])} voto(s) "
            f"e um intervalo de {percentual(mais_largo['amplitude'], 0)} "
            f"[{percentual(mais_largo['inferior'], 0)} — "
            f"{percentual(mais_largo['superior'], 0)}] — praticamente "
            "**não informativo**. Tratar as duas notas como equivalentes num "
            "ranking levaria à decisão errada. Use o filtro *mínimo de votos* na "
            "barra lateral para ver as conclusões sem as notas frágeis."
        )
        st.caption(
            "Método de Wilson em vez da aproximação normal: com 2 votos a "
            "aproximação normal devolveria limites fora de [0, 100]."
        )

    st.divider()

    # ---- IC para a média: quanto custa um "próximo agente"? ---------------
    st.markdown("#### E quanto custa um agente típico?")

    ic_ct = ic_media(df["custo_por_tarefa"])
    if not ic_ct:
        st.info("Amostra insuficiente para o intervalo com os filtros atuais.")
    else:
        m1, m2, m3 = st.columns(3, gap="small")
        m1.metric("Estimativa pontual", formatar(ic_ct["media"], "custo_por_tarefa"),
                  help="Média do custo por tarefa entre os agentes")
        m2.metric("Limite inferior", formatar(ic_ct["inferior"], "custo_por_tarefa"))
        m3.metric("Limite superior", formatar(ic_ct["superior"], "custo_por_tarefa"))

        interpretacao(
            "A média do custo por tarefa é uma **estimativa pontual** — a melhor "
            "aposta, não a verdade. Com 95% de confiança, o custo médio por tarefa "
            f"está entre **{formatar(ic_ct['inferior'], 'custo_por_tarefa')}** e "
            f"**{formatar(ic_ct['superior'], 'custo_por_tarefa')}** "
            f"(n = {ic_ct['n']} agentes). Usamos a distribuição t-Student porque o "
            "desvio padrão da população é desconhecido e a amostra é pequena. "
            "A leitura prática: é essa a faixa de custo esperada para um próximo "
            "agente parecido com os atuais."
        )

    st.divider()

    # ---- Pergunta 4: quem foge do padrão? --------------------------------
    st.markdown("#### Quais agentes fogem do padrão?")
    st.caption(
        "Boxplot da métrica escolhida: a caixa concentra os 50% centrais e os "
        "pontos fora dos limites de 1,5×DIQ são outliers."
    )

    metrica_c = st.selectbox(
        "Métrica",
        [m for m in ["tarefas", "custo_real", "custo_por_tarefa", "interacoes",
                     "tokens", "execucoes", "aprovacao_ponderada"] if m in NUMERICAS],
        format_func=rotulo,
        key="metrica_conf",
    )

    serie = df[metrica_c].dropna()
    if len(serie) < 3:
        st.info("Poucos dados para essa análise com os filtros atuais.")
    else:
        fig_b = go.Figure(
            go.Box(
                x=serie,
                name="",
                boxpoints="all",
                jitter=0.4,
                pointpos=-1.7,
                marker=dict(color=charts.AZUL, size=9,
                            line=dict(width=2, color=charts.SUPERFICIE)),
                line=dict(color=charts.AZUL, width=2),
                fillcolor="rgba(42,120,214,0.12)",
                customdata=df.dropna(subset=[metrica_c])["agente"],
                hovertemplate="<b>%{customdata}</b><br>%{x}<extra></extra>",
            )
        )
        fig_b.update_layout(
            title=f"{rotulo(metrica_c)} — distribuição entre os agentes",
            xaxis_title=f"{rotulo(metrica_c)} ({unidade(metrica_c)})",
        )
        fig_b.update_yaxes(showticklabels=False, showgrid=False)
        st.plotly_chart(
            charts.aplicar_tema(fig_b, altura=300, legenda=False), width="stretch"
        )

        medidas_c = medidas_dispersao(df[metrica_c])
        outliers = detectar_outliers(df, metrica_c)

        if outliers.empty:
            interpretacao(
                f"Nenhum outlier em **{rotulo(metrica_c)}**: todos os agentes ficam "
                "dentro dos limites do boxplot. Os 50% centrais estão entre "
                f"{formatar(medidas_c['Q1'], metrica_c)} e "
                f"{formatar(medidas_c['Q3'], metrica_c)}."
            )
        else:
            nomes = ", ".join(
                f"**{l['agente']}** ({formatar(l[metrica_c], metrica_c)}, "
                f"{numero(l['x mediana'], 1)}× a mediana)"
                for _, l in outliers.iterrows()
            )
            interpretacao(
                f"Fora do padrão em **{rotulo(metrica_c)}**: {nomes}. "
                "Outlier não é erro a descartar — é o achado que pede explicação. "
                "Antes de qualquer decisão, vale entender **por que** esse agente se "
                "comporta de forma tão diferente do resto."
            )

    st.divider()

    # ---- Fechamento ------------------------------------------------------
    st.subheader("Conclusões")
    # TODO: escrever 3 a 5 conclusões, cada uma amarrada a uma das perguntas da
    # aba "Visão geral", e o que fazer a partir delas (replicar, investigar,
    # aposentar).
    st.write("...")

    st.subheader("Limitações")
    st.markdown(
        """
        - **Amostra de 10 agentes.** Suficiente para descrever o conjunto atual,
          pequena para generalizar: os intervalos de confiança são largos e as
          correlações precisam ser lidas com cautela.
        - **Recorte único no tempo.** A base é uma foto, não uma série. Não dá
          para saber se a adoção de um agente está crescendo ou caindo — que é
          justamente a pergunta "virou hábito ou foi só novidade?".
        - **Feedback desbalanceado.** Metade dos agentes tem menos de 12 votos e
          dois têm 2 ou menos, então a aprovação deles é estimativa fraca.
        - **Valores arredondados na origem** para tokens e custo.
        - **Próximo passo:** acompanhar as mesmas métricas por algumas semanas
          para separar novidade de hábito, e coletar mais feedback nos agentes
          com poucos votos antes de decidir sobre eles.
        """
    )
