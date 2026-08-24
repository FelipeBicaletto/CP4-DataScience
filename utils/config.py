"""
Configurações centrais e conteúdo textual do dashboard.

Os campos marcados com "..." / TODO são do perfil profissional e precisam ser
preenchidos. A parte de análise de dados já está configurada para a base de
agentes de IA.
"""

# --- Configuração da página -------------------------------------------------
PAGE_CONFIG = {
    "page_title": "Portifólio",          # TODO: ex. "Nome | Dashboard Profissional"
    "page_icon": "📊",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
}

# --- Identidade / contatos --------------------------------------------------
PERFIL = {
    "nome": "Felipe Mendes Bicaletto",                # TODO: nome completo
    "cargo": "Estagiário da área tecnologia",               # TODO: ex. "Estudante de Engenharia de Software"
    "foto": "assets/image.png",                 # TODO: caminho da imagem, ex. "assets/foto.jpg"
    "resumo": "Trabalhando na empresa de telemedicina Conexa Saúde, como estagiário na área de tecnologia, com foco em desenvolvimento de agentes para ajudar com desenvolvimentos internos",              # TODO: parágrafo de apresentação profissional
    "localizacao": "São Paulo, SP",         # TODO: cidade / estado
    "email": "febicaletto@gmail.com",               # TODO: e-mail de contato
    "links": {
        "LinkedIn": "https://www.linkedin.com/in/felipebicaletto/",        # TODO
        "GitHub": "https://github.com/FelipeBicaletto",          # TODO
    },
    "rodape": "...",              # TODO: ex. "CP1 - Data Science 2025"
}

# --- Destaques exibidos em cartões na aba "Quem sou eu" ---------------------
# Formato: (título, descrição). O título aparece em destaque e a descrição em
# corpo menor, sem limite de linhas — pode escrever um parágrafo.
DESTAQUES: list[tuple[str, str]] = [
    ("Tempo no mercado de trabalho",
     "Estou a 2 anos dentro do mercado, e a 6 meses na área de tecnologia"),
    ("Inglês avançado", "Já fui o representante para reuniões com empresas internacionais"),
    ("Aprendizado rápido", "Já passei por algumas áreas da empresa e sempre me adaptei rápido"),
]

# --- Objetivo profissional (aba "Quem sou eu") ------------------------------
OBJETIVO_PROFISSIONAL = "Me profissionalizar como desenvolvedor de agentes de IA, e atuar em projetos inovadores na área de tecnologia em grandes empresas do ramo."   # TODO: objetivo de carreira / tipo de vaga buscada

# --- Qualificações ----------------------------------------------------------
FORMACAO: list[dict] = [
    {"instituicao": "FIAP", "curso": "Engenharia de software", "periodo": "4° período", "descricao": "Cursando engenharia de software na FIAP, com previsão de conclusão em 2028."},
]

EXPERIENCIAS: list[dict] = [
    {"cargo": "Estagiário da área tecnologia", "empresa": "Conexa Saúde", "periodo": "2023 - Presente", "atividades": ["Desenvolvimento de agentes de IA para auxiliar no desenvolvimento interno", "Colaboração com a equipe de engenharia para implementação de soluções tecnológicas"]},
]

# Idiomas são exibidos na aba "Skills".
IDIOMAS: list[dict] = [
    {"idioma": "Inglês", "nivel": "Avançado"},
    {"idioma": "Português", "nivel": "Nativo"},
]

# --- Skills -----------------------------------------------------------------
SKILLS_TECNICAS: dict[str, list[dict]] = {
    "Linguagens": [{"nome": "Python", "nivel": 70},
                   {"nome": "JavaScript", "nivel": 60}],
    "Agentes de IA": [{"nome": "Desenvolvimento de Agentes", "nivel": 40}],
}

SOFT_SKILLS: list[str] = ["Trabalho em equipe", "Comunicação eficaz", "Resolução de problemas", "Aprendizado rápido", "Adaptabilidade"]


# ===========================================================================
# ANÁLISE DE DADOS - base de agentes de IA
# ===========================================================================

DATASET = {
    "caminho": "data/agentes_ia.csv",
    "nome": "Agentes de IA em operação",
    "fonte": "Painel interno de observabilidade de agentes (Claude CLI)",
    "descricao": (
        "Métricas operacionais dos 10 agentes de IA em produção, cobrindo três "
        "dimensões: adoção pelos usuários, eficiência de custo e performance "
        "percebida (feedback de quem usou)."
    ),
    "contexto_profissional": (
        "Times de engenharia adotam agentes de IA sem medir o retorno. Saber "
        "quais agentes realmente ajudam os desenvolvedores — e a que custo — "
        "orienta onde investir, o que aposentar e o que replicar."
    ),
}

