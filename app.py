"""
CP1 - Dashboard Profissional com Análise de Dados
Disciplina: Data Science and Statistical Computing

Ponto de entrada da aplicação Streamlit.
Responsável apenas pela configuração global e pela navegação entre as abas.
As abas ficam em `views/` e os utilitários compartilhados em `utils/`.
"""

import streamlit as st

from utils.config import PAGE_CONFIG, PERFIL
from utils.style import aplicar_estilo


def main() -> None:
    st.set_page_config(**PAGE_CONFIG)
    aplicar_estilo()
    _sidebar()

    paginas = [
        st.Page("views/sobre_mim.py", title="Quem sou eu", icon=":material/person:", default=True),
        st.Page("views/qualificacoes.py", title="Minhas qualificações", icon=":material/school:"),
        st.Page("views/skills.py", title="Skills", icon=":material/psychology:"),
        st.Page("views/analise_dados.py", title="Análise de Dados", icon=":material/analytics:"),
    ]

    st.navigation(paginas).run()


def _sidebar() -> None:
    """Cabeçalho fixo da barra lateral (identidade + contatos)."""
    with st.sidebar:
        st.markdown(f"### {PERFIL['nome']}")
        st.caption(PERFIL["cargo"])
        st.divider()

        for rotulo, url in PERFIL["links"].items():
            st.markdown(f"- [{rotulo}]({url})")

        st.divider()
        st.caption(PERFIL["rodape"])


if __name__ == "__main__":
    main()
