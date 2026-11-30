"""Painel A3 – Metrô, passarelas e energia por passos em Salvador.

Dados: Observatório Nacional de Mobilidade Sustentável/Insper (dados da Motiva), BNDES,
CTB (2021), DESAL/FMLF (cadastro de passarelas), Rocha (2003), SMFG (2008) e Pavegen.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="A3 · Energia sob os pés de Salvador", page_icon="⚡", layout="wide", initial_sidebar_state="expanded")

# ---------------------------------------------------------------- identidade visual
BG, CARD, EDGE, NAVY, NAV2 = "#0B1220", "#111A2C", "#1F2A3D", "#070C16", "#132036"
INK, MUT, GRID = "#E5E9F0", "#94A3B8", "#1E293B"
TEAL, AMB, SKY, SLATE, GREEN, RED = "#2DD4BF", "#FBBF24", "#60A5FA", "#3B4A63", "#34D399", "#F87171"
CS_TEAL = [[0, CARD], [0.5, "#115E59"], [1, TEAL]]
CS_AMB = [[0, CARD], [0.55, "#92400E"], [1, "#D97706"]]
CS_RG = [[0, "#7F1D1D"], [0.5, "#B45309"], [1, "#047857"]]

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, .stText {{ font-family: 'Inter', 'Segoe UI', sans-serif; }}
.stApp {{ background: {BG}; }}
header[data-testid="stHeader"] {{ background: transparent; height: 0; }}
#MainMenu, footer {{ visibility: hidden; }}
.block-container {{ padding: 1.2rem 1.6rem 2rem 1.6rem; max-width: 100%; }}
section[data-testid="stSidebar"] {{ background: {NAVY}; border-right: 1px solid {EDGE}; }}
section[data-testid="stSidebar"] .block-container {{ padding-top: 1rem; }}
.brand {{ font-weight: 700; font-size: 1.25rem; color: #fff; margin: 0; }}
.brand-sub {{ color: #8C99AA; font-size: .82rem; margin: 2px 0 10px 0; }}
.brand-bar {{ width: 46px; height: 4px; background: {AMB}; border-radius: 2px; margin-bottom: 18px; }}
  padding: .62rem .8rem; border-radius: 6px; margin: 0 0 4px 0; width: 100%;
  border-left: 4px solid transparent; transition: background .15s;
}}
.side-src {{ color: #8C99AA; font-size: .75rem; line-height: 1.45; margin-top: 2rem; }}
.pg-title {{ font-size: 1.85rem; font-weight: 700; color: {INK}; margin: 0; line-height: 1.2; }}
.pg-sub {{ color: {MUT}; font-size: .95rem; margin: .2rem 0 0 0; }}
.kpi {{ background: {CARD}; border: 1px solid {EDGE}; border-top: 3px solid {TEAL}; border-radius: 8px; padding: 14px 16px; height: 118px; }}
.kpi .lab {{ color: {MUT}; font-size: .82rem; margin: 0; }}
.kpi .val {{ color: {INK}; font-size: 1.85rem; font-weight: 700; margin: 6px 0 2px 0; letter-spacing: -.5px; }}
.kpi .val.amb {{ color: {AMB}; }}
.kpi .dl {{ font-size: .78rem; font-weight: 600; margin: 0; }}
.kpi .dl.good {{ color: {GREEN}; }} .kpi .dl.bad {{ color: {RED}; }} .kpi .dl.neu {{ color: {MUT}; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ background: {CARD}; border-color: {EDGE} !important; border-radius: 8px; }}
.card-title {{ display: flex; justify-content: space-between; align-items: baseline; margin: 0 0 .2rem 0; }}
.card-title b {{ color: {INK}; font-size: 1rem; }}
.card-title span {{ color: {MUT}; font-size: .78rem; }}
.insight {{ border-left: 4px solid {TEAL}; padding: 4px 0 4px 12px; margin: 0 0 14px 0; }}
.insight.amb {{ border-left-color: {AMB}; }}
.insight b {{ color: {INK}; font-size: .95rem; }}
.insight p {{ color: {MUT}; font-size: .85rem; margin: 2px 0 0 0; }}
.note {{ color: {MUT}; font-size: .82rem; line-height: 1.5; }}
.formula {{ background: {NAV2}; border-radius: 6px; padding: 12px 14px; color: {INK}; font-size: .95rem; font-weight: 600; }}
div[data-baseweb="select"] > div {{ background: {NAV2}; border-color: #22304A; }}
.stSelectbox label, .stRadio label {{ color: {MUT} !important; font-size: .78rem !important; }}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- dados
DATA = Path(__file__).parent / "data"


@st.cache_data
def carregar():
    t = {p.stem: pd.read_csv(p) for p in DATA.glob("*.csv")}
    for k in ("fEmbarques", "dCalendario", "fSistemaDiario"):
        t[k]["Data"] = pd.to_datetime(t[k]["Data"])
    t["fSistemaMensal"]["Mes"] = pd.to_datetime(t["fSistemaMensal"]["Mes"])
    t["fEmbarques"] = t["fEmbarques"][t["fEmbarques"]["Estacao"] != "Terminal Aeroporto"]
    return t


T = carregar()
PAR = dict(zip(T["pParametros"]["Parametro"], T["pParametros"]["Valor"]))
DIAS = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


# ---------------------------------------------------------------- utilidades
def br(v, d=0):
    s = f"{float(v):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace("-", "−")


def mil(v, d=1):
    return br(v / 1000, d) + " mil"


def header(titulo, sub):
    st.markdown(f'<div class="pg-title">{titulo}</div><div class="pg-sub">{sub}</div>', unsafe_allow_html=True)


def kpi(col, lab, val, delta=None, tom="good", destaque=False):
    d = f'<p class="dl {tom}">{delta}</p>' if delta else ""
    col.markdown(f'<div class="kpi"><p class="lab">{lab}</p><p class="val{" amb" if destaque else ""}">{val}</p>{d}</div>', unsafe_allow_html=True)


def titulo_card(t, nota=""):
    st.markdown(f'<div class="card-title"><b>{t}</b><span>{nota}</span></div>', unsafe_allow_html=True)


def estilo(fig, h=360, legenda=True):
    fig.update_layout(
        height=h, margin=dict(l=8, r=8, t=8, b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color=INK, size=12), showlegend=legenda,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, bgcolor="rgba(0,0,0,0)", font=dict(color=INK)),
        hoverlabel=dict(bgcolor=NAV2, bordercolor=EDGE, font=dict(color=INK, family="Inter")),
        separators=",.",
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor="#334155", tickfont=dict(color=MUT))
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor="#334155", tickfont=dict(color=MUT))
    return fig


def plot(fig):
    for tr in fig.data:
        if tr.type == "heatmap":
            fig.update_xaxes(type="category"); fig.update_yaxes(type="category")
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def linha_luminarias(fig, legenda=True):
    fig.add_hline(y=PAR["Luminarias5x10W"], line_dash="dash", line_color=MUT, line_width=1.5)
    fig.add_scatter(x=[None], y=[None], mode="lines", line=dict(color=MUT, dash="dash"), name="5 luminárias de 10 W (0,95 kWh/dia)", showlegend=legenda)


def energia_kwh_dia(media, uso_pct, ext_m):
    return media * uso_pct / 100 * (ext_m / PAR["PassoMetros"]) * PAR["JoulesPorPasso"] * PAR["Aproveitamento"] / 3.6e6


emb = T["fEmbarques"]
media_est = lambda ano: emb[emb["Data"].dt.year == ano].groupby("Estacao")["Embarques"].mean()

# ---------------------------------------------------------------- navegação
PAGINAS = ["01  Visão geral", "02  Passarelas", "03  Estações do metrô", "04  Três acessos", "05  Energia por passos", "06  Dados e método"]
if "pagina" not in st.session_state:
    st.session_state.pagina = PAGINAS[0]


def ir_para(p):
    st.session_state.pagina = p


with st.sidebar:
    st.markdown('<div class="brand">A3 · Energia</div><div class="brand-sub">Salvador, 2026</div><div class="brand-bar"></div>', unsafe_allow_html=True)
    for i, p in enumerate(PAGINAS):
        st.button(p, key=f"nav{i}", on_click=ir_para, args=(p,), width="stretch")
    st.markdown('<div class="side-src">Fontes: Insper/Motiva, BNDES, CTB (2021), DESAL/FMLF, Rocha (2003), SMFG (2008), Pavegen.<br><br>Análise de Dados e Big Data · Avaliação A3</div>', unsafe_allow_html=True)
pagina = st.session_state.pagina
ativo = PAGINAS.index(pagina)
st.markdown(
    f"""<style>