PERGUNTAS_ANALISE: list[str] = [
    "Quais agentes mais ajudam os desenvolvedores — e o que significa 'ajudar mais': volume entregue ou aprovação de quem usou?",
    "Adoção alta caminha junto com aprovação alta, ou os agentes mais usados não são os mais bem avaliados?",
    "Quanto custa cada tarefa entregue, e os agentes caros entregam proporcionalmente mais?",
    "Quais agentes têm desempenho consistente e quais são imprevisíveis?",
    "Em quais métricas a nota de aprovação é confiável e em quais ela se apoia em pouquíssimos votos?",
]

# Metadados das métricas: rótulo exibido, unidade e o que a métrica significa.
# Usado nos seletores, eixos dos gráficos e textos de interpretação.
METRICAS: dict[str, dict] = {
    "interacoes": {"rotulo": "Interações", "unidade": "msg", "bloco": "Adoção",
                   "ajuda": "Mensagens recebidas de usuários"},
    "usuarios_unicos": {"rotulo": "Usuários únicos", "unidade": "usuários", "bloco": "Adoção",
                        "ajuda": "Quantas pessoas diferentes usaram o agente"},
    "intensidade": {"rotulo": "Intensidade", "unidade": "msg/usuário", "bloco": "Adoção",
                    "ajuda": "Mensagens por usuário — concentração de uso"},
    "tarefas": {"rotulo": "Tarefas", "unidade": "tarefas", "bloco": "Adoção",
                "ajuda": "Volume de trabalho entregue"},
    "taxa_resposta": {"rotulo": "Taxa de resposta", "unidade": "%", "bloco": "Adoção",
                      "ajuda": "Respostas sobre mensagens recebidas — pode passar de 100% em agente proativo"},
    "execucoes": {"rotulo": "Execuções", "unidade": "execuções", "bloco": "Eficiência",
                  "ajuda": "Chamadas do agente no Claude CLI"},
    "tokens": {"rotulo": "Tokens", "unidade": "tokens", "bloco": "Eficiência",
               "ajuda": "Tokens de entrada + saída consumidos"},
    "custo_estimado": {"rotulo": "Custo estimado", "unidade": "US$", "bloco": "Eficiência",
                       "ajuda": "Custo a preço de tabela, sem desconto de cache"},
    "custo_real": {"rotulo": "Custo real", "unidade": "US$", "bloco": "Eficiência",
                   "ajuda": "Custo efetivamente pago, já com o desconto do cache"},
    "cache_lido": {"rotulo": "Cache lido", "unidade": "tokens", "bloco": "Eficiência",
                   "ajuda": "Tokens economizados por reaproveitamento de cache"},
    "tokens_por_execucao": {"rotulo": "Tokens por execução", "unidade": "tokens", "bloco": "Eficiência",
                            "ajuda": "Peso médio de cada execução"},
    "aprovacao_ponderada": {"rotulo": "Aprovação ponderada", "unidade": "%", "bloco": "Performance",
                            "ajuda": "Aprovação ajustada pela quantidade de votos — puxa para a média quando há pouca evidência"},
    "aprovacao_bruta": {"rotulo": "Aprovação bruta", "unidade": "%", "bloco": "Performance",
                        "ajuda": "Resolveu / total de votos, sem ajuste"},
    "votos": {"rotulo": "Votos", "unidade": "votos", "bloco": "Performance",
              "ajuda": "Avaliações recebidas — tamanho da amostra de feedback"},
    "resolveu": {"rotulo": "Resolveu", "unidade": "votos", "bloco": "Performance",
                 "ajuda": "Votos positivos"},
    "nao_resolveu": {"rotulo": "Não resolveu", "unidade": "votos", "bloco": "Performance",
                     "ajuda": "Votos negativos"},
    "crashes": {"rotulo": "Crashes", "unidade": "reinícios", "bloco": "Performance",
                "ajuda": "Reinícios por falha"},
    # Derivadas (criadas em utils/data.py)
    "custo_por_tarefa": {"rotulo": "Custo por tarefa", "unidade": "US$", "bloco": "Derivada",
                         "ajuda": "Custo real dividido pelas tarefas entregues"},
    "tarefas_por_dolar": {"rotulo": "Tarefas por dólar", "unidade": "tarefas/US$", "bloco": "Derivada",
                          "ajuda": "Quanto trabalho cada dólar comprou"},
    "tarefas_por_interacao": {"rotulo": "Tarefas por interação", "unidade": "tarefas/msg", "bloco": "Derivada",
                              "ajuda": "Autonomia: trabalho entregue por mensagem humana"},
    "economia_cache": {"rotulo": "Economia de cache", "unidade": "%", "bloco": "Derivada",
                       "ajuda": "Quanto o cache reduziu do custo de tabela"},
    "custo_por_execucao": {"rotulo": "Custo por execução", "unidade": "US$", "bloco": "Derivada",
                           "ajuda": "Custo real dividido pelas execuções"},
}

# Colunas qualitativas usadas como filtro e como cor nos gráficos.
DIMENSOES: dict[str, str] = {
    "categoria": "Categoria",
    "modo_operacao": "Modo de operação",
    "status": "Status",
}
