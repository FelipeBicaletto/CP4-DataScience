"""Aba "Minhas qualificações" — formação acadêmica e experiência profissional."""

import streamlit as st

from utils.config import EXPERIENCIAS, FORMACAO
from utils.style import cabecalho, card

cabecalho("Minhas qualificações", "Formação acadêmica e experiência profissional")

# Seções empilhadas, sem sub-abas: com poucos itens, as abas escondiam conteúdo
# sem economizar espaço.
st.subheader("Formação acadêmica")
for item in FORMACAO:
    card(
        titulo=item["curso"],
        meta=f"{item['instituicao']} · {item['periodo']}",
        corpo=item["descricao"],
    )

st.divider()

st.subheader("Experiência profissional")
for item in EXPERIENCIAS:
    atividades = "".join(f"<li>{a}</li>" for a in item["atividades"])
    card(
        titulo=item["cargo"],
        meta=f"{item['empresa']} · {item['periodo']}",
        corpo=f"<ul>{atividades}</ul>",
    )
