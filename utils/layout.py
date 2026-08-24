"""
Coordenação de layout entre o `app.py` e as páginas.

A barra lateral é montada em duas etapas: o `app.py` desenha a navegação e os
links, e a página desenha os filtros no meio. Como a ordem visual segue a ordem
de criação dos contêineres (e não a de preenchimento), o `app.py` reserva um
espaço vazio antes dos links e a página o preenche depois.
"""

import streamlit as st

_CHAVE = "_slot_filtros"


def reservar_slot_filtros() -> None:
    """Cria o espaço vazio dos filtros na barra lateral, antes dos links."""
    st.session_state[_CHAVE] = st.sidebar.container()


def slot_filtros():
    """Devolve o espaço reservado para os filtros.

    Se por algum motivo o espaço não existir (página executada isoladamente,
    como nos testes), cai para a barra lateral inteira.
    """
    return st.session_state.get(_CHAVE) or st.sidebar
