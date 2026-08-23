# CP1 — Dashboard Profissional com Análise de Dados

Dashboard desenvolvido em **Streamlit** para a disciplina *Data Science and Statistical Computing*.

## Estrutura

```
app.py                  # ponto de entrada e navegação
views/
  sobre_mim.py          # aba "Quem sou eu"
  qualificacoes.py      # aba "Minhas qualificações"
  skills.py             # aba "Skills"
  analise_dados.py      # aba "Análise de Dados" (parte principal)
utils/
  config.py             # conteúdo textual e configurações
  style.py              # CSS e componentes visuais reutilizáveis
  data.py               # carregamento e tratamento da base
data/                   # base de dados (.csv)
.streamlit/config.toml  # tema
```

## Como executar localmente

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
streamlit run app.py
```

## Próximos passos

1. Preencher os campos marcados como `...` / `TODO` em `utils/config.py`.
2. Colocar a base de dados em `data/` e ajustar `DATASET["caminho"]`.
3. Implementar o tratamento em `utils/data.py:tratar_dados`.
4. Desenvolver os gráficos e testes estatísticos em `views/analise_dados.py`.
5. Publicar no Streamlit Community Cloud.
