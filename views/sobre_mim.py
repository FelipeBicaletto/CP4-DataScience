"""Aba "Quem sou eu" — apresentação profissional."""

import streamlit as st

from utils.config import DESTAQUES, PERFIL
from utils.style import cabecalho

cabecalho("Quem sou eu", "Apresentação profissional")

col_foto, col_texto = st.columns([1, 2.4], gap="large")

with col_foto:
    if PERFIL["foto"]:
        st.image(PERFIL["foto"], use_container_width=True)
    else:
        st.info("Adicione uma foto em `PERFIL['foto']`.")

with col_texto:
    st.subheader(PERFIL["nome"])
    st.write(f"**{PERFIL['cargo']}**")
    st.write(PERFIL["resumo"])

    st.write("")
    c1, c2 = st.columns(2)
    c1.markdown(f"📍 {PERFIL['localizacao']}")
    c2.markdown(f"✉️ {PERFIL['email']}")

st.divider()

# --- Destaques rápidos ------------------------------------------------------
st.subheader("Destaques")
colunas = st.columns(len(DESTAQUES))
for coluna, (rotulo, valor, legenda) in zip(colunas, DESTAQUES):
    coluna.metric(rotulo, valor, legenda)

st.divider()

# --- Objetivo profissional --------------------------------------------------
st.subheader("Objetivo profissional")
st.write("...")  # TODO: objetivo de carreira / tipo de vaga buscada
