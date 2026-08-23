"""
Tema e helpers de visualização (Plotly).

Paleta e regras de marca seguem uma verificação de acessibilidade: os três tons
categóricos passam nos critérios de separação para daltonismo (ΔE ≥ 8) e de
visão normal (ΔE ≥ 15) em todos os pares. O tom aqua fica abaixo de 3:1 de
contraste sobre fundo claro, então todo gráfico que o use acompanha rótulos
visíveis ou a tabela de dados ao lado.
"""

import plotly.graph_objects as go

# --- Paleta -----------------------------------------------------------------
AZUL = "#2a78d6"      # slot categórico 1
LARANJA = "#eb6834"   # slot categórico 2
AQUA = "#1baf7a"      # slot categórico 3
CINZA = "#8a8a85"     # marcas recessivas (grade, referências)
VERMELHO = "#e34948"  # status: atenção

CATEGORICA = [AZUL, LARANJA, AQUA]

# Cor fixa por modo de operação: a cor segue a entidade, nunca o ranking,
# então filtrar não repinta quem sobrou.
CORES_MODO = {"Conversacional": AZUL, "Autônomo": LARANJA}

SUPERFICIE = "#fcfcfb"
TEXTO = "#0b0b0b"
TEXTO_SECUNDARIO = "#52514e"


def aplicar_tema(fig: go.Figure, altura: int = 400, legenda: bool = True) -> go.Figure:
    """Padroniza eixos, grade e legenda: grade recessiva, sem moldura, sem 3D.

    Título e legenda ocupam faixas separadas no topo: o título fica ancorado no
    papel e a legenda abaixo dele. Sem a margem extra as duas se sobrepõem.
    """
    topo = 78 if legenda else 48

    fig.update_layout(
        height=altura + (topo - 48 if legenda else 0),
        # r/b folgados e automargin nos eixos: sem isso os rótulos são cortados.
        margin=dict(l=10, r=24, t=topo, b=24),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=TEXTO, size=13),
        # Padrão brasileiro em eixos e hovers: vírgula decimal, ponto de milhar.
        separators=",.",
        title=dict(
            font=dict(size=15),
            x=0,
            xanchor="left",
            xref="paper",
            y=1,
            yanchor="top",
            # "container" = topo da figura. Com "paper" o título desceria para o
            # topo da área de plotagem, ficando abaixo da legenda e sobre a grade.
            yref="container",
            pad=dict(t=10, b=0, l=4),
        ),
        showlegend=legenda,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            title_text="",
            font=dict(size=12),
        ),
        hoverlabel=dict(bgcolor=SUPERFICIE, font_size=12),
    )
    fig.update_xaxes(
        automargin=True,
        showgrid=False,
        zeroline=False,
        linecolor="rgba(138,138,133,0.35)",
        tickfont=dict(color=TEXTO_SECUNDARIO),
    )
    fig.update_yaxes(
        automargin=True,
        gridcolor="rgba(138,138,133,0.18)",
        zeroline=False,
        linecolor="rgba(0,0,0,0)",
        tickfont=dict(color=TEXTO_SECUNDARIO),
    )
    return fig


def barras_ranking(
    df,
    coluna: str,
    titulo: str,
    rotulo_x: str,
    formatador=None,
    crescente: bool = False,
) -> go.Figure:
    """Barras horizontais ordenadas — forma padrão para comparar magnitude
    entre os agentes. Uma única série, logo uma única cor e sem legenda."""
    dados = df.dropna(subset=[coluna]).sort_values(coluna, ascending=not crescente)
    textos = (
        [formatador(v) for v in dados[coluna]]
        if formatador
        else [f"{v:,.0f}".replace(",", ".") for v in dados[coluna]]
    )

    fig = go.Figure(
        go.Bar(
            x=dados[coluna],
            y=dados["agente"],
            orientation="h",
            marker=dict(color=AZUL, cornerradius=4),
            text=textos,
            textposition="outside",
            textfont=dict(color=TEXTO_SECUNDARIO, size=12),
            hovertemplate="<b>%{y}</b><br>" + rotulo_x + ": %{x}<extra></extra>",
            showlegend=False,
        )
    )
    fig.update_layout(title=titulo, xaxis_title=rotulo_x, bargap=0.35)
    # Espaço à direita para os rótulos externos não serem cortados.
    fig.update_xaxes(range=[0, dados[coluna].max() * 1.18])
    return aplicar_tema(fig, altura=max(320, 34 * len(dados) + 90), legenda=False)


def dispersao(
    df,
    x: str,
    y: str,
    rotulo_x: str,
    rotulo_y: str,
    titulo: str,
    cor_por: str = "modo_operacao",
) -> go.Figure:
    """Dispersão com identidade dupla: cor pelo modo de operação e nome do
    agente no hover. Duas cores apenas — dentro do limite validado."""
    fig = go.Figure()

    for grupo, dados in df.groupby(cor_por, observed=True):
        fig.add_trace(
            go.Scatter(
                x=dados[x],
                y=dados[y],
                mode="markers",
                name=str(grupo),
                marker=dict(
                    size=13,
                    color=CORES_MODO.get(str(grupo), AZUL),
                    line=dict(width=2, color=SUPERFICIE),  # anel de 2px na sobreposição
                ),
                customdata=dados[["agente", "categoria"]],
                hovertemplate=(
                    "<b>%{customdata[0]}</b> · %{customdata[1]}<br>"
                    + rotulo_x + ": %{x}<br>"
                    + rotulo_y + ": %{y}<extra></extra>"
                ),
            )
        )

    fig.update_layout(title=titulo, xaxis_title=rotulo_x, yaxis_title=rotulo_y)
    return aplicar_tema(fig)


def intervalo_confianca(
    rotulos: list[str],
    centros: list[float],
    inferiores: list[float],
    superiores: list[float],
    titulo: str,
    rotulo_x: str,
    referencia: float | None = None,
    texto_referencia: str = "",
) -> go.Figure:
    """Gráfico de intervalos: ponto = estimativa pontual, barra = IC 95%.

    A largura da barra mostra visualmente a diferença de confiabilidade entre
    estimativas com muitos e poucos dados.
    """
    fig = go.Figure()

    for rot, centro, inf, sup in zip(rotulos, centros, inferiores, superiores):
        fig.add_trace(
            go.Scatter(
                x=[inf, sup],
                y=[rot, rot],
                mode="lines",
                line=dict(color=CINZA, width=2),
                hoverinfo="skip",
                showlegend=False,
            )
        )
        fig.add_trace(
            go.Scatter(
                x=[centro],
                y=[rot],
                mode="markers",
                marker=dict(size=11, color=AZUL, line=dict(width=2, color=SUPERFICIE)),
                hovertemplate=(
                    f"<b>{rot}</b><br>estimativa: %{{x:.1f}}<br>"
                    f"IC 95%: [{inf:.1f}".replace(".", ",")
                    + f" — {sup:.1f}]".replace(".", ",")
                    + "<extra></extra>"
                ),
                showlegend=False,
            )
        )

    if referencia is not None:
        fig.add_vline(
            x=referencia,
            line=dict(color=VERMELHO, width=2, dash="dot"),
            annotation_text=texto_referencia,
            annotation_position="top",
            annotation_font=dict(color=VERMELHO, size=12),
        )

    fig.update_layout(title=titulo, xaxis_title=rotulo_x)
    return aplicar_tema(fig, altura=max(320, 32 * len(rotulos) + 110), legenda=False)
