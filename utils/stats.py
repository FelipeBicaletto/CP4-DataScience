"""
Funções estatísticas aplicadas na aba de Análise de Dados.

Cada função implementa um conceito visto em aula, mantido isolado aqui para que
a view cuide apenas de apresentação:

  * Aula 01 - tipos de variável, média, mediana, moda
  * Aula 03/04 - amplitude, desvio médio, variância, desvio padrão, CV%, DIQ,
                 e a regra de outliers do boxplot (1,5 x DIQ)
  * Aula 07 - estimação pontual e intervalar (intervalos de confiança)
"""

import numpy as np
import pandas as pd
from scipy import stats


# ---------------------------------------------------------------------------
# Medidas de posição central (Aula 01)
# ---------------------------------------------------------------------------
def medidas_centrais(serie: pd.Series) -> dict:
    """Média, mediana e moda de uma variável quantitativa."""
    s = serie.dropna()
    if s.empty:
        return {}

    modas = s.mode()
    return {
        "n": int(s.size),
        "Média": float(s.mean()),
        "Mediana": float(s.median()),
        # Sem moda quando todos os valores são distintos (comum em base pequena).
        "Moda": float(modas.iloc[0]) if len(modas) < s.size else np.nan,
    }


# ---------------------------------------------------------------------------
# Medidas de dispersão (Aulas 03 e 04)
# ---------------------------------------------------------------------------
def medidas_dispersao(serie: pd.Series) -> dict:
    """Todas as medidas de dispersão vistas em aula, na ordem apresentada."""
    s = serie.dropna()
    if s.empty:
        return {}

    media = s.mean()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    desvio_padrao = s.std(ddof=1)  # amostral: n-1 graus de liberdade

    return {
        "Mínimo": float(s.min()),
        "Q1": float(q1),
        "Q3": float(q3),
        "Máximo": float(s.max()),
        "Amplitude": float(s.max() - s.min()),
        "Desvio médio": float((s - media).abs().mean()),
        "Variância": float(s.var(ddof=1)),
        "Desvio padrão": float(desvio_padrao),
        # CV% permite comparar dispersão entre variáveis de escalas diferentes.
        "CV (%)": float(desvio_padrao / media * 100) if media else np.nan,
        "DIQ": float(q3 - q1),
    }


def tabela_resumo(df: pd.DataFrame, colunas: list[str]) -> pd.DataFrame:
    """Junta medidas centrais e de dispersão para várias colunas de uma vez."""
    linhas = {}
    for coluna in colunas:
        linhas[coluna] = {**medidas_centrais(df[coluna]), **medidas_dispersao(df[coluna])}
    return pd.DataFrame(linhas).T


# ---------------------------------------------------------------------------
# Outliers pela regra do boxplot (Aula 03)
# ---------------------------------------------------------------------------
def limites_outliers(serie: pd.Series) -> tuple[float, float]:
    """Limites inferior e superior do boxplot: Q1 - 1,5·DIQ e Q3 + 1,5·DIQ."""
    s = serie.dropna()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    diq = q3 - q1
    return float(q1 - 1.5 * diq), float(q3 + 1.5 * diq)


def detectar_outliers(df: pd.DataFrame, coluna: str, rotulo: str = "agente") -> pd.DataFrame:
    """Registros fora dos limites do boxplot, com o quanto se afastam da mediana."""
    inf, sup = limites_outliers(df[coluna])
    mediana = df[coluna].median()

    fora = df[(df[coluna] < inf) | (df[coluna] > sup)]
    if fora.empty:
        return pd.DataFrame(columns=[rotulo, coluna, "Lado", "x mediana"])

    return pd.DataFrame(
        {
            rotulo: fora[rotulo],
            coluna: fora[coluna],
            "Lado": np.where(fora[coluna] > sup, "Acima", "Abaixo"),
            "x mediana": (fora[coluna] / mediana).round(1) if mediana else np.nan,
        }
    ).sort_values(coluna, ascending=False)


# ---------------------------------------------------------------------------
# Intervalos de confiança (Aula 07)
# ---------------------------------------------------------------------------
def ic_media(serie: pd.Series, confianca: float = 0.95) -> dict:
    """IC para a média populacional com desvio padrão desconhecido (t-Student).

    É o caso da nossa base: temos uma amostra pequena de agentes e não
    conhecemos o desvio padrão da população.
    """
    s = serie.dropna()
    n = s.size
    if n < 2:
        return {}

    media = s.mean()
    erro_padrao = stats.sem(s)  # s / raiz(n)
    inf, sup = stats.t.interval(confianca, df=n - 1, loc=media, scale=erro_padrao)

    return {
        "n": int(n),
        "media": float(media),
        "erro_padrao": float(erro_padrao),
        "inferior": float(inf),
        "superior": float(sup),
        "margem": float(sup - media),
        "confianca": confianca,
    }


def ic_proporcao(sucessos: int, total: int, confianca: float = 0.95) -> dict:
    """IC para uma proporção pelo método de Wilson.

    Wilson em vez da aproximação normal simples porque a base tem agentes com
    pouquíssimos votos (n=2), caso em que a aproximação normal falha e pode
    devolver limites fora de [0, 1].
    """
    if total <= 0:
        return {}

    z = stats.norm.ppf(1 - (1 - confianca) / 2)
    p = sucessos / total
    denominador = 1 + z**2 / total
    centro = (p + z**2 / (2 * total)) / denominador
    margem = z * np.sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / denominador

    return {
        "n": int(total),
        "proporcao": float(p),
        "inferior": float(max(0.0, centro - margem)),
        "superior": float(min(1.0, centro + margem)),
        "amplitude": float(min(1.0, centro + margem) - max(0.0, centro - margem)),
        "confianca": confianca,
    }


def ic_correlacao(x: pd.Series, y: pd.Series, confianca: float = 0.95) -> dict:
    """Correlação de Pearson com IC pela transformação z de Fisher."""
    pares = pd.concat([x, y], axis=1).dropna()
    n = len(pares)
    if n < 4:
        return {}

    r, p_valor = stats.pearsonr(pares.iloc[:, 0], pares.iloc[:, 1])

    # Fisher: z = arctanh(r) tem distribuição aproximadamente normal.
    z = np.arctanh(r)
    erro = 1 / np.sqrt(n - 3)
    z_critico = stats.norm.ppf(1 - (1 - confianca) / 2)
    inf, sup = np.tanh([z - z_critico * erro, z + z_critico * erro])

    return {
        "n": int(n),
        "r": float(r),
        "p_valor": float(p_valor),
        "inferior": float(inf),
        "superior": float(sup),
        "confianca": confianca,
    }


def forca_correlacao(r: float) -> str:
    """Rótulo verbal para a força da correlação, usado nas interpretações."""
    a = abs(r)
    if a >= 0.9:
        return "muito forte"
    if a >= 0.7:
        return "forte"
    if a >= 0.5:
        return "moderada"
    if a >= 0.3:
        return "fraca"
    return "muito fraca"
