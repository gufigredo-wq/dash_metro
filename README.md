# Painel A3 – Energia sob os pés de Salvador

Painel em Streamlit com os dados de metrô, passarelas e pedestres do trabalho A3 e os resultados de geração de energia por passos.

## Rodar no computador

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Publicar no Streamlit Community Cloud (link público)

1. Crie um repositório no GitHub e envie **todo o conteúdo desta pasta**, incluindo a pasta `data/` e a pasta oculta `.streamlit/`.
2. Entre em https://share.streamlit.io com a conta do GitHub.
3. Clique em **Create app** > **Deploy a public app from GitHub**.
4. Escolha o repositório, a branch `main` e o arquivo principal `app.py`.
5. Em **Advanced settings**, selecione Python 3.12.
6. Clique em **Deploy**. Em poucos minutos o painel fica disponível num link `https://<nome>.streamlit.app`.

## Estrutura

- `app.py` – o painel (6 páginas).
- `data/` – as tabelas em CSV (embarques diários jan/2023–mar/2026, cadastro e fontes das passarelas, tabelas do relatório).
- `.streamlit/config.toml` – tema escuro do painel.
- `requirements.txt` – bibliotecas com versões fixas.

## Fontes

Observatório Nacional de Mobilidade Sustentável/Insper (dados da Motiva); BNDES, Estudo Nacional de Mobilidade Urbana – RMS, vol. 4, tab. 54; CTB (Bahia, 2021); DESAL/Fundação Mário Leal Ferreira (cadastro de passarelas até 2016); Rocha (2003); Sumitomo Mitsui Financial Group, SAFE n. 73 (2008); Pavegen.