section[data-testid="stSidebar"] [class*="st-key-nav"] button {{
  background: transparent; border: none; border-left: 4px solid transparent; border-radius: 6px;
  justify-content: flex-start; padding: .55rem .8rem; color: #9FAABA; box-shadow: none;
}}
section[data-testid="stSidebar"] [class*="st-key-nav"] button:hover {{ background: {NAV2}; color: #fff; }}
section[data-testid="stSidebar"] [class*="st-key-nav"] button > div {{ justify-content: flex-start; width: 100%; }}
section[data-testid="stSidebar"] [class*="st-key-nav"] button p {{ font-size: .95rem; text-align: left; width: 100%; }}
section[data-testid="stSidebar"] .st-key-nav{ativo} button {{ background: {NAV2}; border-left-color: {AMB}; color: #fff; }}
section[data-testid="stSidebar"] .st-key-nav{ativo} button p {{ font-weight: 700; }}
section[data-testid="stSidebar"] [class*="st-key-nav"] {{ margin-bottom: -10px; }}
</style>""",
    unsafe_allow_html=True,
)


# ================================================================= 01 Visão geral
def visao_geral():
    header("Visão geral", "Metrô, passarelas e quanto a passagem de pedestres geraria de energia")
    t1 = T["fTabela1Periodos"].set_index("Periodo")
    t4 = T["fTabela4Passarela"].set_index("ExtensaoM")
    c = st.columns(5)
    kpi(c[0], "Embarques no metrô em 2025", br(t1.loc["2025", "Embarques"] / 1e6, 1) + " mi", "▼ −0,1% vs. 2024", "bad")
    kpi(c[1], "Média diária em 2025", mil(t1.loc["2025", "MediaDia"], 0), "▲ +15,5% vs. 2023", "good")
    kpi(c[2], "Passarelas no cadastro", "41", "62 vínculos com prefeituras-bairro", "neu")
    kpi(c[3], "Passarela Pernambués, 100 m", br(t4.loc[100, "EnergiaUtil_kWhDia"], 2) + " kWh/dia", "15 mil travessias (CTB, 2021)", "neu", True)
    kpi(c[4], "Metrô inteiro, cenário de Tóquio", br(t1.loc["2025", "EnergiaToquio_kWh"], 1) + " kWh/ano", "0,94 J por embarque", "bad", True)
    st.write("")
    a, b = st.columns([1.55, 1])
    with a, st.container(border=True):
        titulo_card("Média diária de embarques por mês", "jan/2023 – mar/2026 · totais do sistema")
        sm = T["fSistemaMensal"]
        fig = go.Figure(go.Bar(x=sm["Mes"], y=sm["MediaDiaria"], marker_color=TEAL, hovertemplate="%{x|%m/%Y}<br>%{y:,.0f} embarques/dia<extra></extra>"))
        fig.update_yaxes(tickformat=",.0f")
        plot(estilo(fig, 330, False))
    with b, st.container(border=True):
        titulo_card("Energia do metrô inteiro no cenário de Tóquio", "kWh por período")
        fig = go.Figure(go.Bar(x=t1.index, y=t1["EnergiaToquio_kWh"], marker_color=[SLATE, SLATE, AMB, SLATE], text=[br(v, 2) for v in t1["EnergiaToquio_kWh"]], textposition="outside",
                               hovertemplate="%{x}<br>%{y:.2f} kWh<extra></extra>"))
        fig.update_yaxes(range=[0, 38]); fig.update_xaxes(type="category")
        plot(estilo(fig, 330, False))
    a, b, c3 = st.columns([1, 1, 1])
    with a, st.container(border=True):
        titulo_card("Estações com mais embarques (2025)", "média diária")
        r = media_est(2025).sort_values().tail(10)
        fig = go.Figure(go.Bar(y=r.index, x=r.values, orientation="h", marker_color=[AMB if s in ("Acesso Norte", "Pirajá", "Pernambués") else SLATE for s in r.index],
                               text=[mil(v) for v in r.values], textposition="outside", hovertemplate="%{y}<br>%{x:,.0f}/dia<extra></extra>"))
        fig.update_xaxes(visible=False, range=[0, r.max() * 1.25])
        plot(estilo(fig, 360, False))
    with b, st.container(border=True):
        titulo_card("Energia útil por dia nos três acessos", "50% dos embarques · 100 m")
        g = T["fTabela3Cenarios"].query("UsoPct == 50 and ExtensaoM == 100")
        fig = go.Figure(go.Bar(x=g["Estacao"], y=g["kWhDia"], marker_color=TEAL, text=[br(v, 2) for v in g["kWhDia"]], textposition="outside", hovertemplate="%{x}<br>%{y:.3f} kWh/dia<extra></extra>"))
        linha_luminarias(fig)
        fig.update_yaxes(range=[0, 1.4])
        plot(estilo(fig, 360, True))
    with c3, st.container(border=True):
        titulo_card("O que os dados dizem")
        for cls, h, p in [
            ("", "Demanda alta e estável", "O metrô manteve cerca de 320 mil embarques por dia em 2024 e 2025."),
            ("amb", "Energia pequena", "Todo o metrô geraria 30,7 kWh em 2025 no desempenho medido em Tóquio."),
            ("", "Pedestre pouco medido", "Só 9 números de fluxo publicados para 41 passarelas, de naturezas diferentes."),
            ("amb", "Próximo passo", "Contar travessias e medir a energia entregue num piloto em Pernambués."),
        ]:
            st.markdown(f'<div class="insight {cls}"><b>{h}</b><p>{p}</p></div>', unsafe_allow_html=True)


# ================================================================= 02 Passarelas
def passarelas():
    header("Passarelas", "Cadastro municipal, vínculos territoriais e os números de fluxo disponíveis")
    terr = T["fPassarelaTerritorio"]
    fontes = T["fFontesFluxo"]
    pb_opts = ["Todas"] + sorted(terr["PrefeituraBairro"].unique())
    _, f1 = st.columns([3, 1])
    pb = f1.selectbox("Prefeitura-bairro", pb_opts)
    c = st.columns(4)
    kpi(c[0], "Passarelas no cadastro", "41", "DESAL/FMLF, atualizado até 2016", "neu")
    kpi(c[1], "Vínculos com prefeituras-bairro", "62", "cada passarela conta uma vez na cidade", "neu")
    kpi(c[2], "Passarelas compartilhadas", str(terr.groupby("Codigo")["TipoVinculo"].first().eq("Compartilhada").sum()), "atendem a duas prefeituras-bairro", "neu")
    kpi(c[3], "Números de fluxo publicados", str(len(fontes)), "de 2003 a 2023, sem padrão comum", "bad")
    st.write("")
    a, b = st.columns([1, 1.25])
    with a, st.container(border=True):
        titulo_card("Vínculos por prefeitura-bairro", "exclusivos e compartilhados")
        v = terr.groupby(["PrefeituraBairro", "TipoVinculo"]).size().unstack(fill_value=0)
        v = v.loc[v.sum(1).sort_values().index]
        fig = go.Figure()
        for tipo, cor in [("Exclusiva", TEAL), ("Compartilhada", SLATE)]:
            if tipo in v:
                fig.add_bar(y=v.index, x=v[tipo], name=tipo, orientation="h", marker_color=[cor if (pb == "Todas" or i == pb) else "#1E293B" for i in v.index],
                            hovertemplate="%{y}<br>%{x} " + tipo.lower() + "s<extra></extra>")
        fig.update_layout(barmode="stack")
        plot(estilo(fig, 380))
    with b, st.container(border=True):
        titulo_card("Números de fluxo publicados para passarelas e acessos", "escala logarítmica")
        fo = fontes.sort_values("Valor")
        cor = lambda n: TEAL if n in ("Contagem de campo", "Entradas na estação") else AMB if any(k in n for k in ("Previsão", "Projeção", "Expectativa")) else "#64748B"
        fig = go.Figure()
        for nat in fo["Natureza"].unique():
            s = fo[fo["Natureza"] == nat]
            fig.add_scatter(x=s["Valor"], y=s["Trecho"].str.slice(0, 48), mode="markers", name=nat, marker=dict(size=13, color=cor(nat)),
                            customdata=s[["Unidade", "AnoPublicacao", "Fonte"]], hovertemplate="%{y}<br>%{x:,.0f} %{customdata[0]}<br>%{customdata[1]} · %{customdata[2]}<extra></extra>")
        fig.update_xaxes(type="log")
        plot(estilo(fig, 380))
    a, b = st.columns([1, 1.25])
    with a, st.container(border=True):
        titulo_card("Contagem de pedestres no Iguatemi (2003)", "Rocha (2003), p. 55")
        ig = T["fContagemIguatemi2003"]
        fig = go.Figure(go.Bar(x=ig["Passagens"], y=ig["Recorte"], orientation="h", marker_color=[TEAL, SLATE, AMB, AMB], text=[br(v) for v in ig["Passagens"]], textposition="outside",
                               hovertemplate="%{y}<br>%{x:,.0f} passagens<extra></extra>"))
        fig.update_xaxes(visible=False, range=[0, 145000]); fig.update_yaxes(autorange="reversed")
        plot(estilo(fig, 300, False))
        st.markdown('<p class="note">Segunda-feira teve 37,9% mais passagens que o sábado nos mesmos 8 pontos e horários. O pico das 18h às 19h está contido na janela maior: não some as linhas.</p>', unsafe_allow_html=True)
    with b, st.container(border=True):
        titulo_card("Cadastro de passarelas", pb)
        cad = T["dPassarelas"]
        if pb != "Todas":
            cad = cad[cad["Codigo"].isin(terr.loc[terr["PrefeituraBairro"] == pb, "Codigo"])]
        st.dataframe(cad[["Codigo", "Bairros", "PrefeiturasBairro"]].rename(columns={"Codigo": "Código", "PrefeiturasBairro": "Prefeituras-bairro"}), hide_index=True, width="stretch", height=360)
    with st.container(border=True):
        titulo_card("O que cada número de fluxo significa", "interpretação de cada fonte")
        st.dataframe(fontes[["Trecho", "Natureza", "Valor", "Unidade", "PeriodoReferencia", "AnoPublicacao", "Fonte", "Interpretacao"]].rename(
            columns={"PeriodoReferencia": "Período", "AnoPublicacao": "Ano", "Interpretacao": "Interpretação"}), hide_index=True, width="stretch")


# ================================================================= 03 Estações do metrô
def estacoes():
    header("Estações do metrô", "Como o fluxo varia por dia, semana, mês e estação")
    _, f1, f2 = st.columns([2.4, 1, 1])
    periodo = f1.selectbox("Período", ["2025", "Jan–mar/2026"])
    tipo = f2.selectbox("Tipo de dia", ["Todos", "Dia útil", "Sábado", "Domingo", "Feriado", "Carnaval"])
    ano = 2025 if periodo == "2025" else 2026
    sd = T["fSistemaDiario"]
    sdp = sd[sd["Data"].dt.year == ano]
    if tipo != "Todos":
        sdp = sdp[sdp["TipoDia"] == tipo]
    cal = T["dCalendario"][["Data", "TipoDia", "DiaSemana"]]
    e = emb[emb["Data"].dt.year == ano].merge(cal, on="Data")
    if tipo != "Todos":
        e = e[e["TipoDia"] == tipo]
    rank = e.groupby("Estacao")["Embarques"].mean().sort_values()
    cr = T["fCrescimentoEstacao"]
    c = st.columns(4)
    kpi(c[0], "Média diária do sistema", mil(sdp["Embarques"].mean()) if len(sdp) else "—", f"{periodo} · {tipo.lower()}", "neu")
    maior = sdp.loc[sdp["Embarques"].idxmax()] if len(sdp) else None
    kpi(c[1], "Maior dia do período", mil(maior["Embarques"]) if maior is not None else "—", maior["Data"].strftime("%d/%m/%Y") if maior is not None else "", "good")
    kpi(c[2], "Estação mais movimentada", rank.index[-1] if len(rank) else "—", mil(rank.iloc[-1]) + " por dia" if len(rank) else "", "neu", True)
    kpi(c[3], "Maior alta jan–mar/2026", cr.iloc[-1]["Estacao"], "▲ +" + br(cr.iloc[-1]["VariacaoPct"], 1) + "% vs. jan–mar/2025", "good")
    st.write("")
    with st.container(border=True):
        titulo_card("Embarques diários do sistema e média móvel de 7 dias", "pontos âmbar = feriados e Carnaval")
        s = sd[sd["Data"].dt.year == ano]
        fig = go.Figure()
        fig.add_scatter(x=s["Data"], y=s["Embarques"], mode="lines", line=dict(color="#475569", width=1), name="Diário", hovertemplate="%{x|%d/%m/%Y}<br>%{y:,.0f}<extra></extra>")
        fig.add_scatter(x=s["Data"], y=s["MediaMovel7"], mode="lines", line=dict(color=TEAL, width=2.5), name="Média móvel 7 dias", hovertemplate="%{x|%d/%m/%Y}<br>%{y:,.0f}<extra></extra>")
        fz = s[s["TipoDia"].isin(["Feriado", "Carnaval"])]
        fig.add_scatter(x=fz["Data"], y=fz["Embarques"], mode="markers", marker=dict(color=AMB, size=8), name="Feriado/Carnaval", customdata=fz["TipoDia"], hovertemplate="%{x|%d/%m/%Y} · %{customdata}<br>%{y:,.0f}<extra></extra>")
        plot(estilo(fig, 300))
    a, b = st.columns([1.3, 1])
    with a, st.container(border=True):
        titulo_card("Mapa de calor: média diária por mês e dia da semana", "mil embarques")
        hm = T["fMapaCalor"]
        hm = hm[hm["AnoMes"].str.startswith(str(ano))].pivot(index="DiaSemana", columns="AnoMes", values="MediaDiaria").reindex(DIAS)
        fig = go.Figure(go.Heatmap(z=hm.values / 1000, x=hm.columns, y=hm.index, colorscale=CS_TEAL, text=np.vectorize(lambda v: br(v, 0))(hm.values / 1000), texttemplate="%{text}",
                                   textfont=dict(color=INK, size=11), showscale=False, hovertemplate="%{y}, %{x}<br>%{z:.1f} mil<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        plot(estilo(fig, 400, False))
    with b, st.container(border=True):
        titulo_card("Média diária por estação", f"{periodo} · {tipo.lower()}")
        fig = go.Figure(go.Bar(y=rank.index, x=rank.values, orientation="h", marker_color=[AMB if s in ("Acesso Norte", "Pirajá", "Pernambués") else TEAL for s in rank.index],
                               text=[br(v / 1000, 1) for v in rank.values], textposition="outside", hovertemplate="%{y}<br>%{x:,.0f}/dia<extra></extra>"))
        fig.update_xaxes(visible=False, range=[0, rank.max() * 1.18 if len(rank) else 1])
        plot(estilo(fig, 400, False))
    a, b = st.columns([1.3, 1])
    with a, st.container(border=True):
        titulo_card("Matriz estação × mês: média diária (mil)", "jan/2025 – mar/2026")
        em = T["fEstacaoMes"].pivot(index="Estacao", columns="AnoMes", values="MediaDiaria")
        em = em.loc[em.mean(1).sort_values(ascending=False).index[:14]]
        fig = go.Figure(go.Heatmap(z=em.values / 1000, x=em.columns, y=em.index, colorscale=CS_AMB, text=np.vectorize(lambda v: br(v, 1))(em.values / 1000), texttemplate="%{text}",
                                   textfont=dict(color=INK, size=10), showscale=False, hovertemplate="%{y}, %{x}<br>%{z:.1f} mil<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        plot(estilo(fig, 440, False))
    with b, st.container(border=True):
        titulo_card("Variação jan–mar/2026 vs. jan–mar/2025", "%")
        fig = go.Figure(go.Bar(y=cr["Estacao"], x=cr["VariacaoPct"], orientation="h", marker_color=[GREEN if v >= 0 else RED for v in cr["VariacaoPct"]],
                               hovertemplate="%{y}<br>%{x:.1f}%<extra></extra>"))
        plot(estilo(fig, 440, False))


# ================================================================= 04 Três acessos
def tres_acessos():
    header("Três acessos analisados", "Acesso Norte, Pirajá e Pernambués no relatório: maio/2023 e hoje")
    t2 = T["fTabela2Acessos"]
    c = st.columns(3)
    for col, (_, r) in zip(c, t2.iterrows()):
        kpi(col, r["Estacao"] + ": média jan–mar/2026", mil(r["MediaJanMar2026"]), "maio/2023 (BNDES, dia útil): " + mil(r["Maio2023_BNDES"]), "neu", r["Estacao"] == "Acesso Norte")
    st.write("")
    a, b = st.columns([1, 1])
    with a, st.container(border=True):
        titulo_card("Embarques médios por período", "BNDES: dia útil típico · Insper/Motiva: todos os dias")
        fig = go.Figure()
        for colname, nome, cor in [("Maio2023_BNDES", "Maio/2023 (BNDES)", SLATE), ("Media2025", "2025", TEAL), ("MediaJanMar2026", "Jan–mar/2026", AMB)]:
            fig.add_bar(x=t2["Estacao"], y=t2[colname], name=nome, marker_color=cor, text=[mil(v) for v in t2[colname]], textposition="outside", hovertemplate="%{x}<br>" + nome + ": %{y:,.0f}<extra></extra>")
        fig.update_layout(barmode="group"); fig.update_yaxes(range=[0, 46000])
        plot(estilo(fig, 380))
        st.markdown('<p class="note">As bases têm calendários diferentes; por isso a comparação entre maio/2023 e hoje é só indicativa.</p>', unsafe_allow_html=True)
    with b, st.container(border=True):
        titulo_card("Perfil da semana nos três acessos", "média diária, 2025–2026")
        pw = T["fPerfilSemanal"]
        fig = go.Figure()
        for est, cor in [("Acesso Norte", AMB), ("Pirajá", TEAL), ("Pernambués", SKY)]:
            s = pw[pw["Estacao"] == est].sort_values("DiaSemanaNum")
            fig.add_scatter(x=[d[:3] for d in s["DiaSemana"]], y=s["MediaDiaria"], mode="lines+markers", name=est, line=dict(color=cor, width=2.5), hovertemplate=est + " · %{x}<br>%{y:,.0f}<extra></extra>")
        plot(estilo(fig, 400))
    with st.container(border=True):
        titulo_card("Média diária por mês nos três acessos", "jan/2025 – mar/2026")
        em = T["fEstacaoMes"]
        fig = go.Figure()
        for est, cor in [("Acesso Norte", AMB), ("Pirajá", TEAL), ("Pernambués", SKY)]:
            s = em[em["Estacao"] == est]
            fig.add_scatter(x=s["AnoMes"], y=s["MediaDiaria"], mode="lines+markers", name=est, line=dict(color=cor, width=2.5), hovertemplate=est + " · %{x}<br>%{y:,.0f}<extra></extra>")
        plot(estilo(fig, 300))


# ================================================================= 05 Energia por passos
def energia():
    header("Energia por passos", "Fórmula do relatório com o fluxo real das catracas · altere os filtros")
    estacoes_lista = sorted(emb[emb["Data"].dt.year >= 2025]["Estacao"].unique())
    _, f1, f2, f3, f4 = st.columns([1.2, 1, 1, 1, 1])
    est = f1.selectbox("Estação", estacoes_lista, index=estacoes_lista.index("Pernambués"))
    periodo = f2.selectbox("Período", ["Jan–mar/2026", "2025"])
    uso = int(f3.selectbox("Passageiros sobre o piso", ["25% dos embarques", "50% dos embarques", "100% dos embarques"], index=1).split("%")[0])
    ext = int(f4.selectbox("Extensão do piso", ["25 m", "50 m", "100 m"], index=2).split(" ")[0])
    ano = 2026 if periodo.startswith("Jan") else 2025
    medias = media_est(ano)
    kd = energia_kwh_dia(medias[est], uso, ext)
    cob = kd / PAR["Luminarias5x10W"]
    c = st.columns(4)
    kpi(c[0], "Energia útil por dia", br(kd, 3) + " kWh", f"{est} · média {mil(medias[est])}/dia", "neu", True)
    kpi(c[1], "Energia útil por ano", br(kd * 365, 1) + " kWh", "mesma média por 365 dias", "neu")
    kpi(c[2], "Das 5 luminárias de 10 W", br(cob * 100, 0) + "%", "0,95 kWh/dia, das 5h à meia-noite", "good" if cob >= 1 else "bad")
    kpi(c[3], "Passos por travessia", br(ext / PAR["PassoMetros"], 1), f"{ext} m ÷ 0,75 m · 3 J por passo · 75%", "neu")
    st.write("")
    a, b = st.columns([1, 1])
    with a, st.container(border=True):
        titulo_card("Grade de cenários: kWh/dia", f"{est} · {periodo}")
        us, xs = [25, 50, 100], [25, 50, 100]
        z = np.array([[energia_kwh_dia(medias[est], u, x) for x in xs] for u in us])
        fig = go.Figure(go.Heatmap(z=z, x=[f"{x} m" for x in xs], y=[f"{u}% dos embarques" for u in us], colorscale=CS_AMB, showscale=False,
                                   text=np.vectorize(lambda v: br(v, 2))(z), texttemplate="%{text}", textfont=dict(size=18, color=INK), hovertemplate="%{y} · %{x}<br>%{z:.3f} kWh/dia<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        plot(estilo(fig, 340, False))
    with b, st.container(border=True):
        titulo_card("Energia útil por dia nos três acessos (Tabela 3)", f"{ext} m · {periodo}")
        fig = go.Figure()
        for u, cor in [(25, SLATE), (50, TEAL), (100, AMB)]:
            ys = [energia_kwh_dia(medias[s], u, ext) for s in ("Acesso Norte", "Pirajá", "Pernambués")]
            fig.add_bar(x=["Acesso Norte", "Pirajá", "Pernambués"], y=ys, name=f"{u}%", marker_color=cor, text=[br(v, 2) for v in ys], textposition="outside", hovertemplate="%{x} · " + f"{u}%" + "<br>%{y:.3f} kWh/dia<extra></extra>")
        linha_luminarias(fig)
        fig.update_layout(barmode="group")
        plot(estilo(fig, 340))
    a, b, c3 = st.columns([1, 1, 1])
    with a, st.container(border=True):
        titulo_card("Passarela Pernambués–Salvador Shopping", "15 mil travessias/dia (CTB, 2021)")
        t4 = T["fTabela4Passarela"]
        fig = go.Figure()
        fig.add_bar(x=t4["Extensao"], y=t4["EnergiaBruta_kWhDia"], name="Bruta", marker_color=SLATE, text=[br(v, 3) for v in t4["EnergiaBruta_kWhDia"]], textposition="outside")
        fig.add_bar(x=t4["Extensao"], y=t4["EnergiaUtil_kWhDia"], name="Útil (75%)", marker_color=TEAL, text=[br(v, 3) for v in t4["EnergiaUtil_kWhDia"]], textposition="outside")
        fig.update_layout(barmode="group"); fig.update_yaxes(range=[0, 2])
        plot(estilo(fig, 320))
    with b, st.container(border=True):
        titulo_card("Rede de 41 passarelas", "kWh úteis por ano, por movimento diário")
        r41 = T["fCenariosRede41"]
        fig = go.Figure(go.Bar(x=[f"{br(v)} travessias/dia" for v in r41["TravessiasDiaPorPassarela"]], y=r41["EnergiaUtil_kWhAno"], marker_color=[SLATE, TEAL, AMB],
                               text=[br(v, 2) for v in r41["EnergiaUtil_kWhAno"]], textposition="outside", customdata=r41["Economia_RS_Ano"],
                               hovertemplate="%{x}<br>%{y:.2f} kWh/ano<br>economia: R$ %{customdata:.2f}/ano<extra></extra>"))
        fig.update_yaxes(range=[0, 135])
        plot(estilo(fig, 320, False))
        st.markdown('<p class="note">Com 2.000 travessias por dia em cada passarela, as 41 juntas equivalem a uma lâmpada de 10 W acesa cerca de 12 horas por dia.</p>', unsafe_allow_html=True)
    with c3, st.container(border=True):
        titulo_card("Cobertura das 5 luminárias", f"% · {ext} m · {periodo}")
        ests = ["Acesso Norte", "Pirajá", "Pernambués"]
        z = np.array([[energia_kwh_dia(medias[s], u, ext) / PAR["Luminarias5x10W"] * 100 for u in (25, 50, 100)] for s in ests])
        fig = go.Figure(go.Heatmap(z=np.minimum(z, 200), x=["25%", "50%", "100%"], y=ests, colorscale=CS_RG, zmin=0, zmax=200, showscale=False,
                                   text=np.vectorize(lambda v: br(v, 0) + "%")(z), texttemplate="%{text}", textfont=dict(size=15, color=INK), hovertemplate="%{y} · %{x}<br>%{text}<extra></extra>"))
        fig.update_yaxes(autorange="reversed")
        plot(estilo(fig, 320, False))


# ================================================================= 06 Dados e método
def dados_metodo():
    header("Dados e método", "De onde vêm os números, como foram tratados e o que ainda falta medir")
    q = T["fQualidade"]
    c = st.columns(4)
    kpi(c[0], "Registros diários usados", br(len(T["fEmbarques"])), "jan/2023 – mar/2026 · chave estação + data única", "good")
    kpi(c[1], "Campo da Pólvora em 2023–2024", br(q[q["Periodo"] == "Distorcido"]["PctCampoPolvora"].mean(), 0) + "%", "dos embarques no arquivo; 3,8% no BNDES", "bad", True)
    kpi(c[2], "Fins de semana em 2023–2024", br(q[q["Periodo"] == "Distorcido"]["PctFimDeSemana"].mean(), 0) + "%", "dos embarques do mês; " + br(q[q["Periodo"] == "Confiável"]["PctFimDeSemana"].mean(), 0) + "% em 2025–2026", "bad")
    kpi(c[3], "Visões por estação e por dia", "2025+", "totais do sistema usam todo o período", "neu")
    st.write("")
    a, b = st.columns([1.4, 1])
    with a, st.container(border=True):
        titulo_card("Participação de Campo da Pólvora e dos fins de semana no mês", "%")
        fig = go.Figure()
        fig.add_vrect(x0="2023-01", x1="2024-12", fillcolor=AMB, opacity=0.08, line_width=0, annotation_text="registro distorcido por estação", annotation_font_color=AMB, annotation_position="top left")
        fig.add_scatter(x=q["AnoMes"], y=q["PctCampoPolvora"], name="Campo da Pólvora", mode="lines+markers", line=dict(color=AMB, width=2.5))
        fig.add_scatter(x=q["AnoMes"], y=q["PctFimDeSemana"], name="Sábados e domingos", mode="lines+markers", line=dict(color=TEAL, width=2.5))
        fig.update_yaxes(range=[0, 100])
        plot(estilo(fig, 360))
    with b, st.container(border=True):
        titulo_card("Como a energia é calculada")
        st.markdown('<div class="formula">Energia útil (kWh/dia) = travessias × (extensão ÷ passo) × joules por passo × aproveitamento ÷ 3.600.000</div>', unsafe_allow_html=True)
        st.write("")
        st.dataframe(T["pParametros"].rename(columns={"Parametro": "Parâmetro"}), hide_index=True, width="stretch", height=260)
    a, b = st.columns([1, 1])
    with a, st.container(border=True):
        titulo_card("Embarques por período (Tabela 1)", "cenário de Tóquio: 0,94 J por embarque")
        st.dataframe(T["fTabela1Periodos"].rename(columns={"Periodo": "Período", "MediaDia": "Média/dia", "EnergiaToquio_kWh": "Tóquio (kWh)"}), hide_index=True, width="stretch")
        st.markdown('<p class="note"><b>LGPD:</b> o painel usa apenas totais por estação e dia; nenhum dado pessoal, cartão ou imagem. Contagens de campo seguem a mesma regra.</p>', unsafe_allow_html=True)
    with b, st.container(border=True):
        titulo_card("Baixar os dados do painel", "CSV")
        for nome, rot in [("fEmbarques", "Embarques diários por estação"), ("fFontesFluxo", "Fontes de fluxo das passarelas"), ("dPassarelas", "Cadastro de passarelas"), ("fTabela3Cenarios", "Cenários de energia")]:
            st.download_button(rot, T[nome].to_csv(index=False).encode("utf-8"), file_name=f"{nome}.csv", mime="text/csv", width="stretch")


{
    PAGINAS[0]: visao_geral,
    PAGINAS[1]: passarelas,
    PAGINAS[2]: estacoes,
    PAGINAS[3]: tres_acessos,
    PAGINAS[4]: energia,
    PAGINAS[5]: dados_metodo,
}[pagina]()
