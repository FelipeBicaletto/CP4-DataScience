"""Aba "Quem sou eu" — apresentação profissional."""

import streamlit as st

from utils.config import DESTAQUES, OBJETIVO_PROFISSIONAL, PERFIL
from utils.style import cabecalho, destaque, resumo

cabecalho("Quem sou eu", "Apresentação profissional")

col_foto, col_texto, col_contato = st.columns([0.8, 2.2, 1], gap="large")

with col_foto:
    if PERFIL["foto"]:
        st.image(PERFIL["foto"], width="stretch")
    else:
        st.info("Adicione uma foto em `PERFIL['foto']`.")

with col_texto:
    st.subheader(PERFIL["nome"])
    st.write(f"**{PERFIL['cargo']}**")
    # Limitado a 6 linhas: um resumo muito longo cresceria a coluna e
    # desalinharia o bloco de contatos ao lado.
    resumo(PERFIL["resumo"])

with col_contato:
    st.markdown(f"📍 {PERFIL['localizacao']}")
    st.markdown(f"✉️ {PERFIL['email']}")

st.divider()

# --- Destaques rápidos ------------------------------------------------------
st.subheader("Destaques")
colunas = st.columns(len(DESTAQUES), gap="medium")
for coluna, (titulo, descricao) in zip(colunas, DESTAQUES):
    with coluna:
        destaque(titulo, descricao)

st.divider()

# --- Objetivo profissional --------------------------------------------------
st.subheader("Objetivo profissional")
st.write(OBJETIVO_PROFISSIONAL)
