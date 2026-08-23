"""
Carregamento, tratamento e classificação da base de agentes de IA.

A base foi construída a partir dos painéis de observabilidade de cada agente
(três blocos de métricas: Adoção, Eficiência e Performance). Valores que o
painel exibia como "—" / "sem dado" foram mantidos como ausentes, não como
zero — ver `NOTAS_QUALIDADE`.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from utils.config import DATASET, METRICAS

# Unidades que contam coisas inteiras: exibidas sem casa decimal.
CONTAGENS = {"tarefas", "votos", "msg", "usuários", "execuções", "reinícios", "tokens"}

# Colunas qualitativas (Aula 01: variáveis nominais) — as demais são quantitativas.
QUALITATIVAS = ["agente", "status", "categoria", "modo_operacao"]

# Ressalvas de qualidade da base, exibidas na aba "Visão geral".
NOTAS_QUALIDADE = [
    "**Valores arredondados na origem.** O painel exibe tokens e custo abreviados "
    "(37.6M, $3.4k), então esses campos carregam o arredondamento da tela.",
    "**Ausências preservadas.** `card-router` não tem intensidade nem taxa de "
    "resposta (0 interações ⇒ divisão por zero) e `QA Gates` não tem aprovação "
    "bruta (0 votos). Ficaram nulos, não zerados: imputar zero rebaixaria "
    "artificialmente a média e o desvio padrão do conjunto.",
    "**Taxa de resposta acima de 100%.** `João Latência` responde mais vezes do "
    "que é chamado (40 respostas / 38 interações) porque atua de forma proativa, "
    "disparando alertas. Não é erro de coleta — é um agente com outro modo de uso.",
    "**Aprovação ponderada não vem só dos votos do agente.** Agentes com 0-2 "
    "votos exibem 96-97%, valor próximo de uma base a priori. Nesses casos a "
    "nota é uma estimativa fraca, não uma medição.",
]


@st.cache_data(show_spinner="Carregando base de dados...")
def carregar_dados() -> pd.DataFrame:
    """Lê a base do disco e devolve o DataFrame tratado.

    Retorna DataFrame vazio se o arquivo não existir, para o dashboard seguir
    navegável.
    """
    caminho = Path(DATASET["caminho"])
    if not caminho.exists():
        return pd.DataFrame()

    return tratar_dados(pd.read_csv(caminho))


def tratar_dados(df: pd.DataFrame) -> pd.DataFrame:
    """Tipagem, limpeza e criação das métricas derivadas."""
    df = df.drop_duplicates().copy()

    for coluna in QUALITATIVAS:
        if coluna in df:
            df[coluna] = df[coluna].astype("string").str.strip()

    # Divisões protegidas: a base tem zeros legítimos (0 interações, 0 votos).
    def divide(a: pd.Series, b: pd.Series) -> pd.Series:
        return (a / b.replace(0, np.nan)).astype(float)

    df["custo_por_tarefa"] = divide(df["custo_real"], df["tarefas"]).round(3)
    df["tarefas_por_dolar"] = divide(df["tarefas"], df["custo_real"]).round(2)
    df["tarefas_por_interacao"] = divide(df["tarefas"], df["interacoes"]).round(2)
    df["custo_por_execucao"] = divide(df["custo_real"], df["execucoes"]).round(4)
    df["economia_cache"] = (
        divide(df["custo_estimado"] - df["custo_real"], df["custo_estimado"]) * 100
    ).round(1)

    return df.sort_values("agente").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Metadados e classificação de variáveis (Aula 01)
# ---------------------------------------------------------------------------
def classificar_variaveis(df: pd.DataFrame) -> pd.DataFrame:
    """Tabela de tipos de variável, no vocabulário da Aula 01.

    Justifica as escolhas de gráfico e de medida feitas no restante da análise.
    """
    linhas = []
    for coluna in df.columns:
        if coluna in QUALITATIVAS:
            tipo = "Qualitativa nominal"
            escala = "Sem ordem (rótulo)"
        elif pd.api.types.is_integer_dtype(df[coluna]):
            tipo = "Quantitativa discreta"
            escala = "Contagem (valor inteiro)"
        else:
            tipo = "Quantitativa contínua"
            escala = "Intervalo contínuo"

        meta = METRICAS.get(coluna, {})
        linhas.append(
            {
                "Variável": meta.get("rotulo", coluna),
                "Coluna": coluna,
                "Tipo": tipo,
                "Escala": escala,
                "Unidade": meta.get("unidade", "—"),
                "Significado": meta.get("ajuda", "Identificação do agente"),
            }
        )
    return pd.DataFrame(linhas)


def resumo_qualidade(df: pd.DataFrame) -> pd.DataFrame:
    """Tipo, nulos e valores únicos por coluna."""
    return pd.DataFrame(
        {
            "Tipo": df.dtypes.astype(str),
            "Nulos": df.isna().sum(),
            "% Nulos": (df.isna().mean() * 100).round(1),
            "Únicos": df.nunique(),
        }
    )


def metricas_numericas(df: pd.DataFrame) -> list[str]:
    """Colunas quantitativas disponíveis, na ordem definida em METRICAS."""
    numericas = df.select_dtypes(include="number").columns
    ordenadas = [c for c in METRICAS if c in numericas]
    return ordenadas + [c for c in numericas if c not in ordenadas]


def rotulo(coluna: str) -> str:
    """Rótulo legível de uma coluna, para eixos e textos."""
    return METRICAS.get(coluna, {}).get("rotulo", coluna)


def unidade(coluna: str) -> str:
    return METRICAS.get(coluna, {}).get("unidade", "")


def formatar(valor: float, coluna: str) -> str:
    """Formata um valor conforme a unidade da métrica."""
    if pd.isna(valor):
        return "—"

    und = unidade(coluna)

    if und == "US$":
        return "US$ " + numero(valor, 2)
    if und == "%":
        return numero(valor, 1) + "%"
    if und == "tokens" and abs(valor) >= 1_000_000:
        return numero(valor / 1_000_000, 1) + "M"

    # A casa decimal vem da unidade, não de o valor ser redondo ou não: assim
    # média e mediana da mesma métrica saem no mesmo formato lado a lado.
    # Contagens são inteiras; razões ganham uma casa.
    if und in CONTAGENS:
        return numero(valor, 0)
    return numero(valor, 1 if abs(valor) >= 10 else 2)


def numero(valor: float, decimais: int = 1) -> str:
    """Formata no padrão brasileiro: ponto de milhar, vírgula decimal."""
    if pd.isna(valor):
        return "—"
    return f"{valor:,.{decimais}f}".replace(",", "\x00").replace(".", ",").replace("\x00", ".")


def percentual(valor: float, decimais: int = 1) -> str:
    """Percentual com vírgula decimal — usado em CV%, taxas e aprovações."""
    return "—" if pd.isna(valor) else numero(valor, decimais) + "%"
