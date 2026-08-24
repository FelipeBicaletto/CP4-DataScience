"""
CP1 - Dashboard Profissional com Análise de Dados
Disciplina: Data Science and Statistical Computing

Ponto de entrada da aplicação Streamlit.
Responsável apenas pela configuração global e pela navegação entre as abas.
As abas ficam em `views/` e os utilitários compartilhados em `utils/`.
"""

import streamlit as st

from utils.config import PAGE_CONFIG, PERFIL
from utils.layout import reservar_slot_filtros
from utils.style import aplicar_estilo


def main() -> None:
    st.set_page_config(**PAGE_CONFIG)
    aplicar_estilo()

    paginas = [
        st.Page("views/sobre_mim.py", title="Quem sou eu", icon=":material/person:", default=True),
        st.Page("views/qualificacoes.py", title="Minhas qualificações", icon=":material/school:"),
        st.Page("views/skills.py", title="Skills", icon=":material/psychology:"),
        st.Page("views/analise_dados.py", title="Análise de Dados", icon=":material/analytics:"),
    ]

    # A navegação é desenhada primeiro, no topo da barra lateral.
    pagina = st.navigation(paginas)

    # A ordem da barra lateral vem da ordem em que os espaços são criados, não
    # da ordem em que são preenchidos. Reservamos o espaço dos filtros aqui, no
    # meio, para que a página possa preenchê-lo depois e os links continuem no
    # rodapé — só a aba de Análise usa esse espaço.
    reservar_slot_filtros()
    _rodape_sidebar()

    pagina.run()


def _rodape_sidebar() -> None:
    """Links de contato, fixos no fim da barra lateral.

    Sem separador próprio: a navegação já desenha um acima, e quem tem filtros
    fecha o próprio bloco com um. Assim nunca saem dois seguidos.
    """
    with st.sidebar:
        for rotulo, url in PERFIL["links"].items():
            st.markdown(f"[{rotulo}]({url})")


if __name__ == "__main__":
    main()
