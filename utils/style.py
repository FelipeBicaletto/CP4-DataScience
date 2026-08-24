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
    /* Linhas de métricas respiram entre si */
    [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
        margin-bottom: 0.6rem;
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
