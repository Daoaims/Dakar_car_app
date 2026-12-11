"""Apparence : page d'accueil (orange) et widgets du dashboard (vert sarcelle)."""
import base64
from pathlib import Path
import plotly.graph_objects as go
import streamlit as st

ORANGE, TEAL, RED, GOLD, DARK = "#FF6A13", "#2FA88F", "#CF5B4E", "#C9A441", "#2B3A42"

BG = base64.b64encode((Path(__file__).parent / "assets" / "background.png").read_bytes()).decode()

FONT = "'Times New Roman', Times, serif"

CSS = f"""<style>
html{{font-size:20px}}
.stApp,.stApp p,.stApp li,.stApp label,.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp h5,.stApp button,
.stApp input,.stApp textarea,.stApp [data-baseweb],.stApp [data-testid="stMarkdownContainer"],
.hero,.hero *,.bar{{font-family:{FONT} !important}}
.stApp{{background:url("data:image/png;base64,{BG}") center/cover fixed}}
header[data-testid="stHeader"]{{background:transparent}}
.hero{{display:flex;flex-wrap:wrap;gap:2rem;align-items:center;justify-content:space-between;
 padding:3rem;background:rgba(255,255,255,.65);border-bottom:10px solid {ORANGE};color:#111}}
.hero .big{{font-size:clamp(2.5rem,6vw,4.5rem);font-weight:900;line-height:1}}
.orange{{color:{ORANGE}}} .outline{{color:#fff;-webkit-text-stroke:2px #222}}
.tag{{background:{ORANGE};color:#fff;padding:3px 10px;border-radius:4px;font-size:.75rem;font-weight:700}}
.ball{{width:70px;height:70px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#ffb26b,{ORANGE} 55%,#a63c00)}}
.bar{{background:{DARK};color:#fff;padding:12px 18px;border-left:6px solid {TEAL};font-weight:700;margin-bottom:12px}}
</style>"""

HERO = """<div class="hero">
<div class="ball"></div>
<div><span class="tag">WHAT WE DO</span><h4>Our Services</h4>
<ol><li>Web scraping</li><li>Raw data download</li><li>Dashboard</li><li>Evaluation forms</li></ol></div>
<div><div style="letter-spacing:6px">We Are</div><div style="font-size:2rem">Senegal's</div>
<div class="big orange">CAR DATA</div><div class="big outline">COLLECTION</div><div class="big">PLATFORM</div>
<p>Car listings from Dakar-Auto and Gaaraas, collected and cleaned.</p></div>
<div class="ball"></div></div>"""

def card(fig, title, height=330):
    fig.update_layout(title=dict(text=title.upper(), font=dict(size=17, color=DARK)), height=height,
                      margin=dict(l=70, r=40, t=60, b=70), paper_bgcolor="#E4E9E9",
                      plot_bgcolor="#E4E9E9", font=dict(family="Times New Roman", size=15, color=DARK), legend=dict(orientation="h"))
    fig.update_xaxes(automargin=True, title_standoff=10)
    fig.update_yaxes(automargin=True, title_standoff=10)
    st.plotly_chart(fig, theme=None)

def bars(series, title):
    card(go.Figure(go.Bar(x=series.index.astype(str), y=series.values, marker_color=TEAL)), title)

def trend(table, title):
    fig = go.Figure()
    fig.add_scatter(x=table.index, y=table["price"], name="Median price", line_color=TEAL, mode="lines+markers")
    fig.add_scatter(x=table.index, y=table["listings"], name="Listings", line_color=RED, mode="lines+markers", yaxis="y2")
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False))
    card(fig, title)

def gauge(value, title):
    steps = [dict(range=[a, b], color=c) for a, b, c in ((0, 33, TEAL), (33, 66, GOLD), (66, 100, RED))]
    card(go.Figure(go.Indicator(mode="gauge+number", value=value, number=dict(suffix="%"),
         gauge=dict(axis=dict(range=[0, 100]), steps=steps, bar=dict(color=DARK, thickness=.25)))), title)

def spark(series, value, title):
    fig = go.Figure(go.Scatter(x=series.index, y=series.values, fill="tozeroy", line_color=TEAL))
    fig.add_annotation(text=f"<b>{value}</b>", xref="paper", yref="paper", x=.5, y=1, showarrow=False,
                       font_size=34, bgcolor="white")
    fig.update_yaxes(visible=False)
    card(fig, title)

def pie(series, title):
    colors = [TEAL, ORANGE, RED, GOLD, DARK, "#7FC8B8", "#9AA9AE"]
    fig = go.Figure(go.Pie(labels=series.index.astype(str), values=series.values, hole=0,
                           marker=dict(colors=colors), textinfo="percent", sort=True))
    fig.update_layout(legend=dict(orientation="v", x=1.02, y=.5))
    card(fig, title)
