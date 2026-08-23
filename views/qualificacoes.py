"""Aba "Minhas qualificações" — formação, experiências, certificações e idiomas."""

import streamlit as st

from utils.config import CERTIFICACOES, EXPERIENCIAS, FORMACAO, IDIOMAS
from utils.style import cabecalho, card

cabecalho("Minhas qualificações", "Formação, experiências e certificações")

aba_formacao, aba_exp, aba_cert = st.tabs(
    ["Formação acadêmica", "Experiência profissional", "Certificações e cursos"]
)

with aba_formacao:
    for item in FORMACAO:
        card(
            titulo=item["curso"],
            meta=f"{item['instituicao']} · {item['periodo']}",
            corpo=item["descricao"],
        )

with aba_exp:
    for item in EXPERIENCIAS:
        atividades = "".join(f"<li>{a}</li>" for a in item["atividades"])
        card(
            titulo=item["cargo"],
            meta=f"{item['empresa']} · {item['periodo']}",
            corpo=f"<ul>{atividades}</ul>",
        )

with aba_cert:
    for item in CERTIFICACOES:
        link = f' — <a href="{item["link"]}" target="_blank">ver credencial</a>' if item["link"] else ""
        card(
            titulo=item["nome"],
            meta=f"{item['emissor']} · {item['ano']}{link}",
        )

st.divider()

st.subheader("Idiomas")
colunas = st.columns(max(len(IDIOMAS), 1))
for coluna, idioma in zip(colunas, IDIOMAS):
    coluna.metric(idioma["idioma"], idioma["nivel"])
