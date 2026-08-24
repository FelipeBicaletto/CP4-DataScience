"""Aba "Skills" — competências técnicas e comportamentais."""

import streamlit as st

from utils.config import IDIOMAS, SKILLS_TECNICAS, SOFT_SKILLS
from utils.style import cabecalho, chips, destaque

cabecalho("Skills", "Competências técnicas, ferramentas e soft skills")

st.subheader("Competências técnicas")

for categoria, skills in SKILLS_TECNICAS.items():
    with st.container(border=True):
        st.markdown(f"**{categoria}**")
        for skill in skills:
            col_nome, col_barra = st.columns([1, 3], vertical_alignment="center")
            col_nome.write(skill["nome"])
            col_barra.progress(min(max(skill["nivel"], 0), 100) / 100)

st.divider()

st.subheader("Soft skills")
chips(SOFT_SKILLS)

st.divider()

st.subheader("Idiomas")
colunas = st.columns(max(len(IDIOMAS), 1), gap="medium")
for coluna, idioma in zip(colunas, IDIOMAS):
    with coluna:
        destaque(idioma["idioma"], idioma["nivel"])
