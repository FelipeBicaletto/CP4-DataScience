"""Estilo visual compartilhado (CSS) e componentes de layout reutilizáveis."""

import re

import streamlit as st

_CSS = """
<style>
    /* Espaçamento do topo da página */
    .block-container { padding-top: 2.5rem; padding-bottom: 3rem; }

    /* Cartão genérico usado nas abas de perfil */
    .card {
        border: 1px solid rgba(128, 128, 128, 0.25);
        border-radius: 12px;
        padding: 1.1rem 1.3rem;
        margin-bottom: 0.9rem;
        background: rgba(128, 128, 128, 0.05);
    }
    .card h4 { margin: 0 0 0.2rem 0; }
    .card .meta { font-size: 0.85rem; opacity: 0.7; }

    /* Chips (tags de skills, ferramentas etc.) */
    .chip {
        display: inline-block;
        padding: 0.28rem 0.7rem;
        margin: 0.18rem 0.25rem 0.18rem 0;
        border-radius: 999px;
        border: 1px solid rgba(128, 128, 128, 0.35);
        font-size: 0.83rem;
    }

    /* Bloco de interpretação que acompanha cada gráfico */
    .interpretacao {
        border-left: 3px solid #2a78d6;
        background: rgba(42, 120, 214, 0.06);
        border-radius: 0 8px 8px 0;
        padding: 0.75rem 1rem;
        margin: 0.5rem 0 1.2rem 0;
        font-size: 0.92rem;
        line-height: 1.55;
    }

    /* Métricas em cartão: sem o fundo, os números ficam soltos e desalinhados
       dentro de colunas largas. O cartão delimita cada valor e iguala a altura. */
    [data-testid="stMetric"] {
        background: rgba(128, 128, 128, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.18);
        border-radius: 10px;
        padding: 0.7rem 0.9rem 0.75rem 0.9rem;
        height: 100%;
        /* Espaço entre linhas de métricas. Aplicado no próprio cartão: o
           seletor :has() no bloco pai obrigava o navegador a reavaliar o
           ancestral a cada re-render, e era candidato ao tremor relatado. */
        margin-bottom: 0.5rem;
    }
    [data-testid="stMetricLabel"] p {
        font-size: 0.78rem;
        letter-spacing: 0.02em;
        text-transform: uppercase;
        opacity: 0.72;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.55rem;
        line-height: 1.2;
    }
    /* Cartões de destaque: título em evidência e descrição em corpo menor,
       que quebra em várias linhas (o st.metric truncava tudo em uma linha). */
    .destaque {
        border: 1px solid rgba(128, 128, 128, 0.22);
        border-radius: 10px;
        background: rgba(128, 128, 128, 0.06);
        padding: 0.9rem 1rem 1rem 1rem;
        height: 100%;
    }
    .destaque .titulo {
        font-size: 1.12rem;
        font-weight: 600;
        line-height: 1.3;
        margin-bottom: 0.4rem;
    }
    .destaque .descricao {
        font-size: 0.86rem;
        line-height: 1.55;
        opacity: 0.82;
    }

    /* Foto do perfil com cantos arredondados */
    [data-testid="stImage"] img { border-radius: 12px; }

    /* Multiselect da barra lateral: cresce em vez de rolar por dentro, para
       não cortar a última opção selecionada. */
    section[data-testid="stSidebar"] [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
        max-height: none;
        overflow: visible;
        flex-wrap: wrap;
    }

    /* Ajustes finos */
    footer, #MainMenu { visibility: hidden; }
</style>
"""


def aplicar_estilo() -> None:
    """Injeta o CSS global. Deve ser chamado uma única vez, no app.py."""
    st.markdown(_CSS, unsafe_allow_html=True)


def cabecalho(titulo: str, subtitulo: str = "") -> None:
    """Título padrão de cada aba."""
    st.title(titulo)
    if subtitulo:
        st.caption(subtitulo)
    st.divider()


def card(titulo: str, meta: str = "", corpo: str = "") -> None:
    """Cartão simples para formação, experiências e certificações."""
    st.markdown(
        f"""
        <div class="card">
            <h4>{titulo}</h4>
            <div class="meta">{meta}</div>
            <div>{corpo}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def chips(itens: list[str]) -> None:
    """Lista de tags em linha."""
    html = "".join(f'<span class="chip">{item}</span>' for item in itens)
    st.markdown(html, unsafe_allow_html=True)


def interpretacao(texto: str) -> None:
    """Bloco de leitura que acompanha um gráfico ou tabela.

    Todo gráfico da análise vem com o "o que isso significa" ao lado — um
    número sem interpretação não comunica nada.
    """
    # Dentro de HTML o Streamlit não processa markdown, então **negrito** sairia
    # literal na tela. Convertemos antes de injetar.
    corpo = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", texto)
    st.markdown(
        f'<div class="interpretacao"><b>Leitura:</b> {corpo}</div>',
        unsafe_allow_html=True,
    )


def resumo(texto: str, limite: int = 420) -> None:
    """Parágrafo de apresentação, truncado por tamanho.

    O corte é feito aqui, em Python, e o texto é renderizado como markdown
    nativo — sem `<div>` e sem CSS de recorte. A versão anterior usava
    `-webkit-line-clamp`, que criava um contexto de recorte na área do texto e
    era o principal candidato ao tremor de texto relatado.
    """
    if len(texto) > limite:
        # Corta na última palavra inteira antes do limite.
        texto = texto[:limite].rsplit(" ", 1)[0].rstrip(" ,;:.") + "…"
    st.write(texto)


def destaque(titulo: str, descricao: str) -> None:
    """Cartão de destaque do perfil: título em evidência, descrição em corpo menor.

    Substitui o `st.metric`, que trunca o texto do valor em uma única linha.
    """
    titulo_html = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", titulo)
    desc_html = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", descricao)
    st.markdown(
        f'<div class="destaque">'
        f'<div class="titulo">{titulo_html}</div>'
        f'<div class="descricao">{desc_html}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
