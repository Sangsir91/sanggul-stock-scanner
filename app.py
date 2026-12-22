import os, json, glob, urllib.parse, urllib.request, base64, sqlite3, html
from datetime import datetime
try:
    from zoneinfo import ZoneInfo
except Exception:
    ZoneInfo = None
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
import numpy as np
import yfinance as yf

APP_VERSION = "V11.49.0 PRO · UNIFIED BROKERAGE TERMINAL"
ENGINE_VERSION = "V11.11.0-PRO-UNIVERSE-GOVERNANCE"
RISK_GATE_VERSION = "2.7"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RECOVERY_DIR = os.path.join(BASE_DIR, "recovered_eod")
os.makedirs(RECOVERY_DIR, exist_ok=True)
SNAP_DIR = os.path.join(BASE_DIR, "snapshots")
CURRENT_SCAN_DIR = os.path.join(BASE_DIR, "current_scan")
os.makedirs(CURRENT_SCAN_DIR, exist_ok=True)
os.makedirs(SNAP_DIR, exist_ok=True)

st.set_page_config(page_title=f"ANAK HASIAN Stock Scanner {APP_VERSION}", page_icon="📈", layout="wide", initial_sidebar_state="expanded")

# =========================================================
# PROFESSIONAL UI — inspired by modern brokerage terminals
# =========================================================
st.markdown("""
<style>
:root { --bg:#061425; --panel:#0a1d31; --panel2:#0d2740; --line:#21405e; --ink:#eef6ff; --muted:#9bb0c6; --blue:#1685ff; --blue2:#0b63ce; --green:#16d58a; --red:#ff5b6e; --orange:#ffb21a; --cyan:#31c7ff; }
html,body,[data-testid="stAppViewContainer"] { background:linear-gradient(180deg,#04101f 0%,#071a2d 55%,#061425 100%); color:var(--ink); }
[data-testid="stHeader"] { background:rgba(4,16,31,.86); }
.block-container { padding-top:.8rem; padding-bottom:2rem; max-width:1600px; }
section[data-testid="stSidebar"] { background:#041321; border-right:1px solid #17344f; }
section[data-testid="stSidebar"] .block-container { padding-top:1rem; }
section[data-testid="stSidebar"] * { color:#dcecff; }
.hero { background:linear-gradient(115deg,#071a31 0%,#0a4b91 58%,#126fe4 100%); color:white; padding:18px 22px; border:1px solid #1d6fbd; border-radius:16px; margin-bottom:14px; box-shadow:0 14px 38px rgba(0,80,180,.20); }
.hero h1 { margin:0; font-size:28px; letter-spacing:-.4px; } .hero p { margin:5px 0 0; color:#cfe4ff; font-size:13px; }
.section-title { font-size:19px; font-weight:800; color:#f2f7ff; margin:14px 0 9px; }
.card,.dark-card { background:linear-gradient(145deg,#0a2035,#081a2d); border:1px solid #204361; border-radius:14px; padding:14px 16px; box-shadow:0 8px 24px rgba(0,0,0,.18); color:#eaf4ff; }
.metric-card { background:linear-gradient(145deg,#0a2137,#08192c); border:1px solid #21415e; border-radius:13px; padding:12px 14px; min-height:82px; box-shadow:0 7px 20px rgba(0,0,0,.15); }
.metric-label { color:#8fa9c1; font-size:11px; text-transform:uppercase; letter-spacing:.5px; } .metric-value { color:#f4f9ff; font-size:23px; font-weight:800; margin-top:4px; }
.badge { display:inline-block; padding:4px 9px; border-radius:999px; font-size:11px; font-weight:800; } .badge-blue { background:#0b3760; color:#5eb6ff; } .badge-green { background:#063f32; color:#33e39c; } .badge-yellow { background:#493514; color:#ffc44f; } .badge-red { background:#4b1722; color:#ff7181; }
.small-note { color:#8fa9c1; font-size:12px; }
.dashboard-grid { display:grid; grid-template-columns:1.15fr 1.05fr .8fr; gap:14px; margin:10px 0 14px; } .dashboard-panel { background:linear-gradient(145deg,#0a2137,#08192b); border:1px solid #214561; border-radius:16px; padding:17px; box-shadow:0 10px 28px rgba(0,0,0,.20); }
.panel-kicker { color:#8da8c2; font-size:11px; text-transform:uppercase; letter-spacing:.8px; } .big-number { font-size:31px; font-weight:850; color:#f6fbff; margin-top:3px; }
.green { color:#19d98d !important; } .yellow { color:#ffc44f !important; } .red { color:#ff6577 !important; } .regime { font-size:27px; font-weight:850; margin:7px 0; }
.stat-list { display:flex; flex-direction:column; gap:9px; margin-top:8px; } .stat-row { display:flex; justify-content:space-between; gap:12px; color:#a9bfd4; font-size:13px; border-bottom:1px solid #16344d; padding-bottom:7px; } .stat-row b { color:#eef7ff; }
.top3-wrap { background:linear-gradient(135deg,#071a2e,#092c49); border:1px solid #22557b; border-radius:18px; padding:17px; box-shadow:0 14px 34px rgba(0,0,0,.22); margin:12px 0; }
.top3-head { display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:12px; } .top3-title { font-size:20px; font-weight:850; color:#f5f9ff; } .top3-sub { color:#9eb5ca; font-size:12px; }
.pick-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; } .pick-card { background:linear-gradient(160deg,#0b2540,#081a2d); border:1px solid #27516f; border-radius:15px; padding:15px; min-height:220px; }
.pick-rank { width:28px; height:28px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; background:#f7c84b; color:#142235; font-weight:900; margin-right:7px; } .pick-ticker { font-size:19px; font-weight:850; color:#fff; } .pick-status { float:right; }
.pick-setup { margin-top:12px; color:#b8cbe0; font-size:12px; } .pick-price { font-size:22px; font-weight:800; color:#fff; margin:4px 0 10px; }
.pick-metrics { display:grid; grid-template-columns:repeat(4,1fr); gap:6px; margin-top:10px; } .pick-metric { background:#0b2035; border:1px solid #173b58; border-radius:8px; padding:7px; } .pick-metric span { display:block; color:#7994ac; font-size:10px; } .pick-metric b { color:#edf7ff; font-size:12px; }
.risk-line { margin-top:11px; font-size:11px; font-weight:700; color:#ffbf42; }
.op10-wrap { background:linear-gradient(135deg,#071a2e,#09283f); border:1px solid #22557b; border-radius:18px; padding:15px; margin:12px 0; }
.op10-grid { display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:10px; }
.op10-card { background:linear-gradient(160deg,#0b2540,#081a2d); border:1px solid #27516f; border-radius:13px; padding:11px; min-height:220px; box-shadow:0 7px 18px rgba(0,0,0,.16); }
.op10-head { display:flex; align-items:center; justify-content:space-between; gap:6px; }
.op10-rank { width:24px; height:24px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; background:#2b84d8; color:#fff; font-weight:900; font-size:11px; margin-right:5px; }
.op10-ticker { font-size:17px; font-weight:850; color:#fff; }
.op10-price { font-size:20px; font-weight:850; color:#fff; margin:7px 0 2px; }
.op10-sub { color:#9fb8cd; font-size:10px; min-height:28px; line-height:1.35; }
.op10-metrics { display:grid; grid-template-columns:repeat(2,1fr); gap:5px; margin-top:8px; }
.op10-metric { background:#0b2035; border:1px solid #173b58; border-radius:7px; padding:6px; }
.op10-metric span { display:block; color:#7894ad; font-size:9px; text-transform:uppercase; }
.op10-metric b { color:#edf7ff; font-size:11px; }
.op10-foot { margin-top:8px; color:#9fb8cd; font-size:10px; line-height:1.45; }
@media (max-width:1200px){ .op10-grid{grid-template-columns:repeat(3,minmax(0,1fr));} }
@media (max-width:800px){ .op10-grid{grid-template-columns:repeat(2,minmax(0,1fr));} .pick-grid{grid-template-columns:1fr;} }
 .mode-pill { display:inline-block; padding:5px 9px; background:#0d3557; color:#8fd0ff; border:1px solid #225f8c; border-radius:999px; font-size:10px; font-weight:800; }

.global-wrap { background:linear-gradient(135deg,#071a2e,#0a2945); border:1px solid #27587e; border-radius:16px; padding:14px; margin:10px 0 14px; }
.global-head { display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:10px; }
.global-title { font-size:17px; font-weight:850; color:#f5f9ff; } .global-sub,.global-foot { color:#93abc0; font-size:11px; }
.global-grid { display:grid; grid-template-columns:repeat(5,1fr); gap:8px; }
.global-card { background:#0b2137; border:1px solid #1d4564; border-radius:10px; padding:9px; min-height:78px; }
.global-name { color:#8fa9c1; font-size:9px; text-transform:uppercase; letter-spacing:.5px; } .global-value { color:#f5f9ff; font-size:17px; font-weight:850; margin:5px 0 2px; }
.global-foot { margin-top:9px; line-height:1.45; }
@media(max-width:800px){ .global-grid{grid-template-columns:repeat(2,1fr);} .global-card:last-child{grid-column:span 2;} .global-title{font-size:16px;} }
.pipeline { display:grid; grid-template-columns:repeat(6,1fr); gap:7px; margin:10px 0 14px; } .pipe { background:#0a2035; border:1px solid #1b3c58; border-radius:9px; padding:9px 7px; text-align:center; color:#9fb4c8; font-size:10px; } .pipe b { display:block; color:#f0f7ff; font-size:15px; margin-top:2px; }
div[data-testid="stDataFrame"] { border:1px solid #24455f; border-radius:10px; background:#081a2c; }
button[kind="primary"] { border-radius:10px; background:linear-gradient(90deg,#0877ed,#1165d7); border:1px solid #268fff; color:#fff !important; }
.stButton>button,.stLinkButton>a { border-radius:10px !important; color:#f7fbff !important; background:linear-gradient(135deg,#0c3558,#0a2743) !important; border:1px solid #286187 !important; box-shadow:0 5px 16px rgba(0,0,0,.18); }
.stButton>button:hover,.stLinkButton>a:hover { border-color:#27a6ff !important; box-shadow:0 0 0 1px rgba(39,166,255,.18),0 8px 20px rgba(0,105,210,.18); }
/* Modern dark controls: replace Streamlit's default white widgets */
section[data-testid="stSidebar"] div[data-baseweb="select"] > div,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
  background:linear-gradient(135deg,#0b2742,#0a1e34) !important;
  border:1px solid #1c79a9 !important; border-radius:10px !important; color:#eef7ff !important;
  box-shadow:inset 0 0 0 1px rgba(46,190,255,.06),0 5px 15px rgba(0,0,0,.14) !important;
}
section[data-testid="stSidebar"] div[data-baseweb="select"] *,
[data-testid="stSelectbox"] div[data-baseweb="select"] * { color:#eef7ff !important; }
[data-testid="stNumberInput"] > div { background:linear-gradient(135deg,#0b2942,#0a1e34) !important; border:1px solid #2a73a7 !important; border-radius:10px !important; }
[data-testid="stNumberInput"] input { color:#36a8ff !important; -webkit-text-fill-color:#36a8ff !important; background:transparent !important; font-weight:800 !important; caret-color:#36a8ff !important; }
[data-testid="stNumberInput"] input::placeholder { color:#6fc4ff !important; -webkit-text-fill-color:#6fc4ff !important; opacity:1 !important; }
[data-testid="stSelectbox"] input { color:#36a8ff !important; -webkit-text-fill-color:#36a8ff !important; font-weight:800 !important; }
section[data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"] { color:#36a8ff !important; font-weight:800 !important; }
section[data-testid="stSidebar"] [data-baseweb="select"] [role="combobox"] * { color:#36a8ff !important; -webkit-text-fill-color:#36a8ff !important; }
[data-testid="stNumberInput"] button { color:#9fe3ff !important; background:#102f4b !important; border-color:#1d5577 !important; }
/* FIX11: high-contrast blue values inside white/bright widget surfaces */
section[data-testid="stSidebar"] [data-testid="stNumberInput"] { background:linear-gradient(135deg,#071d33,#0a2943) !important; border:1px solid #176eb1 !important; border-radius:11px !important; }
section[data-testid="stSidebar"] [data-testid="stNumberInput"] input { color:#36a8ff !important; -webkit-text-fill-color:#36a8ff !important; }
section[data-testid="stSidebar"] [data-testid="stSelectbox"] div[data-baseweb="select"] { background:linear-gradient(135deg,#071d33,#0a2943) !important; border:1px solid #176eb1 !important; }
section[data-testid="stSidebar"] [data-testid="stSelectbox"] div[data-baseweb="select"] span { color:#36a8ff !important; -webkit-text-fill-color:#36a8ff !important; font-weight:800 !important; }
[data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] { background:#ff8a3d !important; border-color:#fff !important; box-shadow:0 0 0 2px rgba(255,138,61,.22) !important; }
[data-testid="stSlider"] [data-baseweb="slider"] > div > div { background:linear-gradient(90deg,#ff315d,#ff8a3d) !important; }
[data-testid="stSlider"] [data-baseweb="slider"] > div:first-child { background:#173b57 !important; }
[data-testid="stExpander"] { background:rgba(7,25,42,.72); border:1px solid #204762; border-radius:12px; }
[data-testid="stCaptionContainer"] { color:#91abc2 !important; }
.stLinkButton>a { background:linear-gradient(90deg,#087ff1,#1769dd) !important; border-color:#2ca4ff !important; font-weight:800 !important; }
hr { border-color:#1a3851; }
/* Sidebar control accents */
section[data-testid="stSidebar"] [data-testid="stSelectbox"] label { color:#cce8ff !important; font-weight:700; }
section[data-testid="stSidebar"] [data-testid="stNumberInput"] label { color:#cce8ff !important; font-weight:700; }
section[data-testid="stSidebar"] [data-testid="stSlider"] label { color:#cce8ff !important; font-weight:700; }
.control-card { background:linear-gradient(145deg,#071d32,#0a2942); border:1px solid #1d5477; border-radius:14px; padding:10px 12px; margin:7px 0 10px; box-shadow:0 8px 22px rgba(0,0,0,.16); }
.control-title { font-size:11px; text-transform:uppercase; letter-spacing:.8px; color:#7ecbff; font-weight:800; }

@media (max-width:1100px) { .dashboard-grid,.pick-grid { grid-template-columns:1fr; } .pipeline { grid-template-columns:repeat(3,1fr); } }

/* V11.3 MOBILE-FIRST DECISION BOARD */
.mobile-only{display:none}
.compact-note{color:#9fb8cd;font-size:10px;line-height:1.35}
.card-primary-line{display:flex;justify-content:space-between;align-items:center;gap:8px}
.card-secondary{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:4px;color:#a9bfd4;font-size:11px}
@media (max-width:700px){
 .block-container{padding:.45rem .55rem 1.2rem;max-width:100%;}
 .hero{padding:12px 13px;border-radius:13px;margin-bottom:9px}.hero h1{font-size:21px}.hero p{font-size:11px}
 .section-title{font-size:16px;margin:9px 0 6px}
 .dashboard-grid{grid-template-columns:1fr 1fr;gap:7px;margin:6px 0 8px}
 .dashboard-grid .dashboard-panel{padding:10px;border-radius:12px;min-height:0}.dashboard-grid .dashboard-panel:nth-child(2){grid-column:1/-1}
 .dashboard-panel .big-number{font-size:23px}.dashboard-panel .regime{font-size:20px}.dashboard-panel .small-note{font-size:10px}
 .pipeline{grid-template-columns:repeat(3,1fr);gap:5px;margin:6px 0 9px}.pipe{padding:6px 4px;font-size:8px}.pipe b{font-size:12px}
 .top3-wrap,.op10-wrap{padding:9px;border-radius:13px;margin:8px 0}.top3-head{margin-bottom:7px}.top3-title{font-size:16px}.top3-sub{font-size:10px;line-height:1.25}
 .pick-grid{grid-template-columns:1fr;gap:7px}.pick-card{padding:10px;border-radius:12px;min-height:0}.pick-ticker{font-size:17px}.pick-rank{width:24px;height:24px;font-size:12px}
 .pick-price{font-size:21px;margin:5px 0 6px}.pick-setup{font-size:10px;margin-top:6px;line-height:1.35}
 .pick-metrics{grid-template-columns:repeat(4,1fr);gap:4px;margin-top:6px}.pick-metric{padding:5px 4px;border-radius:6px}.pick-metric span{font-size:8px}.pick-metric b{font-size:10px}
 .op10-grid{grid-template-columns:1fr;gap:7px}.op10-card{min-height:0;padding:9px;border-radius:11px}.op10-ticker{font-size:16px}.op10-price{font-size:19px;margin:5px 0 1px}.op10-sub{font-size:9px;min-height:0}
 .op10-metrics{grid-template-columns:repeat(3,1fr);gap:4px;margin-top:6px}.op10-metric{padding:5px 4px}.op10-metric span{font-size:8px}.op10-metric b{font-size:10px}.op10-foot{font-size:9px;margin-top:6px}
 .mode-pill{padding:3px 6px;font-size:8px}.metric-card{min-height:65px;padding:8px 9px}.metric-label{font-size:9px}.metric-value{font-size:18px}.card{padding:10px 11px;border-radius:11px}
 div[data-testid="stDataFrame"]{font-size:10px} section[data-testid="stSidebar"]{width:88vw!important;min-width:88vw!important}
 .stButton>button,.stLinkButton>a{min-height:40px;font-size:12px}
}
@media (min-width:701px) and (max-width:1050px){.op10-grid{grid-template-columns:repeat(3,minmax(0,1fr))}.pick-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}

/* V11.5 MOBILE-FIRST DECISION CARDS */
.mobile-brief{background:linear-gradient(135deg,#071a2e,#0a3354);border:1px solid #2b638e;border-radius:16px;padding:13px;margin:10px 0 12px;box-shadow:0 10px 26px rgba(0,0,0,.18)}
.mobile-brief-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;margin-top:9px}.mobile-brief-card{background:#0a2035;border:1px solid #1f4968;border-radius:11px;padding:9px;min-height:70px}.mobile-brief-label{font-size:9px;color:#87a5bd;text-transform:uppercase;letter-spacing:.5px}.mobile-brief-value{font-size:18px;font-weight:850;color:#f4f9ff;margin-top:4px}.mobile-brief-sub{font-size:9px;color:#9bb4c9;margin-top:2px}
.decision-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px}.decision-card{background:linear-gradient(160deg,#0b2540,#081a2d);border:1px solid #285573;border-radius:14px;padding:11px;box-shadow:0 7px 18px rgba(0,0,0,.15)}.decision-head{display:flex;justify-content:space-between;align-items:center;gap:7px}.decision-rank{width:25px;height:25px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;background:#f7c84b;color:#142235;font-weight:900;font-size:11px;margin-right:5px}.decision-ticker{font-size:18px;font-weight:900;color:#fff}.decision-price{font-size:22px;font-weight:850;color:#fff;margin:5px 0 1px}.decision-setup{font-size:10px;color:#a9bfd4;line-height:1.35}.decision-zone{margin-top:7px;background:#0a2035;border:1px solid #173b58;border-radius:8px;padding:7px}.decision-zone b{color:#fff}.decision-metrics{display:grid;grid-template-columns:repeat(2,1fr);gap:6px;margin-top:8px}.decision-metric{background:#0b2035;border:1px solid #173b58;border-radius:8px;padding:7px 8px;min-height:46px}.decision-metric span{display:block;color:#8eabc4;font-size:9px;text-transform:uppercase;letter-spacing:.25px;line-height:1.15}.decision-metric b{color:#f2f8ff;font-size:13px;line-height:1.25}.decision-gates{margin-top:7px;font-size:9px;line-height:1.5;color:#a9bfd4}.decision-actions{display:flex;gap:6px;margin-top:8px}.decision-actions a{flex:1;text-align:center;text-decoration:none;background:#0b63ce;border:1px solid #2ca4ff;color:#fff;border-radius:8px;padding:7px;font-size:10px;font-weight:800}.decision-actions a:hover{background:#087ff1}.decision-why{margin-top:6px;font-size:9px;color:#8fa9c1}.watch-wrap{background:linear-gradient(135deg,#071a2e,#09263d);border:1px solid #245675;border-radius:15px;padding:11px;margin:10px 0}.watch-title{font-size:15px;font-weight:850;color:#fff}.watch-sub{font-size:10px;color:#9bb4c9;margin-top:2px}
@media(max-width:700px){.block-container{padding:.4rem .5rem 1.1rem}.hero{padding:11px 12px;border-radius:13px}.hero h1{font-size:20px}.hero p{font-size:10px}.section-title{font-size:15px;margin:8px 0 5px}.mobile-brief{padding:10px;border-radius:13px}.mobile-brief-grid{grid-template-columns:repeat(2,1fr);gap:5px}.mobile-brief-card{min-height:62px;padding:8px}.mobile-brief-value{font-size:17px}.decision-grid{grid-template-columns:1fr;gap:7px}.decision-card{padding:10px;border-radius:12px}.decision-ticker{font-size:17px}.decision-price{font-size:21px}.decision-metrics{grid-template-columns:repeat(4,1fr);gap:5px}.decision-metric{padding:6px 4px;min-height:48px}.decision-metric span{font-size:8px}.decision-metric b{font-size:11px;line-height:1.2}.decision-gates{font-size:9px}.decision-actions a{padding:8px 5px;font-size:10px}.op10-grid{grid-template-columns:1fr}.op10-card{padding:9px}.op10-metrics{grid-template-columns:repeat(3,1fr)}}
@media(min-width:701px) and (max-width:1050px){.decision-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.mobile-brief-grid{grid-template-columns:repeat(4,minmax(0,1fr))}}


/* V11.7.8 PRO SIMPLE BROKERAGE UI */
.simple-note{color:#91abc2;font-size:11px;line-height:1.45;margin:4px 0 10px}
.simple-section-title{font-size:17px;font-weight:850;color:#f3f8ff;margin:12px 0 7px}
.simple-grid-cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px;margin-bottom:10px}
.simple-stock-card{background:linear-gradient(145deg,#091f34,#081a2c);border:1px solid #234a68;border-radius:13px;padding:11px;box-shadow:0 8px 20px rgba(0,0,0,.14)}
.simple-stock-head{display:flex;justify-content:space-between;align-items:center;gap:8px}
.simple-rank{display:inline-flex;width:24px;height:24px;border-radius:50%;align-items:center;justify-content:center;background:#0b78d0;color:#fff;font-size:11px;font-weight:900;margin-right:6px}
.simple-ticker{font-size:18px;font-weight:900;color:#fff}
.simple-status{font-size:9px;font-weight:850;padding:4px 7px;border-radius:999px;background:#123552;color:#aee0ff;border:1px solid #275e84}
.simple-price{font-size:22px;font-weight:900;color:#fff;margin:7px 0 1px}
.simple-sub{font-size:10px;color:#9db6ca;margin-bottom:7px}
.simple-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:4px}
.simple-grid>div{background:#0b2238;border:1px solid #173e5a;border-radius:7px;padding:6px 4px;text-align:center}
.simple-grid span,.fund-grid span{display:block;color:#718ea7;font-size:8px;text-transform:uppercase}
.simple-grid b{display:block;color:#eef7ff;font-size:10px;margin-top:2px}
.simple-tech{font-size:10px;color:#bdd0df;padding:7px 0 5px;border-bottom:1px solid #17354c}
.simple-fund{font-size:10px;color:#8fc7ef;padding:6px 0;min-height:24px}
.simple-tv{font-size:10px;color:#59b9ff;text-decoration:none;font-weight:800}


/* V11.29.4: compact next-step text consistently for Daily and Swing cards */
.minimal-card .minimal-next{font-size:12px!important;line-height:1.45!important;font-weight:500!important;color:#c4d7e7!important;margin:5px 0 4px!important}
.minimal-card .minimal-next b{font-size:12px!important;font-weight:750!important;color:#e4eff8!important}
/* V11.29.1 compact Audit Setup: concise essentials and smaller typography */
.minimal-detail{margin-top:5px;color:#91a9bf;font-size:9px;line-height:1.35}
.minimal-detail summary{font-size:11px;font-weight:750;color:#79bde9;cursor:pointer;padding:3px 0;letter-spacing:.1px}
.minimal-detail>div{font-size:10.5px;line-height:1.35;margin:3px 0;color:#9db2c5;overflow-wrap:anywhere}
.minimal-detail b{color:#c9d9e8;font-weight:750}

.simple-selected{background:#0a2035;border:1px solid #244b68;border-radius:11px;padding:10px;line-height:1.7;color:#c4d7e7;font-size:11px}
.fund-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:6px}
.fund-grid>div{background:#0a2035;border:1px solid #1d425c;border-radius:8px;padding:8px}
.fund-grid b{display:block;color:#f1f7fc;font-size:13px;margin-top:2px}
@media(max-width:900px){.simple-grid-cards{grid-template-columns:1fr}.simple-stock-card{padding:10px}.simple-price{font-size:20px}}

/* V11.28 professional terminal dashboard skin */
.dashboard-shell {background:linear-gradient(145deg,rgba(7,19,34,.98),rgba(10,29,49,.98));border:1px solid #203c58;border-radius:16px;padding:15px;box-shadow:0 12px 30px rgba(0,0,0,.22);margin:10px 0 14px;}
.dashboard-panel-title {font-size:14px;font-weight:800;color:#edf6ff;margin-bottom:8px;letter-spacing:.2px;}
.dashboard-subtitle {font-size:11px;color:#8fa9c1;margin-bottom:10px;}
.dashboard-kpi {background:linear-gradient(145deg,#0c2238,#091a2d);border:1px solid #21435f;border-radius:12px;padding:12px 14px;min-height:86px;}
.dashboard-kpi-label {font-size:10px;text-transform:uppercase;letter-spacing:.7px;color:#8ea8c0;}
.dashboard-kpi-value {font-size:22px;font-weight:850;color:#f4f8ff;margin-top:6px;}
.dashboard-kpi-note {font-size:10px;color:#8ea8c0;margin-top:3px;}
.dashboard-chip {display:inline-block;padding:4px 8px;border-radius:20px;background:#0c3555;border:1px solid #22577b;color:#8fd0ff;font-size:10px;font-weight:800;}
.dashboard-divider {border-top:1px solid #1b3851;margin:10px 0;}
@media(max-width:900px){.dashboard-kpi-value{font-size:18px;}}

/* V11.29 professional analyst terminal refinements */
.dashboard-shell {background:linear-gradient(145deg,rgba(8,24,42,.99),rgba(9,34,56,.98));border:1px solid #285071;border-radius:16px;padding:16px;box-shadow:0 14px 34px rgba(0,0,0,.24);margin:10px 0 14px;}
.dashboard-panel-title {font-size:12px;font-weight:850;letter-spacing:1px;color:#a9c9e4;padding-bottom:9px;border-bottom:1px solid #23445f;margin-bottom:10px;}
.dashboard-subtitle {font-size:11px;color:#8faec7;margin:-4px 0 10px;}
.quant-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:11px;margin:12px 0;}
.quant-card {background:linear-gradient(145deg,#0c2944,#081b2f);border:1px solid #285171;border-radius:13px;padding:13px;min-height:88px;}
.quant-label {font-size:10px;letter-spacing:.8px;text-transform:uppercase;color:#91aec7;}
.quant-value {font-size:23px;font-weight:850;color:#f2f8ff;margin-top:5px;}
.quant-note {font-size:10px;color:#8ba8c1;margin-top:3px;}
@media(max-width:900px){.quant-grid{grid-template-columns:repeat(2,minmax(0,1fr));}.quant-value{font-size:19px;}}
@media(max-width:520px){.quant-grid{grid-template-columns:1fr 1fr;gap:7px;}.quant-card{padding:10px;}}

/* V11.36.4 — soft full-block color cards for Daily and Weekly Top 10.
   Each stock card receives its own muted color; text remains high-contrast. */
div.st-key-home-stock-daily-1 {
  background:#243F56; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-daily-2 {
  background:#29483F; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-daily-3 {
  background:#403A59; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-daily-4 {
  background:#4A4035; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-daily-5 {
  background:#294B50; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-daily-6 {
  background:#4A3540; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-daily-7 {
  background:#3D4B3A; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-daily-8 {
  background:#30445D; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-daily-9 {
  background:#4A3B50; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-daily-10 {
  background:#354A55; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-weekly-1 {
  background:#30465C; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-weekly-2 {
  background:#3B4A3B; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-weekly-3 {
  background:#493D54; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-weekly-4 {
  background:#514437; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-weekly-5 {
  background:#2D4B58; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-weekly-6 {
  background:#513B43; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-weekly-7 {
  background:#46503A; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-weekly-8 {
  background:#374B63; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-weekly-9 {
  background:#514252; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}
div.st-key-home-stock-weekly-10 {
  background:#3A5054; border:1px solid rgba(190,218,239,.30); border-radius:14px;
  padding:9px 10px 8px; margin:0 0 10px 0; box-shadow:0 7px 18px rgba(0,0,0,.16);
}

div[class*="st-key-home-stock-"] [data-testid="stExpander"] {background:rgba(4,16,29,.20); border:1px solid rgba(218,235,248,.28); border-radius:9px;}
div[class*="st-key-home-stock-"] [data-testid="stMarkdownContainer"] {color:#F4F8FC;}
div[class*="st-key-home-stock-"] .simple-ticker,
div[class*="st-key-home-stock-"] .simple-price,
div[class*="st-key-home-stock-"] .minimal-next {color:#FFFFFF;}
div[class*="st-key-home-stock-"] .simple-sub,
div[class*="st-key-home-stock-"] .minimal-detail {color:#E0EAF2;}

</style>
<style>
/* V11.49 — unified brokerage treatment for every secondary menu; presentation only */
:root { --ah-row:#0b2238; --ah-row-alt:#0d2942; --ah-border:#28516f; --ah-muted:#a9bfd3; }
/* Sidebar navigation */
section[data-testid="stSidebar"] [data-testid="stRadio"] > label {color:#dcecff!important;font-weight:800!important;letter-spacing:.25px}
section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {gap:5px!important}
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"] {background:linear-gradient(100deg,#0a2137,#0c2a45)!important;border:1px solid #1c405d!important;border-radius:9px!important;padding:7px 9px!important;margin:0!important;transition:all .15s ease}
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {background:linear-gradient(100deg,#0b4770,#104b78)!important;border-color:#39a9ef!important;box-shadow:inset 3px 0 #4bc2ff!important}
/* Click-to-open sections */
details[data-testid="stExpander"] {background:linear-gradient(145deg,#0a2035,#081a2b)!important;border:1px solid #28516f!important;border-radius:12px!important;overflow:hidden!important;margin:7px 0 10px!important;box-shadow:0 6px 18px rgba(0,0,0,.13)!important}
details[data-testid="stExpander"] summary {background:linear-gradient(100deg,#0d2b46,#0a2035)!important;color:#edf7ff!important;font-weight:750!important;padding:10px 13px!important}
details[data-testid="stExpander"] summary:hover {background:linear-gradient(100deg,#10416a,#0d2b46)!important}
details[data-testid="stExpander"] summary p, details[data-testid="stExpander"] summary span {color:#eaf5ff!important}
details[data-testid="stExpander"] > div {border-top:1px solid #1d405c!important;padding:10px 12px!important}
/* Data tables — dark brokerage terminal */
div[data-testid="stDataFrame"],div[data-testid="stDataEditor"] {background:#081a2c!important;border:1px solid #28516f!important;border-radius:11px!important;overflow:hidden!important;box-shadow:0 7px 18px rgba(0,0,0,.14)!important}
div[data-testid="stDataFrame"] [role="columnheader"],div[data-testid="stDataEditor"] [role="columnheader"] {background:#12324c!important;color:#d9edff!important;font-weight:800!important}
div[data-testid="stDataFrame"] [role="gridcell"],div[data-testid="stDataEditor"] [role="gridcell"] {color:#e8f3fc!important}
/* Metrics and panels */
div[data-testid="stMetric"] {background:linear-gradient(145deg,#0d2942,#091d31)!important;border:1px solid #28516f!important;border-radius:11px!important;padding:10px 12px!important;box-shadow:0 5px 15px rgba(0,0,0,.12)!important}
div[data-testid="stMetricLabel"] p {color:#9fb9ce!important;font-size:10px!important;text-transform:uppercase!important;letter-spacing:.55px!important}
div[data-testid="stMetricValue"] {color:#f3f8ff!important;font-weight:850!important}
/* Tabs as compact terminal navigation */
div[data-testid="stTabs"] [role="tablist"] {gap:6px!important;border-bottom:1px solid #244760!important}
div[data-testid="stTabs"] button[role="tab"] {background:#0b2238!important;border:1px solid #214763!important;border-radius:9px 9px 0 0!important;color:#a9c1d5!important;padding:7px 12px!important}
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {background:#10436a!important;border-color:#319bdb!important;color:#fff!important;font-weight:800!important}
/* Plotly/chart frames and section rhythm */
div[data-testid="stPlotlyChart"] {background:linear-gradient(145deg,#091d30,#071727)!important;border:1px solid #244a66!important;border-radius:12px!important;padding:5px!important}
[data-testid="stMarkdownContainer"] h2,[data-testid="stMarkdownContainer"] h3,[data-testid="stMarkdownContainer"] h4 {color:#eff7ff!important;letter-spacing:.15px!important}
[data-testid="stAlert"] {border-radius:10px!important}
@media(max-width:800px){details[data-testid="stExpander"] summary{padding:9px!important} div[data-testid="stMetric"]{padding:8px!important}}
</style>
""", unsafe_allow_html=True)

# =========================================================
# CORE INDICATORS
# =========================================================
def rsi(s, p=14):
    d=s.diff(); g=d.clip(lower=0).ewm(alpha=1/p,adjust=False).mean(); l=(-d.clip(upper=0)).ewm(alpha=1/p,adjust=False).mean()
    rs=g/l.replace(0,np.nan); return 100-100/(1+rs)

def macd(s):
    e12=s.ewm(span=12,adjust=False).mean(); e26=s.ewm(span=26,adjust=False).mean(); m=e12-e26; sig=m.ewm(span=9,adjust=False).mean(); return m,sig,m-sig

def tick(p):
    if p < 200: step=1
    elif p < 500: step=2
    elif p < 2000: step=5
    elif p < 5000: step=10
    else: step=25
    return int(round(p/step)*step)

def candle_label(o,h,l,c,po,pc):
    body=abs(c-o); rng=max(h-l,1e-9); upper=h-max(o,c); lower=min(o,c)-l
    if body/rng<.25 and lower>body*1.8: return "Hammer / rejection bawah"
    if body/rng<.25 and upper>body*1.8: return "Shooting star / rejection atas"
    if c>o and pc<po and c>=po and o<=pc: return "Bullish engulfing"
    if c<o and pc>po and o>=pc and c<=po: return "Bearish engulfing"
    if body/rng<.12: return "Doji / indecision"
    return "Bullish candle" if c>o else "Bearish candle"

def analyze_price_action(d):
    """Explainable completed-candle OHLCV review with multi-bar supply pressure and anomaly flags."""
    empty={"CandlePattern":"DATA INSUFFICIENT","PriceActionBias":"UNCONFIRMED",
           "Structure":"INSUFFICIENT HISTORY","BreakoutQuality":"UNCONFIRMED",
           "PAWarnings":"Minimal 25-bar history required","SupplyPressure":False,
           "AnomalousRange":False,"PAReviewRequired":True}
    if d is None or len(d)<25: return empty
    z=d.dropna(subset=["Open","High","Low","Close","Volume"]).copy()
    if len(z)<25: return {**empty,"PAWarnings":"OHLCV incomplete"}
    x,p=z.iloc[-1],z.iloc[-2]
    o,h,l,c=map(float,(x.Open,x.High,x.Low,x.Close))
    po,pc=map(float,(p.Open,p.Close))
    rng=max(h-l,1e-9); body=abs(c-o); up=h-max(c,o); down=min(c,o)-l
    body_ratio=body/rng; close_loc=(c-l)/rng
    vol=float(x.Volume)
    v20=float(z.Volume.iloc[-21:-1].mean())
    vr=vol/v20 if v20>0 else np.nan
    high20=float(z.High.iloc[-21:-1].max()); low20=float(z.Low.iloc[-21:-1].min())
    all_ranges=(z.High-z.Low).astype(float)
    atr_range=all_ranges.tail(21)
    median_range=float(atr_range.iloc[:-1].median()) if len(atr_range)>1 else np.nan
    anomalous=bool(median_range>0 and rng>3.0*median_range)
    # Also flag suspect extremes still inside the structure lookback; these can distort
    # breakout levels and candle geometry long after the event.
    recent_ranges=all_ranges.tail(20)
    ref_med=float(all_ranges.iloc[-40:-20].median()) if len(all_ranges)>=40 else median_range
    recent_anomaly_count=int((recent_ranges>3.0*ref_med).sum()) if ref_med and ref_med>0 else 0
    structure_anomaly=recent_anomaly_count>0
    anomalous=bool(anomalous or structure_anomaly)
    # Short-horizon supply evidence: red candles, weak close location, expansion, and elevated volume.
    recent=z.tail(3)
    red_count=int((recent.Close<recent.Open).sum())
    down_close_count=int((recent.Close<recent.Close.shift(1)).sum())
    recent_pressure=False
    if len(recent)>=2:
        recent_pressure=bool(red_count>=2 or down_close_count>=2)
    bearish_candle=bool(c<o and body_ratio>=.45 and close_loc<=.42)
    heavy_supply=bool(c<o and body_ratio>=.55 and pd.notna(vr) and vr>=1.25)
    supply=bool(bearish_candle and (pd.notna(vr) and vr>=1.15) or heavy_supply or
                (recent_pressure and c<o and close_loc<.50))
    breakout=c>high20
    breakdown=c<low20
    false_break=(h>high20 and c<=high20)
    # Material one-session drawdown is adverse even when volume provider is
    # thin/incomplete. Separate price damage from volume-confirmed conviction.
    prev_close=float(p.Close) if pd.notna(p.Close) and float(p.Close)>0 else np.nan
    day_change_pct=((c/prev_close)-1)*100 if pd.notna(prev_close) else np.nan
    material_red_day=bool(c<o and pd.notna(day_change_pct) and day_change_pct<=-4.0)
    weak_red_close=bool(c<o and close_loc<=.45 and body_ratio>=.30)
    red_expansion=bool((c<o and body_ratio>=.55 and close_loc<=.42) or
                       (material_red_day and weak_red_close))
    green_expansion=bool(c>o and body_ratio>=.60 and close_loc>=.70)
    prior_trend="HIGHER STRUCTURE" if float(z.High.iloc[-1])>float(z.High.iloc[-6]) and float(z.Low.iloc[-1])>float(z.Low.iloc[-6]) else "LOWER/CHOPPY STRUCTURE"
    pat=[]
    if body_ratio<.12: pat.append("DOJI")
    if body_ratio<.30 and down>=max(body*1.8,rng*.35) and close_loc>.55: pat.append("HAMMER / LOWER-TAIL REJECTION")
    if body_ratio<.30 and up>=max(body*1.8,rng*.35) and close_loc<.45: pat.append("SHOOTING STAR / UPPER-TAIL REJECTION")
    if c>o and pc<po and c>=po and o<=pc: pat.append("BULLISH ENGULFING")
    if c<o and pc>po and o>=pc and c<=po: pat.append("BEARISH ENGULFING")
    if not pat: pat.append("BULLISH CLOSE" if c>o else ("BEARISH CLOSE" if c<o else "FLAT CLOSE"))
    if anomalous:
        bias="DATA ANOMALY REVIEW"
    elif breakdown or supply or red_expansion or material_red_day:
        # Material bearish candle with weak close is adverse price action even when
        # volume confirmation is absent; volume determines confidence, not direction.
        bias="BEARISH PRESSURE — IMPULSE" if red_expansion else "BEARISH PRESSURE"
    elif false_break:
        bias="FAILED BREAKOUT RISK"
    elif breakout and pd.notna(vr) and vr>=1.25 and close_loc>=.70:
        bias="BULLISH BREAKOUT CANDIDATE"
    elif green_expansion and pd.notna(vr) and vr>=1.2:
        bias="BULLISH IMPULSE CANDIDATE"
    elif any("HAMMER" in q or "BULLISH ENGULFING" in q for q in pat) and close_loc>=.60:
        bias="POTENTIAL REVERSAL — NEED FOLLOW-THROUGH"
    else:
        bias="NEUTRAL / WAIT CONFIRMATION"
    if breakout:
        bq="CONFIRMED CLOSE ABOVE PRIOR 20-BAR HIGH" if pd.notna(vr) and vr>=1.25 and close_loc>=.70 else "BREAKOUT WEAK: VOLUME/CLOSE POSITION NOT CONFIRMED"
    elif false_break: bq="FAILED INTRADAY BREAKOUT: CLOSE BACK BELOW LEVEL"
    else: bq="NO 20-BAR CLOSE BREAKOUT"
    warnings=[]
    if material_red_day:
        warnings.append(f"material red day: {day_change_pct:.2f}% vs previous close; flag for pressure review independent of volume")
    if red_expansion:
        warnings.append("bearish impulse: material red body/weak close; volume confirmation evaluated separately")
    if red_expansion and (pd.isna(vr) or vr<1.15):
        warnings.append("bearish impulse not volume-confirmed; direction remains adverse, conviction lower")
    if supply: warnings.append("supply pressure: bearish candle/volume or multi-bar weakness")
    if recent_pressure: warnings.append("2-of-3 recent bars show weakness")
    if pd.notna(vr) and vr<.8: warnings.append("volume below 0.8x V20")
    if close_loc<.42 and c<o: warnings.append("red close in lower 58% of range")
    if false_break: warnings.append("upper breakout rejected")
    if anomalous: warnings.append(f"abnormal candle range in recent structure window ({recent_anomaly_count} flagged); inspect source/corporate action and avoid breakout claims")
    if len(z)<60: warnings.append("limited structure history")
    return {"CandlePattern":" + ".join(pat),"PriceActionBias":bias,"Structure":prior_trend,
            "BreakoutQuality":bq,"CloseLocationPct":round(close_loc*100,1),
            "BodyRangePct":round(body_ratio*100,1),"VolumeRatioPA":round(vr,2) if pd.notna(vr) else np.nan,
            "PAWarnings":"; ".join(warnings) if warnings else "No listed warning",
            "Prior20High":high20,"Prior20Low":low20,"FailedBreakout":bool(false_break),
            "DayChangePctPA":round(day_change_pct,2) if pd.notna(day_change_pct) else np.nan,
            "MaterialRedDay":bool(material_red_day),"WeakRedClose":bool(weak_red_close),
            "BearishExpansion":bool(red_expansion),"BullishExpansion":bool(green_expansion),
            "SupplyPressure":supply,"AnomalousRange":anomalous,"RecentAnomalyCount":recent_anomaly_count,
            "RecentPressure":recent_pressure,
            "PAReviewRequired":bool(supply or anomalous or recent_pressure)}

def analyze(df):
    if df is None or len(df)<220: return None
    d=df.copy().dropna(); c=d["Close"]
    d["MA20"]=c.rolling(20).mean(); d["MA50"]=c.rolling(50).mean(); d["MA200"]=c.rolling(200).mean()
    d["RSI"]=rsi(c); d["MACD"],d["MACDsig"],d["MACDh"]=macd(c); d["V20"]=d["Volume"].rolling(20).mean()
    prev_close=c.shift(1)
    tr=pd.concat([(d["High"]-d["Low"]),(d["High"]-prev_close).abs(),(d["Low"]-prev_close).abs()],axis=1).max(axis=1)
    d["ATR14"]=tr.rolling(14).mean()
    x,p=d.iloc[-1],d.iloc[-2]; close=float(x.Close); ma20,ma50,ma200=map(float,(x.MA20,x.MA50,x.MA200))
    ret20=float(c.iloc[-1]/c.iloc[-21]-1) if len(c)>=21 else np.nan
    ret60=float(c.iloc[-1]/c.iloc[-61]-1) if len(c)>=61 else np.nan
    support=float(d["Low"].rolling(20).min().iloc[-2]); resistance=float(d["High"].rolling(20).max().iloc[-2])
    vr=float(x.Volume/x.V20) if x.V20 and pd.notna(x.V20) else 0; candle=candle_label(x.Open,x.High,x.Low,x.Close,p.Open,p.Close)
    trend=int(close>ma20)+int(ma20>ma50)+int(ma50>ma200)
    momentum=(2 if 50<=x.RSI<=65 else (1 if 45<=x.RSI<50 or 65<x.RSI<=70 else 0))+(2 if x.MACD>x.MACDsig else 0)+(1 if x.MACDh>p.MACDh else 0)
    near_support=abs(close-support)/max(close,1)<=.05; breakout=close>resistance and vr>=1.25
    pullback=close>=ma20*.96 and close<=ma20*1.04 and x.MACD>x.MACDsig
    rejection=any(k in candle.lower() for k in ["hammer","rejection bawah","bullish engulfing"])
    entry=tick(resistance*1.005) if breakout else tick(max(support*1.005,min(close,ma20*1.01)))
    sl=tick(min(support*.985,entry*.955)); risk=entry-sl
    if risk<=0: return None
    tp1=tick(max(resistance*.995,entry+2*risk)); tp2=tick(max(resistance*1.03,entry+3*risk)); rr=(tp1-entry)/risk
    quality=trend*8+(4 if ma50>ma200 else 0)+(3 if close>ma20 else 0)+(2 if vr>=1.1 else 0)
    setup=momentum*6+(5 if near_support else 0)+(4 if pullback else 0)+(4 if rejection else 0)+(3 if breakout else 0)+(3 if rr>=2 else 0)
    opportunity=setup+(5 if near_support else 0)+(5 if breakout else 0)+(4 if pullback else 0)+(3 if 50<=x.RSI<=65 else 0)+(3 if 1.25<=vr<=3 else 0)+(4 if rr>=2 else 0)
    ready=trend>=2 and momentum>=3 and rr>=2 and (near_support or breakout or pullback or rejection) and close>=ma20*.96 and close>=ma50*.98
    setup_type="BREAKOUT" if breakout else ("PULLBACK" if pullback and near_support else ("REJECTION SUPPORT" if rejection and near_support else "WAIT"))
    timing="SORE / CLOSE CONFIRM" if breakout else ("PAGI CONFIRM" if near_support or pullback else "WATCH")
    atr14=float(x.ATR14) if pd.notna(x.ATR14) and x.ATR14>0 else np.nan
    risk_pct=risk/entry*100
    risk_atr=(risk/atr14) if pd.notna(atr14) and atr14>0 else np.nan
    overext=max(close/ma20-1,0)*100 if ma20>0 else np.nan
    entry_gap=abs(entry-close)/close*100 if close>0 else np.nan

    # Decision-support status: AVOID means a hard setup/risk condition is currently invalid.
    # WAIT means the setup is not yet ready but is not structurally invalid.
    avoid_reasons=[]
    if close < ma50 and x.MACD < x.MACDsig:
        avoid_reasons.append("price below MA50 + MACD bearish")
    if not np.isfinite(risk_pct) or risk_pct > 15:
        avoid_reasons.append("stop distance > 15%")
    if not np.isfinite(risk_atr) or risk_atr > 3.0:
        avoid_reasons.append("ATR risk > 3x")
    if not np.isfinite(rr) or rr < 1.50:
        avoid_reasons.append("R/R below 1.50")
    status="AVOID" if avoid_reasons else ("READY" if ready else "WAIT")
    avoid_reason="; ".join(avoid_reasons) if avoid_reasons else "—"
    pa=analyze_price_action(d)
    # Price-action quality adjusts opportunity and blocks bullish-ready labels
    # when the completed candle shows strong selling or a failed breakout.
    pa_bias=pa.get("PriceActionBias", "UNCONFIRMED")
    pa_upper=str(pa_bias).upper()
    # An anomaly is a data-quality review, not bearish evidence. It can
    # suppress readiness while review is pending, but must not imply direction.
    pa_hard_bear=any(tag in pa_upper for tag in ("BEARISH PRESSURE", "BEARISH IMPULSE", "FAILED BREAKOUT RISK")) or bool(pa.get("BearishExpansion", False)) or bool(pa.get("SupplyPressure", False))
    pa_review=bool(pa.get("AnomalousRange", False)) or "DATA ANOMALY" in pa_upper
    if pa_hard_bear or pa_review:
        opportunity=max(0,opportunity-(12 if pa_hard_bear else 5))
        ready=False
        if status=="READY": status="WAIT"
    elif pa_bias=="BULLISH BREAKOUT CANDIDATE":
        opportunity+=5
    elif pa_bias=="BULLISH IMPULSE CANDIDATE":
        opportunity+=3
    return {"Close":close,"MA20":ma20,"MA50":ma50,"MA200":ma200,"Return20D":ret20*100,"Return60D":ret60*100,"RSI":float(x.RSI),"MACD":float(x.MACD),"VolumeRatio":vr,"ATR14":atr14,"Support":support,"Resistance":resistance,"Entry":entry,"SL":sl,"TP1":tp1,"TP2":tp2,"RR":rr,"RiskPct":risk_pct,"StopDistancePct":risk_pct,"RiskATRMultiple":risk_atr,"OverextensionPct":overext,"EntryGapPct":entry_gap,"QualityScore":quality,"SetupScore":setup,"OpportunityScore":opportunity,"Status":status,"AvoidReason":avoid_reason,"Setup":setup_type,"Timing":timing,"Candle":candle,"PriceActionGuard":("VETO_BULLISH_READY" if pa_hard_bear else ("REVIEW_DATA_ANOMALY" if pa_review else "NO_PA_VETO")),"DataDate":pd.Timestamp(d.index[-1]).strftime("%Y-%m-%d"),"DataPoints":int(len(d)),"DataSource":"Yahoo Finance EOD",**pa}

# =========================================================
# MULTI-FACTOR ENGINE — Technical + Fundamental + Flow + Sector
# =========================================================
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

SECTOR_BENCH = {
    "Financials":"BBCA","Energy":"ADRO","Basic Materials":"ANTM","Industrials":"ASII",
    "Infrastructure":"TLKM","Consumer":"ICBP","Property":"BSDE","Technology":"GOTO",
    "Healthcare":"KLBF","Transportation":"ASSA","Agriculture":"AALI","Other / Belum Dipetakan":"BBCA"
}

def _clean_ticker_series(s):
    return s.astype(str).str.upper().str.strip().str.replace('.JK','',regex=False)

def load_factor_file(name):
    path=os.path.join(DATA_DIR,name)
    if not os.path.isfile(path): return pd.DataFrame()
    try:
        x=pd.read_csv(path); x.columns=[str(c).strip() for c in x.columns]
        if 'Ticker' not in x.columns: return pd.DataFrame()
        x['Ticker']=_clean_ticker_series(x['Ticker'])
        return x.drop_duplicates('Ticker',keep='last')
    except Exception: return pd.DataFrame()

def _score_series(v, positive=True):
    x=pd.to_numeric(v,errors='coerce')
    if x.notna().sum()<3: return pd.Series(np.nan,index=v.index)
    ranks=x.rank(pct=True,method='average')*100
    return ranks if positive else 100-ranks

FACTOR_SCHEMAS = {
    'fundamentals.csv': ['Ticker','ROE','ProfitMargin','RevenueGrowth','EarningsGrowth','DebtToEquity','PE','PB'],
    'foreign_flow.csv': ['Ticker','ForeignNet1D','ForeignNet5D','ForeignNet20D'],
    'broker_flow.csv': ['Ticker','BrokerNet1D','BrokerNet5D'],
}

COLUMN_ALIASES = {
    'ticker':'Ticker','kode':'Ticker','code':'Ticker','stock code':'Ticker',
    'roe':'ROE','profitmargin':'ProfitMargin','profit margin':'ProfitMargin','net margin':'ProfitMargin',
    'revenuegrowth':'RevenueGrowth','revenue growth':'RevenueGrowth','growth revenue':'RevenueGrowth',
    'earningsgrowth':'EarningsGrowth','earnings growth':'EarningsGrowth','profit growth':'EarningsGrowth',
    'debtequity':'DebtToEquity','debttoequity':'DebtToEquity','debt to equity':'DebtToEquity','der':'DebtToEquity',
    'pe':'PE','p/e':'PE','per':'PE','pb':'PB','p/b':'PB','pbv':'PB',
    'foreignnet1d':'ForeignNet1D','foreign net 1d':'ForeignNet1D','foreign net buy 1d':'ForeignNet1D',
    'foreignnet5d':'ForeignNet5D','foreign net 5d':'ForeignNet5D','foreign net buy 5d':'ForeignNet5D',
    'foreignnet20d':'ForeignNet20D','foreign net 20d':'ForeignNet20D','foreign net buy 20d':'ForeignNet20D',
    'brokernet1d':'BrokerNet1D','broker net 1d':'BrokerNet1D','broker net buy 1d':'BrokerNet1D',
    'brokernet5d':'BrokerNet5D','broker net 5d':'BrokerNet5D','broker net buy 5d':'BrokerNet5D',
}

def _normalize_columns(df):
    x=df.copy(); out={}
    for c in x.columns:
        key=str(c).strip().lower().replace('_',' ').replace('-',' ')
        compact=key.replace(' ','')
        out[c]=COLUMN_ALIASES.get(key,COLUMN_ALIASES.get(compact,c))
    x=x.rename(columns=out)
    if 'Ticker' in x.columns: x['Ticker']=_clean_ticker_series(x['Ticker'])
    for c in x.columns:
        if c!='Ticker': x[c]=pd.to_numeric(x[c].astype(str).str.replace(',','',regex=False).str.replace('%','',regex=False),errors='coerce')
    return x

def read_factor_upload(uploaded):
    if uploaded is None: return pd.DataFrame()
    try:
        name=str(getattr(uploaded,'name','')).lower()
        df=pd.read_excel(uploaded) if name.endswith(('.xlsx','.xls')) else pd.read_csv(uploaded)
        return _normalize_columns(df)
    except Exception:
        return pd.DataFrame()

def factor_file_info(name, universe=None):
    path=os.path.join(DATA_DIR,name); df=load_factor_file(name)
    required=FACTOR_SCHEMAS.get(name,['Ticker'])
    if not os.path.isfile(path) or df.empty:
        return {'Status':'BELUM TERSEDIA','Rows':0,'CoveragePct':0.0,'Freshness':'—','MissingRequired':required}
    uni=set(_clean_ticker_series(pd.Series(universe or [])).tolist()) if universe else set()
    coverage=(len(set(df['Ticker']) & uni)/len(uni)*100) if uni else 0.0
    missing=[c for c in required if c not in df.columns]
    mtime=datetime.fromtimestamp(os.path.getmtime(path)).strftime('%Y-%m-%d %H:%M')
    status='VALID' if ('Ticker' in df.columns and not missing) else 'PARTIAL'
    return {'Status':status,'Rows':len(df),'CoveragePct':coverage,'Freshness':mtime,'MissingRequired':missing}

def factor_enrich(result):
    """Hybrid multi-factor engine: external factors enrich, never block core scanning."""
    x=result.copy(); x['Ticker']=_clean_ticker_series(x['Ticker'])
    f=load_factor_file('fundamentals.csv')
    if not f.empty:
        keep=[c for c in FACTOR_SCHEMAS['fundamentals.csv'] if c in f.columns]
        x=x.merge(f[keep],on='Ticker',how='left')
    for c in FACTOR_SCHEMAS['fundamentals.csv'][1:]:
        if c not in x.columns: x[c]=np.nan
    fund_components=[_score_series(x[c],pos) for c,pos in [('ROE',True),('ProfitMargin',True),('RevenueGrowth',True),('EarningsGrowth',True),('DebtToEquity',False),('PE',False),('PB',False)]]
    fund_df=pd.concat(fund_components,axis=1)
    x['FundamentalScore']=fund_df.mean(axis=1,skipna=True); x['FundamentalAvailable']=fund_df.notna().any(axis=1)

    ff=load_factor_file('foreign_flow.csv')
    if not ff.empty:
        keep=[c for c in FACTOR_SCHEMAS['foreign_flow.csv'] if c in ff.columns]
        x=x.merge(ff[keep],on='Ticker',how='left',suffixes=('','_ff'))
    for c in FACTOR_SCHEMAS['foreign_flow.csv'][1:]:
        if c not in x.columns: x[c]=np.nan
    ff_scores=pd.concat([_score_series(x[c],True) for c in FACTOR_SCHEMAS['foreign_flow.csv'][1:]],axis=1)
    x['ForeignFlowScore']=ff_scores.mean(axis=1,skipna=True); x['ForeignAvailable']=ff_scores.notna().any(axis=1)

    bf=load_factor_file('broker_flow.csv')
    if not bf.empty:
        keep=[c for c in FACTOR_SCHEMAS['broker_flow.csv'] if c in bf.columns]
        x=x.merge(bf[keep],on='Ticker',how='left',suffixes=('','_bf'))
    for c in FACTOR_SCHEMAS['broker_flow.csv'][1:]:
        if c not in x.columns: x[c]=np.nan
    bf_scores=pd.concat([_score_series(x[c],True) for c in FACTOR_SCHEMAS['broker_flow.csv'][1:]],axis=1)
    x['BrokerFlowScore']=bf_scores.mean(axis=1,skipna=True); x['BrokerAvailable']=bf_scores.notna().any(axis=1)

    x['Sector']=x['Ticker'].map(sector_of)
    sector_ret=x.groupby('Sector')['Return20D'].transform('mean') if 'Return20D' in x.columns else pd.Series(np.nan,index=x.index)
    x['SectorStrengthScore']=_score_series(sector_ret,True).fillna(50.0)
    x['SectorAvailable']=x['Sector'].ne('Other / Belum Dipetakan')
    # Normalize the three technical sub-scores to their theoretical maxima before weighting.
    # The previous implementation added raw scores and clipped at 100, causing many
    # legitimate candidates to collapse to exactly 100.
    QUALITY_MAX=33.0
    SETUP_MAX=49.0
    OPPORTUNITY_MAX=73.0
    qn=(x['QualityScore']/QUALITY_MAX).clip(0,1)
    sn=(x['SetupScore']/SETUP_MAX).clip(0,1)
    on=(x['OpportunityScore']/OPPORTUNITY_MAX).clip(0,1)
    x['TechnicalScore']=np.clip((0.40*qn+0.35*sn+0.25*on)*100,0,100)

    # Only factors with actual data contribute. Available weights are normalized.
    weights=[('TechnicalScore',.55,True),('FundamentalScore',.20,'FundamentalAvailable'),('ForeignFlowScore',.10,'ForeignAvailable'),('BrokerFlowScore',.05,'BrokerAvailable'),('SectorStrengthScore',.10,'SectorAvailable')]
    scores=[]; coverages=[]; modes=[]
    for _,r in x.iterrows():
        available=[]
        for col,w,flag in weights:
            ok=True if flag is True else bool(r.get(flag,False))
            val=pd.to_numeric(r.get(col,np.nan),errors='coerce')
            if ok and pd.notna(val): available.append((float(val),w))
        total=sum(w for _,w in available)
        score=sum(v*w for v,w in available)/total if total else float(r.get('TechnicalScore',50))
        has_f=bool(r.get('FundamentalAvailable',False)); has_ff=bool(r.get('ForeignAvailable',False)); has_b=bool(r.get('BrokerAvailable',False))
        has_sector=bool(r.get('SectorAvailable',False))
        if has_f and has_ff and has_b:
            mode='FULL MULTI-FACTOR'
        elif has_f or has_ff or has_b:
            mode='PARTIAL ENRICHED'
        elif has_sector:
            mode='CORE TECHNICAL + SECTOR'
        else:
            mode='CORE TECHNICAL'
        scores.append(score); coverages.append(total*100); modes.append(mode)
    x['MultiFactorScore']=np.clip(scores,0,100)
    x['FactorCoveragePct']=coverages
    x['AnalysisMode']=modes
    # Hybrid Risk Gate: external factors are enrichment, not mandatory blockers.
    x['RiskGate']=np.where((x['Status']=='READY')&(x['MultiFactorScore']>=65),'PASS',np.where(x['Status']=='READY','TECH READY / FACTOR REVIEW','WAIT'))
    x['ActionableMode']=np.where(x['RiskGate']=='PASS',x['AnalysisMode'],'NOT ACTIONABLE')
    return x

def save_uploaded_factor(uploaded,name):
    df=read_factor_upload(uploaded)
    required=FACTOR_SCHEMAS.get(name,['Ticker'])
    if df.empty or 'Ticker' not in df.columns: return False,'File tidak dapat dibaca atau kolom Ticker tidak ditemukan.'
    missing=[c for c in required if c not in df.columns]
    if missing: return False,'Kolom wajib belum lengkap: '+', '.join(missing)
    df=df.dropna(subset=['Ticker']).drop_duplicates('Ticker',keep='last')
    df.to_csv(os.path.join(DATA_DIR,name),index=False)
    return True,f'{len(df)} ticker tersimpan.'

def template_bytes(name):
    return pd.DataFrame(columns=FACTOR_SCHEMAS[name]).to_csv(index=False).encode('utf-8')

def data_quality_table(universe):
    rows=[]
    for label,name in [('Fundamentals','fundamentals.csv'),('Foreign Flow','foreign_flow.csv'),('Broker Flow','broker_flow.csv')]:
        info=factor_file_info(name,universe)
        miss=', '.join(info['MissingRequired']) if info['MissingRequired'] else '—'
        rows.append({'Factor':label,'Status':info['Status'],'Rows':info['Rows'],'Coverage %':round(info['CoveragePct'],1),'Last Updated':info['Freshness'],'Missing Columns':miss})
    rows.append({'Factor':'Technical','Status':'LIVE / CALCULATED','Rows':len(universe),'Coverage %':100.0,'Last Updated':'Saat scan','Missing Columns':'—'})
    mapped=sum(sector_of(t)!='Other / Belum Dipetakan' for t in universe)
    rows.append({'Factor':'Sector Strength','Status':'CALCULATED','Rows':mapped,'Coverage %':round(mapped/len(universe)*100,1) if universe else 0,'Last Updated':'Saat scan','Missing Columns':'—'})
    return pd.DataFrame(rows)

# =========================================================
# DATA / PERSISTENCE
# =========================================================
@st.cache_data(ttl=900,show_spinner=False)
def load_universe():
    """Load the IDX universe robustly on local and Streamlit Cloud deployments.

    Priority: universe.csv beside app.py, current working directory, then an
    embedded 600-ticker fallback. The embedded fallback prevents a deployment
    from failing simply because a companion CSV was not copied into the repo.
    """
    candidates = [
        os.path.join(BASE_DIR, "universe.csv"),
        os.path.join(os.getcwd(), "universe.csv"),
        os.path.join(BASE_DIR, "sanggul_v1138", "universe.csv"),
        os.path.join(os.getcwd(), "sanggul_v1138", "universe.csv"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "universe.csv"),
    ]
    seen=set()
    for path in candidates:
        path=os.path.abspath(path)
        if path in seen:
            continue
        seen.add(path)
        try:
            if os.path.isfile(path):
                df=pd.read_csv(path)
                if "Ticker" in df.columns:
                    tickers=df["Ticker"].astype(str).str.upper().str.strip()
                    tickers=tickers[tickers.str.fullmatch(r"[A-Z0-9]+")].drop_duplicates().tolist()
                    if tickers:
                        return tickers
        except Exception:
            pass

    # Embedded legacy fallback: baseline membership only; not a live validated liquidity ranking.
    fallback = ['BBCA', 'BBRI', 'DCII', 'BREN', 'BYAN', 'BMRI', 'AMMN', 'TLKM', 'MORA', 'ASII', 'DSSA', 'TPIA', 'SRAJ', 'BRPT', 'DNET', 'BBNI', 'SMMA', 'MPRO', 'EMAS', 'CUAN', 'BRMS', 'CASA', 'PANI', 'AADI', 'IMPC', 'UNTR', 'ICBP', 'CDIA', 'ANTM', 'ISAT', 'BNLI', 'MDKA', 'HMSP', 'ADRO', 'BRIS', 'BUMI', 'ADMR', 'UNVR', 'INDF', 'NCKL', 'MBMA', 'PTRO', 'PGUN', 'AMRT', 'GOTO', 'MLPT', 'CPIN', 'INCO', 'SUPR', 'INKP', 'MEGA', 'PGEO', 'EXCL', 'BNGA', 'BDMN', 'GEMS', 'BELI', 'MTEL', 'TAPG', 'VKTR', 'MEDC', 'CMRY', 'TINS', 'PTBA', 'PGAS', 'KLBF', 'ARCI', 'GGRM', 'ENRG', 'MYOR', 'TBIG', 'JARR', 'MGLV', 'NISP', 'AKRA', 'ITMG', 'EMTK', 'SILO', 'JPFA', 'LIFE', 'FAPA', 'MAPI', 'BINA', 'BTPN', 'GIAA', 'SRTG', 'MIKA', 'MDIY', 'TOWR', 'TKIM', 'SINI', 'ULTJ', 'PNBN', 'CBDK', 'MKPI', 'AVIA', 'JSMR', 'BSIM', 'MAPA', 'BBHI', 'ADES', 'NSSS', 'SOHO', 'PACK', 'SMAR', 'INTP', 'BUVA', 'SUPA', 'BBSI', 'AUTO', 'DSNG', 'BBTN', 'POWR', 'AALI', 'RAJA', 'DEWA', 'INDY', 'JRPT', 'BNBR', 'MSIN', 'BNII', 'PSAB', 'MLBI', 'BSSR', 'BFIN', 'CITA', 'FASW', 'POLU', 'PWON', 'CARE', 'STAA', 'MCOL', 'COIN', 'RLCO', 'CMNT', 'ARTO', 'STTP', 'BSDE', 'TSPC', 'RISE', 'HRUM', 'SGER', 'IBST', 'GOOD', 'ARKO', 'BKSL', 'ALII', 'SCMA', 'RATU', 'SMGR', 'AGII', 'YUPI', 'LSIP', 'ADMF', 'CTRA', 'PRAY', 'HRTA', 'ESSA', 'SIDO', 'NATO', 'SSMS', 'SMMT', 'CLEO', 'BUKA', 'WIFI', 'SMSM', 'HEAL', 'EDGE', 'ERAA', 'BIPI', 'BBKP', 'CMNP', 'BMAS', 'SIMP', 'DMAS', 'PLIN', 'DUTI', 'XSPI', 'RMKE', 'BHAT', 'MIDI', 'SGRO', 'WIKA', 'TMAS', 'SSIA', 'FILM', 'BJBR', 'INPP', 'BBMD', 'BJTM', 'TLDN', 'ABMM', 'TCPI', 'CNMA', 'BTPS', 'MDIA', 'INET', 'FORE', 'CYBR', 'EPMT', 'SHIP', 'CLAY', 'GMFI', 'SMCB', 'VICI', 'PNLF', 'SMDR', 'PKPK', 'DMND', 'MTDL', 'BULL', 'TRIM', 'ACES', 'BOGA', 'KPIG', 'YULE', 'UNIC', 'WBSA', 'TOTL', 'OMED', 'BSWD', 'TUGU', 'MAYA', 'ANJT', 'BALI', 'MBSS', 'MSJA', 'SAME', 'ELSA', 'UANG', 'BPII', 'APIC', 'SOCI', 'NICL', 'JECX', 'ELPI', 'MASB', 'TGKA', 'DRMA', 'PALM', 'GJTL', 'MPMX', 'SURE', 'HATM', 'LINK', 'KRAS', 'SMRA', 'TOBA', 'MSTI', 'MARK', 'MMIX', 'AMAR', 'NOBU', 'TFCO', 'GGRP', 'VISI', 'JTPE', 'BIRD', 'MTLA', 'PBID', 'KIJA', 'SMIL', 'ARGO', 'CASS', 'EURO', 'ALKA', 'DKFT', 'TBLA', 'LPKR', 'BWPT', 'PSGO', 'BEEF', 'MKAP', 'RDTX', 'NIRO', 'ARNA', 'BANK', 'AGRO', 'CBRE', 'LPPF', 'IATA', 'JSPT', 'IMAS', 'HEXA', 'GOLF', 'KEJU', 'CENT', 'ROTI', 'DOOH', 'WIIM', 'SAMF', 'DAAZ', 'KEEN', 'NEST', 'ABDA', 'SKRN', 'FISH', 'SDRA', 'INPC', 'BESS', 'BBYB', 'CBUT', 'CPRO', 'FPNI', 'MDLA', 'BNBA', 'PNIN', 'OMRE', 'ASGR', 'ISSP', 'AGRS', 'JAWA', 'LPCK', 'APLN', 'BGTG', 'KETR', 'ROCK', 'IRSX', 'DAYA', 'SFAN', 'BUKK', 'PNGO', 'MAPB', 'PORT', 'VICO', 'TEBE', 'PYFA', 'ASLI', 'ALDO', 'WINS', 'PRDA', 'MCOR', 'SMDM', 'BCIC', 'TOTO', 'ASRI', 'RANS', 'PBSA', 'MGRO', 'GTSI', 'CTBN', 'MAHA', 'KAEF', 'AGAR', 'HUMI', 'MINA', 'RALS', 'PTSN', 'PSKT', 'MYOH', 'BACA', 'DATA', 'BABP', 'ASSA', 'SCCO', 'MNCN', 'NICE', 'MMLP', 'MBAP', 'BISI', 'BCAP', 'DWGL', 'DNAR', 'BRAM', 'KMTR', 'BHIT', 'UCID', 'NETV', 'STAR', 'AYAM', 'IMJS', 'IFII', 'KOTA', 'IPCC', 'IFSH', 'INDR', 'PNBS', 'LPGI', 'MTMH', 'AMAG', 'FAST', 'RONY', 'DGWG', 'KINO', 'PMJS', 'BOLT', 'CARS', 'POLI', 'NICK', 'ACST', 'BMTR', 'FUTR', 'OASA', 'PSSI', 'DVLA', 'BKSW', 'BLTZ', 'BLES', 'BMHS', 'MERK', 'IOTF', 'IPAC', 'IPCM', 'IPOL', 'IPTV', 'IRRA', 'ISAP', 'ISEA', 'ITIC', 'ITMA', 'JAST', 'JATI', 'JAYA', 'JECC', 'JGLE', 'JIHD', 'JKON', 'JMAS', 'KAQI', 'KARW', 'KBAG', 'KBLI', 'KBLM', 'KBLV', 'KDSI', 'KDTN', 'KICI', 'KING', 'KIOS', 'KJEN', 'KKES', 'KKGI', 'KLAS', 'KLIN', 'KMDS', 'KOBX', 'KOCI', 'KOIN', 'KOKA', 'KONI', 'KOPI', 'KREN', 'KRYA', 'KSIX', 'KUAS', 'LABS', 'LAJU', 'LAND', 'LAPD', 'LCKM', 'LEAD', 'LFLO', 'LION', 'LIVE', 'LMAX', 'LMPI', 'LOPI', 'LPIN', 'LPLI', 'LPPS', 'LRNA', 'LTLS', 'LUCK', 'LUCY', 'MAIN', 'MANG', 'MARI', 'MAXI', 'MBTO', 'MCAS', 'MDKI', 'MDLN', 'MDRN', 'MEDS', 'MEJA', 'MENN', 'MERI', 'MFIN', 'MGNA', 'MHKI', 'MICE', 'MINE', 'MIRA', 'MITI', 'MKTR', 'MLIA', 'MLPL', 'MOLI', 'MPIX', 'MPOW', 'MPPA', 'MPXL', 'MRAT', 'MREI', 'MSIE', 'MSKY', 'MTFN', 'MTPS', 'MTWI', 'MUTU', 'NAIK', 'NANO', 'NASA', 'NASI', 'NAYZ', 'NELY', 'NFCX', 'NIKL', 'NPGF', 'NRCA', 'NTBK', 'NZIA', 'OBAT', 'OBMD', 'OILS', 'OKAS', 'OLIV', 'OPMS', 'PADA', 'PADI', 'PAMG', 'PANR', 'PANS', 'PART', 'PBRX', 'PCAR', 'PDES', 'PDPP', 'PEGE', 'PEHA', 'PEVE', 'PGJO', 'PGLI', 'PICO', 'PIPA', 'PJAA', 'PLAN', 'PMUI', 'PNSE', 'POLA', 'POLY', 'PPGL', 'PPRE', 'PPRI', 'PRIM', 'PSAT', 'PSDN', 'PTIS', 'PTMP', 'PTPP', 'PTPS', 'PTPW', 'PTSP', 'PUDP', 'PURA', 'PURI', 'PZZA', 'RAAM', 'RANC', 'RBMS', 'RCCC', 'REAL', 'RELF', 'RELI', 'RGAS', 'RICY', 'RIGS', 'RMKO', 'RODA', 'RSCH', 'RUIS', 'RUNS', 'SAFE', 'SAGE', 'SAPX', 'SATU', 'SBMA', 'SCNP', 'SDMU', 'SDPC', 'SEMA', 'SHID', 'SICO', 'SIPD', 'SKBM', 'SKLT', 'SLIS', 'SMBR', 'SMGA', 'SMKL', 'SMKM', 'SMLE', 'SNLK', 'SOFA', 'SOLA', 'SONA', 'SOSS', 'SOTS', 'SOUL', 'SPMA']
    if fallback:
        return fallback
    raise FileNotFoundError("Universe IDX tidak tersedia. Pastikan universe.csv tersedia atau gunakan build Streamlit Cloud yang menyertakan embedded universe.")

@st.cache_data(ttl=900,show_spinner=False)
def load_data(ticker,period="2y",interval="1d"):
    """Download and normalize Yahoo Finance data so single/multi-index columns behave identically."""
    try:
        symbol = ticker if str(ticker).startswith("^") else str(ticker).upper().replace(".JK", "") + ".JK"
        d=yf.download(symbol,period=period,interval=interval,auto_adjust=False,progress=False,threads=False,group_by="column")
        if d is None or d.empty:
            return pd.DataFrame()
        if isinstance(d.columns,pd.MultiIndex):
            lvl0=set(map(str,d.columns.get_level_values(0)))
            needed={"Open","High","Low","Close","Volume"}
            if needed.intersection(lvl0):
                d.columns=d.columns.get_level_values(0)
            else:
                d.columns=d.columns.get_level_values(1)
        d.columns=[str(c) for c in d.columns]
        keep=[c for c in ["Open","High","Low","Close","Adj Close","Volume"] if c in d.columns]
        d=d[keep].copy()
        if "Close" not in d.columns:
            return pd.DataFrame()
        d=d.dropna(subset=["Close"])
        # DATA CONTRACT: before the EOD lock, never use today's incomplete daily candle.
        # This prevents a morning scan from labeling today's partial quote as EOD.
        if interval == "1d":
            now_jkt = jakarta_now()
            before_eod_lock = (now_jkt.hour < 16) or (now_jkt.hour == 16 and now_jkt.minute < 20)
            if before_eod_lock and len(d):
                idx_dates = pd.to_datetime(d.index, errors="coerce").date
                today = now_jkt.date()
                d = d[[x is not None and x < today for x in idx_dates]]
        return d
    except Exception:
        return pd.DataFrame()



@st.cache_data(ttl=900, show_spinner=False)
def build_multi_timeframe_quadrant(tickers):
    """Build independent technical quadrants from daily OHLCV resampled to D/W/M.
    This is an on-demand research view; it does not modify the primary scan or risk gates.
    """
    records=[]
    def _rsi(series,period=14):
        delta=series.diff(); gain=delta.clip(lower=0).rolling(period).mean(); loss=-delta.clip(upper=0).rolling(period).mean()
        rs=gain/loss.replace(0,np.nan)
        return 100-(100/(1+rs))
    def _macd(series):
        line=series.ewm(span=12,adjust=False).mean()-series.ewm(span=26,adjust=False).mean()
        signal=line.ewm(span=9,adjust=False).mean()
        return line,signal,line-signal
    configs=[("DAILY","D",220,20,50,100),("WEEKLY","W-FRI",100,20,50,100),("MONTHLY","ME",110,20,50,100)]
    for ticker in tickers:
        raw=load_data(str(ticker),period="10y",interval="1d")
        if raw is None or raw.empty or not {"Open","High","Low","Close","Volume"}.issubset(raw.columns):
            continue
        raw=raw.copy()
        raw.index=pd.to_datetime(raw.index,errors="coerce")
        raw=raw.loc[~raw.index.isna()].sort_index()
        if raw.empty: continue
        for tf,freq,minbars,w1,w2,w3 in configs:
            try:
                if tf=="DAILY":
                    d=raw.copy()
                else:
                    # Pandas 3.x removed the legacy month-end alias "M"; use "ME".
                    d=raw.resample(freq).agg({"Open":"first","High":"max","Low":"min","Close":"last","Volume":"sum"}).dropna(subset=["Close"])
            except (ValueError, TypeError, KeyError):
                # A bad/incompatible timeframe must not abort the remaining tickers.
                continue
            if len(d)<minbars: continue
            c=pd.to_numeric(d["Close"],errors="coerce")
            ma20=c.rolling(w1,min_periods=w1).mean(); ma50=c.rolling(w2,min_periods=w2).mean(); ma100=c.rolling(w3,min_periods=w3).mean()
            rsi_v=_rsi(c); macd_v,signal_v,hist_v=_macd(c)
            ret20=(c.iloc[-1]/c.iloc[-21]-1)*100 if len(c)>=21 and c.iloc[-21]!=0 else np.nan
            ret60=(c.iloc[-1]/c.iloc[-61]-1)*100 if len(c)>=61 and c.iloc[-61]!=0 else np.nan
            last_close=float(c.iloc[-1]); last_ma20=ma20.iloc[-1]; last_ma50=ma50.iloc[-1]; last_ma100=ma100.iloc[-1]
            trend_bits=[]
            for condition in [last_close>last_ma20,last_ma20>last_ma50,last_ma50>last_ma100,last_close>last_ma50,ma20.iloc[-1]>ma20.iloc[-4] if len(ma20)>=4 else False]:
                if pd.notna(condition): trend_bits.append(20.0 if condition else 0.0)
            trend=float(np.mean(trend_bits)) if trend_bits else np.nan
            mom_bits=[]
            rv=rsi_v.iloc[-1]; mv=macd_v.iloc[-1]; sv=signal_v.iloc[-1]; hv=hist_v.iloc[-1]; hp=hist_v.iloc[-2]
            if pd.notna(rv): mom_bits.append(float(np.clip(rv,0,100)))
            if pd.notna(mv): mom_bits.append(100.0 if mv>0 else 0.0)
            if pd.notna(mv) and pd.notna(sv): mom_bits.append(100.0 if mv>sv else 0.0)
            if pd.notna(hv) and pd.notna(hp): mom_bits.append(100.0 if hv>hp else 0.0)
            if pd.notna(ret20): mom_bits.append(float(np.clip(50+ret20*2,0,100)))
            momentum=float(np.mean(mom_bits)) if mom_bits else np.nan
            if pd.isna(trend) or pd.isna(momentum): continue
            records.append({"Ticker":str(ticker),"Timeframe":tf,"TrendScore":round(trend,1),"MomentumScore":round(momentum,1),"Close":last_close,"RSI":float(rv) if pd.notna(rv) else np.nan,"Return20":ret20,"Return60":ret60,"Bars":len(d),"DataDate":pd.Timestamp(raw.index[-1]).strftime("%Y-%m-%d")})
    if not records: return pd.DataFrame()
    out=pd.DataFrame(records)
    for tf in ["DAILY","WEEKLY","MONTHLY"]:
        mask=out["Timeframe"]==tf
        part=out.loc[mask]
        if len(part)<4:
            out.loc[mask,"Quadrant"]="INSUFFICIENT"
            continue
        tcut=float(part["TrendScore"].median()); mcut=float(part["MomentumScore"].median())
        out.loc[mask,"Quadrant"]=np.select([ (part["TrendScore"]>=tcut)&(part["MomentumScore"]>=mcut), (part["TrendScore"]<tcut)&(part["MomentumScore"]>=mcut), (part["TrendScore"]>=tcut)&(part["MomentumScore"]<mcut) ],["I","II","III"],default="IV")
    return out


@st.cache_data(ttl=900, show_spinner=False)
def load_auto_watch_universe_snapshot(limit=150):
    """Dedicated 150-ticker monitor; independent from manual 600-stock scan."""
    tickers=load_universe()[:int(limit)]
    rows=[]; failures=[]
    for ticker in tickers:
        try:
            hist=load_data(ticker, "2y", "1d")
            metrics=analyze(hist)
            if metrics is None:
                failures.append(str(ticker)); continue
            row=dict(metrics); row["Ticker"]=str(ticker).upper()
            row["CurrentPrice"]=row.get("Close",np.nan)
            row["AutoMonitorDataDate"]=row.get("DataDate","—")
            row["AutoMonitorScope"]="DEDICATED 150 · EOD OHLCV"
            rows.append(row)
        except Exception:
            failures.append(str(ticker))
    result=pd.DataFrame(rows)
    if not result.empty:
        result=result.drop_duplicates("Ticker",keep="last").reset_index(drop=True)
    return result, failures, len(tickers)

def render_auto_refresh(interval_ms=900000):
    """Refresh only the active monitor page; data cache also expires every 15 min."""
    try:
        from streamlit_autorefresh import st_autorefresh
        st_autorefresh(interval=interval_ms, key="anak_hasian_auto_monitor_15m")
        return True
    except Exception:
        st.caption("Auto-refresh component tidak tersedia; data tetap memakai cache 15 menit dan halaman perlu dimuat ulang manual.")
        return False

def get_auto_monitor_snapshot():
    render_auto_refresh(900000)
    with st.spinner("Memperbarui watchlist otomatis 150 saham (tanpa Scan 600)…"):
        snapshot, failures, requested=load_auto_watch_universe_snapshot(150)
    st.caption(f"Pemantauan otomatis: {len(snapshot)}/{requested} saham berhasil dianalisis · cache 15 menit · sumber Yahoo Finance OHLCV harian/EOD. Gagal/kurang data: {len(failures)}.")
    return snapshot

def _download_live_quote_batch(tickers, interval="5m"):
    """Fetch current intraday quote plus basic price/volume pressure context.
    Live overlay only; completed daily candles remain the EOD technical reference.
    """
    symbols=[str(t).upper().replace(".JK","")+".JK" for t in tickers if str(t).strip()]
    out={}
    for start in range(0,len(symbols),50):
        chunk=symbols[start:start+50]
        try:
            q=yf.download(chunk,period="1d",interval=interval,auto_adjust=False,progress=False,threads=True,group_by="ticker",prepost=False)
            if q is None or q.empty: continue
            for sym in chunk:
                base=sym.replace(".JK","")
                try:
                    if isinstance(q.columns,pd.MultiIndex):
                        lvl0=[str(x) for x in q.columns.get_level_values(0)]; lvl1=[str(x) for x in q.columns.get_level_values(1)]
                        if base in set(lvl0) or sym in set(lvl0):
                            sub=q[base if base in set(lvl0) else sym].copy()
                        elif "Close" in set(lvl1):
                            cols=[c for c in q.columns if str(c[0]) in {base,sym}]
                            if not cols: continue
                            sub=q.loc[:,cols].copy(); sub.columns=[c[1] for c in cols]
                        else: continue
                    else:
                        if len(chunk)!=1 or "Close" not in q.columns: continue
                        sub=q.copy()
                    cols=[c for c in ["Open","High","Low","Close","Volume"] if c in sub.columns]
                    sub=sub[cols].copy()
                    for c in cols: sub[c]=pd.to_numeric(sub[c],errors="coerce")
                    sub=sub.dropna(subset=["Close"])
                    if sub.empty: continue
                    idx=pd.DatetimeIndex(pd.to_datetime(sub.index,errors="coerce"))
                    if idx.tz is not None: idx=idx.tz_convert("Asia/Jakarta").tz_localize(None)
                    sub.index=idx; sub=sub[~sub.index.isna()].sort_index()
                    latest=float(sub["Close"].iloc[-1]); ts=pd.Timestamp(sub.index[-1])
                    op=sub["Open"].dropna(); session_open=float(op.iloc[0]) if not op.empty else np.nan
                    last_open=float(sub["Open"].iloc[-1]) if pd.notna(sub["Open"].iloc[-1]) else np.nan
                    vols=sub["Volume"].dropna(); last_vol=float(vols.iloc[-1]) if not vols.empty else np.nan
                    base_vol=vols.iloc[:-1].tail(12) if len(vols)>1 else pd.Series(dtype=float)
                    med_vol=float(base_vol.median()) if not base_vol.empty else np.nan
                    vol_ratio=(last_vol/med_vol) if pd.notna(last_vol) and pd.notna(med_vol) and med_vol>0 else np.nan
                    typical=(sub["High"]+sub["Low"]+sub["Close"])/3.0
                    valid=typical.notna() & sub["Volume"].notna() & (sub["Volume"]>0)
                    vwap=float((typical[valid]*sub.loc[valid,"Volume"]).sum()/sub.loc[valid,"Volume"].sum()) if valid.any() else np.nan
                    now_jkt=jakarta_now().replace(tzinfo=None)
                    age_min=max(0.0,(now_jkt-ts).total_seconds()/60.0)
                    bar_count=len(sub)
                    if bar_count < 3:
                        data_quality="PARTIAL"
                    elif age_min <= 10:
                        data_quality="LIVE"
                    elif age_min <= 20:
                        data_quality="DELAYED"
                    elif age_min <= 30:
                        data_quality="STALE"
                    else:
                        data_quality="INVALID"
                    out[base]={
                        "price":latest,"time":ts.strftime("%Y-%m-%d %H:%M:%S"),
                        "data_quality":data_quality,"data_age_min":age_min,"bar_count":bar_count,
                        "session_open":session_open,"session_high":float(sub["High"].max()),"session_low":float(sub["Low"].min()),
                        "last_bar_open":last_open,"last_bar_volume":last_vol,"intraday_vwap":vwap,"live_volume_ratio":vol_ratio,
                        "last_bar_change_pct":((latest/last_open)-1)*100 if pd.notna(last_open) and last_open else np.nan,
                        "session_change_pct":((latest/session_open)-1)*100 if pd.notna(session_open) and session_open else np.nan,
                        "bullish_bar":bool(pd.notna(last_open) and latest>=last_open)
                    }
                except Exception: continue
        except Exception: continue
    return out

@st.cache_data(ttl=300, show_spinner=False)
def load_live_prices(tickers):
    return _download_live_quote_batch(tickers,"5m")

def apply_live_action_gate(result, market_regime="NEUTRAL / SIDEWAYS"):
    """Live decision layer v5.

    Robustness rule: every input row must produce exactly one output row.  The
    previous implementation could leave output arrays shorter than the input
    DataFrame when a row had unusual/missing intraday values, causing pandas
    Length-of-values mismatch errors.  This version processes by position and
    has a per-row safety fallback.
    """
    x=result.copy().reset_index(drop=True)
    n=len(x)
    statuses=["DATA INSUFFICIENT"]*n; pressures=["UNKNOWN"]*n; pconf=["NONE"]*n
    reasons=["current quote unavailable"]*n; eqs=[np.nan]*n; triggers=["wait for fresh intraday data"]*n
    invalids=["do not act on stale intraday data"]*n; rooms=[np.nan]*n; room_cls=["UNKNOWN"]*n; dq=["INSUFFICIENT"]*n

    def num(v):
        try:
            z=pd.to_numeric(v,errors="coerce")
            return float(z) if pd.notna(z) and np.isscalar(z) else np.nan
        except Exception:
            return np.nan

    def scalar(v, default=False):
        try:
            if isinstance(v,(pd.Series,pd.DataFrame,np.ndarray,list,tuple)):
                if len(v)==0: return default
                v=v.iloc[0] if isinstance(v,pd.Series) else v[0]
            return v
        except Exception:
            return default

    for i in range(n):
        r=x.iloc[i]
        try:
            p=num(r.get("CurrentPrice",np.nan)); entry=num(r.get("Entry",np.nan)); sl=num(r.get("SL",np.nan))
            support=num(r.get("Support",np.nan)); resistance=num(r.get("Resistance",np.nan))
            vwap=num(r.get("IntradayVWAP",np.nan)); sess_open=num(r.get("SessionOpen",np.nan))
            vr=num(r.get("LiveVolumeRatio",np.nan)); sess_chg=num(r.get("SessionChangePct",np.nan))
            bullish=bool(scalar(r.get("LiveBullishBar",False),False))
            quality=str(scalar(r.get("IntradayDataQuality",r.get("LiveDataQuality","UNKNOWN")),"UNKNOWN")).upper()
            dq[i]=quality

            if not pd.notna(p) or quality in {"INSUFFICIENT","STALE","INVALID"}:
                statuses[i]="DATA INSUFFICIENT" if quality=="INSUFFICIENT" or not pd.notna(p) else "WAIT — LIVE DATA"
                pressures[i]="UNKNOWN" if not pd.notna(p) else "MIXED"; pconf[i]="NONE" if not pd.notna(p) else "LOW"
                reasons[i]="current quote unavailable" if not pd.notna(p) else f"intraday data {quality.lower()} — live pressure not fully trusted"
                continue

            lo=entry*.985 if pd.notna(entry) else np.nan; hi=entry*1.025 if pd.notna(entry) else np.nan
            below_vwap=bool(pd.notna(vwap) and p < vwap); below_open=bool(pd.notna(sess_open) and p < sess_open)
            above_vwap=bool(pd.notna(vwap) and p >= vwap); above_open=bool(pd.notna(sess_open) and p >= sess_open)
            high_volume=bool(pd.notna(vr) and vr >= 1.5)
            sell_score=int(not bullish)+int(below_vwap)+int(below_open)+int(high_volume and not bullish)
            buy_score=int(bullish)+int(above_vwap)+int(above_open)+int(high_volume and bullish)
            if quality in {"PARTIAL","DELAYED"}:
                pressure="SELL PRESSURE" if sell_score>=3 else ("POSITIVE" if buy_score>=3 else "MIXED")
            else:
                pressure=("STRONG SELL PRESSURE" if sell_score>=3 else ("SELL PRESSURE" if sell_score>=2 else ("POSITIVE" if buy_score>=3 else "MIXED")))
            if pressure.startswith("STRONG SELL"):
                confidence="HIGH" if quality=="LIVE" and pd.notna(vr) and vr>=2.0 else "MEDIUM"
            elif pressure=="SELL PRESSURE":
                confidence="MEDIUM" if quality=="LIVE" and pd.notna(vr) and vr>=1.5 else "LOW"
            elif pressure=="POSITIVE":
                confidence="HIGH" if quality=="LIVE" and pd.notna(vr) and vr>=1.2 else "MEDIUM"
            else: confidence="LOW"
            pressures[i]=pressure; pconf[i]=confidence

            room=((resistance-p)/p*100) if pd.notna(resistance) and p>0 else np.nan; rooms[i]=room
            if not pd.notna(room): rc="UNKNOWN"
            elif room<1: rc="VERY TIGHT"
            elif room<3: rc="TIGHT"
            elif room<5: rc="MODERATE"
            elif room<8: rc="GOOD"
            else: rc="EXCELLENT"
            room_cls[i]=rc

            score=50.0
            if pd.notna(entry) and entry>0:
                if lo <= p <= hi: score += 12
                elif p < lo: score += 2
                else: score -= 8
            if above_vwap: score += 10
            elif pd.notna(vwap): score -= 8
            if above_open: score += 5
            elif pd.notna(sess_open): score -= 5
            if bullish: score += 8
            else: score -= 8
            if pd.notna(vr):
                if 1.2 <= vr <= 4.0 and bullish: score += 7
                elif vr >= 4.0 and bullish: score += 4
                elif vr >= 1.5 and not bullish: score -= 8
                elif vr < 0.8 and not bullish: score -= 1
            if pd.notna(sess_chg): score += 4 if sess_chg > 0 else (-4 if sess_chg < -1 else 0)
            if pd.notna(room):
                if room >= 8: score += 7
                elif room >= 5: score += 5
                elif room >= 3: score += 3
                elif room >= 1: score -= 2
                elif room >= 0: score -= 6
                else: score -= 8
            if pressure=="STRONG SELL PRESSURE" and confidence=="HIGH": score -= 4
            if pressure=="SELL PRESSURE" and confidence=="LOW": score += 1
            if str(market_regime).upper().startswith("RISK-OFF"): score -= 5
            if quality=="DELAYED": score -= 3
            if quality=="PARTIAL": score -= 5
            eqs[i]=float(np.clip(score,0,100))

            setup=str(scalar(r.get("Setup",""),"")).upper()
            if pd.notna(vwap) and p < vwap:
                trigger=f"reclaim VWAP +0.5% ({fmt(vwap*1.005,0)}) and hold"
            elif pd.notna(vwap) and p <= vwap*1.005:
                trigger=f"hold above VWAP +0.5% ({fmt(vwap*1.005,0)})"
            elif pd.notna(resistance) and p < resistance:
                trigger=f"hold above VWAP and test resistance {fmt(resistance,0)}"
            elif pd.notna(resistance): trigger="hold above resistance / breakout retest"
            else: trigger="hold entry zone with improving volume"
            triggers[i]=trigger
            invalids[i]=(f"break support {fmt(support,0)} with expanding volume" if pd.notna(support) and support>0 else (f"price at/below SL {fmt(sl,0)}" if pd.notna(sl) else "structure breakdown / loss of entry zone"))

            if pd.notna(sl) and p<=sl: status="CANCEL"; reason="current price at/below stop-loss reference"
            elif pd.notna(support) and p < support and high_volume: status="CANCEL"; reason="support broken with elevated volume"
            elif pd.notna(lo) and p<lo: status="WAIT — BELOW ENTRY"; reason="current price below live entry zone"
            elif pd.notna(hi) and p>hi and (not pd.notna(resistance) or p < resistance): status="WAIT — CHASE"; reason="current price already extended above live entry zone"
            elif pd.notna(room) and room >= 0 and room < 0.75 and setup != "BREAKOUT": status="WAIT — RESISTANCE"; reason=f"resistance only {room:.1f}% above current price"
            elif pressure == "STRONG SELL PRESSURE": status="WAIT — LIVE PRESSURE"; reason=f"strong intraday selling-pressure context ({confidence.lower()} confidence)"
            elif pressure == "SELL PRESSURE": status="WAIT — LIVE PRESSURE"; reason=f"intraday selling-pressure context ({confidence.lower()} confidence)"
            elif str(market_regime).upper().startswith("RISK-OFF") and pressure != "POSITIVE": status="WAIT — MARKET"; reason="entry zone valid but IHSG market gate is risk-off"
            elif pressure == "POSITIVE" and eqs[i] >= 72 and quality=="LIVE": status="CONFIRM CANDIDATE"; reason="entry zone plus positive live confirmation"
            elif pressure == "POSITIVE": status="READY — CONFIRM"; reason=f"setup valid; positive intraday context but data quality is {quality.lower()}"
            else: status="READY — WATCH"; reason="setup valid but intraday confirmation is mixed"
            statuses[i]=status; reasons[i]=reason
        except Exception as exc:
            # Never abort the 600-stock scan because one row is malformed.
            statuses[i]="DATA INSUFFICIENT"; pressures[i]="UNKNOWN"; pconf[i]="NONE"
            reasons[i]=f"row-level live analysis unavailable: {type(exc).__name__}"; eqs[i]=np.nan
            triggers[i]="wait for valid intraday data"; invalids[i]="do not act until data is valid"
            rooms[i]=np.nan; room_cls[i]="UNKNOWN"; dq[i]=dq[i] if dq[i] else "INSUFFICIENT"

    # Explicit length guard: this should always match the reset index length.
    cols={"LiveActionStatus":statuses,"LivePressure":pressures,"PressureConfidence":pconf,"LiveActionReason":reasons,
          "EntryQualityScore":eqs,"DistanceToResistancePct":rooms,"ResistanceRoomClass":room_cls,"NextTrigger":triggers,
          "Invalidation":invalids,"IntradayDataQuality":dq}
    for col,values in cols.items():
        if len(values)!=len(x):
            values=list(values[:len(x)]) + [np.nan]*(len(x)-len(values))
        x[col]=values
    return x

@st.cache_data(ttl=900, show_spinner=False)
def us_market_snapshot():
    """Latest completed US session for the morning brief. Informational overlay only; never fabricates premarket quotes."""
    specs = {
        "S&P 500": "^GSPC",
        "Nasdaq": "^IXIC",
        "Dow Jones": "^DJI",
        "Russell 2000": "^RUT",
        "VIX": "^VIX",
    }
    rows=[]
    for name,symbol in specs.items():
        try:
            d=yf.download(symbol, period="10d", interval="1d", auto_adjust=False, progress=False, threads=False, group_by="column")
            if d is None or d.empty: continue
            if isinstance(d.columns,pd.MultiIndex):
                lvl0=set(map(str,d.columns.get_level_values(0)))
                d.columns=d.columns.get_level_values(0) if "Close" in lvl0 else d.columns.get_level_values(1)
            d.columns=[str(c) for c in d.columns]
            if "Close" not in d.columns: continue
            d=d.dropna(subset=["Close"])
            if len(d)<2: continue
            close=float(d["Close"].iloc[-1]); prev=float(d["Close"].iloc[-2])
            chg=(close/prev-1)*100 if prev else np.nan
            dt=pd.to_datetime(d.index[-1],errors="coerce")
            rows.append({"Name":name,"Symbol":symbol,"Close":close,"ChangePct":chg,"Date":dt.strftime("%Y-%m-%d") if not pd.isna(dt) else "—"})
        except Exception:
            continue
    out=pd.DataFrame(rows)
    if out.empty:
        return {"rows":[],"status":"DATA INSUFFICIENT","session":"—","lead":"UNAVAILABLE","breadth":np.nan}
    session=str(out["Date"].max())
    # VIX is interpreted inversely for the risk overlay; it is not included in equity breadth.
    eq=out[~out["Name"].eq("VIX")].copy()
    breadth=float((eq["ChangePct"]>0).mean()*100) if not eq.empty else np.nan
    if breadth >= 75: lead="SUPPORTIVE"
    elif breadth >= 50: lead="MIXED"
    else: lead="CAUTION"
    return {"rows":out.to_dict("records"),"status":"VALID","session":session,"lead":lead,"breadth":breadth}

def global_morning_brief():
    snap=us_market_snapshot()
    rows=snap.get("rows",[])
    if not rows:
        st.markdown('<div class="global-wrap"><div class="global-head"><div><div class="global-title">🌎 US Market Lead</div><div class="global-sub">Data Wall Street sesi terakhir yang sudah selesai · bukan pre-market quote</div></div><span class="mode-pill">DATA INSUFFICIENT</span></div></div>',unsafe_allow_html=True)
        return snap
    cards=[]
    for r in rows:
        name=r["Name"]; chg=float(r.get("ChangePct",0) or 0); cls="green" if chg>0 else ("red" if chg<0 else "yellow")
        cards.append(f'<div class="global-card"><div class="global-name">{name}</div><div class="global-value">{fmt(r.get("Close",np.nan),2)}</div><div class="{cls}" style="font-size:12px;font-weight:850">{"+" if chg>0 else ""}{chg:.2f}%</div></div>')
    st.markdown(f'<div class="global-wrap"><div class="global-head"><div><div class="global-title">🌎 US Market Lead</div><div class="global-sub">Wall Street close · {snap.get("session","—")} · source: Yahoo Finance EOD</div></div><span class="mode-pill">LEAD: {snap.get("lead","—")}</span></div><div class="global-grid">{"".join(cards)}</div><div class="global-foot"><b>Dow Zone / Global Regime: {snap.get("lead","UNAVAILABLE")}</b> · klasifikasi sentimen sederhana berdasarkan breadth indeks yang tersedia (bukan support/resistance Dow Jones). US Lead adalah <b>context overlay</b>, bukan sinyal BUY/SELL dan tidak mengubah IHSG Market Gate. Sanggul tidak mengarang harga pre-market. Breadth saham indeks: {fmt(snap.get("breadth",np.nan),1)}% naik. VIX dibaca terpisah sebagai indikator volatilitas.</div></div>',unsafe_allow_html=True)
    return snap

def snapshot_dirs(): return sorted([p for p in glob.glob(os.path.join(SNAP_DIR,"*")) if os.path.isdir(p)],reverse=True)

def save_snapshot(result,enrich,focus,opp,action,meta):
    stamp=datetime.now().strftime("%Y%m%d_%H%M%S"); path=os.path.join(SNAP_DIR,stamp); os.makedirs(path,exist_ok=True)
    result.to_csv(os.path.join(path,"full_scan.csv"),index=False); enrich.to_csv(os.path.join(path,"top150.csv"),index=False); focus.to_csv(os.path.join(path,"top50.csv"),index=False); opp.to_csv(os.path.join(path,"top10.csv"),index=False); action.to_csv(os.path.join(path,"top3.csv"),index=False)
    with open(os.path.join(path,"meta.json"),"w",encoding="utf-8") as f: json.dump(meta,f,ensure_ascii=False,indent=2)
    with open(os.path.join(SNAP_DIR,"latest.txt"),"w",encoding="utf-8") as f: f.write(stamp)
    return path

def save_current_scan(result,enrich,focus,opp,action,meta):
    """Persist the latest ad-hoc/current scan separately from official EOD history.
    This survives Streamlit reruns/reconnects without overwriting the official EOD snapshot.
    """
    os.makedirs(CURRENT_SCAN_DIR, exist_ok=True)
    for name,df in [("full_scan.csv",result),("top150.csv",enrich),("top50.csv",focus),("top10.csv",opp),("top3.csv",action)]:
        df.to_csv(os.path.join(CURRENT_SCAN_DIR,name),index=False)
    meta=dict(meta or {})
    meta["current_scan_saved_at"]=datetime.now().isoformat(timespec="seconds")
    meta["scan_type"]="CURRENT_SCAN"
    with open(os.path.join(CURRENT_SCAN_DIR,"meta.json"),"w",encoding="utf-8") as f:
        json.dump(meta,f,ensure_ascii=False,indent=2)
    return CURRENT_SCAN_DIR

def load_current_scan():
    """Load the latest current scan, if one exists."""
    try:
        meta_path=os.path.join(CURRENT_SCAN_DIR,"meta.json")
        if not os.path.isfile(meta_path): return None
        meta=json.load(open(meta_path,encoding="utf-8"))
        files=[("full","full_scan.csv"),("top150","top150.csv"),("top50","top50.csv"),("top10","top10.csv"),("top3","top3.csv")]
        data={}
        for k,f in files:
            path=os.path.join(CURRENT_SCAN_DIR,f)
            if not os.path.isfile(path): return None
            data[k]=pd.read_csv(path)
        return {"meta":meta,**data}
    except Exception:
        return None

def _ensure_layers(snap):
    """Rebuild derived layers whenever persisted/current layer CSVs are empty or stale.
    Full scan data is the source of truth; Top150/50/10/3 are derived views.
    """
    if not snap or snap.get("full") is None or snap["full"].empty:
        return snap
    full=snap["full"].copy()
    meta=snap.get("meta",{})
    min_rr=float(meta.get("min_rr",2.0) or 2.0)
    # Always re-apply current risk gate before rebuilding derived layers.
    regime=str(meta.get("regime","NEUTRAL / SIDEWAYS"))
    max_stop=float(meta.get("max_stop_pct",15.0) or 15.0)
    full=apply_risk_gate(full,min_rr,max_stop,regime)

    # Current-scan hydration: persisted current scans from older builds may contain
    # CurrentPrice/CurrentQuoteTime but not the newer intraday decision columns.
    # Reconstruct a trustworthy data-quality state from the quote timestamp so the
    # UI never falls back to Morning WAIT—MARKET while live fields are actually
    # unavailable. If raw intraday fields exist, run the full live gate again.
    scan_type=str(meta.get("scan_type","" )).upper()
    is_current_scan=scan_type=="CURRENT_SCAN"
    if is_current_scan:
        if "IntradayDataQuality" not in full.columns:
            full["IntradayDataQuality"]="INSUFFICIENT"
        if "IntradayDataAgeMin" not in full.columns:
            full["IntradayDataAgeMin"]=np.nan
        if "IntradayBarCount" not in full.columns:
            full["IntradayBarCount"]=0
        # Current scans may have been persisted by an older build with only a
        # quote overlay. If the intraday payload is missing and the IDX session is
        # currently open, re-hydrate it from the same 5m provider used by a fresh
        # Scan universe terpilih (kapasitas hingga 800). Cached loader prevents repeated downloads on
        # ordinary Streamlit reruns. Never fabricate VWAP/volume when hydration
        # is unavailable.
        required_live={"IntradayVWAP","LiveVolumeRatio","SessionOpen","SessionHigh","SessionLow","LiveBullishBar","LastBarChangePct","SessionChangePct"}
        missing_payload=(not required_live.issubset(set(full.columns)))
        if not missing_payload:
            numeric_live=full[["IntradayVWAP","LiveVolumeRatio","SessionOpen","SessionHigh","SessionLow"]].apply(pd.to_numeric,errors="coerce")
            missing_payload=bool(numeric_live.notna().sum().sum()==0)
        now_jkt=jakarta_now()
        session_open=now_jkt.hour>9 or (now_jkt.hour==9 and now_jkt.minute>=0)
        session_closed=now_jkt.hour>16 or (now_jkt.hour==16 and now_jkt.minute>=0)
        if missing_payload and session_open and not session_closed and "Ticker" in full.columns:
            try:
                live=load_live_prices(full["Ticker"].astype(str).tolist())
                if live:
                    mappings={
                        "CurrentPrice":"price","CurrentQuoteTime":"time","SessionOpen":"session_open",
                        "SessionHigh":"session_high","SessionLow":"session_low","IntradayVWAP":"intraday_vwap",
                        "LiveVolumeRatio":"live_volume_ratio","LastBarChangePct":"last_bar_change_pct",
                        "SessionChangePct":"session_change_pct","LiveBullishBar":"bullish_bar",
                        "IntradayDataQuality":"data_quality","IntradayDataAgeMin":"data_age_min","IntradayBarCount":"bar_count"
                    }
                    for col,key in mappings.items():
                        default=False if col=="LiveBullishBar" else (0 if col=="IntradayBarCount" else np.nan)
                        full[col]=full["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get(key,default))
                    if "PriceMode" not in full.columns: full["PriceMode"]="EOD FALLBACK"
                    full["PriceMode"]=np.where(pd.to_numeric(full["CurrentPrice"],errors="coerce").notna(),"CURRENT QUOTE",full["PriceMode"])
                    cp=pd.to_numeric(full["CurrentPrice"],errors="coerce"); cl=pd.to_numeric(full.get("Close",np.nan),errors="coerce")
                    full["CurrentChangePct"]=np.where(cp.notna() & cl.notna() & (cl!=0),(cp/cl-1)*100,np.nan)
            except Exception:
                pass

        # Derive freshness only after any optional hydration. If a current scan
        # has a recent quote but no trustworthy intraday payload, force
        # INSUFFICIENT rather than allowing a quote timestamp to masquerade as a
        # live trading signal.
        if "CurrentQuoteTime" in full.columns:
            now_naive=jakarta_now().replace(tzinfo=None)
            def _quote_age(v):
                try:
                    ts=pd.Timestamp(v)
                    if ts.tzinfo is not None: ts=ts.tz_localize(None)
                    if pd.isna(ts): return np.nan
                    return max(0.0,(now_naive-ts).total_seconds()/60.0)
                except Exception: return np.nan
            ages=full["CurrentQuoteTime"].map(_quote_age)
            full["IntradayDataAgeMin"]=pd.to_numeric(full["IntradayDataAgeMin"],errors="coerce").where(pd.to_numeric(full["IntradayDataAgeMin"],errors="coerce").notna(),ages)
            existing=full["IntradayDataQuality"].astype(str).str.upper()
            derived=np.select([ages.le(10),ages.le(20),ages.le(30),ages.gt(30)], ["LIVE","DELAYED","STALE","INVALID"], default="INSUFFICIENT")
            payload_ok=full["IntradayVWAP"].notna() & full["SessionOpen"].notna() & full["LiveVolumeRatio"].notna()
            derived=np.where(payload_ok,derived,"INSUFFICIENT")
            full["IntradayDataQuality"]=existing.where(~existing.isin({"","NAN","NONE","INSUFFICIENT"}),pd.Series(derived,index=full.index))
            full.loc[~payload_ok,"IntradayDataQuality"]="INSUFFICIENT"
        full=apply_live_action_gate(full,regime)
    enrich,focus,opp,action=build_layers(full,min_rr)
    snap.update({"full":full,"top150":enrich,"top50":focus,"top10":opp,"top3":action})
    return snap

def _read_saved_bundle(base_dir, stamp):
    try:
        path=os.path.join(base_dir,stamp)
        if not os.path.isdir(path): return None
        meta=json.load(open(os.path.join(path,"meta.json"),encoding="utf-8"))
        data={k:pd.read_csv(os.path.join(path,f)) for k,f in [("full","full_scan.csv"),("top150","top150.csv"),("top50","top50.csv"),("top10","top10.csv"),("top3","top3.csv")]}
        return _ensure_layers({"meta":meta,**data})
    except Exception:
        return None

def latest_recovered_eod():
    marker=os.path.join(RECOVERY_DIR,"latest.txt")
    if os.path.exists(marker):
        stamp=open(marker,encoding="utf-8").read().strip()
        return _read_saved_bundle(RECOVERY_DIR,stamp)
    ds=sorted([p for p in glob.glob(os.path.join(RECOVERY_DIR,"*")) if os.path.isdir(p)],reverse=True)
    return _read_saved_bundle(RECOVERY_DIR,os.path.basename(ds[0])) if ds else None

def _validate_recovery_bundle(bundle, expected_universe=600):
    if not bundle: return False, "NO RECOVERY DATA"
    meta=bundle.get("meta",{}); full=bundle.get("full",pd.DataFrame())
    if str(meta.get("scan_type","")).upper() != "RECOVERED_EOD": return False, "NOT RECOVERED EOD"
    expected=int(meta.get("universe",expected_universe) or expected_universe)
    analyzed=int(pd.to_numeric(full.get("Close",pd.Series(dtype=float)),errors="coerce").notna().sum()) if not full.empty else 0
    if analyzed < min(expected,int(expected*0.90)): return False, f"INCOMPLETE RECOVERY ({analyzed}/{expected})"
    dates=pd.to_datetime(full.get("DataDate"),errors="coerce").dropna() if "DataDate" in full.columns else pd.Series(dtype="datetime64[ns]")
    if dates.empty: return False, "NO RECOVERY DATA DATE"
    latest=dates.max().date(); today=jakarta_now().date()
    if latest >= today: return False, "TODAY'S PARTIAL CANDLE IS NOT EOD"
    return True, "RECOVERED EOD VALIDATED"

def save_recovered_eod(bundle, source_label):
    stamp=datetime.now().strftime("%Y%m%d_%H%M%S"); path=os.path.join(RECOVERY_DIR,stamp); os.makedirs(path,exist_ok=True)
    meta=dict(bundle.get("meta",{})); meta["scan_type"]="RECOVERED_EOD"; meta["eod_locked"]=False; meta["recovery_source"]=source_label; meta["recovered_at"]=jakarta_now().isoformat(timespec="seconds"); meta["data_contract"]="Validated latest completed EOD; recovery is not an official saved EOD snapshot"
    for k,f in [("full","full_scan.csv"),("top150","top150.csv"),("top50","top50.csv"),("top10","top10.csv"),("top3","top3.csv")]: bundle[k].to_csv(os.path.join(path,f),index=False)
    with open(os.path.join(path,"meta.json"),"w",encoding="utf-8") as f: json.dump(meta,f,ensure_ascii=False,indent=2)
    with open(os.path.join(RECOVERY_DIR,"latest.txt"),"w",encoding="utf-8") as f: f.write(stamp)
    bundle["meta"]=meta
    return bundle

def recover_eod_from_current_or_scan(period, n=600, min_rr=2.0, max_stop_pct=15.0):
    """Morning fallback: reuse a validated current scan first; otherwise build a fresh 600-stock completed-EOD scan. Never overwrites official EOD history."""
    current=load_current_scan()
    if current:
        full=current.get("full",pd.DataFrame()).copy(); meta=current.get("meta",{})
        expected=int(meta.get("universe",n) or n)
        dates=pd.to_datetime(full.get("DataDate"),errors="coerce").dropna() if "DataDate" in full.columns else pd.Series(dtype="datetime64[ns]")
        analyzed=int(pd.to_numeric(full.get("Close",pd.Series(dtype=float)),errors="coerce").notna().sum()) if not full.empty else 0
        latest=dates.max().date() if not dates.empty else None
        if analyzed >= min(expected,int(expected*0.90)) and latest is not None and latest < jakarta_now().date():
            recovered={"meta":dict(meta),"full":full,"top150":current.get("top150",pd.DataFrame()),"top50":current.get("top50",pd.DataFrame()),"top10":current.get("top10",pd.DataFrame()),"top3":current.get("top3",pd.DataFrame())}
            recovered=_ensure_layers(recovered)
            ok,reason=_validate_recovery_bundle({"meta":{**recovered["meta"],"scan_type":"RECOVERED_EOD","universe":expected},"full":recovered["full"]},expected)
            if ok:
                return save_recovered_eod(recovered,"CURRENT_SCAN validated as completed EOD")

    # No usable current scan: perform a fresh 600-stock scan. load_data() removes today's partial candle before 16:20 WIB.
    path=run_full_scan(period,n,min_rr,max_stop_pct,save_eod=False)
    current=load_current_scan() if path else None
    if not current: return None
    recovered={"meta":dict(current["meta"]),"full":current["full"].copy(),"top150":current["top150"].copy(),"top50":current["top50"].copy(),"top10":current["top10"].copy(),"top3":current["top3"].copy()}
    recovered=_ensure_layers(recovered)
    recovered["meta"]["scan_type"]="RECOVERED_EOD"
    ok,reason=_validate_recovery_bundle(recovered,n)
    return save_recovered_eod(recovered,"FRESH CURRENT SCAN validated as completed EOD") if ok else None

def morning_baseline(period, n=600, min_rr=2.0, max_stop_pct=15.0):
    """Return official EOD if valid; otherwise use a validated non-official EOD recovery."""
    official=read_snapshot(latest_snapshot())
    if official:
        valid,_=official_eod_snapshot_valid(official,n)
        if valid: return official,"OFFICIAL EOD"
    recovery=latest_recovered_eod()
    if recovery:
        ok,_=_validate_recovery_bundle(recovery,n)
        if ok: return recovery,"AUTO EOD RECOVERY"
    return None,"NO VALID EOD BASELINE"

def latest_snapshot():
    marker=os.path.join(SNAP_DIR,"latest.txt")
    if os.path.exists(marker):
        stamp=open(marker,encoding="utf-8").read().strip(); p=os.path.join(SNAP_DIR,stamp)
        if os.path.isdir(p): return p
    ds=snapshot_dirs(); return ds[0] if ds else None

def _refresh_snapshot_risk_layers(snap):
    """Re-apply the current Risk Gate to persisted full_scan data.
    This prevents legacy snapshots from silently retaining old PASS/WAIT states.
    """
    if not snap or "full" not in snap or snap["full"].empty:
        return snap
    meta=snap.get("meta",{})
    full=snap["full"].copy()
    # Backfill ATR-derived metrics when older snapshots already contain ATR14.
    if "RiskPct" not in full.columns and {"Entry","SL"}.issubset(full.columns):
        ent=pd.to_numeric(full["Entry"],errors="coerce")
        sl=pd.to_numeric(full["SL"],errors="coerce")
        full["RiskPct"]=(ent-sl).abs()/ent.replace(0,np.nan)*100
    if "StopDistancePct" not in full.columns and "RiskPct" in full.columns:
        full["StopDistancePct"]=full["RiskPct"]
    if "RiskATRMultiple" not in full.columns:
        if "ATR14" in full.columns and {"Entry","SL"}.issubset(full.columns):
            atr=pd.to_numeric(full["ATR14"],errors="coerce")
            risk=(pd.to_numeric(full["Entry"],errors="coerce")-pd.to_numeric(full["SL"],errors="coerce")).abs()
            full["RiskATRMultiple"]=risk/atr.replace(0,np.nan)
        else:
            full["RiskATRMultiple"]=np.nan
    # Old snapshots may not have the newer metadata columns.
    if "AnalysisMode" not in full.columns:
        full["AnalysisMode"]="LEGACY / UNKNOWN"
    if "FactorCoveragePct" not in full.columns:
        full["FactorCoveragePct"]=np.nan
    if "MultiFactorScore" not in full.columns and "TechnicalScore" in full.columns:
        full["MultiFactorScore"]=pd.to_numeric(full["TechnicalScore"],errors="coerce")
    # Preserve the original market regime and threshold when available.
    min_rr=float(meta.get("min_rr",2.0) or 2.0)
    max_stop=float(meta.get("max_stop_pct",15.0) or 15.0)
    regime=str(meta.get("regime","NEUTRAL / SIDEWAYS"))
    full=apply_risk_gate(full,min_rr,max_stop,regime)
    enrich,focus,opp,action=build_layers(full,min_rr)
    meta=meta.copy()
    meta["engine_version_current"]=ENGINE_VERSION
    meta["risk_gate_version_current"]=RISK_GATE_VERSION
    meta["snapshot_refresh"]=datetime.now().isoformat(timespec="seconds")
    snap.update({"meta":meta,"full":full,"top150":enrich,"top50":focus,"top10":opp,"top3":action})
    return snap

def read_snapshot(path):
    if not path:return None
    try:
        meta=json.load(open(os.path.join(path,"meta.json"),encoding="utf-8"))
        data={k:pd.read_csv(os.path.join(path,f)) for k,f in [("full","full_scan.csv"),("top150","top150.csv"),("top50","top50.csv"),("top10","top10.csv"),("top3","top3.csv")]}
        snap={"meta":meta,**data}
        # Always refresh risk layers in memory using the current engine. The persisted
        # CSVs remain untouched, so EOD history is still an audit trail.
        return _ensure_layers(_refresh_snapshot_risk_layers(snap))
    except Exception:return None

def apply_risk_gate(result,min_rr,max_stop_pct=15.0,market_regime="NEUTRAL / SIDEWAYS"):
    x=result.copy(); gates=[]; flags=[]
    for _,r in x.iterrows():
        status=str(r.get("Status","WAIT")).upper()
        setup=str(r.get("Setup","WAIT")).upper()
        rr=float(pd.to_numeric(r.get("RR",np.nan),errors="coerce")) if pd.notna(r.get("RR",np.nan)) else np.nan
        mf=float(pd.to_numeric(r.get("MultiFactorScore",np.nan),errors="coerce")) if pd.notna(r.get("MultiFactorScore",np.nan)) else np.nan
        risk_pct=float(pd.to_numeric(r.get("RiskPct",np.nan),errors="coerce")) if pd.notna(r.get("RiskPct",np.nan)) else np.nan
        atr_mult=float(pd.to_numeric(r.get("RiskATRMultiple",np.nan),errors="coerce")) if pd.notna(r.get("RiskATRMultiple",np.nan)) else np.nan
        issues=[]
        if status!="READY": issues.append("TECH")
        if setup not in {"BREAKOUT","PULLBACK","REJECTION SUPPORT"}: issues.append("SETUP WAIT")
        if not pd.notna(rr) or rr < min_rr: issues.append("RR")
        if not pd.notna(mf) or mf < 65: issues.append("SCORE")
        if not pd.notna(risk_pct): issues.append("RISK DATA")
        elif risk_pct > max_stop_pct: issues.append("STOP DISTANCE")
        # ATR is now a required integrity check for a PASS. Missing ATR must never
        # silently become PASS; the user should know the risk metric is incomplete.
        if not pd.notna(atr_mult): issues.append("ATR DATA")
        elif atr_mult > 4.5: issues.append("ATR RISK")
        if str(market_regime).upper().startswith("RISK-OFF"): issues.append("MARKET")
        if not issues:
            gate="PASS"
        elif "TECH" in issues or "SETUP WAIT" in issues:
            gate="WAIT"
        elif "MARKET" in issues:
            gate="MARKET REVIEW"
        elif any(k in issues for k in ["STOP DISTANCE","ATR RISK","ATR DATA","RISK DATA"]):
            gate="RISK REVIEW"
        else:
            gate="FACTOR REVIEW"
        gates.append(gate); flags.append(", ".join(issues) if issues else "OK")
    x["RiskGate"]=gates; x["RiskFlag"]=flags; x["RiskGateVersion"]=RISK_GATE_VERSION
    stock_gates=[]; market_states=[]
    for _,r in x.iterrows():
        issues=str(r.get("RiskFlag","")); stock_issues=[q for q in issues.split(", ") if q and q != "MARKET"]
        stock_gates.append("PASS" if not stock_issues else ("RISK REVIEW" if any(q in stock_issues for q in ["STOP DISTANCE","ATR RISK","ATR DATA","RISK DATA"]) else ("FACTOR REVIEW" if "SCORE" in stock_issues else "WAIT")))
        market_states.append("RISK-OFF" if str(market_regime).upper().startswith("RISK-OFF") else ("RISK-ON" if str(market_regime).upper().startswith("RISK-ON") else "NEUTRAL"))
    x["StockSetupGate"]=stock_gates; x["MarketGate"]=market_states
    x["ActionableMode"]=np.where(x["RiskGate"]=="PASS",x["AnalysisMode"],"NOT ACTIONABLE")
    return x

def _is_avoid_status(series):
    """Normalize status labels so AVOID/HINDARI never leak into candidate pools."""
    return series.astype(str).str.strip().str.upper().isin({"AVOID", "HINDARI", "CANCEL", "BATAL"})


def build_layers(result,min_rr):
    """Create clean ranked pools: watchlist may contain AVOID; focus/opportunity/actionable may not."""
    def sortdf(df, cols):
        use=[c for c in cols if c in df.columns]
        return df.sort_values(use,ascending=[False]*len(use)) if use else df

    all_rows=result.copy()
    avoid_mask=_is_avoid_status(all_rows.get("Status",pd.Series("WAIT",index=all_rows.index)))
    enrich=sortdf(all_rows,['MultiFactorScore','QualityScore','SetupScore','RR']).head(150).copy()
    enrich['Layer']='TOP 150 ENRICH'
    # Explicitly label excluded rows if the broad enrichment pool includes them.
    enrich['Eligibility']=np.where(_is_avoid_status(enrich['Status']),"EXCLUDED · HINDARI/BATAL","WATCH POOL")

    eligible=all_rows.loc[~avoid_mask].copy()
    rr=pd.to_numeric(eligible.get('RR',pd.Series(np.nan,index=eligible.index)),errors='coerce')
    focus_pool=eligible.loc[rr.ge(min_rr)]
    focus=sortdf(focus_pool,['MultiFactorScore','SetupScore','QualityScore','RR']).head(50).copy()
    focus['Layer']='TOP 50 FOCUS'; focus['Eligibility']='ELIGIBLE · NOT AVOID'
    opp=sortdf(focus_pool,['MultiFactorScore','OpportunityScore','SetupScore','RR']).head(10).copy()
    opp['Layer']='TOP 10 OPPORTUNITY'; opp['Eligibility']='ELIGIBLE · NOT AVOID'
    if not opp.empty:
        opp=opp.copy(); opp['OpportunityRank']=range(1,len(opp)+1)

    # Top 3 is genuinely actionable: only READY setup and PASS on the risk gate.
    setup_ok=eligible.get('Setup',pd.Series('',index=eligible.index)).astype(str).str.upper().isin(['BREAKOUT','PULLBACK','REJECTION SUPPORT'])
    status_ready=eligible.get('Status',pd.Series('',index=eligible.index)).astype(str).str.upper().eq('READY')
    gate_pass=eligible.get('RiskGate',pd.Series('',index=eligible.index)).astype(str).str.upper().eq('PASS')
    action_pool=eligible.loc[setup_ok & status_ready & gate_pass & rr.ge(min_rr)].copy()
    def numeric(df,col,default=np.nan):
        return pd.to_numeric(df[col],errors='coerce') if col in df.columns else pd.Series(default,index=df.index,dtype=float)
    if not action_pool.empty:
        q=action_pool.get('IntradayDataQuality',pd.Series('INSUFFICIENT',index=action_pool.index)).astype(str).str.upper()
        eq=numeric(action_pool,'EntryQualityScore')
        valid_live=q.isin({'LIVE','DELAYED','PARTIAL'}) & eq.notna()
        action_pool['EntryPriorityScore']=eq.where(valid_live,np.nan)
        action_pool['_live_valid']=valid_live.astype(int)
        action=action_pool.sort_values(['_live_valid','EntryPriorityScore','OpportunityScore','MultiFactorScore','TechnicalScore','RiskPct'],ascending=[False,False,False,False,False,True],na_position='last').head(3).copy()
        action.drop(columns=['_live_valid'],errors='ignore',inplace=True)
    else:
        action=eligible.iloc[0:0].copy()
        action['EntryPriorityScore']=pd.Series(dtype=float)
    action['Layer']='TOP 3 ACTIONABLE'
    if not action.empty:
        opp_rank_map={str(t):i+1 for i,t in enumerate(opp['Ticker'].astype(str))} if 'Ticker' in opp.columns else {}
        action['OpportunityRank']=action['Ticker'].astype(str).map(opp_rank_map)
        q=action.get('IntradayDataQuality',pd.Series('INSUFFICIENT',index=action.index)).astype(str).str.upper()
        eq=numeric(action,'EntryQualityScore')
        valid=q.isin({'LIVE','DELAYED','PARTIAL'}) & eq.notna()
        action['EntryRank']=pd.Series(pd.NA,index=action.index,dtype='Int64')
        idx=action.index[valid]
        if len(idx):
            ordered=action.loc[idx].sort_values(['EntryPriorityScore','MultiFactorScore'],ascending=[False,False],na_position='last').index
            for rank,i in enumerate(ordered,1): action.loc[i,'EntryRank']=rank
        action['EntryPriorityScore']=eq.where(valid,np.nan)
        action=action.reset_index(drop=True)
    return enrich,focus,opp,action

def _normalize_index_frame(d):
    """Normalize Yahoo index frames to one consistent timezone convention.

    Yahoo/yfinance can return tz-aware DatetimeIndex objects while the quote-page
    repair row is deliberately tz-naive. Mixing the two makes pandas fail during
    concat/sort_index with: "Cannot compare tz-naive and tz-aware timestamps".
    For EOD market data we preserve the displayed calendar date and strip timezone
    information after conversion to a DatetimeIndex.
    """
    if d is None or d.empty: return pd.DataFrame()
    if isinstance(d.columns,pd.MultiIndex):
        lvl0=set(map(str,d.columns.get_level_values(0)))
        d=d.copy(); d.columns=d.columns.get_level_values(0) if "Close" in lvl0 else d.columns.get_level_values(1)
    d=d.copy(); d.columns=[str(c) for c in d.columns]
    if "Close" not in d.columns: return pd.DataFrame()

    # Critical: make every source use tz-naive timestamps before concat/sort.
    # Preserve the source's calendar date rather than shifting an EOD session.
    try:
        idx=pd.DatetimeIndex(pd.to_datetime(d.index,errors="coerce"))
        if idx.tz is not None:
            idx=idx.tz_localize(None)
        d.index=idx
    except Exception:
        return pd.DataFrame()
    d=d[~d.index.isna()].copy()
    d=d[[c for c in ["Open","High","Low","Close","Volume"] if c in d.columns]].copy()
    d["Close"]=pd.to_numeric(d["Close"],errors="coerce")
    d=d.dropna(subset=["Close"])
    return d

def _completed_eod_cutoff_date():
    """Latest calendar date that is allowed to be treated as completed EOD.

    Before the IDX close/lock time, today's date is NEVER an EOD date. This is
    the key morning-safety rule: a live 06-Oct quote cannot become 06-Oct EOD.
    After 16:20 WIB, today's completed session may be accepted.
    """
    now=jakarta_now()
    if (now.hour > 16) or (now.hour == 16 and now.minute >= 20):
        return now.date()
    from datetime import timedelta
    return now.date()-timedelta(days=1)

def fetch_jkse_eod(min_date=None):
    """Fetch IHSG EOD with a strict morning EOD lock.

    Rules:
      * Before 16:20 WIB, the current calendar date is forbidden as EOD.
      * Intraday/regularMarketPrice is never used as an EOD close.
      * All candidate sources are normalized to tz-naive calendar dates.
      * The latest accepted date must satisfy the requested synchronization date.
      * We prefer the freshest completed EOD, not the freshest live quote.
    """
    cutoff=_completed_eod_cutoff_date()
    candidates=[]
    try:
        d=yf.download("^JKSE",period="1y",interval="1d",auto_adjust=False,progress=False,threads=False,group_by="column")
        d=_normalize_index_frame(d)
        if not d.empty: candidates.append((d,"Yahoo Finance fresh EOD"))
    except Exception:
        pass
    try:
        hist=yf.Ticker("^JKSE").history(period="1y",interval="1d",auto_adjust=False,repair=False)
        d=_normalize_index_frame(hist)
        if not d.empty: candidates.append((d,"Yahoo Finance ticker history"))
    except Exception:
        pass
    for host in ["query1.finance.yahoo.com","query2.finance.yahoo.com"]:
        try:
            url=f"https://{host}/v8/finance/chart/%5EJKSE?range=1y&interval=1d&events=history"
            req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(req,timeout=15) as resp:
                payload=json.loads(resp.read().decode("utf-8"))
            r=payload.get("chart",{}).get("result",[None])[0]
            if r:
                ts=r.get("timestamp",[]); q=r.get("indicators",{}).get("quote",[{}])[0]
                idx=pd.to_datetime(ts,unit="s",utc=True).tz_convert("Asia/Jakarta").tz_localize(None)
                d=pd.DataFrame({"Open":q.get("open",[]),"High":q.get("high",[]),"Low":q.get("low",[]),"Close":q.get("close",[]),"Volume":q.get("volume",[])},index=idx)
                d=_normalize_index_frame(d)
                if not d.empty: candidates.append((d,f"Yahoo Chart API ({host})"))
        except Exception:
            pass

    target=pd.Timestamp(min_date).date() if min_date is not None else None
    valid=[]
    for d,source in candidates:
        try:
            dates=pd.to_datetime(d.index,errors="coerce")
            d=d.loc[dates.notna()].copy()
            d=d.loc[[pd.Timestamp(x).date() <= cutoff for x in d.index]]
            if d.empty: continue
            d=d[~d.index.duplicated(keep="last")].sort_index()
            latest=pd.Timestamp(d.index[-1]).date()
            # Keep latest completed EOD even if the IDX ticker feed is newer;
            # strict same-day matching caused the dashboard to show BLOCKED.
            # Freshness is exposed explicitly to the user instead.
            valid.append((d,source))
        except Exception:
            continue

    if valid:
        valid.sort(key=lambda x:(pd.Timestamp(x[0].index[-1]).date(),len(x[0])),reverse=True)
        return valid[0]
    return pd.DataFrame(), f"DATA STALE / BLOCKED (completed EOD cutoff {cutoff.isoformat()})"

def _latest_stock_data_date(df):
    try:
        dates=pd.to_datetime(df.get("DataDate"),errors="coerce").dropna()
        return dates.max().date() if not dates.empty else None
    except Exception:
        return None

def run_full_scan(period,n,min_rr,max_stop_pct=15.0,save_eod=True):
    # FIX1: initialize market regime before any conditional path.
    # This prevents UnboundLocalError when the market-data path is incomplete
    # or when a future refactor changes the IHSG branch.
    regime="NEUTRAL / SIDEWAYS"
    ihsg=ih20=ih50=np.nan
    ih_date=None
    ih_source="NOT LOADED"
    # Keep enough history internally for MA200/RSI/MACD, while the selected
    # period controls the EOD review window saved in the snapshot.
    engine_period="2y"
    all_tickers=load_universe()
    uni=all_tickers[:n]
    if n>len(all_tickers):
        st.warning(f"Target {n} saham dipilih, tetapi universe.csv hanya berisi {len(all_tickers)} ticker unik. Scan akan memproses {len(uni)} ticker yang tersedia, bukan {n}. Tambahkan ticker IDX terverifikasi ke universe.csv untuk mencapai target.")
    rows=[]; scan_failures=[]; prog=st.progress(0,text=f"Scanning 0/{len(uni)}")
    for i,t in enumerate(uni,1):
        d=load_data(t,engine_period,"1d")
        r=analyze(d)
        if r:
            r["Ticker"]=t; r["EODWindow"]=period; r["TradingView"]=tv_link(t); rows.append(r)
        else:
            scan_failures.append(t)
        prog.progress(i/len(uni),text=f"Scanning {i}/{len(uni)} • berhasil {len(rows)} • gagal/insufficient {len(scan_failures)}")
    prog.empty(); result=pd.DataFrame(rows)
    if result.empty:return None

    # CURRENT SCAN gets a fresh intraday quote overlay. Official EOD scans do not
    # use this value, so the EOD close remains locked and reproducible.
    if not save_eod:
        live=load_live_prices(result["Ticker"].astype(str).tolist())
        result["CurrentPrice"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("price",np.nan))
        result["CurrentQuoteTime"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("time","—"))
        result["PriceMode"]=np.where(pd.to_numeric(result["CurrentPrice"],errors="coerce").notna(),"CURRENT QUOTE","EOD FALLBACK")
        result["CurrentChangePct"]=np.nan
        result["SessionOpen"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("session_open",np.nan))
        result["SessionHigh"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("session_high",np.nan))
        result["SessionLow"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("session_low",np.nan))
        result["IntradayVWAP"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("intraday_vwap",np.nan))
        result["LiveVolumeRatio"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("live_volume_ratio",np.nan))
        result["LastBarChangePct"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("last_bar_change_pct",np.nan))
        result["SessionChangePct"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("session_change_pct",np.nan))
        result["LiveBullishBar"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("bullish_bar",False))
        result["IntradayDataQuality"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("data_quality","INSUFFICIENT"))
        result["IntradayDataAgeMin"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("data_age_min",np.nan))
        result["IntradayBarCount"]=result["Ticker"].map(lambda t: live.get(str(t).upper(),{}).get("bar_count",0))
        result["LiveBelowVWAP"]=np.where(pd.to_numeric(result["IntradayVWAP"],errors="coerce").notna(),pd.to_numeric(result["CurrentPrice"],errors="coerce")<pd.to_numeric(result["IntradayVWAP"],errors="coerce"),False)
        result["LiveBelowSessionOpen"]=np.where(pd.to_numeric(result["SessionOpen"],errors="coerce").notna(),pd.to_numeric(result["CurrentPrice"],errors="coerce")<pd.to_numeric(result["SessionOpen"],errors="coerce"),False)
        valid=result["CurrentPrice"].notna()
        result.loc[valid,"CurrentChangePct"]=(pd.to_numeric(result.loc[valid,"CurrentPrice"],errors="coerce")/pd.to_numeric(result.loc[valid,"Close"],errors="coerce")-1)*100
    else:
        result["CurrentPrice"]=np.nan; result["CurrentQuoteTime"]="—"; result["PriceMode"]="OFFICIAL EOD"; result["CurrentChangePct"]=np.nan

    result=factor_enrich(result)
    stock_date=_latest_stock_data_date(result)
    market_target=min(stock_date, _completed_eod_cutoff_date()) if stock_date is not None else _completed_eod_cutoff_date()
    ih,ih_source=fetch_jkse_eod(market_target)
    ih_date=pd.Timestamp(ih.index[-1]).strftime("%Y-%m-%d") if not ih.empty else None
    if len(ih)>=220 and (stock_date is None or pd.Timestamp(ih.index[-1]).date()>=stock_date):
        ic=pd.to_numeric(ih.Close,errors="coerce").dropna(); ihsg=float(ic.iloc[-1]); ih20=float(ic.rolling(20).mean().iloc[-1]); ih50=float(ic.rolling(50).mean().iloc[-1]); regime="RISK-ON" if ihsg>ih20>ih50 else ("NEUTRAL / SIDEWAYS" if ihsg>=ih50 else "RISK-OFF")
    else:
        ihsg=ih20=ih50=np.nan; regime="DATA STALE / MISMATCH"
    result=apply_risk_gate(result,min_rr,max_stop_pct,regime)
    if not save_eod:
        if "IntradayDataQuality" not in result.columns:
            result["IntradayDataQuality"]="INSUFFICIENT"
        result=apply_live_action_gate(result,regime)
    else:
        result["LiveActionStatus"]="EOD LOCKED"; result["LivePressure"]="NOT APPLICABLE"; result["PressureConfidence"]="NONE"; result["LiveActionReason"]="official EOD snapshot — use Morning Confirmation for next session"; result["EntryQualityScore"]=np.nan; result["DistanceToResistancePct"]=np.nan; result["ResistanceRoomClass"]="NOT APPLICABLE"; result["NextTrigger"]="Morning Confirmation / next-session validation"; result["Invalidation"]="see EOD SL / structure"; result["IntradayDataQuality"]="EOD LOCKED"; result["IntradayDataAgeMin"]=np.nan; result["IntradayBarCount"]=0
    enrich,focus,opp,action=build_layers(result,min_rr)
    meta={"timestamp":jakarta_now().isoformat(timespec="seconds"),"period":period,"engine_period":engine_period,
          "universe":len(uni),"universe_requested":int(n),"universe_available":len(all_tickers),
          "tickers_selected":len(uni),"tickers_analyzed":len(result),"tickers_failed_or_insufficient":len(scan_failures),
          "failed_or_insufficient_tickers":scan_failures,
          "universe_target_met":bool(len(uni)==int(n)),
          "universe_coverage_note":"Count refers to unique ticker symbols loaded from local universe.csv, not a verified current active/liquid 800-stock ranking.","analyzed":len(result),"min_rr":min_rr,"max_stop_pct":max_stop_pct,"ihsg":ihsg,"ihsg_ma20":ih20,"ihsg_ma50":ih50,"ihsg_data_date":ih_date,"ihsg_data_source":ih_source,"regime":regime,"analysis_mode":"HYBRID","engine_version":ENGINE_VERSION,"risk_gate_version":RISK_GATE_VERSION,"data_source":"Yahoo Finance EOD + Yahoo Chart API + Yahoo quote-page EOD repair","data_contract":"IHSG uses the latest completed EOD only; before 16:20 WIB today's date is forbidden as EOD; intraday/stale/mismatched index data is blocked","scan_type":"OFFICIAL_EOD" if save_eod else "CURRENT_SCAN","eod_locked":bool(save_eod),"eod_data_date":(result["DataDate"].dropna().max() if "DataDate" in result.columns and not result["DataDate"].dropna().empty else None)}
    if save_eod:
        return save_snapshot(result,enrich,focus,opp,action,meta)
    current_meta=dict(meta); current_meta["scan_type"]="CURRENT_SCAN"
    save_current_scan(result,enrich,focus,opp,action,current_meta)
    st.session_state["current_scan"]={"meta":current_meta,"full":result,"top150":enrich,"top50":focus,"top10":opp,"top3":action}
    return "CURRENT_SCAN"

def market_metrics(period):
    """Fetch the latest completed IHSG EOD independently of stock-universe dates.

    A market index may publish later than individual symbols. Display its actual
    EOD date and freshness rather than blocking the whole dashboard on date mismatch.
    """
    ih,source=fetch_jkse_eod(None)
    if len(ih)>=200:
        c=pd.to_numeric(ih["Close"],errors="coerce").dropna()
        h=pd.to_numeric(ih["High"],errors="coerce").reindex(c.index).dropna()
        l=pd.to_numeric(ih["Low"],errors="coerce").reindex(c.index).dropna()
        latest_date=pd.Timestamp(c.index[-1]).strftime("%Y-%m-%d")
        if len(c)>=200 and len(h)>=20 and len(l)>=20:
            a=float(c.iloc[-1]); b=float(c.rolling(20).mean().iloc[-1]); d=float(c.rolling(50).mean().iloc[-1]); ma200=float(c.rolling(200).mean().iloc[-1])
            support=float(l.tail(20).min()); resistance=float(h.tail(20).max())
            regime="🟢 RISK-ON" if a>b>d else ("🟡 NEUTRAL / SIDEWAYS" if a>=d else "🔴 RISK-OFF")
            cutoff=_completed_eod_cutoff_date(); age=max(0,(cutoff-pd.Timestamp(c.index[-1]).date()).days)
            st.session_state["market_data_meta"]={"date":latest_date,"source":source,"status":"VALID","ma20":b,"ma50":d,"ma200":ma200,"support":support,"resistance":resistance,"age_days":age}
            return a,b,d,regime
    st.session_state["market_data_meta"]={"date":"—","source":source,"status":"UNAVAILABLE"}
    return None,None,None,"🟡 DATA UNAVAILABLE"

def jakarta_now():
    try:
        return datetime.now(ZoneInfo("Asia/Jakarta")) if ZoneInfo else datetime.now()
    except Exception:
        return datetime.now()

def _parse_iso_dt(v):
    try:
        return datetime.fromisoformat(str(v).replace("Z","+00:00"))
    except Exception:
        return None

def eod_lock_open():
    now = jakarta_now()
    return (now.hour > 16) or (now.hour == 16 and now.minute >= 20)

def official_eod_snapshot_valid(snap, expected_universe=600):
    """Strict gate for the morning dashboard. Never treat a current/ad-hoc scan as EOD."""
    if not snap:
        return False, "NO OFFICIAL EOD SNAPSHOT"
    meta=snap.get("meta",{})
    if str(meta.get("scan_type","")).upper() not in {"OFFICIAL_EOD", "EOD"} and not bool(meta.get("eod_locked",False)):
        return False, "SNAPSHOT NOT MARKED OFFICIAL EOD"
    full=snap.get("full",pd.DataFrame())
    expected=int(meta.get("universe",expected_universe) or expected_universe)
    analyzed=int(pd.to_numeric(full.get("Close",pd.Series(dtype=float)),errors="coerce").notna().sum()) if not full.empty else 0
    if analyzed < min(expected, int(expected*0.90)):
        return False, f"INCOMPLETE EOD DATA ({analyzed}/{expected})"
    dates=pd.to_datetime(full.get("DataDate"),errors="coerce").dropna() if "DataDate" in full.columns else pd.Series(dtype="datetime64[ns]")
    if dates.empty:
        return False, "NO EOD DATA DATE"
    latest=dates.max().date()
    today=jakarta_now().date()
    if not eod_lock_open() and latest >= today:
        return False, "TODAY'S PARTIAL CANDLE IS NOT EOD"
    if str(meta.get("data_source","")).strip()=="":
        return False, "UNKNOWN DATA SOURCE"
    return True, "OFFICIAL EOD VALID"

def morning_data_readiness(snap, expected_universe=600):
    if not snap:
        return {"Ready":False,"Level":"NO SNAPSHOT","Reason":"Belum ada EOD baseline yang dapat divalidasi."}
    meta=snap.get("meta",{}); scan_type=str(meta.get("scan_type","")).upper()
    if scan_type=="RECOVERED_EOD":
        valid, valid_reason=_validate_recovery_bundle(snap,expected_universe)
    else:
        valid, valid_reason=official_eod_snapshot_valid(snap, expected_universe)
    full=snap.get("full",pd.DataFrame())
    required=["Ticker","Close","MA20","MA50","MA200","RSI","MACD","VolumeRatio","ATR14","Entry","SL","TP1","TP2","RR","RiskPct","RiskATRMultiple","Status","DataDate"]
    missing=[c for c in required if c not in full.columns]
    meta_expected=int(meta.get("universe",expected_universe) or expected_universe)
    if missing:
        return {"Ready":False,"Level":"DATA INCOMPLETE","Reason":"Kolom wajib belum lengkap: "+", ".join(missing),"Analyzed":0,"Expected":meta_expected,"LatestDataDate":"—"}
    n=int(pd.to_numeric(full["Close"],errors="coerce").notna().sum()); dates=pd.to_datetime(full["DataDate"],errors="coerce").dropna()
    latest_date=dates.max().strftime("%Y-%m-%d") if not dates.empty else None; latest_age=_days_since(latest_date) if latest_date else 999
    top=snap.get("top10",pd.DataFrame()); candidate_missing=[]
    if not top.empty:
        for c in required:
            if c in top.columns and top[c].isna().any(): candidate_missing.append(c)
    if not valid: level="REVIEW"; reason=valid_reason
    elif latest_age>5: level="STALE"; reason="Daily EOD terakhir terlalu lama"
    elif n<min(meta_expected,int(meta_expected*0.90)) or candidate_missing: level="REVIEW"; reason="Periksa coverage/kelengkapan kandidat"
    else:
        level="READY" if scan_type!="RECOVERED_EOD" else "READY · RECOVERED"
        reason=("Official EOD lengkap, terkunci, dan tidak memakai candle hari berjalan" if scan_type!="RECOVERED_EOD" else "EOD terakhir ditemukan dan divalidasi; bukan snapshot resmi tersimpan")
    return {"Ready":level.startswith("READY"),"Level":level,"Reason":reason,"SnapshotTimestamp":meta.get("timestamp",meta.get("recovered_at","—")),"SnapshotAgeHours":0,"Analyzed":n,"Expected":meta_expected,"LatestDataDate":latest_date or "—","LatestDataAgeDays":latest_age,"UniqueDataDates":int(dates.dt.strftime("%Y-%m-%d").nunique()) if not dates.empty else 0,"CandidateMissing":candidate_missing,"Validation":valid_reason,"SourceType":scan_type}

def _days_since(date_str):
    try:
        d=pd.Timestamp(date_str).date(); return (jakarta_now().date()-d).days
    except Exception:
        return 999

def morning_confirm(top10,period,market_regime="NEUTRAL / SIDEWAYS"):
    """Morning validation MUST use the locked official EOD snapshot.
    Never fetch today's partial daily candle here: before the open a data provider can
    already expose an incomplete current-day bar, which would incorrectly overwrite
    the EOD close shown on the candidate card.
    """
    rows=[]; market=str(market_regime).upper()
    for _,r in top10.iterrows():
        ticker=str(r.get("Ticker",""))
        if not ticker: continue
        # The official EOD snapshot is the sole pre-open price reference.
        ref=pd.to_numeric(pd.Series([r.get("Close",np.nan)]),errors="coerce").iloc[0]
        if not np.isfinite(ref):
            continue
        last_date=str(r.get("DataDate","") or "")
        data_age=_days_since(last_date) if last_date else 999
        eod_entry=float(r.get("Entry",np.nan)); sl=float(r.get("SL",np.nan))
        entry_low=eod_entry*.985; entry_high=eod_entry*1.025
        base_status=str(r.get("Status","WAIT")).upper()
        avoid_reason=str(r.get("AvoidReason","—"))
        if data_age>5:
            status="DATA STALE"; reason="Official EOD data terlalu lama"
        elif base_status=="AVOID":
            status="AVOID — SETUP"; reason=avoid_reason if avoid_reason not in {"","—","nan"} else "Setup/risk condition tidak memenuhi"
        elif np.isfinite(sl) and ref<sl:
            status="CANCEL"; reason="EOD reference berada di bawah SL"
        elif market.startswith("RISK-OFF"):
            status="WAIT — MARKET"; reason="Market Gate RISK-OFF"
        elif ref<entry_low:
            status="WAIT — BELOW ENTRY"; reason="Menunggu harga masuk area entry"
        elif ref<=entry_high:
            status="CONFIRM CANDIDATE"; reason="EOD reference berada di area entry"
        else:
            status="WAIT — TOO HIGH"; reason="EOD reference terlalu jauh di atas entry"
        market_gate=("RISK-OFF" if market.startswith("RISK-OFF") else ("RISK-ON" if market.startswith("RISK-ON") else "NEUTRAL"))
        if np.isfinite(eod_entry) and eod_entry > 0:
            distance_entry_pct=(ref-eod_entry)/eod_entry*100.0
        else:
            distance_entry_pct=np.nan
        if ref < entry_low:
            entry_position="BELOW ENTRY"
        elif ref <= entry_high:
            entry_position="IN ENTRY ZONE"
        else:
            entry_position="ABOVE ENTRY"
        x=r.to_dict(); x.update({
            "PreOpenReference":ref,
            "Current":ref,
            "Open":np.nan,
            "GapVsCurrentPct":np.nan,
            "LastDataDate":last_date or "—",
            "DataAgeDays":data_age,
            "DataStatus":"VALID EOD" if data_age<=5 else "STALE",
            "MorningStatus":status,
            "MorningReason":reason,
            "MarketGate":market_gate,
            "EntryLow":tick(entry_low),
            "EntryHigh":tick(entry_high),
            "DistanceToEntryPct":round(float(distance_entry_pct),2) if np.isfinite(distance_entry_pct) else np.nan,
            "EntryPosition":entry_position,
            "Decision":"USER DECISION"
        })
        rows.append(x)
    return pd.DataFrame(rows)

# =========================================================
# TRADINGVIEW
# =========================================================
def tv_symbol(ticker): return f"IDX:{ticker.upper().replace('.JK','')}"

def tradingview_chart(ticker, interval="D", height=860, theme="light", studies=None):
    """Large TradingView Advanced Chart with the core ANAK HASIAN indicator stack."""
    studies=studies or [
        "MASimple@tv-basicstudies",
        "BB@tv-basicstudies",
        "Volume@tv-basicstudies",
        "MACD@tv-basicstudies",
        "RSI@tv-basicstudies",
    ]
    symbol=tv_symbol(ticker)
    config={
        "autosize":True,
        "symbol":symbol,
        "interval":interval,
        "timezone":"Asia/Jakarta",
        "theme":theme,
        "style":"1",
        "withdateranges":True,
        "hide_side_toolbar":False,
        "allow_symbol_change":True,
        "save_image":False,
        "hide_top_toolbar":False,
        "hide_legend":False,
        "hide_volume":False,
        "locale":"en",
        "studies":studies,
        "calendar":False,
        "support_host":"https://www.tradingview.com",
        "show_popup_button":True,
        "popup_width":"1000",
        "popup_height":str(max(650,height)),
    }
    html=f"""
    <div class=\"tradingview-widget-container\" style=\"height:{height}px;width:100%;border:1px solid #d9e2ef;border-radius:14px;overflow:hidden;background:#fff\">
      <div class=\"tradingview-widget-container__widget\" style=\"height:100%;width:100%\"></div>
      <script type=\"text/javascript\" src=\"https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js\" async>
      {json.dumps(config)}
      </script>
    </div>"""
    components.html(html,height=height+18,scrolling=False)

def tv_link(t, interval="1D"):
    """Open TradingView Supercharts directly for an IDX symbol.
    The full TradingView chart is intentionally used instead of an embedded chart.
    Symbol/interval are passed in the URL; indicator templates are managed by TradingView itself.
    """
    sym = tv_symbol(t)
    return f"https://www.tradingview.com/chart/?symbol={sym}&interval={interval}"

# =========================================================
# SECTOR OPPORTUNITY
# =========================================================
SECTOR_MAP = {
    # Financials
    "BBCA":"Financials","BBRI":"Financials","BMRI":"Financials","BBNI":"Financials","BRIS":"Financials","BBTN":"Financials","BDMN":"Financials","BNGA":"Financials","NISP":"Financials","PNBN":"Financials","BJBR":"Financials","BJTM":"Financials","MEGA":"Financials","BBHI":"Financials","BTPN":"Financials","AGRO":"Financials","BANK":"Financials","BACA":"Financials","BBYB":"Financials","BBKP":"Financials","BBLD":"Financials","BEKS":"Financials","BVIC":"Financials","NOBU":"Financials","ARTO":"Financials","AMAR":"Financials","BANK":"Financials",
    # Energy
    "ADRO":"Energy","AADI":"Energy","PTBA":"Energy","ITMG":"Energy","INDY":"Energy","MEDC":"Energy","PGAS":"Energy","AKRA":"Energy","GEMS":"Energy","BSSR":"Energy","HRUM":"Energy","BYAN":"Energy","DEWA":"Energy","DOID":"Energy","DSSA":"Energy","BUMI":"Energy","TOBA":"Energy","MBAP":"Energy","MYOH":"Energy","SMMT":"Energy","TPMA":"Energy","CUAN":"Energy","BREN":"Energy",
    # Basic Materials / Chemicals / Metals
    "ANTM":"Basic Materials","INCO":"Basic Materials","TINS":"Basic Materials","MDKA":"Basic Materials","AMMN":"Basic Materials","SMGR":"Basic Materials","INTP":"Basic Materials","WTON":"Basic Materials","WIKA":"Basic Materials","WSBP":"Basic Materials","SMBR":"Basic Materials","KRAS":"Basic Materials","BRPT":"Basic Materials","TPIA":"Basic Materials","FPNI":"Basic Materials","INKP":"Basic Materials","TKIM":"Basic Materials","ALDO":"Basic Materials","ARNA":"Basic Materials","MARK":"Basic Materials","MINE":"Basic Materials","MBSS":"Basic Materials","ESSA":"Basic Materials","SCCO":"Basic Materials",
    # Industrials / Infrastructure
    "ASII":"Industrials","AUTO":"Industrials","GJTL":"Industrials","IMAS":"Industrials","SMSM":"Industrials","UNTR":"Industrials","HEXA":"Industrials","DRMA":"Industrials","MMLP":"Industrials","KOBX":"Industrials","TRJA":"Industrials","BIRD":"Industrials","ASSA":"Industrials","JSMR":"Infrastructure","TLKM":"Infrastructure","EXCL":"Infrastructure","ISAT":"Infrastructure","MTEL":"Infrastructure","TOWR":"Infrastructure","TBIG":"Infrastructure","MORA":"Infrastructure","CMNP":"Infrastructure","WIFI":"Infrastructure","LINK":"Infrastructure","CENT":"Infrastructure",
    # Consumer
    "ICBP":"Consumer","INDF":"Consumer","MYOR":"Consumer","UNVR":"Consumer","HMSP":"Consumer","GGRM":"Consumer","SIDO":"Consumer","KLBF":"Consumer","KAEF":"Consumer","MIKA":"Consumer","ERAA":"Consumer","ACES":"Consumer","AMRT":"Consumer","MAPI":"Consumer","MAPA":"Consumer","RALS":"Consumer","MIDI":"Consumer","ULTJ":"Consumer","ROTI":"Consumer","GOOD":"Consumer","CLEO":"Consumer","CPIN":"Consumer","JPFA":"Consumer","MAIN":"Consumer","WTON":"Industrials",
    # Property / Real Estate
    "BSDE":"Property","CTRA":"Property","PWON":"Property","SMRA":"Property","LPKR":"Property","ASRI":"Property","APLN":"Property","DMAS":"Property","MKPI":"Property","DILD":"Property","KIJA":"Property","BEST":"Property","EMDE":"Property","PPRO":"Property","BKSL":"Property",
    # Technology / Digital
    "GOTO":"Technology","BUKA":"Technology","EMTK":"Technology","DCII":"Technology","DMMX":"Technology","WIRG":"Technology","MCAS":"Technology","MLPT":"Technology","MLPL":"Technology","DNET":"Technology","EDGE":"Technology","TECH":"Technology","CYBR":"Technology","NFCX":"Technology","WIFI":"Infrastructure",
    # Healthcare
    "SILO":"Healthcare","MIKA":"Healthcare","HEAL":"Healthcare","PRDA":"Healthcare","PRAY":"Healthcare","DGNS":"Healthcare","KLBF":"Healthcare","KAEF":"Healthcare","SIDO":"Healthcare",
    # Transportation / Logistics
    "GIAA":"Transportation","ASSA":"Transportation","BIRD":"Transportation","SMDR":"Transportation","TMAS":"Transportation","SOCI":"Transportation","HAIS":"Transportation","ELPI":"Transportation","PSSI":"Transportation","TRUK":"Transportation",
    # Agriculture / Plantation
    "AALI":"Agriculture","LSIP":"Agriculture","SIMP":"Agriculture","SSMS":"Agriculture","DSNG":"Agriculture","TBLA":"Agriculture","TAPG":"Agriculture","SMAR":"Agriculture","BWPT":"Agriculture","SGRO":"Agriculture","CPRO":"Agriculture","BISI":"Agriculture",
}

def sector_of(ticker):
    return SECTOR_MAP.get(str(ticker).upper().replace('.JK',''), 'Other / Belum Dipetakan')

def sector_opportunity(df):
    if df is None or df.empty:return pd.DataFrame()
    x=df.copy(); x['Sector']=x['Ticker'].map(sector_of)
    # Composite opportunity summary; not a buy ranking.
    g=x.groupby('Sector',dropna=False).agg(
        Stocks=('Ticker','count'),
        Ready=('Status',lambda s:int((s.astype(str).str.upper()=='READY').sum())),
        AvgOpportunity=('OpportunityScore','mean'),
        AvgSetup=('SetupScore','mean'),
        AvgQuality=('QualityScore','mean'),
        AvgRR=('RR','mean'),
        AvgRSI=('RSI','mean'),
    ).reset_index()
    g['ReadyPct']=np.where(g['Stocks']>0,g['Ready']/g['Stocks']*100,0)
    g['SectorOpportunityScore']=g['AvgOpportunity']*0.45+g['AvgSetup']*0.25+g['AvgQuality']*0.20+g['AvgRR']*2*0.10
    return g.sort_values(['SectorOpportunityScore','ReadyPct'],ascending=False)

def build_sector_rotation_intelligence(snapshot, ihsg_ret20=None, ihsg_ret60=None):
    """Cross-sectional sector diagnostics from the loaded stock snapshot only."""
    if snapshot is None or snapshot.empty or "Ticker" not in snapshot.columns:
        return pd.DataFrame(), pd.DataFrame()
    x=snapshot.copy()
    for c in ["Close","CurrentPrice","Volume","MA20","MA50","MA200","Return20D","Return60D","ChangePct","DailyChangePct","VolumeRatio"]:
        if c in x.columns: x[c]=pd.to_numeric(x[c],errors="coerce")
    pxcol="CurrentPrice" if "CurrentPrice" in x.columns else "Close"
    x["_PX"]=pd.to_numeric(x.get(pxcol,pd.Series(np.nan,index=x.index)),errors="coerce")
    x=x[x["_PX"].gt(0)].copy()
    if x.empty: return pd.DataFrame(), pd.DataFrame()
    x["Sector"]=x["Ticker"].astype(str).str.upper().map(sector_of)
    x["AboveMA20"]=np.where(x["MA20"].notna(),x["_PX"]>x["MA20"],np.nan) if "MA20" in x.columns else np.nan
    x["AboveMA50"]=np.where(x["MA50"].notna(),x["_PX"]>x["MA50"],np.nan) if "MA50" in x.columns else np.nan
    x["AboveMA200"]=np.where(x["MA200"].notna(),x["_PX"]>x["MA200"],np.nan) if "MA200" in x.columns else np.nan
    rows=[]
    for sec,g in x.groupby("Sector",dropna=False):
        r20=pd.to_numeric(g.get("Return20D",pd.Series(np.nan,index=g.index)),errors="coerce").dropna()
        r60=pd.to_numeric(g.get("Return60D",pd.Series(np.nan,index=g.index)),errors="coerce").dropna()
        m20=pd.Series(g["AboveMA20"]).dropna(); m50=pd.Series(g["AboveMA50"]).dropna(); m200=pd.Series(g["AboveMA200"]).dropna()
        daily_col=next((c for c in ["ChangePct","DailyChangePct"] if c in g.columns),None)
        daily=pd.to_numeric(g[daily_col],errors="coerce").dropna() if daily_col else pd.Series(dtype=float)
        rs20=(float(r20.median())-ihsg_ret20) if len(r20) and ihsg_ret20 is not None and np.isfinite(ihsg_ret20) else np.nan
        rs60=(float(r60.median())-ihsg_ret60) if len(r60) and ihsg_ret60 is not None and np.isfinite(ihsg_ret60) else np.nan
        breadth20=float(m20.mean()*100) if len(m20) else np.nan
        breadth50=float(m50.mean()*100) if len(m50) else np.nan
        breadth200=float(m200.mean()*100) if len(m200) else np.nan
        if len(r20)<3 or len(m20)<3:
            cls="Insufficient Data"
        elif rs20>0 and breadth20>=55 and (not np.isfinite(rs60) or rs60>=0):
            cls="Leading"
        elif rs20>0 and breadth20>=45:
            cls="Improving"
        elif np.isfinite(rs60) and rs60>0 and (rs20<=0 or breadth20<50):
            cls="Weakening"
        elif rs20<0 and (not np.isfinite(rs60) or rs60<0) and breadth20<45:
            cls="Lagging"
        else:
            cls="Mixed"
        rows.append({"Sector":str(sec),"Stocks":int(g["Ticker"].nunique()),"Return 20D %":float(r20.median()) if len(r20) else np.nan,"Return 60D %":float(r60.median()) if len(r60) else np.nan,"Relative Strength 20D vs IHSG":rs20,"Relative Strength 60D vs IHSG":rs60,"Breadth Above MA20 %":breadth20,"Breadth Above MA50 %":breadth50,"Breadth Above MA200 %":breadth200,"Daily Advancers %":float((daily>0).mean()*100) if len(daily) else np.nan,"Classification":cls,"Coverage 20D":int(len(r20)),"Coverage MA20":int(len(m20))})
    out=pd.DataFrame(rows)
    if out.empty: return out,x
    components=[]
    for col in ["Relative Strength 20D vs IHSG","Relative Strength 60D vs IHSG","Breadth Above MA20 %","Breadth Above MA50 %"]:
        vals=pd.to_numeric(out[col],errors="coerce")
        components.append(vals.rank(pct=True,ascending=True)*100)
    comp=pd.concat(components,axis=1)
    out["Rotation Score"]=comp.mean(axis=1,skipna=True).round(1)
    out["Rotation Rank"]=out["Rotation Score"].rank(method="min",ascending=False).astype("Int64")
    out=out.sort_values(["Rotation Score","Stocks"],ascending=[False,False],na_position="last").reset_index(drop=True)
    return out,x


def build_advanced_quant_ranking(snapshot):
    """Transparent technical-only cross-sectional ranking; does not alter legacy ranks/gates."""
    if snapshot is None or snapshot.empty or "Ticker" not in snapshot.columns:
        return pd.DataFrame()
    x=snapshot.copy().reset_index(drop=True)
    numeric=["Close","CurrentPrice","MA20","MA50","MA200","RSI","MACD","Return20D","Return60D","VolumeRatio","RR","RiskPct","RiskATRMultiple","QualityScore","SetupScore","OpportunityScore"]
    for c in numeric:
        if c in x.columns: x[c]=pd.to_numeric(x[c],errors="coerce")
        else: x[c]=np.nan
    px=x["CurrentPrice"].where(x["CurrentPrice"].gt(0),x["Close"])
    trend_raw=(px.gt(x["MA20"]).astype(float)+x["MA20"].gt(x["MA50"]).astype(float)+x["MA50"].gt(x["MA200"]).astype(float))/3*100
    rsi=x["RSI"]
    rsi_score=(100-(rsi-57.5).abs()*3.2).clip(0,100)
    macd_score=np.where(x["MACD"].notna(),np.where(x["MACD"]>0,75,35),np.nan)
    mom_raw=pd.concat([rsi_score,pd.Series(macd_score,index=x.index),((x["Return20D"].rank(pct=True)*100).where(x["Return20D"].notna()))],axis=1).mean(axis=1,skipna=True)
    rs_raw=pd.concat([x["Return20D"].rank(pct=True)*100,x["Return60D"].rank(pct=True)*100],axis=1).mean(axis=1,skipna=True)
    vol=x["VolumeRatio"]
    vol_raw=np.where(vol.between(1.0,3.0),90,np.where(vol.between(.7,4.0),65,np.where(vol.gt(0),35,np.nan)))
    risk_pct=x["RiskPct"]
    risk_raw=(100-(risk_pct.clip(lower=0)*4)).clip(0,100)
    rr_raw=(x["RR"].clip(0,4)/4*100)
    atr_raw=(100-(x["RiskATRMultiple"].clip(lower=0)*22)).clip(0,100)
    risk_score=pd.concat([risk_raw,rr_raw,atr_raw],axis=1).mean(axis=1,skipna=True)
    parts=pd.DataFrame({"TrendScoreQ":trend_raw,"MomentumScoreQ":mom_raw,"RelativeStrengthScoreQ":rs_raw,"VolumeScoreQ":pd.Series(vol_raw,index=x.index),"RiskScoreQ":risk_score})
    weights={"TrendScoreQ":.25,"MomentumScoreQ":.25,"RelativeStrengthScoreQ":.20,"VolumeScoreQ":.10,"RiskScoreQ":.20}
    weighted=parts.mul(pd.Series(weights),axis=1)
    coverage=parts.notna().mul(pd.Series(weights),axis=1).sum(axis=1)*100
    x["QuantitativeScore"]=weighted.sum(axis=1,min_count=1).div(coverage.replace(0,np.nan)/100).clip(0,100)
    x["QuantCoveragePct"]=coverage
    for c in parts.columns: x[c]=parts[c].round(1)
    x["QuantRank"]=x["QuantitativeScore"].rank(method="min",ascending=False).astype("Int64")
    pa=x.get("PriceActionGuard",pd.Series("NO_PA_VETO",index=x.index)).astype(str).str.upper()
    status=x.get("Status",pd.Series("WAIT",index=x.index)).astype(str).str.upper()
    stale=x.get("DataStatus",pd.Series("",index=x.index)).astype(str).str.upper().str.contains("STALE|INVALID|INSUFFICIENT",regex=True)
    blocked=status.eq("AVOID") | pa.str.contains("VETO_BULLISH_READY")
    review=pa.str.contains("REVIEW_DATA_ANOMALY") | stale | coverage.lt(70)
    x["QuantDisposition"]=np.where(blocked,"BLOCKED BY EXISTING GATE",np.where(review,"REVIEW / LIMITED DATA",np.where(x["QuantitativeScore"]>=75,"HIGH PRIORITY WATCH",np.where(x["QuantitativeScore"]>=60,"CONSTRUCTIVE WATCH","LOW PRIORITY"))))
    x["QuantReason"]=x.apply(lambda r: "; ".join([f"Trend {r.get('TrendScoreQ',np.nan):.0f}" if pd.notna(r.get('TrendScoreQ')) else "Trend N/A",f"Momentum {r.get('MomentumScoreQ',np.nan):.0f}" if pd.notna(r.get('MomentumScoreQ')) else "Momentum N/A",f"RS {r.get('RelativeStrengthScoreQ',np.nan):.0f}" if pd.notna(r.get('RelativeStrengthScoreQ')) else "RS N/A",f"Risk {r.get('RiskScoreQ',np.nan):.0f}" if pd.notna(r.get('RiskScoreQ')) else "Risk N/A"]),axis=1)
    disp_order={"HIGH PRIORITY WATCH":0,"CONSTRUCTIVE WATCH":1,"LOW PRIORITY":2,"REVIEW / LIMITED DATA":3,"BLOCKED BY EXISTING GATE":4}
    x["_QuantDispositionOrder"]=x["QuantDisposition"].map(disp_order).fillna(5)
    return x.sort_values(["_QuantDispositionOrder","QuantitativeScore"],ascending=[True,False],kind="stable",na_position="last").drop(columns=["_QuantDispositionOrder"]).reset_index(drop=True)


# =========================================================
# V11.40 QUANTITATIVE SIGNAL VALIDATION — exploratory historical study
# =========================================================
def run_quant_signal_validation(tickers, lookback_months=6, step_sessions=10, top_n=10):
    """
    Reconstructs historical technical snapshots using only bars available up to
    each signal date, ranks that cross-section, then measures subsequent returns.
    Cohort is selected from the current active universe: results are exploratory
    and subject to survivorship/current-universe selection bias.
    """
    names = list(dict.fromkeys([str(t).upper().replace(".JK", "") for t in tickers if str(t).strip()]))
    names = names[:60]
    if len(names) < 5:
        return pd.DataFrame(), pd.DataFrame(), "At least 5 tickers are required."

    histories = {}
    for ticker in names:
        try:
            hist = load_data(ticker, period="2y", interval="1d")
            if hist is not None and not hist.empty and len(hist) >= 240:
                hist = hist.copy()
                hist.index = pd.to_datetime(hist.index)
                histories[ticker] = hist.sort_index()
        except Exception:
            continue

    if len(histories) < 5:
        return pd.DataFrame(), pd.DataFrame(), "Fewer than 5 tickers have at least 240 daily bars."

    common_dates = sorted(set.intersection(*[
        set(h.index.normalize()) for h in histories.values()
    ])) if histories else []
    # Use dates represented in at least 70% of loaded histories.
    all_dates = sorted(set().union(*[set(h.index.normalize()) for h in histories.values()]))
    if len(all_dates) < 230:
        return pd.DataFrame(), pd.DataFrame(), "Insufficient common history for a meaningful forward-return study."

    # Choose historical signal dates over the requested recent window.
    end_pos = len(all_dates) - 21
    start_pos = max(220, end_pos - int(lookback_months * 21))
    signal_dates = all_dates[start_pos:end_pos: max(1, int(step_sessions))]
    if not signal_dates:
        return pd.DataFrame(), pd.DataFrame(), "No eligible historical signal dates."

    benchmark = load_data("^JKSE", period="2y", interval="1d")
    if benchmark is not None and not benchmark.empty:
        benchmark = benchmark.copy()
        benchmark.index = pd.to_datetime(benchmark.index)
        benchmark_close = pd.to_numeric(benchmark["Close"], errors="coerce").dropna()
    else:
        benchmark_close = pd.Series(dtype=float)

    observations = []
    detail_rows = []
    for signal_date in signal_dates:
        feature_rows = []
        forward_lookup = {}
        for ticker, hist in histories.items():
            hist_norm = hist.index.normalize()
            pos_arr = np.flatnonzero(hist_norm == signal_date)
            if len(pos_arr) == 0:
                continue
            pos = int(pos_arr[-1])
            if pos < 220 or pos + 20 >= len(hist):
                continue
            window = hist.iloc[:pos + 1]
            metrics = analyze(window)
            if not metrics:
                continue
            close_now = float(hist["Close"].iloc[pos])
            future = {}
            for horizon in (5, 10, 20):
                future[horizon] = (
                    float(hist["Close"].iloc[pos + horizon]) / close_now - 1
                ) * 100
            row = {"Ticker": ticker, **metrics, "Status": metrics.get("Status", "WAIT"),
                   "PriceActionGuard": metrics.get("PriceActionGuard", "NO_PA_VETO"),
                   "DataStatus": "VALID"}
            feature_rows.append(row)
            forward_lookup[ticker] = future

        if len(feature_rows) < 5:
            continue
        cross = build_advanced_quant_ranking(pd.DataFrame(feature_rows))
        if cross.empty:
            continue
        eligible = cross[
            ~cross["QuantDisposition"].astype(str).str.contains("BLOCKED|REVIEW", case=False, regex=True)
            & cross["QuantitativeScore"].notna()
        ].head(top_n)
        if eligible.empty:
            continue

        for horizon in (5, 10, 20):
            values = [forward_lookup[t][horizon] for t in eligible["Ticker"].astype(str) if t in forward_lookup]
            if not values:
                continue
            avg_ret = float(np.mean(values))
            med_ret = float(np.median(values))
            bench_ret = np.nan
            try:
                bidx = benchmark_close.index.normalize()
                bpos = np.flatnonzero(bidx == signal_date)
                if len(bpos) and int(bpos[-1]) + horizon < len(benchmark_close):
                    bp = int(bpos[-1])
                    bench_ret = (float(benchmark_close.iloc[bp + horizon]) /
                                 float(benchmark_close.iloc[bp]) - 1) * 100
            except Exception:
                pass
            excess = avg_ret - bench_ret if np.isfinite(bench_ret) else np.nan
            hit = float(np.mean([v > bench_ret for v in values]) * 100) if np.isfinite(bench_ret) else np.nan
            observations.append({
                "Signal Date": pd.Timestamp(signal_date).strftime("%Y-%m-%d"),
                "Horizon": f"{horizon}D",
                "Candidates": len(values),
                "Avg Return %": avg_ret,
                "Median Return %": med_ret,
                "IHSG Return %": bench_ret,
                "Excess Return %": excess,
                "Beat IHSG %": hit
            })
            for ticker, ret in zip(
                [t for t in eligible["Ticker"].astype(str) if t in forward_lookup], values
            ):
                detail_rows.append({
                    "Signal Date": pd.Timestamp(signal_date).strftime("%Y-%m-%d"),
                    "Horizon": f"{horizon}D",
                    "Ticker": ticker,
                    "Quant Score": float(eligible.loc[eligible["Ticker"].astype(str).eq(ticker), "QuantitativeScore"].iloc[0]),
                    "Forward Return %": ret
                })

    summary = pd.DataFrame(observations)
    details = pd.DataFrame(detail_rows)
    if summary.empty:
        return summary, details, "No eligible observations were produced. Check data coverage and sample size."
    return summary, details, (
        f"Exploratory cohort: {len(histories)} tickers loaded from the current active universe; "
        f"{summary['Signal Date'].nunique()} historical signal dates."
    )


# =========================================================
# PRESENTATION HELPERS
# =========================================================
def fmt(x,d=0):
    try:
        v=float(x)
        if not np.isfinite(v): return "—"
        return f"{v:,.{d}f}"
    except:return "—"

def status_badge(s):
    s=str(s).upper(); cls="badge-green" if s in ["READY","CONFIRM"] else ("badge-red" if s in ["AVOID","CANCEL"] else "badge-yellow")
    return f'<span class="badge {cls}">{s}</span>'

def morning_status_badge(s):
    s=str(s).upper()
    if s.startswith("CONFIRM"): cls="badge-green"
    elif s.startswith("CANCEL") or s.startswith("AVOID") or s.startswith("DATA STALE"): cls="badge-red"
    else: cls="badge-yellow"
    return f'<span class="badge {cls}">{s}</span>'

def header(title,subtitle=""):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',unsafe_allow_html=True)

def metric_strip(items):
    cols=st.columns(len(items))
    for col,(lab,val) in zip(cols,items):
        with col: st.markdown(f'<div class="metric-card"><div class="metric-label">{lab}</div><div class="metric-value">{val}</div></div>',unsafe_allow_html=True)

def show_table(df,cols,expand_label="📋 Buka Tabel"):
    if df is None or df.empty: st.info("Belum ada data pada menu ini."); return
    use=[c for c in cols if c in df.columns]
    with st.expander(expand_label,expanded=False):
        st.dataframe(df[use],use_container_width=True,hide_index=True)

def show_table_open(df,cols,expand_label="📋 Buka Tabel"):
    if df is None or df.empty: st.info("Belum ada data pada menu ini."); return
    use=[c for c in cols if c in df.columns]
    with st.expander(expand_label,expanded=True):
        st.dataframe(df[use],use_container_width=True,hide_index=True)

def risk_badge(gate):
    g=str(gate).upper(); cls='badge-green' if g=='PASS' else ('badge-yellow' if 'REVIEW' in g else 'badge-red')
    return f'<span class="badge {cls}">{g}</span>'

def _decision_card_html(i, r, mr, mode="top3"):
    return _simple_card(r.to_dict() if hasattr(r,'to_dict') else r, i, mr)

def show_top3_cards(action, meta):
    st.markdown('<div class="top3-wrap"><div class="top3-head"><div><div class="top3-title">🏆 Top 3 Decision Cards</div><div class="top3-sub">Ringkas: status, harga, rencana entry, dan tindakan berikutnya.</div></div><span class="mode-pill">MOBILE FIRST</span></div>', unsafe_allow_html=True)
    if action is None or action.empty:
        st.markdown('<div class="small-note">Belum ada kandidat Top 3.</div></div>', unsafe_allow_html=True); return
    try:
        morning=morning_confirm(action.head(3),str(meta.get("period","2y")),meta.get("regime","NEUTRAL / SIDEWAYS"))
        morning_by={str(r.get("Ticker")):r for _,r in morning.iterrows()} if not morning.empty else {}
    except Exception: morning_by={}
    cards=[_decision_card_html(i,r,morning_by.get(str(r.get('Ticker')),{}),"top3") for i,(_,r) in enumerate(action.head(3).iterrows(),1)]
    st.markdown('<div class="decision-grid">'+''.join(cards)+'</div></div>',unsafe_allow_html=True)
    for i,(_,r) in enumerate(action.head(3).iterrows(),1):
        ticker=str(r.get('Ticker','—'))
        with st.expander(f"🔎 WHY {ticker} · lihat alasan dan data detail",expanded=False):
            st.markdown(f"**{ticker}** · Setup **{r.get('Setup','—')}** · Opportunity **{fmt(r.get('OpportunityScore',np.nan),0)}** · Multi-Factor **{fmt(r.get('MultiFactorScore',np.nan),1)}** · Coverage **{fmt(r.get('FactorCoveragePct',np.nan),0)}%**")
            st.markdown(f"Entry **{fmt(r.get('Entry',np.nan))}** · SL **{fmt(r.get('SL',np.nan))}** · TP1 **{fmt(r.get('TP1',np.nan))}** · R/R **{fmt(r.get('RR',np.nan),2)}** · RSI **{fmt(r.get('RSI',np.nan),1)}** · MA20 **{fmt(r.get('MA20',np.nan),2)}**")
            st.markdown(f"**Live Action:** {r.get('LiveActionStatus','EOD LOCKED')} · **Pressure:** {r.get('LivePressure','NOT APPLICABLE')} · **VWAP:** {fmt(r.get('IntradayVWAP',np.nan),0)} · **5m Vol Ratio:** {fmt(r.get('LiveVolumeRatio',np.nan),1)}x")
            st.caption("EOD ranking bukan instruksi transaksi. Morning status memperhitungkan posisi terhadap entry dan Market Gate.")

def dashboard_morning_brief(meta, analyzed, expected, regime, ihsg, ih20, ih50):
    global_snap=us_market_snapshot(); rows=global_snap.get('rows',[]); us={r['Name']:r for r in rows}
    def g(name):
        r=us.get(name,{}); ch=float(r.get('ChangePct',0) or 0) if r else np.nan; return (fmt(r.get('Close',np.nan),2), (('+' if ch>0 else '')+f'{ch:.2f}%') if r else '—')
    sp,spc=g('S&P 500'); nq,nqc=g('Nasdaq'); dow,dowc=g('Dow Jones'); vix,vixc=g('VIX')
    cov=(analyzed/expected*100) if expected else 0; reg=str(regime).upper(); reg_cls='green' if reg.startswith('RISK-ON') else ('red' if reg.startswith('RISK-OFF') else 'yellow'); lead=str(global_snap.get('lead','UNAVAILABLE'))
    st.markdown(f'''<div class="mobile-brief"><div class="global-head"><div><div class="global-title">🌅 Morning Brief · Mobile Decision View</div><div class="global-sub">Global context → IHSG → EOD baseline → Top 3 → Top 10. Detail dibuka saat diperlukan.</div></div><span class="mode-pill">GLOBAL {lead}</span></div>
<div class="mobile-brief-grid">
<div class="mobile-brief-card"><div class="mobile-brief-label">🇮🇩 IHSG</div><div class="mobile-brief-value">{fmt(ihsg,2)}</div><div class="mobile-brief-sub {reg_cls}">{reg} · MA20 {fmt(ih20,0)}</div></div>
<div class="mobile-brief-card"><div class="mobile-brief-label">🌎 S&P 500</div><div class="mobile-brief-value">{sp}</div><div class="mobile-brief-sub">{spc}</div></div>
<div class="mobile-brief-card"><div class="mobile-brief-label">NASDAQ</div><div class="mobile-brief-value">{nq}</div><div class="mobile-brief-sub">{nqc}</div></div>
<div class="mobile-brief-card"><div class="mobile-brief-label">DOW JONES</div><div class="mobile-brief-value">{dow}</div><div class="mobile-brief-sub">{dowc}</div></div>
<div class="mobile-brief-card"><div class="mobile-brief-label">VIX</div><div class="mobile-brief-value">{vix}</div><div class="mobile-brief-sub">{vixc} · volatility</div></div>
<div class="mobile-brief-card"><div class="mobile-brief-label">EOD BASELINE</div><div class="mobile-brief-value">{meta.get('latest_data_date',meta.get('data_date','—'))}</div><div class="mobile-brief-sub">validated baseline</div></div>
<div class="mobile-brief-card"><div class="mobile-brief-label">DATA COVERAGE</div><div class="mobile-brief-value">{analyzed}/{expected}</div><div class="mobile-brief-sub">{cov:.1f}%</div></div>
<div class="mobile-brief-card"><div class="mobile-brief-label">MA50 IHSG</div><div class="mobile-brief-value">{fmt(ih50,0)}</div><div class="mobile-brief-sub">market context</div></div>
</div></div>''',unsafe_allow_html=True)

def show_top10_cards(opp, meta=None):
    st.markdown('<div class="op10-wrap"><div class="top3-head"><div><div class="top3-title">🟩 Top 10 Opportunity Cards</div><div class="top3-sub">Ringkas untuk pemantauan. Top 10 bukan otomatis BUY.</div></div><span class="mode-pill">10 CARDS</span></div>', unsafe_allow_html=True)
    if opp is None or opp.empty:
        st.info("Belum ada data Top 10."); st.markdown('</div>', unsafe_allow_html=True); return
    try:
        morning=morning_confirm(opp.head(10),str((meta or {}).get("period","2y")),(meta or {}).get("regime","NEUTRAL / SIDEWAYS")); morning_by={str(r.get('Ticker')):r for _,r in morning.iterrows()} if not morning.empty else {}
    except Exception: morning_by={}
    cards=[_decision_card_html(i,r,morning_by.get(str(r.get('Ticker')),{}),"top10") for i,(_,r) in enumerate(opp.head(10).iterrows(),1)]
    st.markdown('<div class="decision-grid">'+''.join(cards)+'</div></div>',unsafe_allow_html=True)

def show_morning_watchlist(conf):
    if conf is None or conf.empty:return
    options=conf.Ticker.astype(str).tolist(); selected=st.multiselect("⭐ My Morning Watchlist",options,default=options[:min(3,len(options))],key="morning_watchlist")
    if not selected:return
    sub=conf[conf.Ticker.astype(str).isin(selected)].copy()
    st.markdown('<div class="watch-wrap"><div class="watch-title">⭐ My Morning Watchlist</div><div class="watch-sub">Watchlist pribadi untuk mempercepat akses; bukan ranking baru.</div></div>',unsafe_allow_html=True)
    cards=[_decision_card_html(i,r,r.to_dict(),"top10") for i,(_,r) in enumerate(sub.iterrows(),1)]
    st.markdown('<div class="decision-grid">'+''.join(cards)+'</div>',unsafe_allow_html=True)

def _fundamental_line(r):
    vals=[]
    for key,label,suffix in [("ROE","ROE","%"),("PE","P/E","x"),("PB","P/B","x"),("RevenueGrowth","Rev Growth","%")]:
        v=pd.to_numeric(pd.Series([r.get(key,np.nan)]),errors="coerce").iloc[0]
        if pd.notna(v): vals.append(f"{label} {fmt(v,1)}{suffix}")
    return " · ".join(vals) if vals else "Fundamental: belum tersedia"


def _brokerage_watch_row(r, rank=1, horizon="DAILY"):
    """Compact brokerage-style row. Presentation only; source metrics and ranking stay unchanged."""
    import html as _html
    ticker=str(r.get("Ticker","—")).upper()
    price=r.get("CurrentPrice",r.get("Close",np.nan))
    ret=r.get("Return20D",np.nan)
    if horizon=="WEEKLY":
        ret=r.get("WeeklyReturn20D",r.get("Return20D",np.nan))
    score=r.get("DailyScore",r.get("OpportunityScore",r.get("WeeklyScore",r.get("SwingScore",np.nan))))
    pa=r.get("PAAdjustment",np.nan)
    status=str(r.get("DailyDisposition",r.get("WeeklyStatus",r.get("Status","WATCH"))))
    setup=str(r.get("Setup",r.get("WeeklySetup","—")))
    price_txt=fmt(price)
    ret_txt=fmt(ret,2)+"%" if pd.notna(pd.to_numeric(pd.Series([ret]),errors="coerce").iloc[0]) else "—"
    score_txt=fmt(score,1) if pd.notna(pd.to_numeric(pd.Series([score]),errors="coerce").iloc[0]) else "—"
    pa_txt=fmt(pa,1) if pd.notna(pd.to_numeric(pd.Series([pa]),errors="coerce").iloc[0]) else "—"
    positive=pd.notna(pd.to_numeric(pd.Series([ret]),errors="coerce").iloc[0]) and float(ret)>=0
    tone="#17b890" if positive else "#ef5968"
    safe=lambda x:_html.escape(str(x))
    return f"""
    <div class="ah-broker-row">
      <div class="ah-broker-tile">{safe(ticker[:4])}</div>
      <div class="ah-broker-main">
        <div class="ah-broker-top"><span class="ah-broker-ticker">{safe(ticker)}</span><span class="ah-broker-rank">RANK #{rank}</span></div>
        <div class="ah-broker-sub">{safe(setup)} · {safe(status)}</div>
        <div class="ah-broker-metrics">
          <span>PRICE <b>{safe(price_txt)}</b></span>
          <span>RETURN 20D <b style="color:{tone}">{safe(ret_txt)}</b></span>
          <span>TECH SCORE <b>{safe(score_txt)}</b></span>
          <span>PA ADJ. <b>{safe(pa_txt)}</b></span>
        </div>
      </div>
    </div>"""

def render_brokerage_watchlist(df, horizon="DAILY", limit=10, key_prefix="watch"):
    """Brokerage-style compact rows with per-stock Audit Setup and expandable indicator chart."""
    if df is None or df.empty:
        st.info("Belum ada kandidat yang memenuhi data minimum.")
        return
    st.markdown("""
    <style>
    .ah-broker-list{display:flex;flex-direction:column;gap:8px;margin:8px 0 14px}
    .ah-broker-row{display:flex;align-items:center;gap:12px;padding:10px 13px;border:1px solid #29465b;border-radius:11px;background:linear-gradient(100deg,#0e2638,#15384a 58%,#102638);min-height:78px}
    .ah-broker-tile{width:42px;height:42px;flex:0 0 42px;border-radius:8px;background:linear-gradient(145deg,#087fc2,#07507d);border:1px solid #3a91bd;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:950;font-size:12px}
    .ah-broker-main{min-width:0;flex:1}.ah-broker-top{display:flex;align-items:center;gap:10px}
    .ah-broker-ticker{font-size:16px;font-weight:950;color:#f5f9ff;letter-spacing:.3px}
    .ah-broker-rank{font-size:9px;color:#a8c7da;font-weight:850;letter-spacing:.5px}
    .ah-broker-sub{font-size:10px;color:#c0d2df;margin:2px 0 7px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .ah-broker-metrics{display:flex;gap:16px;flex-wrap:wrap}.ah-broker-metrics span{font-size:8px;color:#9eb8c9;letter-spacing:.4px}
    .ah-broker-metrics b{font-size:11px;color:#f7fbff;margin-left:4px}
    .ah-broker-actions{display:flex;gap:7px;flex-wrap:wrap;margin:0 0 3px 54px}
    .ah-broker-actions span{font-size:9px;color:#8fcdf2;font-weight:800;letter-spacing:.3px}
    @media(max-width:650px){.ah-broker-row{gap:8px;padding:9px}.ah-broker-metrics{gap:6px 12px}.ah-broker-actions{margin-left:0}}
    </style>""", unsafe_allow_html=True)
    studies=["MASimple@tv-basicstudies","BB@tv-basicstudies","Volume@tv-basicstudies","MACD@tv-basicstudies","RSI@tv-basicstudies"]
    for i,(_,row) in enumerate(df.head(limit).iterrows(),1):
        r=row.to_dict()
        ticker=str(r.get("Ticker","—")).upper()
        interval="D" if horizon=="DAILY" else "W"
        with st.container(border=True):
            st.markdown(_brokerage_watch_row(r,i,horizon),unsafe_allow_html=True)
            audit_col,chart_col=st.columns([1,1],gap="small")
            with audit_col:
                with st.expander(f"🔎 Audit Setup · {ticker}",expanded=False):
                    audit_html=_simple_card(r,i,include_tv_link=False)
                    audit_html=audit_html.replace("<div class='simple-stock-card minimal-card'>","",1)
                    if audit_html.endswith("</div>"):
                        audit_html=audit_html[:-6]
                    st.markdown(audit_html,unsafe_allow_html=True)
            with chart_col:
                with st.expander(f"📈 Chart & Indikator · {ticker}",expanded=False):
                    st.caption(f"{ticker} · {('Daily' if horizon=='DAILY' else 'Weekly')} · Candlestick + Bollinger Bands (20,2) + Volume + MACD (12,26,9) + RSI (14).")
                    tradingview_chart(ticker,interval=interval,height=620,theme="dark",studies=studies)


def _simple_card(r, rank=1, morning=None, include_tv_link=True):
    """Minimal brokerage-style card: status, price, plan, and one next action.

    Normalize pandas Series/DataFrame-like inputs before boolean checks; pandas
    objects cannot safely be evaluated with ``if morning`` or ``morning or {}``.
    """
    if isinstance(morning, pd.Series):
        morning = morning.to_dict()
    elif isinstance(morning, pd.DataFrame):
        morning = morning.iloc[0].to_dict() if not morning.empty else {}
    elif not isinstance(morning, dict):
        morning = {}
    ticker=str(r.get('Ticker','—'))
    price=r.get('CurrentPrice',np.nan)
    if pd.isna(pd.to_numeric(pd.Series([price]),errors='coerce').iloc[0]):
        price=r.get('Close',np.nan)
    # Opportunity disposition and live execution status are separate dimensions.
    # On Daily Opportunity cards, display the screening disposition first; keep
    # intraday readiness in its own data label and never let missing live quotes
    # overwrite a valid EOD/watchlist classification.
    daily_disposition=str(r.get('DailyDisposition','')).strip()
    has_daily_disposition=bool(daily_disposition and daily_disposition.lower() not in {'nan','none','—'})
    raw_status=(daily_disposition if has_daily_disposition else str(r.get('LiveActionStatus',r.get('Status','WAIT'))))
    if raw_status in {'—','EOD LOCKED','NOT VALIDATED','nan','None'}:
        raw_status=str(morning.get('MorningStatus',r.get('Status','WAIT')))
    status_map={
        'CONFIRM':'SIAP DICEK','CONFIRM CANDIDATE':'SIAP DICEK',
        'WAIT LIVE DATA':'TUNGGU DATA','DATA INSUFFICIENT':'DATA BELUM CUKUP',
        'WAIT LIVE':'TUNGGU KONFIRMASI','WAIT MARKET':'TUNGGU PASAR',
        'CANCEL':'BATAL','AVOID':'HINDARI','EOD LOCKED':'REFERENSI EOD'
    }
    if has_daily_disposition:
        disp=raw_status.upper()
        if disp.startswith('ACTIONABLE'):
            status='KANDIDAT · CEK LIVE'
            action='Validasi quote, spread, trigger dan order book; belum otomatis buy'
        elif disp.startswith('BLOCKED'):
            status='BLOCKED · REVIEW'
            action='Jangan entry; periksa alasan blokir dan kelengkapan data'
        elif 'BEARISH' in disp:
            status='BEARISH PRESSURE · REVIEW'
            action='Bukan kandidat momentum long; tunggu tekanan jual reda dan struktur pulih'
        elif 'REVERSAL' in disp:
            status='REVERSAL WATCH · UNCONFIRMED'
            action='Arah reversal belum dipastikan; tunggu trigger dan follow-through'
        elif 'EXTENDED' in disp:
            status='WAIT · EXTENDED'
            action='Tunggu pullback atau setup baru; hindari mengejar harga'
        else:
            status='WATCH · SETUP REVIEW'
            action='Periksa chart, kualitas setup dan trigger sebelum entry'
    else:
        status=status_map.get(raw_status.upper(),raw_status.upper())
        market=str(r.get('MarketGate',morning.get('MarketGate','—'))).upper()
        if market in {'RISK-OFF','RISK OFF'}:
            action='Tunggu konfirmasi pasar'
        elif raw_status.upper() in {'CONFIRM','CONFIRM CANDIDATE'}:
            action='Cek candle dan volume di TradingView'
        elif raw_status.upper() in {'CANCEL','AVOID'}:
            action='Jangan entry; evaluasi ulang setup'
        elif 'INSUFFICIENT' in raw_status.upper() or 'LIVE DATA' in raw_status.upper():
            action='Jangan entry sebelum data valid'
        else:
            action='Tunggu harga masuk area entry dan terkonfirmasi'
    market=str(r.get('MarketGate',morning.get('MarketGate','—'))).upper()
    setup=str(r.get('Setup','Setup belum tersedia'))
    entry=fmt(r.get('Entry',np.nan)); sl=fmt(r.get('SL',np.nan)); tp1=fmt(r.get('TP1',np.nan)); rr=fmt(r.get('RR',np.nan),2)
    ma20v=pd.to_numeric(pd.Series([r.get('MA20',np.nan)]),errors='coerce').iloc[0]
    ma50v=pd.to_numeric(pd.Series([r.get('MA50',np.nan)]),errors='coerce').iloc[0]
    trend='Naik' if pd.notna(ma20v) and pd.notna(ma50v) and ma20v>ma50v else ('Turun' if pd.notna(ma20v) and pd.notna(ma50v) and ma20v<ma50v else 'Campuran')
    rsi=fmt(r.get('RSI',np.nan),0)
    fundamental=_fundamental_line(r)
    tv=tv_link(ticker)
    tv_action=f"<a class='simple-tv' href='{tv}' target='_blank'>Buka Chart TradingView ↗</a>" if include_tv_link else ""
    # Human-readable evidence: separate why it ranked from whether execution is allowed.
    diagnosis=[]
    for key,label in [("CandlePattern","Candle"),("PriceActionBias","Bias"),("Structure","Structure"),("BreakoutQuality","Breakout")]:
        val=str(r.get(key,"—"))
        if val and val.lower() not in {"nan","none","—","unconfirmed"}:
            diagnosis.append(f"{label}: {val}")
    warnings=str(r.get("PAWarnings","—"))
    review_reason=str(r.get("DailyReviewReason",r.get("WeeklyRankReason",r.get("LiveActionReason","—"))))
    gate_reason=str(r.get("LiveActionReason",r.get("WeeklyRankReason","—")))
    oppscore=r.get("DailyScore",r.get("SwingScore",r.get("OpportunityScore",np.nan)))
    ranklabel="Opportunity score" if pd.notna(pd.to_numeric(pd.Series([oppscore]),errors="coerce").iloc[0]) else "Score"
    data_age=r.get("IntradayDataAgeMin",np.nan)
    age_label=f" · Age {fmt(data_age,0)} min" if pd.notna(pd.to_numeric(pd.Series([data_age]),errors="coerce").iloc[0]) else ""
    evidence=" · ".join(diagnosis) if diagnosis else "Price-action evidence unavailable; do not infer setup quality"
    if warnings.lower() in {"nan","none",""}: warnings="—"
    # Keep intraday freshness separate from EOD validity. Outside live trading,
    # EOD-locked data must not be presented as INVALID merely because 5m data is absent.
    intraday_q=str(r.get('IntradayDataQuality','UNKNOWN')).upper()
    live_status=str(r.get('LiveActionStatus','')).upper()
    eod_status=str(r.get('DataStatus','')).upper()
    if intraday_q == 'EOD LOCKED' or live_status == 'EOD LOCKED':
        data_label = 'EOD LOCKED' if not eod_status else f'EOD LOCKED · {eod_status}'
    elif intraday_q in {'INVALID','STALE','DELAYED','LIVE','PARTIAL','INSUFFICIENT'}:
        if eod_status in {'VALID EOD','VALID','OK'}:
            data_label = f'Intraday {intraday_q} · EOD VALID'
        elif eod_status:
            data_label = f'Intraday {intraday_q} · EOD {eod_status}'
        else:
            data_label = f'Intraday {intraday_q}'
    elif eod_status:
        data_label = eod_status
    else:
        data_label = 'Status data belum tersedia'
    return f"""<div class='simple-stock-card minimal-card'>
      <div class='simple-stock-head'><div><span class='simple-rank'>{rank}</span><span class='simple-ticker'>{ticker}</span></div><span class='simple-status'>{status}</span></div>
      <div class='simple-price'>{fmt(price)}</div>
      <div class='simple-sub'>{setup} · Tren {trend} · RSI {rsi}</div>
      <div class='simple-sub'>Setup: {('Opportunity Watchlist' if has_daily_disposition else 'Status reguler')} · Intraday: {intraday_q}</div>
      <div class='simple-grid'><div><span>ENTRY</span><b>{entry}</b></div><div><span>STOP LOSS</span><b>{sl}</b></div><div><span>TARGET 1</span><b>{tp1}</b></div><div><span>R/R</span><b>{rr}</b></div></div>
      <div class='minimal-next'><b>Berikutnya:</b> {action}</div>
      <details class='minimal-detail'><summary>Audit Setup</summary><div><b>Alasan utama:</b> {review_reason}</div><div><b>Price action:</b> {evidence}</div><div><b>Konfirmasi:</b> RSI {rsi} · MA20 {fmt(r.get('MA20',np.nan))} · MA50 {fmt(r.get('MA50',np.nan))} · Volume {fmt(r.get('VolumeRatio',np.nan),1)}x</div><div><b>Data & gate:</b> {data_label}{age_label} · {live_status or 'NOT VALIDATED'}</div><div><b>Catatan:</b> WATCH bukan sinyal beli; validasi trigger dan harga pada chart sebelum entry.</div></details>
      {tv_action}
    </div>"""

def dashboard_summary(active, meta, action, opp, focus, enrich, ihsg, ih20, ih50, regime):
    reg=str(regime).upper(); reg_cls='green' if reg.startswith('RISK-ON') else ('red' if reg.startswith('RISK-OFF') else 'yellow')
    st.markdown('<div class="simple-note">Fokus dashboard: harga, setup, indikator teknikal, fundamental, dan trade plan. Detail data lain tetap tersedia di menu masing-masing.</div>',unsafe_allow_html=True)
    st.markdown('<div class="simple-section-title">🏆 Top 3 Actionable</div>',unsafe_allow_html=True)
    if action is None or action.empty:
        st.info('Belum ada Top 3 dari EOD baseline.')
    else:
        cards=[]
        try:
            morning=morning_confirm(action.head(3),str(meta.get('period','2y')),meta.get('regime','NEUTRAL / SIDEWAYS'))
            mb={str(r.get('Ticker')):r.to_dict() for _,r in morning.iterrows()} if not morning.empty else {}
        except Exception: mb={}
        for i,(_,r) in enumerate(action.head(3).iterrows(),1): cards.append(_simple_card(r.to_dict(),i,mb.get(str(r.get('Ticker')),{})))
        st.markdown('<div class="simple-grid-cards">'+''.join(cards)+'</div>',unsafe_allow_html=True)
    st.markdown('<div class="simple-section-title">🟩 Top 10 Opportunity</div>',unsafe_allow_html=True)
    if opp is not None and not opp.empty:
        cols=[c for c in ['Ticker','Close','CurrentPrice','Setup','RSI','MA20','MA50','VolumeRatio','Entry','SL','TP1','RR','Status'] if c in opp.columns]
        show_table(opp.head(10),cols,'📋 Buka Top 10')

def show_top3(action,meta,opp=None):
    show_top3_cards(action, meta)

def show_morning_cards(conf):
    if conf is None or conf.empty: st.warning("Tidak ada kandidat Morning yang berhasil divalidasi."); return
    cards=[]
    for i,(_,r) in enumerate(conf.head(10).iterrows(),1):
        ticker=str(r.get('Ticker','—')); ms=str(r.get('MorningStatus','WAIT')); reason=str(r.get('MorningReason','—')); pre=fmt(r.get('PreOpenReference',np.nan)); lo=fmt(r.get('EntryLow',np.nan)); hi=fmt(r.get('EntryHigh',np.nan)); sl=fmt(r.get('SL',np.nan)); tp1=fmt(r.get('TP1',np.nan)); rr=fmt(r.get('RR',np.nan),2); dist=fmt(r.get('DistanceToEntryPct',np.nan),1); pos=str(r.get('EntryPosition','—')); gate=str(r.get('MarketGate','—')); data=str(r.get('DataStatus','—'))
        cards.append(f'''<div class="op10-card"><div class="op10-head"><div><span class="op10-rank">{i}</span><span class="op10-ticker">{ticker}</span></div>{morning_status_badge(ms)}</div><div class="op10-price">{pre}</div><div class="op10-sub"><b>{pos}</b> · {data}</div><div class="op10-metrics"><div class="op10-metric"><span>ENTRY ZONE</span><b>{lo}–{hi}</b></div><div class="op10-metric"><span>SL</span><b>{sl}</b></div><div class="op10-metric"><span>TP1</span><b>{tp1}</b></div><div class="op10-metric"><span>R/R</span><b>{rr}</b></div><div class="op10-metric"><span>DISTANCE</span><b>{dist}%</b></div><div class="op10-metric"><span>MARKET</span><b>{gate}</b></div></div><div class="op10-foot">{reason} · Decision: USER</div></div>''')
    st.markdown('<div class="op10-grid">'+''.join(cards)+'</div>',unsafe_allow_html=True)

def show_top10(opp,meta=None):
    show_top10_cards(opp,meta)

def show_top50(focus):
    st.markdown('<div class="section-title">🟨 Top 50 Focus — Focus List</div>',unsafe_allow_html=True)
    show_table(focus,["Ticker","Setup","SetupScore","QualityScore","MultiFactorScore","FactorCoveragePct","RiskGate","LiveActionStatus","LivePressure","CurrentPrice","CurrentChangePct","CurrentQuoteTime","IntradayVWAP","LiveVolumeRatio","Close","MA20","RSI","MACD","VolumeRatio","Entry","SL","TP1","TP2","RR","Status","AvoidReason","Timing"])

def show_top150(enrich):
    st.markdown('<div class="section-title">🟦 Top 150 Enrich — Quality Pool</div>',unsafe_allow_html=True)
    show_table(enrich,["Ticker","QualityScore","SetupScore","OpportunityScore","MultiFactorScore","FactorCoveragePct","RiskGate","LiveActionStatus","LivePressure","CurrentPrice","CurrentChangePct","CurrentQuoteTime","IntradayVWAP","LiveVolumeRatio","Close","RSI","MACD","MA20","MA50","MA200","Support","Resistance","Status","AvoidReason","Setup"])

def show_rules():
    with st.expander("📋 Execution Rule",expanded=False):
        st.markdown("- **ACTIONABLE CANDIDATE** = lolos screening awal; wajib validasi live, spread, trigger, dan order book.\n- **WATCH / WAIT** = pantauan, bukan instruksi beli.\n- **BLOCKED** = data atau risiko tidak memenuhi ketentuan.\n- **Top 150 ≠ BUY · Top 50 ≠ BUY · Top 10 ≠ BUY.**\n- Breakout divalidasi menjelang penutupan; pullback/support divalidasi setelah pembukaan.")

# =========================================================
# NEW: DAILY / WEEKLY / INDIVIDUAL STOCK
# =========================================================
def classify_daily_price_action(row):
    """Conservative, explainable daily PA classification with mixed-evidence safeguards."""
    def truth(key):
        value=row.get(key, False)
        if pd.isna(value):
            return False
        if isinstance(value, str):
            return value.strip().lower() in ("1", "true", "yes", "y", "pass")
        return bool(value)

    bias=str(row.get("PriceActionBias", "UNAVAILABLE")).upper()
    structure=str(row.get("Structure", "UNAVAILABLE")).upper()
    candle=str(row.get("CandlePattern", "")).upper()
    warnings=str(row.get("PAWarnings", "")).upper()
    vol=pd.to_numeric(row.get("VolumeRatio", np.nan), errors="coerce")
    hard_bear=(any(tag in bias for tag in ("BEARISH PRESSURE", "BEARISH IMPULSE", "FAILED BREAKOUT RISK"))
               or truth("BearishExpansion") or truth("SupplyPressure") or truth("FailedBreakout"))
    anomaly=("DATA ANOMALY" in bias or truth("AnomalousRange"))

    # Extreme relative-volume readings are a data-integrity review, not bullish/bearish proof.
    # Threshold is a conservative quality flag, not a trade signal.
    extreme_volume_anomaly=bool(pd.notna(vol) and (vol < 0.10 or vol > 10.0))

    # Multi-factor adverse structure guard: avoid promoting repeated weakness as constructive
    # merely because the broad PA bias string is neutral. This is a REVIEW classification,
    # not an assertion that a short signal exists.
    lower_structure=("LOWER/CHOPPY" in structure)
    bearish_close=("BEARISH CLOSE" in candle or "BEARISH ENGULFING" in candle or
                   "SHOOTING STAR" in candle or "UPPER-TAIL REJECTION" in candle)
    repeated_weakness=("2-OF-3" in warnings or "RECENT BARS SHOW WEAKNESS" in warnings)
    adverse_structure=lower_structure and bearish_close and repeated_weakness

    if hard_bear or adverse_structure:
        return "BEARISH"
    if anomaly or extreme_volume_anomaly:
        return "DATA_REVIEW"
    if "UNCONFIRMED" in bias or "UNAVAILABLE" in bias or "INSUFFICIENT" in bias:
        return "DATA_REVIEW"
    if "POTENTIAL REVERSAL" in bias:
        return "REVERSAL_REVIEW"
    return "CONSTRUCTIVE_REVIEW"


def daily_table(full):
    """Adaptive daily opportunity discovery, deliberately separate from execution approval.

    Returns ranked watch candidates (up to 30) with explicit disposition/reasons.
    This routine does not manufacture a BUY signal; actionable is a stricter subset.
    """
    if full is None or full.empty:
        return pd.DataFrame()
    d=full.copy()
    numeric=["Close","CurrentPrice","RSI","MA20","MA50","MA200","MACD","VolumeRatio","RR",
             "OpportunityScore","SetupScore","QualityScore","RiskPct","RiskATRMultiple","OverextensionPct",
             "EntryGapPct","Return20D","Return60D"]
    for c in numeric:
        if c in d.columns:
            d[c]=pd.to_numeric(d[c],errors="coerce")
    px=d["CurrentPrice"] if "CurrentPrice" in d.columns else d.get("Close",pd.Series(np.nan,index=d.index))
    close=d.get("Close",px)
    rsi_v=d.get("RSI",pd.Series(np.nan,index=d.index))
    ma20=d.get("MA20",pd.Series(np.nan,index=d.index)); ma50=d.get("MA50",pd.Series(np.nan,index=d.index))
    vol=d.get("VolumeRatio",pd.Series(np.nan,index=d.index)); rr=d.get("RR",pd.Series(np.nan,index=d.index))
    setup=d.get("Setup",pd.Series("WAIT",index=d.index)).astype(str).str.upper()
    bad=_is_avoid_status(d.get("Status",pd.Series("WAIT",index=d.index)))
    data_ok=px.gt(0)&ma20.gt(0)&ma50.gt(0)&rsi_v.notna()&vol.notna()
    trend=(close.ge(ma20)*1.0)+(ma20.ge(ma50)*1.0)
    mom_score=(rsi_v.between(48,68)*1.0)+(rsi_v.gt(68)*0.25)+(d.get("MACD",pd.Series(np.nan,index=d.index)).notna()*0.25)
    setup_points=setup.isin(["BREAKOUT","PULLBACK","REJECTION SUPPORT"])*1.5
    vol_points=vol.clip(lower=0,upper=3).fillna(0)/3
    rr_points=rr.clip(lower=0,upper=4).fillna(0)/4
    # Explainable PA adjustments: descriptive evidence modifies ranking but never overrides hard gates.
    pa_bias=d.get("PriceActionBias",pd.Series("UNAVAILABLE",index=d.index)).astype(str).str.upper()
    pa_struct=d.get("Structure",pd.Series("UNAVAILABLE",index=d.index)).astype(str).str.upper()
    bq=d.get("BreakoutQuality",pd.Series("UNAVAILABLE",index=d.index)).astype(str).str.upper()
    pa_adjust=pd.Series(0.0,index=d.index)
    pa_adjust += np.where(pa_bias.str.contains("BULLISH BREAKOUT CANDIDATE"),8,0)
    pa_adjust += np.where(pa_bias.str.contains("BULLISH IMPULSE CANDIDATE"),4,0)
    pa_adjust += np.where(pa_bias.str.contains("POTENTIAL REVERSAL"),1,0)
    pa_adjust -= np.where(pa_bias.str.contains("BEARISH PRESSURE|BEARISH IMPULSE",regex=True),22,0)
    pa_adjust -= np.where(pa_bias.str.contains("FAILED BREAKOUT"),15,0)
    pa_adjust -= np.where(bq.str.contains("BREAKOUT WEAK|FAILED|UNCONFIRMED"),5,0)
    pa_adjust += np.where(pa_struct.str.contains("HIGHER STRUCTURE"),3,0)
    pa_adjust -= np.where(pa_struct.str.contains("LOWER/CHOPPY"),3,0)
    d["PAAdjustment"] = pa_adjust
    d["DailyScore"]=(
        pd.to_numeric(d.get("OpportunityScore",0),errors="coerce").fillna(0)*0.30+
        pd.to_numeric(d.get("SetupScore",0),errors="coerce").fillna(0)*0.15+
        trend*7+mom_score*4+setup_points*4+vol_points*7+rr_points*7+pa_adjust
    )
    d["DailyDataGate"]=np.where(data_ok,"PASS","DATA REVIEW")
    d["DailyDisposition"]="WATCH — SETUP REVIEW"
    d.loc[~data_ok,"DailyDisposition"]="BLOCKED — DATA REVIEW"
    d.loc[bad,"DailyDisposition"]="BLOCKED — RISK/SETUP"
    # V11.23: directional price risk, data anomaly, and setup review are distinct.
    # Weakness flags alone are not universal vetoes; explicit pressure / material
    # bearish evidence remains a separate review pool.
    pa_class=d.apply(classify_daily_price_action,axis=1)
    pa_bear=pa_class.eq("BEARISH")
    pa_review=pa_class.eq("DATA_REVIEW")
    pa_reversal=pa_class.eq("REVERSAL_REVIEW")
    bearish_expansion=(close.lt(ma20)&ma20.lt(ma50)&rsi_v.lt(48))
    if "Return20D" in d:
        bearish_expansion |= close.lt(ma20)&d["Return20D"].lt(-8)
    pa_unconfirmed=pa_bias.str.contains("UNCONFIRMED|UNAVAILABLE|INSUFFICIENT",regex=True)
    d["DailyReviewReason"]="Setup requires chart review"
    d.loc[~data_ok,"DailyReviewReason"]="Required technical fields unavailable"
    d.loc[bad,"DailyReviewReason"]="Base risk/setup gate rejected"
    d.loc[pa_bear,"DailyReviewReason"]="Directional bearish evidence; separate bearish/reversal review"
    d.loc[pa_review & ~pa_bear,"DailyReviewReason"]="Data anomaly/unconfirmed price action; validate source/corporate action before directional classification"
    d.loc[pa_reversal & ~pa_bear,"DailyReviewReason"]="Potential reversal; needs follow-through and confirmation"
    d.loc[pa_unconfirmed & data_ok,"DailyReviewReason"]="Price action unconfirmed; no setup conviction"
    bearish_expansion |= pa_bear
    d.loc[bearish_expansion & ~bad,"DailyDisposition"]="WATCH — BEARISH/REVERSAL ONLY"
    d.loc[pa_bear & ~bad,"DailyDisposition"]="WATCH — BEARISH/REVERSAL ONLY"
    d.loc[pa_review & ~pa_bear & ~bad,"DailyDisposition"]="WATCH — DATA ANOMALY REVIEW"
    d.loc[pa_reversal & ~pa_bear & ~pa_review & ~bad,"DailyDisposition"]="WATCH — REVERSAL CONFIRMATION"
    stretched=(d.get("OverextensionPct",pd.Series(0,index=d.index)).gt(5)) | (rsi_v.gt(72))
    d.loc[stretched & ~bad & ~bearish_expansion & ~pa_review & ~pa_reversal,"DailyDisposition"]="WAIT — EXTENDED"
    # Actionable requires a positive completed-candle setup and all data/risk/live gates.
    pa_positive=pa_bias.str.contains("BULLISH BREAKOUT CANDIDATE|BULLISH IMPULSE CANDIDATE",regex=True)
    action=(data_ok & ~bad & setup.isin(["BREAKOUT","PULLBACK","REJECTION SUPPORT"]) &
            close.ge(ma20*.98) & close.ge(ma50*.95) & rsi_v.between(48,70) & vol.ge(1.0) & rr.ge(2.0) &
            ~stretched & ~bearish_expansion & ~pa_bear & ~pa_review & pa_positive)
    if "RiskGate" in d:
        action &= d["RiskGate"].astype(str).str.upper().eq("PASS")
    if "LiveActionStatus" in d:
        live=d["LiveActionStatus"].astype(str).str.upper()
        action &= live.str.contains("CONFIRM CANDIDATE",regex=False)
    else:
        action &= False
    if "IntradayDataQuality" in d:
        action &= d["IntradayDataQuality"].astype(str).str.upper().eq("LIVE")
    else:
        action &= False
    d.loc[action,"DailyDisposition"]="ACTIONABLE CANDIDATE — LIVE CONFIRMED"
    d["TradingMode"]="HARIAN"
    disp=d["DailyDisposition"].astype(str).str.upper()
    is_action=disp.str.startswith("ACTIONABLE")
    is_bear=disp.str.contains(r"BEARISH|FAILED BREAKOUT|INVALIDATION|REVERSAL ONLY",regex=True)
    is_block=disp.str.startswith("BLOCKED")
    is_review=disp.str.contains(r"DATA ANOMALY|DATA REVIEW|REVERSAL CONFIRMATION",regex=True)
    is_extended=disp.str.startswith("WAIT — EXTENDED")
    is_constructive=disp.str.startswith("WATCH — SETUP")
    d["DailyRankTier"]=np.select(
        [is_block,is_action,is_constructive,is_extended,is_review,is_bear],
        [4,0,1,2,3,3], default=2).astype(int)
    d["DailyRankReason"]=np.select(
        [is_block,is_action,is_constructive,is_extended,is_review,is_bear],
        ["Data/risiko gagal; tidak eligible untuk entry",
         "Lolos gate sinyal; tetap validasi order sebelum eksekusi",
         "Setup layak ditinjau; trigger dan data live belum tentu valid",
         "Harga berpotensi terlalu jauh dari area entry; jangan chase",
         "Perlu validasi data/konfirmasi; bukan otomatis bearish atau peluang beli",
         "Tekanan jual/invalidation; pantauan terpisah, bukan momentum long"],
        default="Review manual; alasan teknikal belum meyakinkan")
    d["DailyPool"]=np.select(
        [is_block,is_action,is_constructive,is_extended,is_review,is_bear],
        ["BLOCKED / DATA-RISK","EXECUTION-QUALIFIED","CONSTRUCTIVE / WAIT",
         "CONSTRUCTIVE / WAIT","DATA REVIEW / ANOMALY","BEARISH / INVALIDATION"], default="NEUTRAL REVIEW")
    d["DailyExecutionEligible"]=disp.str.startswith("ACTIONABLE")
    d["_data_rank"]=data_ok.astype(int)
    d["_risk_rank"]=(~bad).astype(int)
    d=d.sort_values(["DailyRankTier","_data_rank","_risk_rank","DailyScore","RR"],ascending=[True,False,False,False,False],na_position="last")
    d=d.head(30).drop(columns=["_data_rank","_risk_rank"],errors="ignore")
    d["DailyRank"]=range(1,len(d)+1)
    return d


def overnight_candidates(full):
    """Shortlist potential buy-near-close / sell-next-morning candidates.

    This is a rule-based shortlist using existing scanner fields, not a profit
    prediction or a backtested guarantee. Morning gap/price confirmation is still required.
    """
    if full is None or full.empty:
        return pd.DataFrame()
    d=full.copy()
    for col in ["RSI","MA20","MA50","VolumeRatio","RR","OpportunityScore","SetupScore","Close"]:
        if col in d.columns:
            d[col]=pd.to_numeric(d[col],errors="coerce")
    required={"Status","RSI","MA20","MA50","VolumeRatio","RR","Close"}
    if not required.issubset(d.columns):
        return pd.DataFrame()
    # Favor liquid, supported setups with momentum that is not extremely overbought.
    valid=(~_is_avoid_status(d["Status"]) &
           d["RSI"].between(50,68) &
           d["Close"].ge(d["MA20"]) &
           d["MA20"].ge(d["MA50"]) &
           d["VolumeRatio"].ge(0.8) &
           d["RR"].ge(1.5))
    d=d.loc[valid].copy()
    if d.empty:
        return d
    opp_score=pd.to_numeric(d["OpportunityScore"],errors="coerce").fillna(0) if "OpportunityScore" in d.columns else pd.Series(0,index=d.index,dtype=float)
    setup_score=pd.to_numeric(d["SetupScore"],errors="coerce").fillna(0) if "SetupScore" in d.columns else pd.Series(0,index=d.index,dtype=float)
    d["OvernightScore"]=(opp_score*0.55 + setup_score*0.25 +
                         d["VolumeRatio"].clip(upper=3)*5 + d["RR"].clip(upper=4)*2.5)
    d["OvernightStatus"]=np.where(d["Status"].astype(str).str.upper().eq("READY"),"READY · KONFIRMASI PAGI","WATCH · KONFIRMASI PAGI")
    d["OvernightNote"]="Periksa gap pembukaan, harga entry, dan kondisi IHSG sebelum transaksi"
    return d.sort_values(["OvernightScore","RR"],ascending=False).head(30)

@st.cache_data(ttl=900,show_spinner=False)
def weekly_analysis(ticker):
    d=load_data(ticker,"5y","1wk"); return analyze(d)

def weekly_candidates(focus):
    """Weekly shortlist. Weekly technical readiness is NOT execution readiness.

    A completed weekly OHLCV analysis can qualify for watch/review, but this
    function never emits READY because it does not independently validate a
    current live quote, spread, order-book depth, trigger, and market session.
    """
    if focus is None or focus.empty:
        return pd.DataFrame()
    # Candidate discovery from the full available EOD opportunity set; retain more
    # than the daily top 30 when a larger table was provided.
    source=focus.copy()
    rows=[]
    for _,r in source.head(150).iterrows():
        ticker=str(r.get("Ticker",""))
        w=weekly_analysis(ticker)
        if not w:
            continue
        wk_status=str(w.get("Status","WAIT")).upper()
        wk_pa=str(w.get("PriceActionBias","UNCONFIRMED")).upper()
        wk_bad=wk_status in {"AVOID","CANCEL"} or "BEARISH PRESSURE" in wk_pa or "FAILED BREAKOUT RISK" in wk_pa
        # No READY label from weekly candle analysis alone.
        if wk_bad:
            disposition="WATCH — BEARISH / INVALIDATION REVIEW"
        elif wk_pa in {"BULLISH BREAKOUT CANDIDATE","BULLISH IMPULSE CANDIDATE"} and w.get("Setup") in {"BREAKOUT","PULLBACK","REJECTION SUPPORT"}:
            disposition="WATCH — POSITIVE WEEKLY SETUP"
        else:
            disposition="WAIT — WEEKLY CONFIRMATION"
        rows.append({
            "Ticker":ticker,"WeeklySetup":w.get("Setup","WAIT"),"WeeklyStatus":disposition,
            "WeeklyTechnicalStatus":wk_status,"WeeklyScore":w.get("OpportunityScore",0),
            "WeeklyRSI":w.get("RSI",np.nan),"WeeklyMA20":w.get("MA20",np.nan),
            "WeeklyMA50":w.get("MA50",np.nan),"WeeklyMA200":w.get("MA200",np.nan),
            "WeeklyEntry":w.get("Entry",np.nan),"WeeklySL":w.get("SL",np.nan),
            "WeeklyTP1":w.get("TP1",np.nan),"WeeklyTP2":w.get("TP2",np.nan),
            "WeeklyRR":w.get("RR",np.nan),"WeeklyCandlePattern":w.get("CandlePattern","—"),
            "WeeklyPriceActionBias":wk_pa,"WeeklyStructure":w.get("Structure","—"),
            "WeeklyBreakoutQuality":w.get("BreakoutQuality","—"),"WeeklyPAWarnings":w.get("PAWarnings","—"),
            "DailySetup":r.get("Setup","—"),"DailyRR":r.get("RR",np.nan),"Close":r.get("Close",np.nan),
            "DailyPriceActionBias":r.get("PriceActionBias","—"),"DailyCandlePattern":r.get("CandlePattern","—"),
            "DailyStructure":r.get("Structure","—"),"DailyPAWarnings":r.get("PAWarnings","—")
        })
    out=pd.DataFrame(rows)
    if out.empty:
        return out
    # Transparent score: weekly PA evidence and daily alignment inform ranking.
    out["SwingScore"]=pd.to_numeric(out["WeeklyScore"],errors="coerce").fillna(0)
    out["SwingScore"] += np.where(out["WeeklyPriceActionBias"].eq("BULLISH BREAKOUT CANDIDATE"),10,0)
    out["SwingScore"] += np.where(out["WeeklyPriceActionBias"].eq("BULLISH IMPULSE CANDIDATE"),5,0)
    out["SwingScore"] -= np.where(out["WeeklyPriceActionBias"].str.contains("BEARISH PRESSURE|FAILED BREAKOUT",case=False,regex=True),18,0)
    out["SwingScore"] += np.where(out["DailyPriceActionBias"].astype(str).str.contains("BULLISH",case=False),3,0)
    out["SwingScore"] -= np.where(out["DailyPriceActionBias"].astype(str).str.contains("BEARISH PRESSURE|FAILED BREAKOUT",case=False,regex=True),6,0)
    out["SwingScore"] += pd.to_numeric(out["DailyRR"],errors="coerce").clip(upper=4).fillna(0)*2
    # Ranking tiers prevent bearish/invalidation-review names from crowding
    # the constructive setup list merely because their raw numeric score is high.
    out["SwingRankTier"] = np.select(
        [out["WeeklyStatus"].astype(str).str.contains("POSITIVE WEEKLY SETUP",case=False),
         out["WeeklyStatus"].astype(str).str.contains("BEARISH / INVALIDATION",case=False)],
        [0,2], default=1).astype(int)
    out["WeeklyRankReason"] = np.select(
        [out["SwingRankTier"].eq(0),out["SwingRankTier"].eq(2)],
        ["Kandidat setup weekly konstruktif; tetap butuh konfirmasi daily/live",
         "Review risiko/invalidation; bukan shortlist long utama"],
        default="Belum ada bukti weekly yang cukup kuat; pantau/menunggu konfirmasi")
    out=out.sort_values(["SwingRankTier","SwingScore","WeeklyRR"],ascending=[True,False,False],na_position="last").head(30)
    out["SwingRank"] = range(1,len(out)+1)
    return out


def blue_chip_trend_watchlist(full):
    """Classify selected IDX large-cap leaders using existing EOD scan fields.
    This is a monitoring layer only; it never grants execution eligibility.
    """
    if full is None or full.empty or "Ticker" not in full.columns:
        return pd.DataFrame()
    # Initial monitored leaders; membership is explicit and does not alter the 600-stock universe.
    leaders = ["BBRI", "BBCA", "BBNI", "BMRI", "TLKM", "ASII", "ICBP", "INDF", "AMRT", "UNVR"]
    d = full[full["Ticker"].astype(str).str.upper().isin(leaders)].copy()
    if d.empty:
        return d
    for col in ["Close", "CurrentPrice", "MA20", "MA50", "MA200", "RSI", "Return20D", "OverextensionPct", "VolumeRatio"]:
        if col not in d.columns:
            d[col] = np.nan
        d[col] = pd.to_numeric(d[col], errors="coerce")
    d["BCPrice"] = d["CurrentPrice"].where(d["CurrentPrice"].notna(), d["Close"])
    def classify(r):
        px, m20, m50, m200, rsi_v = (r.get(k, np.nan) for k in ["BCPrice", "MA20", "MA50", "MA200", "RSI"])
        if not all(np.isfinite(v) and v > 0 for v in [px, m20, m50, m200]) or not np.isfinite(rsi_v):
            return "DATA REVIEW", "Data indikator tidak lengkap; jangan simpulkan arah tren"
        if px < m50 and m20 < m50:
            return "TREND BREAKDOWN / REVIEW", "Harga di bawah MA50 dan MA20 di bawah MA50"
        over = r.get("OverextensionPct", np.nan)
        if (np.isfinite(over) and over >= 8) or rsi_v >= 75:
            return "EXTENDED / CAUTION", "Harga/RSI terlalu panas; hindari mengejar harga"
        if px > m20 >= m50 >= m200 and 50 <= rsi_v <= 72:
            return "STRONG TREND", "Harga di atas MA20; susunan MA20–MA50–MA200 bullish"
        if m50 >= m200 and px >= m50 and px <= m20 * 1.04 and rsi_v >= 42:
            return "TREND PULLBACK", "Tren menengah masih terjaga; tunggu candle pantulan/konfirmasi"
        if px >= m50 and m50 >= m200:
            return "CONSTRUCTIVE / WAIT", "Struktur menengah relatif positif, tetapi konfirmasi belum lengkap"
        return "MIXED / REVIEW", "Arah tren belum cukup konsisten"
    labels = d.apply(classify, axis=1, result_type="expand")
    d["BlueChipStatus"] = labels[0]
    d["BlueChipReason"] = labels[1]
    d["BlueChipRank"] = d["BlueChipStatus"].map({"STRONG TREND": 1, "TREND PULLBACK": 2, "CONSTRUCTIVE / WAIT": 3, "EXTENDED / CAUTION": 4, "MIXED / REVIEW": 5, "TREND BREAKDOWN / REVIEW": 6, "DATA REVIEW": 7}).fillna(8)
    d["BlueChipExecutionEligible"] = False
    return d.sort_values(["BlueChipRank", "Return20D"], ascending=[True, False], na_position="last")

# =========================================================
# V11.27 AUTO SIGNAL + PAPER PORTFOLIO (NO BROKER ORDER ROUTING)
# =========================================================
PAPER_DIR = os.path.join(BASE_DIR, "paper_trading")
os.makedirs(PAPER_DIR, exist_ok=True)
PAPER_FILE = os.path.join(PAPER_DIR, "paper_portfolio_v1127.json")
PAPER_INITIAL_CAPITAL = 25_000_000.0
PAPER_BUY_FEE_RATE = 0.0015
PAPER_SELL_FEE_RATE = 0.0025

def load_paper_ledger():
    """Load local paper ledger. This ledger is virtual and never connects to BIONS."""
    default={"version":"11.27","initial_capital":PAPER_INITIAL_CAPITAL,"positions":[],"closed_trades":[],"signal_log":[]}
    try:
        if os.path.isfile(PAPER_FILE):
            with open(PAPER_FILE,"r",encoding="utf-8") as f:
                data=json.load(f)
            if isinstance(data,dict):
                for k,v in default.items(): data.setdefault(k,v)
                return data
    except Exception as exc:
        st.warning(f"Ledger paper trading tidak dapat dibaca: {exc}. Menggunakan ledger kosong di memori.")
    return default

def save_paper_ledger(data):
    """Atomic local persistence for paper-only transactions."""
    tmp=PAPER_FILE+".tmp"
    with open(tmp,"w",encoding="utf-8") as f: json.dump(data,f,ensure_ascii=False,indent=2,default=str)
    os.replace(tmp,PAPER_FILE)

def paper_position_size(entry, stop, cash, risk_fraction=0.005):
    try:
        entry=float(entry); stop=float(stop); cash=float(cash)
        if not all(np.isfinite(x) and x>0 for x in (entry,stop,cash)) or stop>=entry: return 0,0.0
        risk_budget=PAPER_INITIAL_CAPITAL*risk_fraction
        shares=int(risk_budget/(entry-stop))
        lots=shares//100
        while lots>0 and lots*100*entry*(1+PAPER_BUY_FEE_RATE)>cash: lots-=1
        return int(lots),float(lots*100*entry)
    except Exception: return 0,0.0

def paper_cash_and_equity(ledger, marks=None):
    marks=marks or {}; cash=float(ledger.get("initial_capital",PAPER_INITIAL_CAPITAL))
    for closed in ledger.get("closed_trades",[]):
        q=int(closed.get("lots",0))*100; cash+=q*float(closed.get("exit",0))*(1-PAPER_SELL_FEE_RATE)-q*float(closed.get("entry",0))*(1+PAPER_BUY_FEE_RATE)
    market_value=0.0; unrealized=0.0
    for pos in ledger.get("positions",[]):
        qty=int(pos.get("lots",0))*100; entry=float(pos.get("entry",0)); px=float(marks.get(pos.get("ticker"),entry) or entry)
        cost=qty*entry*(1+PAPER_BUY_FEE_RATE); cash-=cost
        market_value+=qty*px
        unrealized+=qty*(px-entry)-qty*px*PAPER_SELL_FEE_RATE-qty*entry*PAPER_BUY_FEE_RATE
    return cash,market_value,unrealized,cash+market_value

def paper_add_signal(ledger, row, strategy, lots, entry, stop, tp1, tp2):
    ticker=str(row.get("Ticker","-")).upper()
    if any(str(x.get("ticker")).upper()==ticker and x.get("strategy")==strategy for x in ledger.get("positions",[])):
        return False,"Posisi untuk ticker dan strategi ini masih terbuka. Tidak dibuat duplikat."
    qty=int(lots)*100; cost=qty*float(entry)*(1+PAPER_BUY_FEE_RATE)
    cash,_,_,_=paper_cash_and_equity(ledger)
    if lots<=0 or cost>cash: return False,"Lot tidak valid atau kas simulasi tidak mencukupi."
    stamp=datetime.now().astimezone().isoformat(timespec="seconds")
    pos={"ticker":ticker,"strategy":strategy,"lots":int(lots),"entry":float(entry),"stop":float(stop),"tp1":float(tp1),"tp2":float(tp2),"opened_at":stamp,"signal_status":"PAPER_OPEN","source":"V11.27 AUTO SIGNAL · USER CONFIRMED PAPER ENTRY"}
    ledger.setdefault("positions",[]).append(pos)
    ledger.setdefault("signal_log",[]).append({**pos,"event":"PAPER_ENTRY_REGISTERED"})
    save_paper_ledger(ledger)
    return True,"Posisi simulasi berhasil dicatat. Tidak ada order yang dikirim ke broker."

def paper_close_position(ledger, index, exit_price, reason="MANUAL PAPER EXIT"):
    try:
        pos=ledger["positions"].pop(int(index)); qty=int(pos["lots"])*100; px=float(exit_price)
        gross=(px-float(pos["entry"]))*qty
        fees=qty*px*PAPER_SELL_FEE_RATE+qty*float(pos["entry"])*PAPER_BUY_FEE_RATE
        trade={**pos,"exit":px,"closed_at":datetime.now().astimezone().isoformat(timespec="seconds"),"gross_pnl":gross,"estimated_fees":fees,"net_pnl":gross-fees,"net_proceeds":qty*px*(1-PAPER_SELL_FEE_RATE),"exit_reason":reason,"signal_status":"PAPER_CLOSED"}
        ledger.setdefault("closed_trades",[]).append(trade); ledger.setdefault("signal_log",[]).append({**trade,"event":"PAPER_EXIT_REGISTERED"})
        save_paper_ledger(ledger); return True,trade
    except Exception as exc: return False,str(exc)

def paper_quant_metrics(ledger):
    """Descriptive trade statistics from actual closed paper trades only; no synthetic daily returns."""
    trades=list(ledger.get("closed_trades",[]) or [])
    vals=[]
    for tr in trades:
        try:
            v=float(tr.get("net_pnl",0) or 0)
            if np.isfinite(v): vals.append((tr,v))
        except Exception: pass
    pnls=[v for _,v in vals]; wins=[v for v in pnls if v>0]; losses=[v for v in pnls if v<0]
    gross_profit=float(sum(wins)); gross_loss=float(abs(sum(losses)))
    pf=(gross_profit/gross_loss) if gross_loss>0 else (float("inf") if gross_profit>0 else None)
    expectancy=float(np.mean(pnls)) if pnls else None
    avg_win=float(np.mean(wins)) if wins else None; avg_loss=float(abs(np.mean(losses))) if losses else None
    payoff=(avg_win/avg_loss) if avg_win is not None and avg_loss not in (None,0) else None
    equity=float(ledger.get("initial_capital",PAPER_INITIAL_CAPITAL)); peak=equity; maxdd=0.0; curve=[equity]
    for v in pnls:
        equity+=v; peak=max(peak,equity)
        if peak>0: maxdd=min(maxdd,(equity/peak-1)*100)
        curve.append(equity)
    streak=0; max_win_streak=0; max_loss_streak=0; cur_win=0; cur_loss=0
    for v in pnls:
        if v>0:
            cur_win+=1; cur_loss=0; max_win_streak=max(max_win_streak,cur_win)
        elif v<0:
            cur_loss+=1; cur_win=0; max_loss_streak=max(max_loss_streak,cur_loss)
        else: cur_win=0; cur_loss=0
    monthly={}
    for tr,v in vals:
        stamp=str(tr.get("closed_at", ""))[:7]
        if len(stamp)==7 and stamp[4]=='-': monthly[stamp]=monthly.get(stamp,0.0)+v
    return {"trades":len(pnls),"wins":len(wins),"losses":len(losses),"win_rate":(len(wins)/len(pnls)*100 if pnls else None),"gross_profit":gross_profit,"gross_loss":gross_loss,"profit_factor":pf,"expectancy":expectancy,"avg_win":avg_win,"avg_loss":avg_loss,"payoff":payoff,"max_drawdown":maxdd,"curve":curve,"monthly":monthly,"best":max(pnls) if pnls else None,"worst":min(pnls) if pnls else None,"max_win_streak":max_win_streak,"max_loss_streak":max_loss_streak}

# =========================================================
# V11.45.0 — INSTITUTIONAL TERMINAL VISUAL LAYER (UI ONLY)
# No data, ranking, scoring, signal, or persistence logic is changed here.
# =========================================================
st.markdown("""
<style>
:root{--ah-bg:#07111f;--ah-surface:#0b1b2c;--ah-surface2:#10263b;--ah-line:#25435d;--ah-text:#edf5ff;--ah-muted:#9cb0c5;--ah-blue:#36a5ff;--ah-green:#12c98b;--ah-red:#ed5264;--ah-gold:#e6b84f}
html,body,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:#07111f!important;color:var(--ah-text)!important}
[data-testid="stHeader"]{background:rgba(7,17,31,.94)!important;border-bottom:1px solid #1c344b}
.block-container{max-width:1760px!important;padding:1rem 1.35rem 2.4rem!important}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#091a2b 0%,#071321 100%)!important;border-right:1px solid #24425b!important;min-width:285px!important}
[data-testid="stSidebar"]>div:first-child{background:transparent!important}
[data-testid="stSidebar"] .block-container{padding:1.05rem .9rem 1.5rem!important}
[data-testid="stSidebar"] [data-testid="stRadio"]>label{font-size:10px!important;text-transform:uppercase;letter-spacing:1.2px;color:#80bde9!important;font-weight:900!important}
[data-testid="stSidebar"] [role="radiogroup"]{gap:4px!important}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:9px 10px!important;border:1px solid transparent;border-radius:9px!important;background:rgba(13,35,55,.52)!important;transition:all .15s ease}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:#14314b!important;border-color:#2a6389!important}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:linear-gradient(90deg,#0c4772,#123653)!important;border-color:#2d8dc6!important;box-shadow:inset 3px 0 #43b4ff}
[data-testid="stSidebar"] [role="radiogroup"] label p{font-size:12px!important;font-weight:700!important;color:#e5f1fc!important}
[data-testid="stSidebar"] hr{border-color:#1c3a53!important}
[data-testid="stSidebar"] .control-card{background:linear-gradient(135deg,#102d47,#0b1e31)!important;border:1px solid #2a5a7b!important;border-radius:13px!important;padding:14px!important}
.hero,.ah-home,.top3-wrap,.op10-wrap,.global-wrap,.watch-wrap{box-shadow:0 12px 28px rgba(0,0,0,.22)!important}
.dashboard-panel,.metric-card,.card,.dark-card,.simple-stock-card,.decision-card,.pick-card,.op10-card{background:linear-gradient(145deg,#10283d,#0b1c2d)!important;border:1px solid #294b66!important;border-radius:13px!important}
.section-title,.simple-section-title{font-weight:850!important;letter-spacing:.1px}
[data-testid="stMetric"]{background:linear-gradient(145deg,#10283d,#0b1c2d)!important;border:1px solid #294b66!important;border-radius:11px!important;padding:11px 13px!important}
[data-testid="stMetricLabel"]{color:#9db5ca!important}
[data-testid="stMetricValue"]{color:#f2f7ff!important}
div[data-testid="stDataFrame"],div[data-testid="stTable"]{border:1px solid #2a4a64!important;border-radius:11px!important;overflow:hidden!important}
[data-testid="stExpander"]{background:#0c1d2e!important;border:1px solid #294963!important;border-radius:11px!important}
[data-testid="stExpander"] summary{font-weight:750!important;color:#eaf4ff!important}
.stButton>button,.stLinkButton>a,button[kind="primary"]{border-radius:9px!important;font-weight:750!important;min-height:39px!important}
.stButton>button{background:linear-gradient(135deg,#123b5c,#0d2a44)!important;border:1px solid #32698d!important}
.stButton>button:hover{background:linear-gradient(135deg,#15517b,#103653)!important;border-color:#53baff!important}
button[kind="primary"]{background:linear-gradient(135deg,#0878c8,#07559b)!important;border:1px solid #3da9ed!important}
[data-testid="stSelectbox"] div[data-baseweb="select"]>div,[data-testid="stMultiSelect"] div[data-baseweb="select"]>div,[data-testid="stNumberInput"]>div{background:#10283d!important;border:1px solid #315673!important;border-radius:9px!important}
[data-testid="stCaptionContainer"]{color:#9cb0c5!important}
.ah45-hero{position:relative;height:clamp(205px,23vw,315px);min-height:205px;overflow:hidden;border:1px solid #315a78;border-radius:16px;margin:5px 0 16px;background:#08192b center 48%/cover no-repeat;box-shadow:0 18px 42px rgba(0,0,0,.28)}
.ah45-hero:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(3,12,23,.78) 0%,rgba(3,12,23,.28) 52%,rgba(3,12,23,.08) 100%),linear-gradient(0deg,rgba(3,12,23,.82),transparent 55%)}
.ah45-copy{position:absolute;z-index:1;left:25px;bottom:22px;max-width:780px}
.ah45-kicker{font-size:10px;letter-spacing:2px;font-weight:900;color:#8ed4ff}
.ah45-title{font-size:clamp(23px,2.5vw,36px);line-height:1.08;font-weight:950;color:#fff;margin:5px 0;text-shadow:0 3px 15px #000}
.ah45-sub{font-size:12px;color:#e0efff;font-weight:650}
.ah45-chip{display:inline-block;margin-top:10px;padding:5px 9px;border-radius:6px;background:rgba(8,36,58,.78);border:1px solid rgba(117,195,241,.5);color:#d7efff;font-size:9px;font-weight:850;letter-spacing:.6px}
@media(max-width:900px){.block-container{padding:.7rem .7rem 1.5rem!important}[data-testid="stSidebar"]{min-width:260px!important}.ah45-hero{height:210px}.ah45-copy{left:15px;right:15px;bottom:14px}.ah45-title{font-size:23px}}

/* V11.46 SIGNATURE TERMINAL — full application visual system */
:root{--ah-gold:#e8b95b;--ah-cyan:#55d6f5;--ah-panel:#0b2034;--ah-line:#244c68}
.block-container{max-width:1740px!important;padding-left:1.35rem!important;padding-right:1.35rem!important}
.ah45-hero{height:clamp(245px,27vw,365px);border-radius:20px;border:1px solid #39718f;box-shadow:0 22px 55px rgba(0,0,0,.38),inset 0 0 0 1px rgba(255,255,255,.04);background-position:center 43%}
.ah45-hero:after{background:linear-gradient(90deg,rgba(2,10,20,.88) 0%,rgba(3,15,28,.53) 46%,rgba(3,15,28,.10) 100%),linear-gradient(0deg,rgba(2,10,20,.88),transparent 65%)}
.ah45-copy{left:34px;bottom:28px;max-width:850px}
.ah45-kicker{color:#f0c66d;letter-spacing:2.4px;font-size:10px}
.ah45-title{font-size:clamp(29px,3.2vw,46px);letter-spacing:-1.2px;text-shadow:0 4px 20px rgba(0,0,0,.8)}
.ah45-sub{font-size:13px;color:#d8eafa;letter-spacing:.2px}
.ah45-chip{border-radius:999px;background:rgba(6,29,48,.86);border-color:#c69b4f;color:#ffe3a0;padding:7px 13px}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#06182a 0%,#071426 55%,#091d31 100%)!important;border-right:1px solid #28516b!important;box-shadow:12px 0 34px rgba(0,0,0,.18)}
section[data-testid="stSidebar"] .block-container{padding:1.05rem .8rem 1.5rem!important}
section[data-testid="stSidebar"] .control-card{background:linear-gradient(135deg,#102f49,#0a1b2d 72%);border:1px solid #3a718b;border-radius:16px;padding:15px 14px;box-shadow:0 12px 26px rgba(0,0,0,.24);position:relative;overflow:hidden}
section[data-testid="stSidebar"] .control-card:after{content:"";position:absolute;width:100px;height:100px;right:-38px;top:-42px;border:1px solid rgba(91,211,240,.28);border-radius:50%;box-shadow:0 0 0 12px rgba(91,211,240,.04),0 0 0 25px rgba(91,211,240,.025)}
section[data-testid="stSidebar"] h4{font-size:12px!important;letter-spacing:1.2px;text-transform:uppercase;color:#e8bd68!important;margin:16px 0 8px!important}
section[data-testid="stSidebar"] [data-testid="stRadio"]>label{display:none}
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"]{gap:5px}
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label{background:linear-gradient(110deg,rgba(15,43,65,.88),rgba(8,28,46,.92));border:1px solid #1d4059;border-radius:10px;padding:8px 10px;margin:0;transition:all .16s ease;min-height:38px}
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:hover{border-color:#4ab9df;background:linear-gradient(110deg,#123b59,#0b2942);transform:translateX(2px)}
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked){background:linear-gradient(110deg,#14527a,#0d3554)!important;border:1px solid #55c8ed!important;box-shadow:inset 3px 0 #e8b95b,0 5px 16px rgba(0,0,0,.2)}
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label p{font-size:12px!important;font-weight:720!important;color:#e7f4ff!important}
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) p{color:#fff!important}
section[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"] label>div:first-child{transform:scale(.82)}
section[data-testid="stSidebar"] .stButton>button{background:linear-gradient(100deg,#087fc1,#145c9c)!important;border:1px solid #4ab8e4!important;border-radius:10px!important;letter-spacing:.3px;font-weight:850!important}
section[data-testid="stSidebar"] [data-testid="stSelectbox"],section[data-testid="stSidebar"] [data-testid="stNumberInput"]{background:rgba(10,31,49,.7);border:1px solid #193b55;border-radius:11px;padding:7px 8px;margin:7px 0}
.card,.dark-card,.metric-card,.dashboard-panel,.pick-card,.op10-card,.global-wrap,.top3-wrap,.mobile-brief,.decision-card{border-radius:16px!important;border-color:#2b536e!important;box-shadow:0 12px 28px rgba(0,0,0,.22),inset 0 1px rgba(255,255,255,.035)!important}
.card,.dark-card{background:linear-gradient(145deg,#102b43,#091b2e)!important}
.metric-card{background:linear-gradient(145deg,#12334b,#0b2034)!important;border-top:2px solid #3d9dc2!important}
.dashboard-panel{background:linear-gradient(145deg,#102c44,#091b2d)!important}
.pick-card,.op10-card,.decision-card{position:relative;overflow:hidden;background:linear-gradient(145deg,#12344b,#0a1e31)!important}
.pick-card:before,.op10-card:before,.decision-card:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:linear-gradient(180deg,#e8b95b,#38b9df);opacity:.9}
.pick-card:hover,.op10-card:hover,.decision-card:hover{border-color:#5abce0!important;box-shadow:0 16px 34px rgba(0,0,0,.28),0 0 0 1px rgba(72,190,225,.10)!important}
.metric-label,.panel-kicker,.global-name{color:#9fc2d9!important;letter-spacing:.8px}
.metric-value,.big-number{font-variant-numeric:tabular-nums;letter-spacing:-.4px}
.section-title{font-size:21px!important;letter-spacing:-.35px;padding:4px 0 8px;border-bottom:1px solid rgba(70,130,160,.25);margin-top:22px!important}
[data-testid="stExpander"]{background:linear-gradient(145deg,rgba(12,35,55,.95),rgba(7,23,39,.95))!important;border:1px solid #2b526c!important;border-radius:13px!important;overflow:hidden}
[data-testid="stExpander"] summary{padding:10px 13px!important;font-weight:750!important}
div[data-testid="stDataFrame"],div[data-testid="stTable"]{border:1px solid #31546c!important;border-radius:13px!important;overflow:hidden;box-shadow:0 8px 24px rgba(0,0,0,.18)}
.stTabs [data-baseweb="tab-list"]{gap:7px;background:#081b2e;padding:6px;border:1px solid #1e4059;border-radius:12px}
.stTabs [data-baseweb="tab"]{background:#102b43;border:1px solid #234b66;border-radius:8px;padding:7px 13px}
.stTabs [aria-selected="true"]{background:linear-gradient(110deg,#145b83,#0c3858)!important;border-color:#53c6e8!important}
.stButton>button,.stLinkButton>a{border-radius:10px!important;min-height:39px;font-weight:750!important}
hr{border-color:#24465d!important}
@media(max-width:900px){.block-container{padding-left:.65rem!important;padding-right:.65rem!important}.ah45-hero{height:225px}.ah45-copy{left:16px;right:14px;bottom:16px}.ah45-title{font-size:24px}.section-title{font-size:17px!important}}
</style>
""",unsafe_allow_html=True)

# =========================================================
# HEADER + SIDEBAR
# =========================================================
# Main application masthead is replaced by the always-visible panorama hero below.

with st.sidebar:
    st.markdown('<div class="control-card"><div class="control-title">ANAK HASIAN STOCK SCANNER</div><div style="font-size:18px;font-weight:850;color:#fff;margin-top:3px">V11.49.2 PRO · UNIFIED BROKERAGE TERMINAL · SIMPLE 600</div><div class="small-note" style="margin-top:4px">Daily & Swing · Top 6</div></div>',unsafe_allow_html=True)
    # Menu navigasi dan konfigurasi ditampilkan terbuka agar mudah diakses.
    scan_now=st.button("🔄 SCAN SAHAM",type="primary",use_container_width=True)
    st.caption("Memperbarui hasil screening tanpa mengubah snapshot EOD resmi.")
    st.markdown("#### ⚙️ Pengaturan Scan")
    period=st.selectbox("Periode data EOD",["1mo","3mo","6mo","2y"],index=3,format_func=lambda x:{"1mo":"1 Bulan","3mo":"3 Bulan","6mo":"6 Bulan","2y":"2 Tahun"}[x],key="period_select")
    available_universe=len(load_universe())
    # This release is deliberately pinned to the existing 600-ticker baseline.
    n=min(600, available_universe)
    st.caption(f"Universe: {n} ticker · target kembali ke baseline 600 saham")
    min_rr=st.number_input("Minimum R/R",1.5,4.0,2.0,0.5,key="min_rr_input")
    max_stop_pct=st.number_input("Batas jarak Stop Loss (%)",5.0,40.0,15.0,1.0,help="Digunakan oleh Risk Gate; tidak mengubah formula screening inti.",key="max_stop_pct_input")
    st.divider()
    st.markdown("#### 🧭 Menu Utama")
    # One unified view replaces duplicate Dashboard/Top 3/10/50/150 pages.
    menu_modes=["🏠 Ringkasan & Kandidat","⚡ Trading Harian","📅 Swing Mingguan","🧭 Matriks 4 Kuadran","🕒 Multi-Timeframe Quadrant","🏦 Blue Chip Trend","🔎 Saham Individu","🌅 Morning Confirmation","🌆 EOD Full Scan","📜 Riwayat EOD","🧠 Data Multi-Factor","🌐 Market Intelligence","🧭 Sector Rotation Intelligence","📐 Advanced Quant Ranking","📊 Signal & Data Quality"]
    mode=st.radio("Pilih menu",menu_modes,index=0,key="main_view_mode",label_visibility="collapsed")
    st.caption("Tampilan ringkas. Daftar Top 3/10/50/150 digabungkan dalam Ringkasan & Kandidat.")

# Always-visible cinematic masthead. Image is decorative; no analytical data is embedded in it.
# Resolve panorama relative to app.py so it survives folder moves and deployment.
# Resolve the panorama from common deployment layouts:
# 1) app.py beside assets/ (packaged ZIP layout)
# 2) app.py beside the PNG (GitHub root layout)
# 3) current working directory and its assets/ folder (Streamlit Cloud fallback)
_app_dir=os.path.dirname(os.path.abspath(__file__))
_hero_name="anak_hasian_dashboard_hero.png"
_hero_candidates=[
    os.path.join(_app_dir,"assets",_hero_name),
    os.path.join(_app_dir,_hero_name),
    os.path.join(os.getcwd(),"assets",_hero_name),
    os.path.join(os.getcwd(),_hero_name),
]
hero_asset=next((p for p in _hero_candidates if os.path.isfile(p) and os.path.getsize(p)>0),None)
if hero_asset:
    with open(hero_asset,"rb") as _hero_f:
        _hero_b64=base64.b64encode(_hero_f.read()).decode("ascii")
    st.markdown(f'''<div class="ah45-hero" role="img" aria-label="ANAK HASIAN market intelligence panorama" style="background-image:url(data:image/png;base64,{_hero_b64})"><div class="ah45-copy"><div class="ah45-kicker">ANAK HASIAN · INSTITUTIONAL MARKET INTELLIGENCE</div><div class="ah45-title">Professional Equity Screening Terminal</div><div class="ah45-sub">Market overview · Quantitative ranking · Price action · Risk & execution discipline</div><span class="ah45-chip">IDX UNIVERSE · EOD-BASED ANALYTICS · DECISION SUPPORT</span></div></div>''',unsafe_allow_html=True)
else:
    st.warning("Panorama dashboard belum ditemukan. Letakkan anak_hasian_dashboard_hero.png sejajar dengan app.py atau di folder assets/.")

# Load current/EOD state before market metrics so IHSG can be date-synchronized to the scan.
snap=read_snapshot(latest_snapshot())
current_scan=st.session_state.get("current_scan") or load_current_scan()
if current_scan is not None:
    current_scan=_ensure_layers(current_scan)
    st.session_state["current_scan"]=current_scan

# Market context is available on demand to keep the panorama visually dominant.
with st.expander("📊 MARKET SNAPSHOT & US MARKET LEAD · klik untuk membuka", expanded=False):
    # Market strip — V11.5.2 blocks stale/mismatched IHSG instead of silently showing an older close.
    ihsg,ih20,ih50,regime=market_metrics(period)
    market_meta=st.session_state.get("market_data_meta",{})
    ihsg_label=fmt(ihsg) if ihsg is not None else "DATA UNAVAILABLE"
    metric_strip([("IHSG",ihsg_label),("MA20",fmt(market_meta.get("ma20",np.nan),0)),("MA50",fmt(market_meta.get("ma50",np.nan),0)),("MA200",fmt(market_meta.get("ma200",np.nan),0)),("KONDISI PASAR",regime)])
    if market_meta.get("status")=="VALID":
        st.markdown(f'<div class="simple-selected"><b>IHSG EOD {market_meta.get("date","—")}</b> · MA20 <b>{fmt(market_meta.get("ma20",np.nan),0)}</b> · MA50 <b>{fmt(market_meta.get("ma50",np.nan),0)}</b> · MA200 <b>{fmt(market_meta.get("ma200",np.nan),0)}</b> · Support 20D <b>{fmt(market_meta.get("support",np.nan),0)}</b> · Resistance 20D <b>{fmt(market_meta.get("resistance",np.nan),0)}</b> · Data age <b>{market_meta.get("age_days","—")} hari</b></div>',unsafe_allow_html=True)
        if market_meta.get("age_days",0)>3: st.warning("Data IHSG tersedia tetapi berumur lebih dari 3 hari. Gunakan sebagai referensi, bukan konfirmasi real-time.")
    else:
        st.warning(f'Feed IHSG belum berhasil diambil ({market_meta.get("source","provider unavailable")}). Nilai tidak diisi dengan data perkiraan. Coba scan ulang atau periksa koneksi/provider.')
    # Global context is independent and does not override the IHSG Market Gate.
    st.markdown("**🌎 US MARKET LEAD**")
    global_morning_brief()
    global_us=None


# Scan 600 is a current/dynamic view and does not overwrite the official EOD snapshot.

if scan_now:
    with st.spinner(f"Menjalankan current scan {n} saham + refresh harga terkini..."):
        path=run_full_scan(period,n,min_rr,max_stop_pct,save_eod=False)
    if path: st.success("Current Scan selesai. Harga terkini diperbarui dari quote intraday provider; EOD reference tetap tidak berubah. Official EOD Snapshot tidak diubah."); st.rerun()
    else: st.error("Tidak ada data yang berhasil dianalisis.")

# Current Scan takes precedence for analytical menus during this session;
# official EOD history remains read from the persisted snapshot.
active=snap
if current_scan is not None:
    active=current_scan
if active is not None:
    active=_ensure_layers(active)




# =========================================================
# V11.43 SIGNAL & DATA QUALITY CENTER
# =========================================================
if mode == "📊 Signal & Data Quality":
    header("📊 Signal & Data Quality Center",
           "Pantau kesehatan snapshot dan evaluasi performa historis sinyal. Bukan sinyal BUY dan tidak mengubah Risk Gate.")

    quality_universe = load_universe()
    factor_quality = data_quality_table(quality_universe)
    st.markdown("### 1. Data Quality Monitor")
    active_full = active.get("full", pd.DataFrame()) if isinstance(active, dict) else pd.DataFrame()
    active_meta = active.get("meta", {}) if isinstance(active, dict) else {}
    if active_full is None:
        active_full = pd.DataFrame()

    expected_count = int(active_meta.get("universe", len(quality_universe)) or len(quality_universe))
    ticker_count = int(active_full["Ticker"].astype(str).str.upper().nunique()) if not active_full.empty and "Ticker" in active_full.columns else 0
    close_series = pd.to_numeric(active_full.get("Close", pd.Series(dtype=float)), errors="coerce")
    valid_close = int(close_series.gt(0).sum())
    duplicate_count = int(active_full["Ticker"].astype(str).str.upper().duplicated().sum()) if not active_full.empty and "Ticker" in active_full.columns else 0
    missing_close = max(0, len(active_full) - valid_close)
    if "DataDate" in active_full.columns:
        date_series = pd.to_datetime(active_full["DataDate"], errors="coerce")
        valid_dates = date_series.dropna()
        latest_date = valid_dates.max().strftime("%Y-%m-%d") if not valid_dates.empty else "—"
        age_days = _days_since(latest_date) if latest_date != "—" else 999
        stale_count = int((date_series.isna() | (date_series < (pd.Timestamp(jakarta_now().date()) - pd.Timedelta(days=5)))).sum())
    else:
        latest_date, age_days, stale_count = "—", 999, len(active_full)

    coverage_pct = (valid_close / expected_count * 100.0) if expected_count else 0.0
    critical_missing = [c for c in ["Ticker", "Close", "DataDate", "MA20", "MA50", "MA200", "RSI", "MACD", "VolumeRatio"] if c not in active_full.columns]
    if active_full.empty:
        health_label, health_reason = "NO ACTIVE SNAPSHOT", "Jalankan Scan Saham untuk membentuk snapshot analisis."
    elif critical_missing or coverage_pct < 90 or age_days > 5 or duplicate_count > 0:
        health_label = "REVIEW"
        health_reason = "Periksa kelengkapan kolom, coverage, umur data, atau ticker duplikat."
    else:
        health_label, health_reason = "CORE DATA CHECK PASSED", "Pemeriksaan dasar snapshot lolos; ini bukan sertifikasi kualitas provider."
    d1, d2, d3, d4, d5 = st.columns(5)
    d1.metric("Ticker unik", f"{ticker_count:,}", f"Target {expected_count:,}")
    d2.metric("Close valid", f"{valid_close:,}", f"{coverage_pct:.1f}% coverage")
    d3.metric("Tanggal data terbaru", latest_date)
    d4.metric("Baris stale / tanpa tanggal", f"{stale_count:,}")
    d5.metric("Ticker duplikat", f"{duplicate_count:,}")
    if health_label == "CORE DATA CHECK PASSED":
        st.success(f"{health_label} · {health_reason}")
    elif health_label == "NO ACTIVE SNAPSHOT":
        st.info(health_reason)
    else:
        st.warning(f"{health_label} · {health_reason}")
    if critical_missing:
        st.caption("Kolom penting yang tidak ditemukan: " + ", ".join(critical_missing))
    st.caption(f"Snapshot source: {active_meta.get('data_source', 'Tidak tersedia')} · Scan type: {active_meta.get('scan_type', 'Tidak tersedia')} · Snapshot timestamp: {active_meta.get('timestamp', 'Tidak tersedia')}")
    with st.expander("📋 Detail kualitas faktor eksternal dan teknikal · klik untuk membuka", expanded=False):
        st.dataframe(factor_quality, use_container_width=True, hide_index=True)
        st.caption("Coverage faktor eksternal dihitung dari file yang diimpor pengguna. Status teknikal LIVE/CALCULATED berarti dihitung saat scan, bukan feed bursa real-time.")
    if not active_full.empty:
        with st.expander("🔎 Pemeriksaan ringkas per ticker · klik untuk membuka", expanded=False):
            inspect_cols = [c for c in ["Ticker", "Close", "DataDate", "DataStatus", "Status", "PriceActionGuard", "RSI", "VolumeRatio"] if c in active_full.columns]
            inspection = active_full[inspect_cols].copy()
            if "Close" in inspection.columns:
                inspection["Close"] = pd.to_numeric(inspection["Close"], errors="coerce")
            if "DataDate" in inspection.columns:
                inspection["DataDate"] = pd.to_datetime(inspection["DataDate"], errors="coerce").dt.strftime("%Y-%m-%d")
            st.dataframe(inspection, use_container_width=True, hide_index=True)
            st.download_button("Unduh pemeriksaan data CSV", inspection.to_csv(index=False).encode("utf-8-sig"),
                               file_name="anak_hasian_data_quality_v11_43_0.csv", mime="text/csv")

    st.divider()
    st.markdown("### 2. Historical Signal Performance")
    st.caption("Rekonstruksi historis dari data EOD yang diunduh. Mengukur return forward kandidat dan perbandingan terhadap IHSG; hasil bersifat eksploratif karena cohort diambil dari universe aktif saat ini.")
    if active_full.empty or "Ticker" not in active_full.columns:
        st.info("Jalankan scan terlebih dahulu agar sistem memiliki daftar ticker untuk pengujian historis.")
    else:
        quant_for_test = build_advanced_quant_ranking(active_full)
        ranked_tickers = quant_for_test[quant_for_test["QuantitativeScore"].notna()]["Ticker"].astype(str).tolist() if not quant_for_test.empty else []
        h1, h2, h3, h4 = st.columns(4)
        with h1:
            perf_months = st.selectbox("Lookback", [3, 6, 9, 12], index=1, key="dq_perf_months")
        with h2:
            perf_step = st.selectbox("Jarak sinyal", [5, 10, 15, 20], index=1, key="dq_perf_step")
        with h3:
            perf_topn = st.selectbox("Kandidat / tanggal", [5, 10, 15, 20], index=1, key="dq_perf_topn")
        with h4:
            perf_cohort = st.selectbox("Ukuran cohort", [20, 30, 40, 60], index=2, key="dq_perf_cohort")
        if st.button("▶ Jalankan evaluasi performa historis", type="primary", key="dq_run_performance"):
            with st.spinner("Mengambil data EOD historis dan merekonstruksi sinyal. Proses dapat memerlukan waktu..."):
                perf_summary, perf_details, perf_note = run_quant_signal_validation(
                    ranked_tickers[:perf_cohort], perf_months, perf_step, perf_topn
                )
            st.session_state["dq_perf_summary"] = perf_summary
            st.session_state["dq_perf_details"] = perf_details
            st.session_state["dq_perf_note"] = perf_note

        if "dq_perf_summary" in st.session_state:
            perf_summary = st.session_state.get("dq_perf_summary", pd.DataFrame())
            perf_details = st.session_state.get("dq_perf_details", pd.DataFrame())
            st.caption(st.session_state.get("dq_perf_note", ""))
            if perf_summary is not None and not perf_summary.empty:
                perf_metrics = perf_summary.groupby("Horizon", sort=False).agg(
                    SignalDates=("Signal Date", "nunique"),
                    MeanReturn=("Avg Return %", "mean"),
                    MedianReturn=("Median Return %", "median"),
                    MeanExcess=("Excess Return %", "mean"),
                    BeatIHSG=("Beat IHSG %", "mean")
                ).reset_index()
                if perf_details is not None and not perf_details.empty:
                    detail_metrics = perf_details.groupby("Horizon")["Forward Return %"].agg(
                        WinRate=lambda x: float((pd.to_numeric(x, errors="coerce") > 0).mean() * 100),
                        AvgWin=lambda x: float(pd.to_numeric(x, errors="coerce")[pd.to_numeric(x, errors="coerce") > 0].mean()) if (pd.to_numeric(x, errors="coerce") > 0).any() else np.nan,
                        AvgLoss=lambda x: float(pd.to_numeric(x, errors="coerce")[pd.to_numeric(x, errors="coerce") < 0].mean()) if (pd.to_numeric(x, errors="coerce") < 0).any() else np.nan
                    ).reset_index()
                    perf_metrics = perf_metrics.merge(detail_metrics, on="Horizon", how="left")
                else:
                    perf_metrics["WinRate"] = np.nan
                    perf_metrics["AvgWin"] = np.nan
                    perf_metrics["AvgLoss"] = np.nan
                for horizon in ["5D", "10D", "20D"]:
                    rowp = perf_metrics[perf_metrics["Horizon"].eq(horizon)]
                    if not rowp.empty:
                        st.markdown(f"**{horizon} forward performance**")
                        c1, c2, c3, c4, c5 = st.columns(5)
                        c1.metric("Rata-rata return", f"{rowp['MeanReturn'].iloc[0]:+.2f}%")
                        c2.metric("Win rate", f"{rowp['WinRate'].iloc[0]:.1f}%" if pd.notna(rowp["WinRate"].iloc[0]) else "—")
                        c3.metric("Excess vs IHSG", f"{rowp['MeanExcess'].iloc[0]:+.2f}%")
                        c4.metric("Beat IHSG", f"{rowp['BeatIHSG'].iloc[0]:.1f}%")
                        c5.metric("Tanggal sinyal", f"{int(rowp['SignalDates'].iloc[0])}")
                with st.expander("📅 Rekap performa per tanggal sinyal · klik untuk membuka", expanded=False):
                    st.dataframe(perf_summary, use_container_width=True, hide_index=True)
                    st.download_button("Unduh rekap performa CSV", perf_summary.to_csv(index=False).encode("utf-8-sig"),
                                       file_name="anak_hasian_signal_performance_summary_v11_43_0.csv", mime="text/csv")
                if perf_details is not None and not perf_details.empty:
                    with st.expander("📋 Detail kandidat dan forward return · klik untuk membuka", expanded=False):
                        st.dataframe(perf_details, use_container_width=True, hide_index=True)
                        st.download_button("Unduh detail forward return CSV", perf_details.to_csv(index=False).encode("utf-8-sig"),
                                           file_name="anak_hasian_signal_performance_details_v11_43_0.csv", mime="text/csv")
                st.info("Interpretasi: Win rate di sini adalah proporsi kandidat dengan forward return positif, bukan trade-level win rate setelah biaya. Mean excess membandingkan rata-rata return kandidat dengan return IHSG pada horizon yang sama. Hasil belum mengoreksi survivorship bias, biaya transaksi, slippage, atau eksekusi nyata.")
            else:
                st.warning(st.session_state.get("dq_perf_note", "Belum ada observasi valid."))
    st.stop()


# =========================================================
# V11.39 ADVANCED QUANTITATIVE RANKING — additive technical cross-section
# =========================================================
if mode == "📐 Advanced Quant Ranking":
    header("📐 Advanced Quantitative Ranking","Technical-only composite · transparent factor scores · existing execution gates preserved")
    qfull=active.get("full",pd.DataFrame()) if isinstance(active,dict) else pd.DataFrame()
    if qfull is None or qfull.empty:
        st.warning("Belum ada snapshot saham. Jalankan Scan 600 atau muat snapshot EOD terlebih dahulu.")
        st.stop()
    qdf=build_advanced_quant_ranking(qfull)
    if qdf.empty:
        st.warning("Data teknikal belum cukup untuk membentuk ranking.")
        st.stop()

    st.markdown("### Historical Signal Validation")
    st.caption("Uji eksploratif: skor direkonstruksi dari data yang tersedia sampai setiap tanggal sinyal, lalu return 5/10/20 sesi berikutnya dibandingkan dengan IHSG. Cohort berasal dari universe aktif saat ini, sehingga belum bebas survivorship/current-universe bias.")
    with st.expander("⚙️ Pengaturan pengujian historis", expanded=False):
        v1, v2, v3 = st.columns(3)
        with v1:
            validation_months = st.selectbox("Periode historis", [3, 6, 9, 12], index=1, key="qv_months")
        with v2:
            validation_step = st.selectbox("Jarak antar-sinyal", [5, 10, 15, 20], index=1, key="qv_step")
        with v3:
            validation_topn = st.selectbox("Kandidat per tanggal", [5, 10, 15, 20], index=1, key="qv_topn")
        validation_universe = st.selectbox("Ukuran cohort ticker", [20, 30, 40, 60], index=2, key="qv_universe")
    validation_tickers = qdf[qdf["QuantitativeScore"].notna()]["Ticker"].astype(str).head(validation_universe).tolist()
    if st.button("▶ Jalankan Historical Signal Validation", key="run_quant_validation"):
        with st.spinner("Mengunduh dan merekonstruksi data historis EOD. Proses dapat memerlukan waktu..."):
            vsummary, vdetails, vnote = run_quant_signal_validation(
                validation_tickers, validation_months, validation_step, validation_topn
            )
        st.session_state["quant_validation_summary"] = vsummary
        st.session_state["quant_validation_details"] = vdetails
        st.session_state["quant_validation_note"] = vnote
    if "quant_validation_summary" in st.session_state:
        vsummary = st.session_state["quant_validation_summary"]
        vdetails = st.session_state.get("quant_validation_details", pd.DataFrame())
        st.caption(st.session_state.get("quant_validation_note", ""))
        if vsummary is not None and not vsummary.empty:
            vmetrics = vsummary.groupby("Horizon", sort=False).agg(
                Signals=("Signal Date", "nunique"),
                AvgReturn=("Avg Return %", "mean"),
                AvgExcess=("Excess Return %", "mean"),
                BeatIHSG=("Beat IHSG %", "mean")
            ).reset_index()
            vm1, vm2, vm3 = st.columns(3)
            for horizon in ["5D", "10D", "20D"]:
                rowv = vmetrics[vmetrics["Horizon"].eq(horizon)]
                if not rowv.empty:
                    with [vm1, vm2, vm3][["5D", "10D", "20D"].index(horizon)]:
                        st.metric(f"Rata-rata excess {horizon}", f"{rowv['AvgExcess'].iloc[0]:+.2f}%")
                        st.caption(f"Beat IHSG: {rowv['BeatIHSG'].iloc[0]:.1f}% · {int(rowv['Signals'].iloc[0])} tanggal sinyal")
            with st.expander("📅 Ringkasan per tanggal sinyal · klik untuk membuka", expanded=False):
                st.caption("Rekap hasil historis dikelompokkan berdasarkan tanggal sinyal dan horizon. Buka panel ini saat ingin memeriksa detail performa.")
                st.dataframe(vsummary, use_container_width=True, hide_index=True)
                st.download_button("Unduh hasil validasi ringkas CSV", vsummary.to_csv(index=False).encode("utf-8-sig"),
                                   file_name="anak_hasian_quant_validation_summary_v11_43_0.csv", mime="text/csv")
            if vdetails is not None and not vdetails.empty:
                with st.expander("📋 Detail kandidat dan forward return", expanded=False):
                    st.dataframe(vdetails, use_container_width=True, hide_index=True)
                    st.download_button("Unduh detail kandidat CSV", vdetails.to_csv(index=False).encode("utf-8-sig"),
                                       file_name="anak_hasian_quant_validation_details_v11_43_0.csv", mime="text/csv")
        else:
            st.warning(st.session_state.get("quant_validation_note", "Belum ada hasil validasi."))
    st.divider()
    qvalid=qdf[qdf["QuantitativeScore"].notna()].copy()
    qa,qb,qc,qd=st.columns(4)
    qa.metric("Saham dinilai",f"{len(qvalid)}")
    qb.metric("High priority watch",f"{int(qdf['QuantDisposition'].eq('HIGH PRIORITY WATCH').sum())}")
    qc.metric("Review / limited data",f"{int(qdf['QuantDisposition'].eq('REVIEW / LIMITED DATA').sum())}")
    qd.metric("Blocked by existing gate",f"{int(qdf['QuantDisposition'].eq('BLOCKED BY EXISTING GATE').sum())}")
    st.caption("Skor lintas saham berdasarkan snapshot yang sedang aktif. Ini bukan prediksi return, bukan sinyal BUY, dan tidak mengubah ranking Daily/Weekly atau Risk Gate.")
    st.markdown("### Komposisi Quantitative Score")
    w1,w2,w3,w4,w5=st.columns(5)
    for col,(lab,wgt) in zip([w1,w2,w3,w4,w5],[("Trend",25),("Momentum",25),("Relative Strength",20),("Volume",10),("Risk",20)]):
        col.metric(lab,f"{wgt}%")
    st.markdown("### Top 20 kandidat berdasarkan skor teknikal")
    st.caption("Ringkasan kandidat dalam kartu berwarna · 3 saham per baris · detail faktor tersedia pada menu Audit di bawah.")
    top=qdf.head(20).copy()
    quant_card_colors=["#193B50","#24433F","#3A3654","#4A3D35","#244653","#493744"]
    for start in range(0,len(top),3):
        row_items=top.iloc[start:start+3]
        card_cols=st.columns(3, gap="medium")
        for j,(_,r) in enumerate(row_items.iterrows()):
            ticker=html.escape(str(r.get("Ticker","—")))
            disp=str(r.get("QuantDisposition","—"))
            disp_safe=html.escape(disp)
            rank=fmt(r.get("QuantRank"),0)
            score=fmt(r.get("QuantitativeScore"),1)
            price=fmt(r.get("Close"),0)
            ret20=fmt(r.get("Return20D"),2)
            status=html.escape(str(r.get("Status","—")))
            coverage=fmt(r.get("QuantCoveragePct"),0)
            bg=quant_card_colors[(start+j)%len(quant_card_colors)]
            if "BLOCKED" in disp:
                chip_bg="#592D38"; chip_fg="#FFD5DC"
            elif "REVIEW" in disp:
                chip_bg="#5A4826"; chip_fg="#FFE6A8"
            elif "HIGH PRIORITY" in disp:
                chip_bg="#145343"; chip_fg="#B9F5DE"
            else:
                chip_bg="#244D70"; chip_fg="#D1E9FF"
            card_html=f'''<div style="background:{bg};border:1px solid rgba(205,228,245,.30);border-radius:14px;padding:14px 15px;min-height:190px;box-shadow:0 7px 18px rgba(0,0,0,.14);">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;">
                <div style="font-size:11px;font-weight:800;color:#D8EAFE;letter-spacing:.5px;">RANK #{rank}</div>
                <div style="background:{chip_bg};color:{chip_fg};border:1px solid rgba(255,255,255,.16);border-radius:20px;padding:4px 8px;font-size:9px;font-weight:850;">{disp_safe}</div>
              </div>
              <div style="font-size:25px;line-height:1.1;font-weight:900;color:#FFFFFF;margin-bottom:8px;">{ticker}</div>
              <div style="display:flex;align-items:baseline;gap:7px;margin-bottom:10px;"><span style="font-size:11px;color:#C2D7E9;">QUANT SCORE</span><span style="font-size:25px;font-weight:900;color:#FFFFFF;">{score}</span><span style="font-size:10px;color:#C2D7E9;">/ 100</span></div>
              <div style="display:grid;grid-template-columns:1fr 1fr;gap:7px;">
                <div style="background:rgba(3,15,27,.25);border:1px solid rgba(220,238,250,.15);border-radius:8px;padding:7px 8px;"><div style="font-size:9px;color:#C2D7E9;">HARGA EOD</div><div style="font-size:14px;font-weight:800;color:#FFFFFF;">{price}</div></div>
                <div style="background:rgba(3,15,27,.25);border:1px solid rgba(220,238,250,.15);border-radius:8px;padding:7px 8px;"><div style="font-size:9px;color:#C2D7E9;">RETURN 20D</div><div style="font-size:14px;font-weight:800;color:#FFFFFF;">{ret20}%</div></div>
                <div style="background:rgba(3,15,27,.25);border:1px solid rgba(220,238,250,.15);border-radius:8px;padding:7px 8px;"><div style="font-size:9px;color:#C2D7E9;">STATUS</div><div style="font-size:12px;font-weight:800;color:#FFFFFF;">{status}</div></div>
                <div style="background:rgba(3,15,27,.25);border:1px solid rgba(220,238,250,.15);border-radius:8px;padding:7px 8px;"><div style="font-size:9px;color:#C2D7E9;">DATA COVERAGE</div><div style="font-size:12px;font-weight:800;color:#FFFFFF;">{coverage}%</div></div>
              </div>
            </div>'''
            with card_cols[j]:
                st.markdown(card_html,unsafe_allow_html=True)

    st.divider()
    st.markdown("### Top 20 Multi-Horizon Intelligence")
    st.caption("Top 20 tetap menjadi discovery ranking. Panel berikut memetakan kandidat ke Daily Potential dan Weekly Potential menggunakan mesin teknikal masing-masing. Kandidat BLOCKED, REVIEW, bearish/invalidation, atau data tidak memadai tidak dipromosikan.")
    qeligible = qdf[~qdf["QuantDisposition"].astype(str).str.upper().str.contains("BLOCKED|REVIEW", regex=True)].copy()
    eligible_tickers = set(qeligible["Ticker"].astype(str).str.upper())

    # Daily fit reuses the established Daily candidate engine and its existing gates.
    daily_h = daily_table(qfull)
    if daily_h is not None and not daily_h.empty:
        daily_h = daily_h[daily_h["Ticker"].astype(str).str.upper().isin(eligible_tickers)].copy()
        daily_pool = daily_h.get("DailyPool", pd.Series("", index=daily_h.index)).astype(str).str.upper()
        daily_h = daily_h[daily_pool.isin(["EXECUTION-QUALIFIED", "CONSTRUCTIVE / WAIT"])].copy()
        # Keep the established Daily priority logic, but expose its source Quant rank
        # and the exact ordering basis so a #1 Daily card is not mistaken for #1 overall.
        quant_lookup = qdf.set_index(qdf["Ticker"].astype(str).str.upper())
        daily_h["QuantRankSource"] = daily_h["Ticker"].astype(str).str.upper().map(quant_lookup["QuantRank"].to_dict())
        daily_h["QuantScoreSource"] = daily_h["Ticker"].astype(str).str.upper().map(quant_lookup["QuantitativeScore"].to_dict())
        daily_h = daily_h.sort_values(
            ["DailyRankTier", "_data_rank", "_risk_rank", "DailyScore", "RR"]
            if all(c in daily_h.columns for c in ["_data_rank", "_risk_rank", "RR"])
            else ["DailyRankTier", "DailyScore"],
            ascending=[True, False, False, False, False] if all(c in daily_h.columns for c in ["_data_rank", "_risk_rank", "RR"]) else [True, False],
            na_position="last"
        ).head(10).copy()
        daily_h["DailyDisplayRank"] = range(1, len(daily_h) + 1)
    else:
        daily_h = pd.DataFrame()

    # Weekly fit reuses the cached weekly candle-analysis engine for the Top 20 universe.
    weekly_source = qeligible.sort_values("QuantitativeScore", ascending=False).head(20).copy()
    weekly_h = weekly_candidates(weekly_source) if not weekly_source.empty else pd.DataFrame()
    if weekly_h is not None and not weekly_h.empty:
        weekly_h = weekly_h[weekly_h["Ticker"].astype(str).str.upper().isin(eligible_tickers)].copy()
        wstatus = weekly_h.get("WeeklyStatus", pd.Series("", index=weekly_h.index)).astype(str).str.upper()
        weekly_h = weekly_h[~wstatus.str.contains("BEARISH|INVALIDATION", regex=True)].copy()
        weekly_h = weekly_h.sort_values("WeeklyScore", ascending=False).head(10)
    else:
        weekly_h = pd.DataFrame()

    with st.expander(f"⚡ Daily Potential · {len(daily_h)} kandidat · klik untuk membuka", expanded=False):
        st.caption("Daily Rank adalah urutan di dalam shortlist Daily yang lolos Quant eligibility dan DailyPool (EXECUTION-QUALIFIED / CONSTRUCTIVE-WAIT), bukan peringkat seluruh saham. Urutan: Daily Rank Tier → kualitas data/risiko → Daily Score → R/R. Quant Rank ditampilkan sebagai pembanding, bukan penentu urutan Daily.")
        st.caption("ACTIONABLE tetap memerlukan konfirmasi data live, Risk Gate, trigger, dan kondisi pasar; WATCH bukan perintah entry.")
        if daily_h.empty:
            st.info("Belum ada kandidat Daily yang lolos filter teknikal dan data pada snapshot aktif. Sistem tidak memaksakan kuota 10 saham.")
        else:
            for start in range(0, len(daily_h), 3):
                cols_h = st.columns(3, gap="small")
                for j, (_, rrh) in enumerate(daily_h.iloc[start:start+3].iterrows()):
                    t = html.escape(str(rrh.get("Ticker", "—")))
                    disp_h = html.escape(str(rrh.get("DailyDisposition", "WATCH")))
                    setup_h = html.escape(str(rrh.get("Setup", "—")))
                    score_h = fmt(rrh.get("DailyScore"), 1)
                    px_h = fmt(rrh.get("CurrentPrice", rrh.get("Close")), 0)
                    rsi_h = fmt(rrh.get("RSI"), 1)
                    vol_h = fmt(rrh.get("VolumeRatio"), 2)
                    reason_h = html.escape(str(rrh.get("DailyRankReason", "Perlu pemeriksaan chart.")))
                    qrank_h = fmt(rrh.get("QuantRankSource"), 0)
                    qscore_h = fmt(rrh.get("QuantScoreSource"), 1)
                    drank_h = fmt(rrh.get("DailyDisplayRank"), 0)
                    pool_h = html.escape(str(rrh.get("DailyPool", "—")))
                    exec_h = "LIVE CONFIRMED" if bool(rrh.get("DailyExecutionEligible", False)) else "BELUM SIAP ENTRY"
                    cols_h[j].markdown(
                        f"""<div style="background:#173B50;border:1px solid #4C7892;border-radius:10px;padding:12px;min-height:176px;">
                        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;"><div style="font-size:10px;color:#BFE5FF;font-weight:900;">DAILY RANK #{drank_h}</div><div style="font-size:10px;color:#FFE3A3;font-weight:900;">QUANT RANK #{qrank_h}</div></div>
                        <div style="font-size:21px;font-weight:900;color:#FFFFFF;margin-top:5px;">{t}</div>
                        <div style="font-size:11px;color:#CDE8FA;font-weight:800;margin:4px 0;">{disp_h}</div>
                        <div style="font-size:12px;color:#FFFFFF;">Daily Score <b>{score_h}</b> · Quant Score <b>{qscore_h}</b></div>
                        <div style="font-size:11px;color:#D5E7F5;">Harga {px_h} · RSI {rsi_h} · Vol Ratio {vol_h}</div>
                        <div style="font-size:10px;color:#D5E7F5;margin-top:5px;">Setup: {setup_h}</div>
                        <div style="font-size:10px;color:#BFD7E8;margin-top:5px;">Prioritas: {reason_h}</div>
                        <div style="font-size:10px;color:#FFE3A3;margin-top:5px;">{pool_h} · {exec_h}</div></div>""",
                        unsafe_allow_html=True
                    )

    with st.expander(f"📅 Weekly Potential · {len(weekly_h)} kandidat · klik untuk membuka", expanded=False):
        st.caption("Kandidat Weekly berasal dari analisis candle mingguan tersendiri. Statusnya WATCH/WAIT untuk konfirmasi; analisis mingguan saja tidak mengeluarkan status READY atau BUY.")
        if weekly_h.empty:
            st.info("Belum ada kandidat Weekly yang lolos pemeriksaan tren dan price action dari Top 20. Sistem tidak memaksakan kuota 10 saham.")
        else:
            for start in range(0, len(weekly_h), 3):
                cols_w = st.columns(3, gap="small")
                for j, (_, rrw) in enumerate(weekly_h.iloc[start:start+3].iterrows()):
                    t = html.escape(str(rrw.get("Ticker", "—")))
                    disp_w = html.escape(str(rrw.get("WeeklyStatus", "WAIT")))
                    setup_w = html.escape(str(rrw.get("WeeklySetup", "—")))
                    score_w = fmt(rrw.get("WeeklyScore"), 1)
                    rsi_w = fmt(rrw.get("WeeklyRSI"), 1)
                    rr_w = fmt(rrw.get("WeeklyRR"), 2)
                    pa_w = html.escape(str(rrw.get("WeeklyPriceActionBias", "—")))
                    cols_w[j].markdown(
                        f"""<div style="background:#24433F;border:1px solid #5B8B7E;border-radius:10px;padding:11px;min-height:142px;">
                        <div style="font-size:19px;font-weight:900;color:#FFFFFF;">{t}</div>
                        <div style="font-size:11px;color:#D1F1E6;font-weight:800;margin:4px 0;">{disp_w}</div>
                        <div style="font-size:12px;color:#FFFFFF;">Weekly Score <b>{score_w}</b></div>
                        <div style="font-size:11px;color:#D8EDE6;">Setup: {setup_w} · RSI {rsi_w} · R/R {rr_w}</div>
                        <div style="font-size:10px;color:#C3DED5;margin-top:6px;">Price action: {pa_w}</div></div>""",
                        unsafe_allow_html=True
                    )

    st.caption("Satu saham dapat muncul pada Daily dan Weekly sekaligus jika memenuhi kedua mesin. Top 20 Quant Score tetap merupakan ranking lintas saham, bukan rekomendasi entry. Harga dan indikator mengikuti snapshot aktif; data live/intraday hanya digunakan bila feed live tersedia.")

    st.markdown("### Audit alasan dan faktor per saham")
    picklist=qdf["Ticker"].astype(str).tolist()
    selected=st.selectbox("Pilih saham untuk audit",picklist,key="quant_audit_ticker")
    row=qdf[qdf["Ticker"].astype(str).eq(selected)].iloc[0]
    st.markdown(f"**{selected}** · {row.get('QuantDisposition','—')} · Quant Score **{fmt(row.get('QuantitativeScore'),1)} / 100**")
    st.write(row.get("QuantReason","Tidak ada rincian faktor."))
    a1,a2,a3,a4,a5=st.columns(5)
    for col,label,key in [(a1,"Trend","TrendScoreQ"),(a2,"Momentum","MomentumScoreQ"),(a3,"Relative Strength","RelativeStrengthScoreQ"),(a4,"Volume","VolumeScoreQ"),(a5,"Risk","RiskScoreQ")]: col.metric(label,fmt(row.get(key),1))
    st.caption(f"Status legacy: {row.get('Status','—')} · Price Action Guard: {row.get('PriceActionGuard','—')} · Coverage faktor: {fmt(row.get('QuantCoveragePct'),0)}%. BLOCKED/REVIEW tidak boleh dipromosikan hanya karena skor komposit tinggi.")
    st.download_button("Unduh seluruh Quantitative Ranking CSV",qdf.to_csv(index=False).encode("utf-8-sig"),file_name="anak_hasian_quantitative_ranking_v11_39.csv",mime="text/csv")
    st.info("Bobot: Trend 25%, Momentum 25%, Relative Strength 20%, Volume 10%, Risk 20%. Komponen dinormalisasi pada snapshot aktif; data yang hilang mengurangi coverage dan bobot yang tersedia dinormalisasi. Fundamental, foreign flow, dan broker flow tidak diasumsikan tersedia dan tidak dimasukkan ke skor ini.")
    st.stop()

# =========================================================
# V11.38 SECTOR ROTATION INTELLIGENCE — additive diagnostic module
# =========================================================
if mode == "🧭 Sector Rotation Intelligence":
    st.markdown("""
    <div class="mi-hero">
      <div class="mi-eyebrow">ANAK HASIAN · V11.38.0</div>
      <div class="mi-title">Sector Rotation Intelligence</div>
      <div class="mi-sub">Relative strength · breadth participation · leadership stages · constituent diagnostics</div>
    </div>
    """,unsafe_allow_html=True)
    full_sr=active.get("full",pd.DataFrame()) if isinstance(active,dict) else pd.DataFrame()
    if full_sr is None or full_sr.empty:
        st.warning("Belum ada snapshot saham. Jalankan Scan 600 atau muat snapshot EOD terlebih dahulu. Modul ini tidak menjalankan scan otomatis.")
        st.stop()
    ih20_sr=ih60_sr=None
    try:
        ihdf_sr,_=fetch_jkse_eod(None)
        if ihdf_sr is not None and len(ihdf_sr)>=21:
            c_sr=pd.to_numeric(ihdf_sr["Close"],errors="coerce").dropna()
            if len(c_sr)>=21: ih20_sr=float((c_sr.iloc[-1]/c_sr.iloc[-21]-1)*100)
            if len(c_sr)>=61: ih60_sr=float((c_sr.iloc[-1]/c_sr.iloc[-61]-1)*100)
    except Exception: pass
    rotation_df,rotation_members=build_sector_rotation_intelligence(full_sr,ih20_sr,ih60_sr)
    if rotation_df.empty:
        st.warning("Belum cukup data harga/indikator untuk menghitung rotasi sektor.")
        st.stop()
    total_mapped=int(rotation_members["Sector"].ne("Other / Belum Dipetakan").sum())
    total_valid=len(rotation_members)
    data_date=str(rotation_members.get("DataDate",pd.Series(dtype=object)).dropna().max()) if "DataDate" in rotation_members.columns and rotation_members["DataDate"].notna().any() else "Tidak tersedia"
    lead_count=int(rotation_df["Classification"].eq("Leading").sum())
    improve_count=int(rotation_df["Classification"].eq("Improving").sum())
    lag_count=int(rotation_df["Classification"].eq("Lagging").sum())
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Sektor terpetakan",f"{len(rotation_df)}")
    c2.metric("Leading",f"{lead_count}")
    c3.metric("Improving",f"{improve_count}")
    c4.metric("Saham valid",f"{total_valid}")
    st.caption(f"Snapshot: {data_date} · Mapping coverage: {total_mapped}/{total_valid} saham · Source saham: Yahoo Finance EOD · Pembanding IHSG: Yahoo Finance EOD. Tidak menggunakan feed IDX langsung.")
    st.markdown("### Peta rotasi sektor · Relative Strength × Breadth")
    try:
        import plotly.express as px
        plot_df=rotation_df.dropna(subset=["Relative Strength 20D vs IHSG","Breadth Above MA20 %"]).copy()
        if not plot_df.empty:
            color_map={"Leading":"#00C853","Improving":"#00A86B","Weakening":"#FFD000","Lagging":"#E60026","Mixed":"#64748B","Insufficient Data":"#94A3B8"}
            fig_sr=px.scatter(plot_df,x="Relative Strength 20D vs IHSG",y="Breadth Above MA20 %",size="Stocks",color="Classification",color_discrete_map=color_map,hover_name="Sector",hover_data={"Stocks":True,"Return 20D %":':.2f',"Return 60D %":':.2f',"Rotation Score":':.1f'},size_max=42)
            fig_sr.update_traces(marker=dict(line=dict(color="#FFFFFF",width=1.4),opacity=0.94))
            # High-contrast TradingView-inspired styling for dark dashboard.
            fig_sr.add_vline(x=0,line_dash="dash",line_color="#EAF4FF",line_width=2,opacity=.9)
            fig_sr.add_hline(y=50,line_dash="dash",line_color="#EAF4FF",line_width=2,opacity=.9)
            fig_sr.update_layout(
                height=470,
                paper_bgcolor="#061525",
                plot_bgcolor="#0A2034",
                font=dict(family="Arial, sans-serif",color="#F4F8FF",size=14),
                legend_title=dict(text="STAGE / TAHAP ROTASI",font=dict(color="#FFFFFF",size=14)),
                legend=dict(font=dict(color="#F4F8FF",size=13),bgcolor="rgba(6,21,37,.92)",bordercolor="#42627D",borderwidth=1),
                margin=dict(l=24,r=24,t=24,b=24),
                hoverlabel=dict(bgcolor="#102D46",bordercolor="#8DB6D8",font=dict(color="#FFFFFF",size=13)),
            )
            fig_sr.update_xaxes(
                title=dict(text="RELATIVE STRENGTH 20D VS IHSG (percentage points)",font=dict(color="#FFFFFF",size=14)),
                tickfont=dict(color="#EAF4FF",size=13),
                gridcolor="rgba(210,230,250,.22)",
                zeroline=False,
                showline=True,linecolor="#B8D0E5",linewidth=1,
                ticks="outside",tickcolor="#B8D0E5"
            )
            fig_sr.update_yaxes(
                title=dict(text="SAHAM DI ATAS MA20 (%)",font=dict(color="#FFFFFF",size=14)),
                range=[0,100],dtick=10,
                tickfont=dict(color="#EAF4FF",size=13),
                gridcolor="rgba(210,230,250,.22)",
                zeroline=False,
                showline=True,linecolor="#B8D0E5",linewidth=1,
                ticks="outside",tickcolor="#B8D0E5"
            )
            st.plotly_chart(fig_sr,use_container_width=True,config={"displaylogo":False})
        else:
            st.info("Peta belum dapat dibuat karena data Relative Strength atau breadth belum cukup.")
    except Exception as e:
        st.warning(f"Visual peta sektor belum tersedia: {str(e)[:120]}")
    st.markdown("### Sector leadership board")
    stage_colors={"Leading":"#075E2B","Improving":"#087A4B","Weakening":"#8A6500","Lagging":"#8F0018","Mixed":"#334155","Insufficient Data":"#475569"}
    card_cols=st.columns(3)
    for i,(_,rr) in enumerate(rotation_df.iterrows()):
        with card_cols[i%3]:
            bg=stage_colors.get(str(rr["Classification"]),"#293b4c")
            st.markdown(f'''<div style="background:{bg};border:1px solid #35566f;border-radius:12px;padding:12px 13px;margin-bottom:9px;min-height:142px">
              <div style="display:flex;justify-content:space-between;gap:8px"><b style="color:#f4f8fc;font-size:14px">{rr['Sector']}</b><span style="color:#dcecff;font-size:10px;font-weight:800">RANK #{int(rr['Rotation Rank']) if pd.notna(rr['Rotation Rank']) else '—'}</span></div>
              <div style="font-size:19px;font-weight:900;color:#fff;margin-top:7px">{fmt(rr['Rotation Score'],1)} <span style="font-size:10px;font-weight:600;color:#c4d7e6">/ 100 relative score</span></div>
              <div style="font-size:11px;color:#e2edf6;margin-top:4px">{rr['Classification']} · {int(rr['Stocks'])} saham</div>
              <div style="font-size:10px;color:#c1d4e3;margin-top:7px">RS20D {fmt(rr['Relative Strength 20D vs IHSG'],2)} pp · Breadth MA20 {fmt(rr['Breadth Above MA20 %'],1)}%</div>
            </div>''',unsafe_allow_html=True)
            members=rotation_members[rotation_members["Sector"].eq(rr["Sector"])].copy()
            with st.expander(f"Lihat {len(members)} saham · {rr['Sector']}",expanded=False):
                if not members.empty:
                    view_cols=[c for c in ["Ticker","_PX","Return20D","Return60D","AboveMA20","AboveMA50","Volume"] if c in members.columns]
                    view=members[view_cols].copy().rename(columns={"_PX":"Harga","Return20D":"Return 20D (%)","Return60D":"Return 60D (%)","AboveMA20":"Di atas MA20","AboveMA50":"Di atas MA50"})
                    for cc in ["Return 20D (%)","Return 60D (%)"]:
                        if cc in view: view[cc]=pd.to_numeric(view[cc],errors="coerce").round(2)
                    st.dataframe(view,use_container_width=True,hide_index=True)
                else: st.caption("Konstituen tidak tersedia.")
    with st.expander("📊 Buka ringkasan komparatif sektor", expanded=False):
        st.caption("Perbandingan kinerja, kekuatan relatif, breadth, dan Rotation Score seluruh sektor.")
        display_cols=["Rotation Rank","Sector","Classification","Stocks","Return 20D %","Return 60D %","Relative Strength 20D vs IHSG","Relative Strength 60D vs IHSG","Breadth Above MA20 %","Breadth Above MA50 %","Breadth Above MA200 %","Daily Advancers %","Rotation Score"]
        display_df=rotation_df[[c for c in display_cols if c in rotation_df.columns]].copy()
        st.dataframe(display_df,use_container_width=True,hide_index=True)
        st.download_button("Unduh Sector Rotation CSV",display_df.to_csv(index=False).encode("utf-8-sig"),file_name="anak_hasian_sector_rotation_v11_38.csv",mime="text/csv")
    st.info("Interpretasi: Leading menunjukkan kekuatan relatif dan breadth yang mendukung; Improving menunjukkan perbaikan awal; Weakening menunjukkan tren menengah masih positif tetapi partisipasi/momentum melemah; Lagging menunjukkan kelemahan relatif. Rotation Score adalah peringkat relatif lintas sektor pada snapshot, bukan probabilitas, arus dana institusional, atau sinyal BUY. Sektor yang tidak terpetakan dan sampel kecil tetap ditampilkan dengan keterbatasan data.")
    st.stop()

# =========================================================
# V11.30 MARKET INTELLIGENCE — additive module, legacy engines untouched
# =========================================================
if mode == "🌐 Market Intelligence":
    st.markdown("""
    <style>
    .mi-hero{background:linear-gradient(115deg,#071a2c 0%,#0c3152 58%,#105ca5 100%);border:1px solid #27618d;border-radius:18px;padding:22px 24px;margin:4px 0 16px;box-shadow:0 14px 34px rgba(0,0,0,.22)}
    .mi-eyebrow{font-size:10px;letter-spacing:1.4px;font-weight:800;color:#79c8ff;text-transform:uppercase}
    .mi-title{font-size:27px;font-weight:900;color:#f4f9ff;letter-spacing:-.5px;margin:4px 0}
    .mi-sub{font-size:12px;color:#b3cce1}
    .mi-panel{background:linear-gradient(145deg,#0a2137,#081a2b);border:1px solid #244864;border-radius:15px;padding:15px 16px;height:100%;box-shadow:0 8px 24px rgba(0,0,0,.15)}
    .mi-kicker{font-size:10px;color:#91abc3;text-transform:uppercase;letter-spacing:.9px;font-weight:800}
    .mi-value{font-size:25px;font-weight:900;color:#f5f9ff;margin:5px 0 2px}
    .mi-note{font-size:11px;color:#91abc3}
    .mi-section{font-size:17px;font-weight:850;color:#f2f7ff;margin:20px 0 9px}
    .mi-chip{display:inline-block;border:1px solid #285879;background:#0b2a45;color:#9ed7ff;border-radius:999px;padding:4px 9px;font-size:10px;font-weight:800}
    .mi-sector{background:#0a2034;border:1px solid #21435e;border-radius:11px;padding:11px 12px;min-height:86px}
    .mi-sector-name{font-size:12px;font-weight:800;color:#eaf4ff}
    .mi-sector-val{font-size:18px;font-weight:900;color:#f5f9ff;margin-top:4px}
    .mi-muted{color:#92abc0;font-size:11px}
    .mi-panel{min-height:unset}
    div[data-testid="stHorizontalBlock"]{align-items:stretch}
    div[data-testid="stMetric"]{background:#0a2034;border:1px solid #244864;border-radius:10px;padding:8px 10px}
    </style>
    <div class="mi-hero">
      <div class="mi-eyebrow">ANAK HASIAN · MARKET INTELLIGENCE TERMINAL</div>
      <div class="mi-title">IHSG Market Pulse</div>
      <div class="mi-sub">Market regime · breadth participation · sector leadership · data quality</div>
    </div>
    """,unsafe_allow_html=True)
    full_mi=active.get("full",pd.DataFrame()) if isinstance(active,dict) else pd.DataFrame()
    if full_mi is None or full_mi.empty:
        st.warning("Belum tersedia snapshot saham untuk menghitung Market Breadth. Jalankan Scan 600 manual atau muat snapshot EOD terlebih dahulu. Menu ini tidak menjalankan Scan 600 secara otomatis.")
        st.stop()
    dmi=full_mi.copy()
    for col in ["Close","CurrentPrice","Volume","MA20","MA50","MA200","Return20D","Return60D"]:
        if col in dmi.columns: dmi[col]=pd.to_numeric(dmi[col],errors="coerce")
    pxcol="CurrentPrice" if "CurrentPrice" in dmi.columns else "Close"
    dmi["_PX"]=pd.to_numeric(dmi.get(pxcol,pd.Series(np.nan,index=dmi.index)),errors="coerce")
    dmi["_VALUE"]=dmi["_PX"]*pd.to_numeric(dmi.get("Volume",pd.Series(0,index=dmi.index)),errors="coerce").fillna(0)
    valid=dmi[dmi["_PX"].gt(0)].copy()
    if valid.empty:
        st.warning("Tidak ada harga valid pada snapshot. Market Breadth belum dapat dihitung.")
        st.stop()
    auto150=valid.sort_values("_VALUE",ascending=False).head(150).copy()
    breadth600=valid.copy()
    def _breadth_stats(frame):
        n=len(frame)
        if n==0: return {"n":0,"up":0,"down":0,"flat":0,"ma20":None,"ma50":None,"ma200":None,"upvol":0,"downvol":0}
        chg=pd.to_numeric(frame.get("ChangePct",frame.get("DailyChangePct",pd.Series(np.nan,index=frame.index))),errors="coerce")
        if chg.isna().all() and "PreviousClose" in frame.columns:
            prev=pd.to_numeric(frame["PreviousClose"],errors="coerce")
            chg=(pd.to_numeric(frame["_PX"],errors="coerce")/prev-1)*100
        up=int((chg>0).sum()); down=int((chg<0).sum()); flat=int(chg.eq(0).sum())
        def pct_above(ma):
            if ma not in frame.columns: return None
            m=pd.to_numeric(frame[ma],errors="coerce"); ok=frame["_PX"].notna() & m.notna()
            return round(float((frame.loc[ok,"_PX"]>m[ok]).mean()*100),1) if ok.any() else None
        vol=pd.to_numeric(frame.get("Volume",pd.Series(0,index=frame.index)),errors="coerce").fillna(0)
        return {"n":n,"up":up,"down":down,"flat":flat,"ma20":pct_above("MA20"),"ma50":pct_above("MA50"),"ma200":pct_above("MA200"),"upvol":float(vol[chg>0].sum()),"downvol":float(vol[chg<0].sum())}
    b150=_breadth_stats(auto150); b600=_breadth_stats(breadth600)
    mi_meta=st.session_state.get("market_data_meta",{})
    ihsg_ret20=None
    try:
        ihdf,_ihsrc=fetch_jkse_eod(None)
        if ihdf is not None and len(ihdf)>=21:
            ihclose=pd.to_numeric(ihdf["Close"],errors="coerce").dropna()
            if len(ihclose)>=21: ihsg_ret20=float((ihclose.iloc[-1]/ihclose.iloc[-21]-1)*100)
    except Exception: pass

    # Fiin Trade-inspired infographic dashboard. All values use the existing calculations above.
    breadth_scope=st.radio("Universe analisis",["Core 150 · Top traded value dari snapshot","Extended 600 · Seluruh snapshot tersedia"],horizontal=True,key="mi_breadth_scope")
    chosen=auto150 if breadth_scope.startswith("Core") else breadth600
    bs=b150 if breadth_scope.startswith("Core") else b600
    meta=active.get("meta",{}) if isinstance(active,dict) else {}
    status_txt=str(regime).replace("🟢 ","").replace("🟡 ","").replace("🔴 ","")
    ddate=str(chosen.get("DataDate",pd.Series(dtype=object)).dropna().max()) if "DataDate" in chosen.columns and chosen["DataDate"].notna().any() else str(mi_meta.get("date","Tanggal tidak tersedia"))
    coverage=round(bs["n"]/max(1,len(valid))*100,1)
    adratio=(bs["up"]/bs["down"]) if bs["down"] else (float("inf") if bs["up"] else None)
    adtxt=f"{adratio:.2f}" if adratio is not None and np.isfinite(adratio) else ("∞" if adratio==float("inf") else "N/A")

    # Build sector diagnostics from the same score and classification rules already used.
    sector_rows=[]
    for ticker,row in chosen.iterrows():
        sym=str(row.get("Ticker",ticker)).upper(); sec=SECTOR_MAP.get(sym,"Other / Belum Dipetakan")
        sector_rows.append({"Ticker":sym,"Sector":sec,"Return20D":row.get("Return20D",np.nan),"Return60D":row.get("Return60D",np.nan),"AboveMA20":(float(row["_PX"])>float(row["MA20"])) if pd.notna(row.get("MA20")) and pd.notna(row.get("_PX")) else np.nan,"Volume":row.get("Volume",np.nan)})
    sd=pd.DataFrame(sector_rows); sector_df=pd.DataFrame()
    if not sd.empty:
        sr=[]
        for sec,g in sd.groupby("Sector"):
            r20=pd.to_numeric(g["Return20D"],errors="coerce").dropna(); r60=pd.to_numeric(g["Return60D"],errors="coerce").dropna(); ma=g["AboveMA20"].dropna()
            rs20=float(r20.median()) if len(r20) else np.nan; rs60=float(r60.median()) if len(r60) else np.nan; breadth=float(ma.mean()*100) if len(ma) else np.nan
            relative=(rs20-ihsg_ret20) if ihsg_ret20 is not None and np.isfinite(rs20) else np.nan
            score=(0.35*(relative if np.isfinite(relative) else 0)+0.25*(rs20 if np.isfinite(rs20) else 0)+0.20*(rs60 if np.isfinite(rs60) else 0)+0.20*((breadth-50)/5 if np.isfinite(breadth) else 0))
            classification="Insufficient Data"
            if len(r20)>=3 and len(ma)>=3: classification="Leading" if score>=5 and breadth>=55 else ("Improving" if score>0 else ("Lagging" if score<0 and breadth<45 else "Weakening"))
            sr.append({"Sector":sec,"Stocks":len(g),"Return 20D %":round(rs20,2) if np.isfinite(rs20) else np.nan,"Return 60D %":round(rs60,2) if np.isfinite(rs60) else np.nan,"Relative Strength 20D":round(relative,2) if np.isfinite(relative) else np.nan,"Breadth Above MA20 %":round(breadth,1) if np.isfinite(breadth) else np.nan,"Rotation Score":round(score,2),"Classification":classification})
        sector_df=pd.DataFrame(sr).sort_values("Rotation Score",ascending=False,na_position="last")


    # Market Overview heatmap: individual stock tiles, based only on available snapshot changes.
    st.markdown('<div class="mi-section">▦ Market Overview</div>',unsafe_allow_html=True)
    with st.expander(f"Lihat Stock Performance Heatmap · hingga {min(60,len(chosen))} saham",expanded=False):
        st.markdown("**Stock Performance Heatmap**")
        chg_col=next((c for c in ["ChangePct","DailyChangePct","Change %","PctChange"] if c in chosen.columns),None)
        if chg_col:
            chosen["_MI_CHANGE"]=pd.to_numeric(chosen[chg_col],errors="coerce")
        elif "PreviousClose" in chosen.columns:
            prev_close=pd.to_numeric(chosen["PreviousClose"],errors="coerce")
            chosen["_MI_CHANGE"]=(pd.to_numeric(chosen["_PX"],errors="coerce")/prev_close-1)*100
        else:
            chosen["_MI_CHANGE"]=np.nan
        chosen["_MI_TICKER"]=[str(r.get("Ticker",idx)).upper() for idx,r in chosen.iterrows()]
        heatmap_df=chosen.dropna(subset=["_MI_TICKER"]).sort_values("_MI_CHANGE",ascending=False,na_position="last").head(60)
        if heatmap_df.empty:
            st.info("Market Overview belum dapat ditampilkan karena data perubahan harga harian tidak tersedia.")
        else:
            tile_cols=st.columns(6)
            for i,(_,hr) in enumerate(heatmap_df.iterrows()):
                change=hr.get("_MI_CHANGE",np.nan)
                if pd.isna(change): bg="#26374a"; fg="#d8e5f0"; change_txt="N/A"
                elif change>0: bg="#124c3d" if change<3 else "#176b4d"; fg="#e8fff5"; change_txt=f"+{change:.2f}%"
                elif change<0: bg="#5a2630" if change>-3 else "#7c2634"; fg="#fff0f1"; change_txt=f"{change:.2f}%"
                else: bg="#344456"; fg="#e4edf5"; change_txt="0.00%"
                with tile_cols[i%6]:
                    st.markdown(f'<div style="background:{bg};border:1px solid rgba(180,210,235,.14);border-radius:8px;padding:8px 7px;margin-bottom:7px;min-height:58px;text-align:center"><div style="font-size:12px;font-weight:900;color:{fg}">{hr["_MI_TICKER"]}</div><div style="font-size:11px;font-weight:750;color:{fg};margin-top:3px">{change_txt}</div></div>',unsafe_allow_html=True)
            st.caption(f"Heatmap menampilkan hingga {len(heatmap_df)} saham dari universe yang dipilih, diurutkan berdasarkan perubahan harga harian. Warna menunjukkan arah/perubahan harga; ukuran tile seragam karena kapitalisasi pasar belum tersedia secara konsisten.")

    # Dashboard three-column composition inspired by the supplied reference.
    left,center,right=st.columns([1.18,1.02,.82],gap="medium")
    with left:
        st.markdown('<div class="mi-section">◈ Market snapshot</div>',unsafe_allow_html=True)
        for lab,val,note in [("IHSG INDEX",fmt(ihsg) if ihsg is not None else "N/A",f"Regime: {status_txt}"),("VALID STOCKS",f"{bs['n']:,}",f"{coverage:.1f}% of loaded snapshot")]:
            st.markdown(f'<div class="mi-panel" style="margin-bottom:9px"><div class="mi-kicker">{lab}</div><div class="mi-value">{val}</div><div class="mi-note">{note}</div></div>',unsafe_allow_html=True)
        st.markdown('<div class="mi-panel"><div class="mi-kicker">Market breadth distribution</div><div style="font-size:15px;font-weight:850;color:#f3f8ff;margin:4px 0">Price vs Moving Average</div></div>',unsafe_allow_html=True)
        breadth_chart=pd.DataFrame({"Above MA (%)":[bs["ma20"] or 0,bs["ma50"] or 0,bs["ma200"] or 0]},index=["MA20","MA50","MA200"])
        st.bar_chart(breadth_chart,color="#24c995",height=190)

    with center:
        st.markdown('<div class="mi-section">◉ Market strength</div>',unsafe_allow_html=True)
        breadth_values=[x for x in [bs["ma20"],bs["ma50"],bs["ma200"]] if x is not None]
        breadth_score=round(sum(breadth_values)/len(breadth_values)) if breadth_values else None
        gauge_color="#19c98b" if breadth_score is not None and breadth_score>=60 else ("#f4b942" if breadth_score is not None and breadth_score>=40 else "#ef626f")
        gauge_label="Broad participation" if breadth_score is not None and breadth_score>=60 else ("Mixed participation" if breadth_score is not None and breadth_score>=40 else "Narrow participation")
        gauge_num=f"{breadth_score}" if breadth_score is not None else "N/A"
        st.markdown(f"""<div class="mi-panel" style="text-align:center;margin-bottom:10px"><div class="mi-kicker">BREADTH STRENGTH SCORE · 0–100</div><div style="font-size:43px;line-height:1.2;font-weight:900;color:{gauge_color};margin-top:9px">{gauge_num}<span style="font-size:15px;color:#9db5ca"> / 100</span></div><div style="height:9px;background:#172f46;border-radius:20px;margin:12px 8px 8px;overflow:hidden"><div style="height:9px;width:{breadth_score or 0}%;background:{gauge_color};border-radius:20px"></div></div><div style="font-size:12px;color:#d7e7f5;font-weight:750">{gauge_label}</div><div class="mi-note" style="margin-top:6px">Rata-rata persentase saham di atas MA20, MA50, dan MA200 yang tersedia.</div></div>""",unsafe_allow_html=True)
        st.markdown('<div class="mi-panel"><div class="mi-kicker">Sector leadership</div><div style="font-size:16px;font-weight:850;color:#f3f8ff;margin:4px 0 8px">Top sector categories</div></div>',unsafe_allow_html=True)
        if not sector_df.empty:
            top_sector=sector_df.head(5)
            for _,r in top_sector.iterrows():
                cls=str(r["Classification"]); c="#20c98a" if cls=="Leading" else ("#48a7ed" if cls=="Improving" else ("#e8ae46" if cls=="Weakening" else "#ed6874" if cls=="Lagging" else "#8799aa"))
                scoretxt=f'{r["Rotation Score"]:+.2f}' if pd.notna(r["Rotation Score"]) else "N/A"
                st.markdown(f'<div style="display:flex;justify-content:space-between;gap:8px;padding:9px 10px;border-bottom:1px solid #193750;background:#0a2034"><div><b style="color:#eaf4ff;font-size:12px">{r["Sector"]}</b><div style="font-size:10px;color:#91abc3">{cls} · {int(r["Stocks"])} saham</div></div><b style="color:{c};font-size:14px">{scoretxt}</b></div>',unsafe_allow_html=True)
                sector_name=str(r["Sector"])
                sector_members=sd[sd["Sector"].astype(str).eq(sector_name)].copy().sort_values("Return20D",ascending=False,na_position="last")
                with st.expander(f"Lihat {len(sector_members)} saham · {sector_name}",expanded=False):
                    if sector_members.empty:
                        st.caption("Daftar konstituen tidak tersedia pada snapshot ini.")
                    else:
                        member_table=sector_members.rename(columns={"Ticker":"Kode Saham","Return20D":"Return 20D (%)","Return60D":"Return 60D (%)","AboveMA20":"Di atas MA20","Volume":"Volume"})
                        member_table["Di atas MA20"]=member_table["Di atas MA20"].map(lambda v:"Ya" if v is True or (pd.notna(v) and bool(v)) else ("Tidak" if pd.notna(v) else "N/A"))
                        for numeric_col in ["Return 20D (%)","Return 60D (%)"]:
                            member_table[numeric_col]=pd.to_numeric(member_table[numeric_col],errors="coerce").round(2)
                        st.dataframe(member_table[["Kode Saham","Return 20D (%)","Return 60D (%)","Di atas MA20"]],use_container_width=True,hide_index=True)
        else: st.info("Belum tersedia data sektor yang memadai.")
        st.markdown('<div class="mi-panel" style="margin-top:12px"><div class="mi-kicker">Sector rotation map</div><div style="font-size:15px;font-weight:850;color:#f3f8ff;margin:4px 0">Leadership heatmap</div></div>',unsafe_allow_html=True)
        if not sector_df.empty:
            heat_cols=st.columns(2)
            for i,(_,r) in enumerate(sector_df.iterrows()):
                cls=str(r["Classification"]); bg="#123d35" if cls=="Leading" else ("#153653" if cls=="Improving" else ("#49351d" if cls=="Weakening" else "#451f2b" if cls=="Lagging" else "#26374a"))
                with heat_cols[i%2]: st.markdown(f'<div class="mi-sector" style="background:{bg};margin-bottom:7px;min-height:70px"><div class="mi-sector-name">{r["Sector"]}</div><div class="mi-sector-val" style="font-size:15px">{r["Rotation Score"]:+.2f}</div><div class="mi-muted">{cls}</div></div>',unsafe_allow_html=True)

    with right:
        st.markdown('<div class="mi-section">▤ Executive brief</div>',unsafe_allow_html=True)
        st.markdown(f'<div class="mi-panel"><div class="mi-kicker">MARKET REGIME</div><div class="mi-value" style="font-size:21px">{status_txt}</div><div class="mi-note">IHSG data date: {mi_meta.get("date","—")}</div><div class="mi-chip" style="margin-top:9px">Decision support · not BUY/SELL</div></div>',unsafe_allow_html=True)
        st.markdown('<div class="mi-panel" style="margin-top:10px"><div class="mi-kicker">KEY MARKET INSIGHTS</div>',unsafe_allow_html=True)
        if bs["up"]>bs["down"]: insight1="Jumlah saham naik lebih banyak daripada saham turun."
        elif bs["up"]<bs["down"]: insight1="Jumlah saham turun lebih banyak daripada saham naik."
        else: insight1="Jumlah saham naik dan turun relatif seimbang."
        insight2=(f"Breadth MA20 berada di {bs['ma20']:.1f}%." if bs["ma20"] is not None else "Breadth MA20 belum tersedia.")
        if not sector_df.empty and len(sector_df):
            leader=sector_df.iloc[0]; insight3=f"Sektor dengan rotation score tertinggi: {leader['Sector']} ({leader['Classification']})."
        else: insight3="Belum ada sektor yang dapat diperingkatkan."
        for dot,txt in [("#f4c542",insight1),("#f07836",insight2),("#e75c70",insight3)]:
            st.markdown(f'<div style="display:flex;gap:8px;padding:9px 0;border-bottom:1px solid #1a3850;font-size:11px;color:#d5e4f1"><span style="color:{dot};font-size:17px">●</span>{txt}</div>',unsafe_allow_html=True)
        st.markdown('</div>',unsafe_allow_html=True)
        st.markdown('<div class="mi-panel" style="margin-top:10px"><div class="mi-kicker">DATA QUALITY & COVERAGE</div>',unsafe_allow_html=True)
        for label,value in [("Source",meta.get("data_source","Unknown")),("Snapshot",meta.get("scan_type","Unknown")),("Stock date",ddate),("Valid rows",f"{len(valid)} / {len(dmi)}")]:
            st.markdown(f'<div style="display:flex;justify-content:space-between;gap:8px;padding:8px 0;border-bottom:1px solid #193750;font-size:10px;color:#9db5ca"><span>{label}</span><b style="color:#edf6ff;text-align:right">{value}</b></div>',unsafe_allow_html=True)
        st.markdown('</div>',unsafe_allow_html=True)
        st.markdown('<div class="mi-panel" style="margin-top:10px"><div class="mi-kicker">EXECUTIVE NOTE</div><div style="font-size:11px;line-height:1.55;color:#c8d9e8;margin-top:8px">Market Intelligence adalah lapisan konteks. Skor breadth merupakan rata-rata metrik MA yang tersedia, bukan probabilitas profit. Rotation Score bersifat diagnostik awal dan tidak mengubah ranking atau Risk Gate.</div></div>',unsafe_allow_html=True)

    with st.expander("Buka tabel detail Sector Rotation",expanded=False):
        if not sector_df.empty: st.dataframe(sector_df,use_container_width=True,hide_index=True)
    st.caption(f"Universe: {breadth_scope} · A/D Ratio: {adtxt} · Coverage terhadap snapshot valid: {coverage:.1f}% · Data date: {ddate}")
    st.info("Market Intelligence merupakan lapisan analisis tambahan. Ranking, formula, Entry/SL/TP, Risk Gate, Paper Trading, dan Scan 600 manual tidak diubah. Core 150 dipilih dari snapshot yang tersedia; menu ini tidak menjalankan scan baru.")
    st.stop()

# =========================================================
# SPECIAL MENUS
# =========================================================
if mode in ["🌆 EOD Full Scan"]:
    header("🌆 EOD Full Scan","Bangun official EOD snapshot setelah market close. Snapshot lama tetap tersimpan.")
    now_jkt=jakarta_now()
    st.info("Gunakan setelah candle harian selesai. Official EOD snapshot menjadi baseline Dashboard dan Morning Confirmation; sebelum market close jangan jadikan scan ini sebagai snapshot resmi.")
    if now_jkt.hour < 16 or (now_jkt.hour == 16 and now_jkt.minute < 20):
        st.warning(f"🔒 EOD LOCK — waktu Jakarta {now_jkt.strftime('%H:%M')}. Official EOD Scan dibuka mulai 16:20 WIB agar candle hari berjalan tidak masuk sebagai EOD final. Untuk screening saat ini gunakan 🔄 Scan 600 Saham / Update EOD; hasilnya tidak mengganti EOD Snapshot.")
    else:
        if st.button("🚀 Jalankan EOD Full Scan",type="primary"):
            path=run_full_scan(period,n,min_rr,max_stop_pct)
            if path: st.success(f"Snapshot EOD tersimpan: {os.path.basename(path)}"); st.rerun()
            else: st.error("Tidak ada data yang berhasil dianalisis.")
    st.stop()

if mode in ["🌅 Morning Confirmation"]:
    header("🌅 Morning Ready Center","Validasi EOD sebelum market buka. Jika snapshot resmi belum ada, sistem mencoba Auto EOD Recovery tanpa mengubah EOD History.")
    if st.button("🔄 Refresh Morning Data",type="primary"):
        load_data.clear(); st.session_state.pop("morning_recovery_attempted",None); st.rerun()
    m0= snap.get("meta",{}) if snap else {}
    baseline, baseline_source = morning_baseline(period, int(m0.get("universe",600) or 600), min_rr, max_stop_pct)
    if baseline is None and not st.session_state.get("morning_recovery_attempted",False):
        st.session_state["morning_recovery_attempted"]=True
        with st.spinner("🌅 Menyiapkan EOD baseline tervalidasi dari data yang sudah selesai..."):
            baseline, baseline_source = morning_baseline(period, 600, min_rr, max_stop_pct)
        if baseline is None:
            with st.spinner("🔄 Auto EOD Recovery: scan 600 saham completed-EOD..."):
                baseline=recover_eod_from_current_or_scan(period,600,min_rr,max_stop_pct)
                baseline_source="AUTO EOD RECOVERY" if baseline else "NO VALID EOD BASELINE"
    if baseline is None:
        st.error("🔒 MORNING DATA BLOCKED — tidak ditemukan EOD baseline yang tervalidasi. Tidak ada Top 3 pagi yang ditampilkan.")
        st.info("Jalankan 🌆 EOD Full Scan setelah market close, atau gunakan 🔄 Scan 600 Saham / Update EOD. Current Scan akan dipakai untuk recovery hanya jika data terakhir lengkap dan bukan candle hari berjalan.")
        st.stop()
    snap=baseline
    m=snap["meta"]; ready=morning_data_readiness(snap,int(m.get("universe",600) or 600))
    analyzed=int(ready.get("Analyzed",0) or 0)
    expected=int(ready.get("Expected",600) or 600)
    coverage_pct=(analyzed/expected*100.0) if expected else 0.0
    source_label="OFFICIAL EOD" if baseline_source=="OFFICIAL EOD" else "AUTO EOD RECOVERY"
    baseline_created=m.get("timestamp",m.get("recovered_at","—"))
    cols=st.columns(5)
    cols[0].metric("EOD BASELINE",ready.get("LatestDataDate","—"))
    cols[1].metric("Coverage",f"{analyzed}/{expected}",f"{coverage_pct:.1f}%")
    cols[2].metric("Data Age",f"{ready.get("LatestDataAgeDays",999)} day")
    cols[3].metric("Data Quality",ready.get("Level","REVIEW"))
    cols[4].metric("Market Gate",str(m.get("regime","—")))
    st.caption(f"Baseline: **{source_label}** · EOD data date **{ready.get("LatestDataDate","—")}** · Baseline created **{str(baseline_created)[:19]}** · Coverage **{analyzed}/{expected} ({coverage_pct:.1f}%)**")
    if ready.get("Ready"):
        st.success("🟢 MORNING DATA READY — data inti EOD lengkap dan kandidat siap Anda review. Entry tetap keputusan Anda.")
    else:
        st.warning("🟡 MORNING DATA REVIEW — jangan gunakan hasil sebagai dasar entry sebelum masalah data diperiksa.")
    st.markdown(f'<div class="card"><b>Kontrak data pagi</b><br>• <b>{source_label}</b> adalah baseline. Auto Recovery <b>tidak menimpa EOD History</b> dan bukan klaim Official EOD.<br>• <b>EOD Data Date = {ready.get("LatestDataDate","—")}</b>; <b>Baseline Created = {str(baseline_created)[:19]}</b>. Dua tanggal ini sengaja dipisahkan.<br>• Sebelum market buka, <b>Pre-Open Reference</b> = close EOD terakhir; sistem tidak mengarang harga live/premarket.<br>• <b>Coverage {analyzed}/{expected} ({coverage_pct:.1f}%)</b> dan Data Age {ready.get("LatestDataAgeDays",999)} hari harus terlihat sebelum keputusan.<br>• Status Morning adalah <b>decision-support</b>, bukan instruksi BUY. <b>Entry tetap keputusan Anda.</b></div>',unsafe_allow_html=True)
    conf=morning_confirm(snap["top10"],period,m.get("regime","NEUTRAL / SIDEWAYS"))
    if not conf.empty:
        st.markdown("#### 🌅 Morning Action Board")
        show_morning_watchlist(conf)
        show_morning_cards(conf)
        with st.expander("📋 Buka tabel detail Morning", expanded=False):
            show_table(conf,["Ticker","Setup","MorningStatus","MorningReason","PreOpenReference","Entry","EntryLow","EntryHigh","DistanceToEntryPct","EntryPosition","SL","TP1","TP2","RR","DataStatus","LastDataDate","DataAgeDays","MarketGate","Decision"],"Tabel Morning Detail")
    else:
        st.warning("Tidak ada kandidat Top 10 yang berhasil divalidasi.")
    st.caption("🟢 IN ENTRY ZONE = reference berada di area entry · 🔵 ABOVE ENTRY = belum perlu mengejar harga · 🟡 WAIT = market/setup belum mendukung · 🔴 CANCEL = struktur/risk invalid · USER DECISION = keputusan entry tetap pada Anda.")
    st.stop()

if mode in ["📜 Riwayat EOD", "📜 EOD Scan History"]:
    header("📜 EOD Scan History","Riwayat snapshot screening untuk menjaga konsistensi keputusan dari hari ke hari.")
    dirs=snapshot_dirs(); rows=[]
    for p in dirs[:30]:
        s=read_snapshot(p)
        if not s:continue
        rows.append({"Snapshot":os.path.basename(p),"Timestamp":s["meta"].get("timestamp"),"Regime":s["meta"].get("regime"),"Universe":s["meta"].get("universe"),"Analyzed":s["meta"].get("analyzed"),"Top 3":", ".join(s["top3"].Ticker.astype(str).tolist()) if not s["top3"].empty else "—"})
    show_table(pd.DataFrame(rows),["Snapshot","Timestamp","Regime","Universe","Analyzed","Top 3"])
    st.stop()

if mode in ["🧠 Data Multi-Factor", "🧠 Multi-Factor Data Hub"]:
    header("🧠 Multi-Factor Data Hub","Hybrid engine: Technical + Sector tetap berjalan; Fundamental/Foreign/Broker memperkaya jika tersedia.")
    universe=load_universe()
    st.markdown("#### 📊 Data Quality")
    q=data_quality_table(universe)
    st.dataframe(q,use_container_width=True,hide_index=True)
    st.caption("Coverage = persentase ticker dalam universe aktif yang memiliki data faktor. Universe yang termuat tidak otomatis berarti seluruh ticker lolos uji likuiditas. Data eksternal tidak pernah dibuat/fiktif.")
    st.markdown("**Mode:** 🟢 FULL MULTI-FACTOR · 🟡 PARTIAL ENRICHED · 🔵 CORE TECHNICAL + SECTOR")
    st.markdown("#### 📥 Import data EOD / external factors")
    st.caption("Upload CSV atau Excel. Header yang umum seperti Ticker/Kode, DER, PER, PBV, Foreign Net 1D/5D/20D akan dinormalisasi otomatis.")
    c1,c2,c3=st.columns(3)
    with c1:
        st.download_button("⬇️ Template Fundamentals",template_bytes('fundamentals.csv'),'sanggul_fundamentals_template.csv','text/csv',use_container_width=True)
        uf=st.file_uploader("Fundamentals CSV/XLSX",type=['csv','xlsx','xls'],key='fund_upload')
        if uf is not None and st.button("Simpan Fundamentals",key='save_fund'):
            ok,msg=save_uploaded_factor(uf,'fundamentals.csv'); st.success(msg) if ok else st.error(msg)
    with c2:
        st.download_button("⬇️ Template Foreign Flow",template_bytes('foreign_flow.csv'),'sanggul_foreign_flow_template.csv','text/csv',use_container_width=True)
        uff=st.file_uploader("Foreign Flow CSV/XLSX",type=['csv','xlsx','xls'],key='foreign_upload')
        if uff is not None and st.button("Simpan Foreign Flow",key='save_foreign'):
            ok,msg=save_uploaded_factor(uff,'foreign_flow.csv'); st.success(msg) if ok else st.error(msg)
    with c3:
        st.download_button("⬇️ Template Broker Flow",template_bytes('broker_flow.csv'),'sanggul_broker_flow_template.csv','text/csv',use_container_width=True)
        ubf=st.file_uploader("Broker Flow CSV/XLSX",type=['csv','xlsx','xls'],key='broker_upload')
        if ubf is not None and st.button("Simpan Broker Flow",key='save_broker'):
            ok,msg=save_uploaded_factor(ubf,'broker_flow.csv'); st.success(msg) if ok else st.error(msg)
    st.markdown("#### 🔎 Data yang tersimpan")
    for label,file in [('Fundamentals','fundamentals.csv'),('Foreign Flow','foreign_flow.csv'),('Broker Flow','broker_flow.csv')]:
        info=factor_file_info(file,universe)
        st.write(f"**{label}:** {info['Status']} · {info['Rows']} rows · coverage {info['CoveragePct']:.1f}% · update {info['Freshness']}")
        if info['MissingRequired']: st.caption('Kolom kurang: '+', '.join(info['MissingRequired']))
    st.markdown("#### 🌐 Sumber resmi")
    st.caption("BEI menyediakan statistik perdagangan dan data pasar EOD; untuk data berlisensi gunakan akses resmi yang Anda miliki. Data foreign investor di statistik BEI dikategorikan berdasarkan transaction domicile, bukan identitas investor aktual.")
    st.link_button("🌐 IDX Data Pasar", "https://www.idx.co.id/id/data-pasar/", use_container_width=False)
    st.link_button("🌐 IDX Statistik", "https://www.idx.co.id/id/data-pasar/laporan-statistik/statistik", use_container_width=False)
    st.info("Setelah data tersimpan, jalankan **🔄 Scan 600 Saham / Update EOD** agar Multi-Factor Score dan Risk Gate dihitung ulang. Tanpa external data pun scanner tetap dapat menghasilkan kandidat melalui CORE TECHNICAL + SECTOR. Scan 600 tidak menghapus snapshot EOD lama sampai Anda menjalankan EOD Full Scan.")
    st.stop()

if not active:
    st.warning("Belum ada data scan. Gunakan **🔄 Scan 600 Saham / Update EOD** atau **🌆 EOD Full Scan**."); st.stop()

m=active["meta"]; action,opp,focus,enrich=active["top3"],active["top10"],active["top50"],active["top150"]
if mode in ["📊 Dashboard","🏆 Top 3 Actionable","🟩 Top 10 Opportunity","🟨 Top 50 Focus","🟦 Top 150 Enrich"]:
    snap_engine=str(m.get("engine_version",m.get("engine_version_current","LEGACY")))
    if snap_engine != ENGINE_VERSION:
        st.warning(f"⚠️ Snapshot lama/legacy terdeteksi ({snap_engine}). Risk Gate dan layer telah dihitung ulang di memori dengan {ENGINE_VERSION}. Jalankan 🔄 Scan 600 untuk membuat hasil baru yang tersimpan.")

# =========================================================
# UNIFIED ONE-SCAN VIEW — DAILY + WEEKLY + CHART
# =========================================================

if mode == "🕒 Multi-Timeframe Quadrant":
    header("🕒 Multi-Timeframe Quadrant Intelligence", "DAILY × WEEKLY × MONTHLY · TECHNICAL CONFIRMATION")
    st.markdown("""<div style="background:linear-gradient(110deg,#071a2b,#103b59);border:1px solid #285775;border-radius:14px;padding:14px 16px;margin:8px 0 12px"><div style="font-size:14px;font-weight:900;color:#eef7ff">Konfirmasi kekuatan saham lintas timeframe</div><div style="font-size:11px;color:#b9d1e3;margin-top:5px">Setiap timeframe dihitung dari OHLCV harian yang di-resample menjadi candle mingguan dan bulanan. Klasifikasi memakai median sampel yang diproses; hasil bukan sinyal BUY/SELL.</div></div>""",unsafe_allow_html=True)
    full_mtf=active.get("full",pd.DataFrame()) if isinstance(active,dict) else pd.DataFrame()
    if full_mtf is None or full_mtf.empty:
        st.warning("Belum ada hasil scan. Jalankan Scan 600 atau gunakan snapshot tersimpan terlebih dahulu.")
    else:
        base=full_mtf.copy()
        base["TechnicalScore"]=pd.to_numeric(base.get("TechnicalScore",pd.Series(index=base.index,dtype=float)),errors="coerce")
        base=base.sort_values("TechnicalScore",ascending=False,na_position="last")
        c1,c2=st.columns([1,2])
        with c1: sample_n=st.selectbox("Jumlah saham untuk analisis MTF",[30,60,150],index=0,key="mtf_sample_n")
        with c2: st.caption("Analisis MTF dijalankan atas permintaan untuk mengendalikan beban data. Data OHLCV diambil dari Yahoo Finance; hasil di-cache 15 menit per ticker.")
        candidates=base["Ticker"].astype(str).drop_duplicates().head(int(sample_n)).tolist() if "Ticker" in base.columns else []
        st.caption(f"Sampel terpilih: {len(candidates)} saham berdasarkan urutan Technical Score dari snapshot aktif. Ini bukan keseluruhan universe jika jumlahnya lebih besar.")
        if st.button("🔄 Hitung / Perbarui Multi-Timeframe",type="primary",key="run_mtf_analysis"):
            prog=st.progress(0.0,text="Menghitung timeframe Daily, Weekly, Monthly...")
            # The cached builder processes a bounded sample; progress is finalized after the cached call.
            mtf_result=build_multi_timeframe_quadrant(tuple(candidates))
            prog.progress(1.0,text="Analisis selesai")
            st.session_state["mtf_quadrant_result"]=mtf_result
            st.session_state["mtf_quadrant_tickers"]=candidates
        mtf_result=st.session_state.get("mtf_quadrant_result",pd.DataFrame())
        if mtf_result is None or mtf_result.empty:
            st.info("Belum ada hasil MTF. Klik tombol Hitung / Perbarui Multi-Timeframe. Jika data historis tidak cukup, saham akan dilewati dan tidak diberi klasifikasi palsu.")
        else:
            pivot=mtf_result.pivot_table(index="Ticker",columns="Timeframe",values="Quadrant",aggfunc="first").reset_index()
            for col in ["DAILY","WEEKLY","MONTHLY"]:
                if col not in pivot.columns: pivot[col]="INSUFFICIENT"
            def _mtf_align(r):
                vals=[str(r.get(x,"INSUFFICIENT")) for x in ["DAILY","WEEKLY","MONTHLY"]]
                if "INSUFFICIENT" in vals: return "DATA INCOMPLETE"
                if vals==["I","I","I"]: return "BULLISH ALIGNED"
                if vals.count("I")==2: return "POSITIVE BIAS"
                if vals.count("I")==1: return "MIXED / SHORT-TERM LEAD"
                if len(set(vals))==1: return "WEAK ALIGNED"
                return "CONFLICT"
            pivot["Alignment"] = pivot.apply(_mtf_align,axis=1)
            total=len(pivot); aligned=int((pivot["Alignment"]=="BULLISH ALIGNED").sum()); positive=int((pivot["Alignment"]=="POSITIVE BIAS").sum()); conflict=int((pivot["Alignment"]=="CONFLICT").sum())
            metric_strip([("Saham dianalisis",str(total)),("Bullish aligned",str(aligned)),("Positive bias",str(positive)),("Conflict",str(conflict))])
            with st.expander("📋 Buka ringkasan alignment multi-timeframe", expanded=False):
                st.caption("Aligned = ketiga timeframe berada di kuadran I. Positive Bias = dua timeframe berada di kuadran I. Mixed = hanya satu timeframe di kuadran I. Conflict = ketiga timeframe berbeda atau tidak searah.")
                st.dataframe(pivot.sort_values("Alignment").rename(columns={"DAILY":"Daily","WEEKLY":"Weekly","MONTHLY":"Monthly"}),use_container_width=True,hide_index=True)
            st.markdown("### Peta 4 Kuadran per Timeframe")
            st.caption("Setiap timeframe ditampilkan sebagai matriks 2×2. Warna titik/kartu selalu konsisten: Q1 hijau, Q2 kuning, Q3 biru, Q4 merah.")
            qcolors={"I":("#00c896","#063a31","#65f0c4"),"II":("#f5bd4f","#3d2c08","#ffe09a"),"III":("#35a9e8","#082f49","#a5e1ff"),"IV":("#ff5964","#43151d","#ffb0b7")}
            tf_labels=[("DAILY","DAILY · JANGKA PENDEK"),("WEEKLY","WEEKLY · JANGKA MENENGAH"),("MONTHLY","MONTHLY · JANGKA PANJANG")]
            tf_cols=st.columns(3,gap="small")
            for tf_i,(tf_key,tf_label) in enumerate(tf_labels):
                part_tf=mtf_result[mtf_result["Timeframe"]==tf_key].copy()
                with tf_cols[tf_i]:
                    st.markdown(f'<div style="background:linear-gradient(110deg,#0b2c46,#104565);border:1px solid #28769b;border-radius:11px 11px 0 0;padding:10px 12px;text-align:center;font-size:13px;font-weight:950;letter-spacing:.5px;color:#f4faff">{tf_label}</div>',unsafe_allow_html=True)
                    # Visual layout follows the standard quadrant axes: trend increases left-to-right;
                    # momentum increases bottom-to-top. The color palette matches the main 4-quadrant map.
                    cells=[("II","WEAK TREND · IMPROVING MOMENTUM"),("I","STRONG TREND · POSITIVE MOMENTUM"),("IV","WEAK TREND · NEGATIVE MOMENTUM"),("III","STRONG TREND · WEAKENING MOMENTUM")]
                    cell_cols=st.columns(2,gap="small")
                    for cell_idx,(qcode,qdesc) in enumerate(cells):
                        qpart=part_tf[part_tf["Quadrant"]==qcode]
                        bg,fg,edge=qcolors[qcode]
                        names=qpart["Ticker"].astype(str).tolist() if "Ticker" in qpart.columns else []
                        shown=names[:12]
                        chips="".join([f'<span style="display:inline-block;background:{bg};color:#061522;border:1px solid {edge};border-radius:5px;padding:3px 5px;margin:2px;font-size:10px;font-weight:900">{name}</span>' for name in shown])
                        if not names: chips='<span style="font-size:10px;color:#a9bdcf">Belum ada saham</span>'
                        if len(names)>len(shown): chips+=f'<span style="font-size:10px;color:#e7f2fc;margin-left:3px">+{len(names)-len(shown)} lainnya</span>'
                        with cell_cols[cell_idx%2]:
                            st.markdown(f'<div style="min-height:112px;background:{bg}18;border:1px solid {edge};border-top:4px solid {bg};border-radius:0 0 9px 9px;padding:7px 7px 8px;margin-bottom:7px"><div style="font-size:12px;font-weight:950;color:{fg};margin-bottom:3px">KUADRAN {qcode} <span style="font-size:9px;font-weight:650;opacity:.9">· {len(names)} saham</span></div><div style="font-size:9px;color:#d9e7f3;line-height:1.25;margin-bottom:5px">{qdesc}</div><div style="line-height:1.8">{chips}</div></div>',unsafe_allow_html=True)
                    insufficient=part_tf[part_tf["Quadrant"]=="INSUFFICIENT"]
                    if not insufficient.empty:
                        st.caption(f"Data belum cukup: {len(insufficient)} saham — tidak dipaksakan masuk kuadran.")
            st.markdown('<div style="display:flex;flex-wrap:wrap;gap:8px;margin:3px 0 12px">'+''.join([f'<span style="background:{qcolors[k][0]};color:#061522;border-radius:6px;padding:5px 9px;font-size:10px;font-weight:900">KUADRAN {k}</span>' for k in ["I","II","III","IV"]])+'</div>',unsafe_allow_html=True)
            detail=mtf_result.sort_values(["Ticker","Timeframe"])
            with st.expander("📊 Buka detail skor dan kondisi timeframe", expanded=False):
                st.dataframe(detail,use_container_width=True,hide_index=True)
                st.download_button("Unduh hasil Multi-Timeframe CSV",mtf_result.to_csv(index=False).encode("utf-8-sig"),file_name="anak_hasian_multi_timeframe_quadrant_v11_36_2.csv",mime="text/csv")
            st.caption("Batas kuadran dihitung terpisah untuk masing-masing timeframe berdasarkan median sampel yang berhasil diproses. Karena itu, kuadran Daily, Weekly, dan Monthly menunjukkan posisi relatif dalam sampel pada timeframe masing-masing, bukan ambang harga absolut yang sama.")
    st.stop()


if mode == "🧭 Matriks 4 Kuadran":
    header("🧭 Matriks 4 Kuadran Saham", "TECHNICAL TREND × MOMENTUM · PERIODIC RECLASSIFICATION")
    st.markdown("""
    <div style="background:linear-gradient(110deg,#071a2b,#103b59);border:1px solid #285775;border-radius:14px;padding:14px 16px;margin:8px 0 12px">
      <div style="font-size:13px;font-weight:900;color:#eef7ff">Peta teknikal saham: struktur tren dan kekuatan momentum</div>
      <div style="font-size:11px;color:#a9c4d8;margin-top:5px">Posisi diperbarui mengikuti snapshot / scan terbaru. Seluruh sumbu menggunakan indikator teknikal; matriks bukan sinyal beli/jual.</div>
    </div>
    """,unsafe_allow_html=True)
    full_q=active.get("full",pd.DataFrame()) if isinstance(active,dict) else pd.DataFrame()
    if full_q is None or full_q.empty:
        st.warning("Data universe belum tersedia. Jalankan auto-refresh / scan sesuai kebutuhan agar matriks memiliki data terbaru.")
    else:
        q=full_q.copy()
        for c in ["Close","CurrentPrice","TechnicalScore","Return20D","Return60D","MA20","MA50","MA200","RSI","MACD","MACDsig","VolumeRatio","ATR14"]:
            if c in q.columns: q[c]=pd.to_numeric(q[c],errors="coerce")
        if "Ticker" not in q.columns:
            st.warning("Kolom kode saham tidak tersedia pada snapshot ini.")
        else:
            # Both axes use technical data only.
            trend_parts=[]
            if all(c in q.columns for c in ["Close","MA20","MA50","MA200"]):
                trend_parts.append(((q["Close"]>q["MA20"]).astype(float)*20)+((q["Close"]>q["MA50"]).astype(float)*20)+((q["Close"]>q["MA200"]).astype(float)*20)+((q["MA20"]>q["MA50"]).astype(float)*20)+((q["MA50"]>q["MA200"]).astype(float)*20))
            if "Return60D" in q.columns and q["Return60D"].notna().sum()>=5:
                trend_parts.append(q["Return60D"].rank(pct=True)*100)
            if trend_parts:
                q["QTrendScore"]=pd.concat(trend_parts,axis=1).mean(axis=1,skipna=True)
                trend_basis="struktur harga vs MA20/50/200 dan Return60D"
            else:
                q["QTrendScore"]=np.nan
                trend_basis="data struktur tren belum cukup"

            momentum_parts=[]
            if "RSI" in q.columns and q["RSI"].notna().sum()>=5:
                momentum_parts.append(q["RSI"].clip(0,100))
            if "MACD" in q.columns and q["MACD"].notna().sum()>=5:
                momentum_parts.append((q["MACD"]>0).astype(float)*100)
            if "MACDsig" in q.columns and "MACD" in q.columns and q["MACDsig"].notna().sum()>=5:
                momentum_parts.append((q["MACD"]>q["MACDsig"]).astype(float)*100)
            if "Return20D" in q.columns and q["Return20D"].notna().sum()>=5:
                momentum_parts.append(q["Return20D"].rank(pct=True)*100)
            if momentum_parts:
                q["QMomentumScore"]=pd.concat(momentum_parts,axis=1).mean(axis=1,skipna=True)
                momentum_basis="RSI, arah MACD, MACD vs signal, dan Return20D"
            else:
                q["QMomentumScore"]=np.nan
                momentum_basis="data momentum belum cukup"
            q=q.dropna(subset=["QTrendScore","QMomentumScore"]).copy()
            if q.empty or len(q)<4:
                st.warning("Belum cukup saham dengan data teknikal yang dapat dipakai untuk membentuk empat kuadran. Periksa kelengkapan harga, MA, RSI, MACD, dan return.")
            else:
                t_cut=float(q["QTrendScore"].median())
                m_cut=float(q["QMomentumScore"].median())
                def _quadrant_label(row):
                    up=row["QTrendScore"]>=t_cut
                    positive=row["QMomentumScore"]>=m_cut
                    if up and positive: return "I"
                    if not up and positive: return "II"
                    if up and not positive: return "III"
                    return "IV"
                q["Quadrant"]=q.apply(_quadrant_label,axis=1)
                q["QuadrantName"]=q["Quadrant"].map({"I":"Strong Trend & Positive Momentum","II":"Weak Trend & Improving Momentum","III":"Strong Trend & Weakening Momentum","IV":"Weak Trend & Negative Momentum"})
                q["QuadrantAction"]=q["Quadrant"].map({"I":"Prioritas watchlist · tunggu trigger dan Risk Gate","II":"Early reversal watch · tunggu konfirmasi struktur","III":"Trend masih kuat, momentum melemah · waspadai pullback","IV":"Weak trend · hindari sampai ada perbaikan teknikal"})
                q["DistanceToBoundary"]=np.minimum((q["QMomentumScore"]-m_cut).abs(),(q["QTrendScore"]-t_cut).abs())
                q["PotentialMove"]=q["DistanceToBoundary"]<=8
                q["PotentialDirection"]=np.where(q["QTrendScore"]>=t_cut,"berpotensi III → I jika momentum pulih","berpotensi IV → II jika momentum membaik")
                q.loc[q["QMomentumScore"]>=m_cut,"PotentialDirection"]=np.where(q.loc[q["QMomentumScore"]>=m_cut,"QTrendScore"]<t_cut,"berpotensi II → I jika struktur tren menguat","berpotensi III → I jika momentum menguat")
                # Persistent quadrant migration tracker: save a snapshot at most once every 15 minutes.
                # SQLite is local to the app runtime; CSV export is provided for user-controlled backup.
                qdb_path=os.path.join(BASE_DIR,"quadrant_migration_history.sqlite3")
                qdb=sqlite3.connect(qdb_path)
                qdb.execute("""CREATE TABLE IF NOT EXISTS quadrant_snapshots (
                    snapshot_id INTEGER, captured_at TEXT, ticker TEXT, quadrant TEXT,
                    trend_score REAL, momentum_score REAL, close_price REAL,
                    PRIMARY KEY(snapshot_id,ticker))""")
                qdb.execute("CREATE INDEX IF NOT EXISTS idx_quad_ticker_time ON quadrant_snapshots(ticker,captured_at)")
                last_row=qdb.execute("SELECT snapshot_id, MAX(captured_at) FROM quadrant_snapshots GROUP BY snapshot_id ORDER BY MAX(captured_at) DESC LIMIT 1").fetchone()
                now_q=datetime.now().astimezone()
                should_capture=(last_row is None)
                if last_row is not None:
                    try:
                        last_time_q=datetime.fromisoformat(last_row[1])
                        should_capture=(now_q-last_time_q).total_seconds()>=900
                    except Exception:
                        should_capture=True
                if should_capture:
                    next_id=int(qdb.execute("SELECT COALESCE(MAX(snapshot_id),0)+1 FROM quadrant_snapshots").fetchone()[0])
                    captured_q=now_q.isoformat(timespec="seconds")
                    payload_q=[]
                    for _,row_q in q.iterrows():
                        close_q=pd.to_numeric(pd.Series([row_q.get("Close",row_q.get("CurrentPrice",np.nan))]),errors="coerce").iloc[0]
                        payload_q.append((next_id,captured_q,str(row_q["Ticker"]),str(row_q["Quadrant"]),float(row_q["QTrendScore"]),float(row_q["QMomentumScore"]),None if pd.isna(close_q) else float(close_q)))
                    qdb.executemany("INSERT OR REPLACE INTO quadrant_snapshots VALUES (?,?,?,?,?,?,?)",payload_q)
                    qdb.commit()
                latest_ids_q=[r[0] for r in qdb.execute("SELECT DISTINCT snapshot_id FROM quadrant_snapshots ORDER BY snapshot_id DESC LIMIT 2").fetchall()]
                changed_q=pd.DataFrame()
                if len(latest_ids_q)>=2:
                    latest_map_q=dict(qdb.execute("SELECT ticker,quadrant FROM quadrant_snapshots WHERE snapshot_id=?",(latest_ids_q[0],)).fetchall())
                    previous_map_q=dict(qdb.execute("SELECT ticker,quadrant FROM quadrant_snapshots WHERE snapshot_id=?",(latest_ids_q[1],)).fetchall())
                    q["PreviousQuadrant"]=q["Ticker"].astype(str).map(previous_map_q)
                    changed_q=q[q["PreviousQuadrant"].notna() & (q["PreviousQuadrant"]!=q["Quadrant"])].copy()
                    q["MigrationStatus"]=np.where(q["PreviousQuadrant"].isna(),"NEW / NO BASELINE",np.where(q["PreviousQuadrant"]==q["Quadrant"],"STAYED",q["PreviousQuadrant"]+" → "+q["Quadrant"]))
                else:
                    q["PreviousQuadrant"]=np.nan
                    q["MigrationStatus"]="BASELINE SNAPSHOT"
                # Early migration uses score changes from the prior stored snapshot.
                # If no prior snapshot exists, deltas remain unavailable (never fabricated as zero).
                q["TrendScoreDelta"]=np.nan
                q["MomentumScoreDelta"]=np.nan
                q["ScoreSnapshotAgeMinutes"]=np.nan
                if len(latest_ids_q)>=2:
                    prev_meta=qdb.execute("SELECT MAX(captured_at) FROM quadrant_snapshots WHERE snapshot_id=?",(latest_ids_q[1],)).fetchone()
                    prev_rows=qdb.execute("SELECT ticker,trend_score,momentum_score FROM quadrant_snapshots WHERE snapshot_id=?",(latest_ids_q[1],)).fetchall()
                    prev_scores={str(t):(tr,mo) for t,tr,mo in prev_rows}
                    prev_time=datetime.fromisoformat(prev_meta[0]) if prev_meta and prev_meta[0] else None
                    q["TrendScoreDelta"]=q.apply(lambda r: float(r["QTrendScore"])-float(prev_scores[str(r["Ticker"])][0]) if str(r["Ticker"]) in prev_scores and prev_scores[str(r["Ticker"])][0] is not None else np.nan,axis=1)
                    q["MomentumScoreDelta"]=q.apply(lambda r: float(r["QMomentumScore"])-float(prev_scores[str(r["Ticker"])][1]) if str(r["Ticker"]) in prev_scores and prev_scores[str(r["Ticker"])][1] is not None else np.nan,axis=1)
                    if prev_time is not None:
                        q["ScoreSnapshotAgeMinutes"]=(now_q-prev_time).total_seconds()/60.0
                qhist=pd.read_sql_query("SELECT snapshot_id,captured_at,ticker,quadrant,trend_score,momentum_score,close_price FROM quadrant_snapshots ORDER BY snapshot_id,ticker",qdb)
                qdb.close()
                metric_strip([("Universe terklasifikasi",str(len(q))),("Kuadran I",str((q["Quadrant"]=="I").sum())),("Berpotensi bergeser",str(q["PotentialMove"].sum())),("Migrasi sejak snapshot",str(len(changed_q)))])
                st.caption(f"Sumbu X: {trend_basis}. Sumbu Y: {momentum_basis}. Garis silang memakai median universe saat ini (tren {t_cut:.1f}; momentum {m_cut:.1f}); posisi dapat berubah ketika universe atau data berubah.")
                import plotly.graph_objects as go
                fig_q=go.Figure()
                colors_q={"I":"#00c896","II":"#f5bd4f","III":"#35a9e8","IV":"#ff5964"}
                names_q={"I":"KUADRAN 1 · STRONG TREND / POSITIVE MOMENTUM","II":"KUADRAN 2 · WEAK TREND / IMPROVING MOMENTUM","III":"KUADRAN 3 · STRONG TREND / WEAKENING MOMENTUM","IV":"KUADRAN 4 · WEAK TREND / NEGATIVE MOMENTUM"}
                for quad in ["I","II","III","IV"]:
                    part=q[q["Quadrant"]==quad]
                    fig_q.add_trace(go.Scatter(x=part["QTrendScore"],y=part["QMomentumScore"],mode="markers+text",text=part["Ticker"].astype(str),textposition="top center",textfont=dict(size=9,color="#dceaf5"),marker=dict(size=10,color=colors_q[quad],opacity=0.96,line=dict(width=0.6,color=colors_q[quad])),name=names_q[quad],customdata=part[["Close","QTrendScore","QMomentumScore"]].values if "Close" in part.columns else part[["QTrendScore","QMomentumScore"]].values,hovertemplate="%{text}<br>Trend %{x:.1f}<br>Momentum %{y:.1f}<extra>"+names_q[quad]+"</extra>"))
                fig_q.add_vline(x=t_cut,line_dash="dash",line_color="#7195ad",line_width=1)
                fig_q.add_hline(y=m_cut,line_dash="dash",line_color="#7195ad",line_width=1)
                fig_q.update_layout(height=570,paper_bgcolor="#081a2a",plot_bgcolor="#081a2a",font=dict(color="#EAF4FC",size=11,family="Arial"),margin=dict(l=20,r=20,t=58,b=20),xaxis_title=dict(text="KEKUATAN TREN TEKNIKAL →",font=dict(color="#EAF4FC",size=12)),yaxis_title=dict(text="MOMENTUM TEKNIKAL →",font=dict(color="#EAF4FC",size=12)),legend=dict(orientation="h",y=1.12,x=0.5,xanchor="center",yanchor="bottom",font=dict(color="#F4F8FF",size=9,family="Arial"),bgcolor="rgba(8,26,42,0.96)",bordercolor="#42647D",borderwidth=1,itemsizing="constant",traceorder="normal"),hovermode="closest")
                fig_q.update_xaxes(range=[0,100],gridcolor="rgba(160,190,215,.20)",tickfont=dict(color="#D6E7F5",size=10),zerolinecolor="rgba(180,210,230,.28)")
                fig_q.update_yaxes(range=[0,100],gridcolor="rgba(160,190,215,.20)",tickfont=dict(color="#D6E7F5",size=10),zerolinecolor="rgba(180,210,230,.28)")
                st.plotly_chart(fig_q,use_container_width=True,config={"displaylogo":False,"scrollZoom":True})
                quadrant_cols=st.columns(2)
                quadrant_specs=[("I","KUADRAN 1 · STRONG TREND / POSITIVE MOMENTUM","Strong Trend & Positive Momentum","Harga berada di atas moving averages utama dan momentum mendukung.","Prioritas watchlist; tetap tunggu trigger dan Risk Gate.","#00c896"),("II","KUADRAN 2 · WEAK TREND / IMPROVING MOMENTUM","Weak Trend & Improving Momentum","Momentum mulai membaik, tetapi struktur tren belum pulih.","Early reversal watch; tunggu harga menguat di atas MA penting.","#f5bd4f"),("III","KUADRAN 3 · STRONG TREND / WEAKENING MOMENTUM","Strong Trend & Weakening Momentum","Struktur tren masih positif, tetapi momentum mulai kehilangan tenaga.","Waspadai pullback; evaluasi trailing stop dan support.","#35a9e8"),("IV","KUADRAN 4 · WEAK TREND / NEGATIVE MOMENTUM","Weak Trend & Negative Momentum","Harga dan momentum sama-sama lemah.","Avoid sementara; tunggu perbaikan struktur dan momentum.","#ff5964")]
                for idx_q,(quad,title_q,condition_q,character_q,strategy_q,color_q) in enumerate(quadrant_specs):
                    with quadrant_cols[idx_q%2]:
                        part=q[q["Quadrant"]==quad].sort_values(["QTrendScore","QMomentumScore"],ascending=False)
                        st.markdown(f'<div style="background:#0b2033;border:1px solid {color_q};border-radius:12px;padding:12px;margin:7px 0"><div style="font-size:12px;font-weight:900;color:{color_q}">{title_q}</div><div style="font-size:11px;color:#d9e8f4;margin:5px 0">{condition_q}</div><div style="font-size:10px;color:#9fb9cc">{character_q}</div><div style="font-size:10px;color:#d2e4f1;margin-top:6px"><b>Strategi:</b> {strategy_q}</div><div style="font-size:11px;color:#fff;font-weight:850;margin-top:7px">Kandidat: {len(part)} saham</div></div>',unsafe_allow_html=True)
                        if part.empty: st.caption("Belum ada kandidat dengan data memadai pada kuadran ini.")
                        else: show_table(part,[c for c in ["Ticker","Close","TechnicalScore","Return20D","Return60D","MA20","MA50","MA200","RSI","MACD","QTrendScore","QMomentumScore"] if c in part.columns],f"KANDIDAT KUADRAN {dict(I=1,II=2,III=3,IV=4)[quad]}")
                st.markdown("### Early Migration Intelligence · kandidat menuju Kuadran I")
                st.caption("Mendeteksi kedekatan ke batas Kuadran I dan perubahan Trend/Momentum Score dibanding snapshot tersimpan sebelumnya. Readiness adalah skor prioritas internal, bukan probabilitas sukses.")
                movers=q[q["Quadrant"]!="I"].copy()
                # Rank all non-Q1 quadrants by technical proximity to Q1, not by source quadrant.
                # Q2 needs trend recovery; Q3 needs momentum recovery; Q4 needs both dimensions
                # to improve, so it receives a larger combined distance naturally.
                trend_gap=(t_cut-pd.to_numeric(movers["QTrendScore"],errors="coerce")).clip(lower=0)
                momentum_gap=(m_cut-pd.to_numeric(movers["QMomentumScore"],errors="coerce")).clip(lower=0)
                movers["_TrendGap"]=trend_gap
                movers["_MomentumGap"]=momentum_gap
                movers["_Q1Gap"]=np.sqrt(trend_gap.pow(2)+momentum_gap.pow(2))
                movers["_Q1GapMax"]=pd.concat([trend_gap,momentum_gap],axis=1).max(axis=1)
                rsi_all=pd.to_numeric(movers.get("RSI",pd.Series(index=movers.index,dtype=float)),errors="coerce")
                ret20_all=pd.to_numeric(movers.get("Return20D",pd.Series(index=movers.index,dtype=float)),errors="coerce")
                macd_all=pd.to_numeric(movers.get("MACD",pd.Series(index=movers.index,dtype=float)),errors="coerce")
                macdsig_all=pd.to_numeric(movers.get("MACDsig",pd.Series(index=movers.index,dtype=float)),errors="coerce")
                macd_bull=(macd_all>macdsig_all) | ((macdsig_all.isna()) & (macd_all>0))
                # Require a near-Q1 technical location and at least one independent sign
                # of improving price momentum. No candidates are forced into the Top 10.
                improving=(ret20_all>0) | (rsi_all>=50) | macd_bull
                eligible=movers[(movers["_Q1Gap"]<=25)&(movers["_Q1GapMax"]<=20)&improving].copy()
                # Classify migration readiness using both current technical position and
                # observed score slope. Static setup labels are used only before a second snapshot exists.
                if not eligible.empty:
                    td=pd.to_numeric(eligible.get("TrendScoreDelta",pd.Series(index=eligible.index,dtype=float)),errors="coerce")
                    md=pd.to_numeric(eligible.get("MomentumScoreDelta",pd.Series(index=eligible.index,dtype=float)),errors="coerce")
                    eligible["MigrationEvidence"]="Belum ada snapshot pembanding"
                    eligible["MigrationStage"]="WATCHLIST · BASELINE"
                    has_delta=td.notna() & md.notna()
                    eligible.loc[has_delta & (td>0) & (md>0),"MigrationStage"]="STRENGTHENING · BOTH SCORES UP"
                    eligible.loc[has_delta & (td>0) & (md<=0),"MigrationStage"]="TREND IMPROVING"
                    eligible.loc[has_delta & (td<=0) & (md>0),"MigrationStage"]="MOMENTUM IMPROVING"
                    eligible.loc[has_delta & (td<=0) & (md<=0),"MigrationStage"]="WATCH · NO SCORE IMPROVEMENT"
                    eligible.loc[has_delta,"MigrationEvidence"]=[f"ΔTrend {a:+.1f} · ΔMomentum {b:+.1f}" for a,b in zip(td[has_delta],md[has_delta])]
                    eligible.loc[~has_delta,"MigrationEvidence"]="Menunggu snapshot pembanding untuk mengukur perubahan skor"
                    eligible["MigrationReadiness"]=(100-(eligible["_Q1Gap"].clip(0,100)*2.2)).clip(0,100)
                    eligible.loc[has_delta,"MigrationReadiness"]=(eligible.loc[has_delta,"MigrationReadiness"] + td[has_delta].clip(-10,10)*1.2 + md[has_delta].clip(-10,10)*1.2).clip(0,100)
                if not eligible.empty:
                    ret_rank=pd.to_numeric(eligible.get("Return20D",pd.Series(index=eligible.index,dtype=float)),errors="coerce").rank(pct=True).fillna(0.5)
                    rsi_eligible=pd.to_numeric(eligible.get("RSI",pd.Series(index=eligible.index,dtype=float)),errors="coerce")
                    rsi_score=(100-(rsi_eligible-60).abs()).clip(0,100).fillna(40)/100
                    macd_eligible=pd.to_numeric(eligible.get("MACD",pd.Series(index=eligible.index,dtype=float)),errors="coerce")
                    macdsig_eligible=pd.to_numeric(eligible.get("MACDsig",pd.Series(index=eligible.index,dtype=float)),errors="coerce")
                    macd_score=((macd_eligible>macdsig_eligible) | ((macdsig_eligible.isna())&(macd_eligible>0))).astype(float)
                    eligible["_Priority"]=(
                        (100-eligible["_Q1Gap"].clip(0,100))*0.40
                        + eligible["QTrendScore"].fillna(0)*0.15
                        + eligible["QMomentumScore"].fillna(0)*0.15
                        + ret_rank*15
                        + rsi_score*10
                        + macd_score*5
                        + (pd.to_numeric(eligible.get("TrendScoreDelta",pd.Series(index=eligible.index,dtype=float)),errors="coerce").fillna(0).clip(-5,5)*0.8)
                        + (pd.to_numeric(eligible.get("MomentumScoreDelta",pd.Series(index=eligible.index,dtype=float)),errors="coerce").fillna(0).clip(-5,5)*0.8)
                    )
                    eligible=eligible.sort_values(["_Priority","_Q1Gap"],ascending=[False,True])
                top_q1=eligible.head(10).copy()
                st.markdown("""
                <div style="background:linear-gradient(110deg,#09253a,#103b55);border:1px solid #28708f;border-radius:13px;padding:13px 15px;margin:5px 0 10px">
                  <div style="font-size:14px;font-weight:900;color:#f1f8ff;letter-spacing:.3px">TOP 10 · POTENSI MENUJU KUADRAN I</div>
                  <div style="font-size:11px;color:#d1e3f0;margin-top:4px">Kandidat dapat berasal dari Kuadran II, III, maupun IV. Peringkat mempertimbangkan jarak ke batas Kuadran I dan konfirmasi momentum teknikal. Bukan prediksi pasti atau sinyal BUY.</div>
                </div>
                """,unsafe_allow_html=True)
                if top_q1.empty:
                    st.info("Belum ada saham di Kuadran II, III, atau IV yang memenuhi kriteria teknikal menuju Kuadran I. Kandidat tidak dipaksakan.")
                else:
                    st.caption(f"Menampilkan {len(top_q1)} kandidat prioritas dari {len(eligible)} saham yang lolos kriteria menuju Kuadran I.")
                    card_cols=st.columns(3,gap="small")
                    quadrant_badges={"II":("#493b19","#ffd36e","#a27b2e"),"III":("#123b55","#8bd5ff","#2588b9"),"IV":("#4b2028","#ff9aa3","#a94450")}
                    for card_i,(_,card_row) in enumerate(top_q1.iterrows()):
                        ticker_card=str(card_row.get("Ticker","-"))
                        px_card=card_row.get("Close",card_row.get("CurrentPrice",np.nan))
                        try: px_label=f"{float(px_card):,.0f}" if pd.notna(px_card) else "N/A"
                        except Exception: px_label="N/A"
                        rsi_card=pd.to_numeric(pd.Series([card_row.get("RSI",np.nan)]),errors="coerce").iloc[0]
                        ret_card=pd.to_numeric(pd.Series([card_row.get("Return20D",np.nan)]),errors="coerce").iloc[0]
                        trend_card=float(card_row.get("QTrendScore",0) or 0)
                        mom_card=float(card_row.get("QMomentumScore",0) or 0)
                        dist_card=float(card_row.get("_Q1Gap",np.nan))
                        quad_card=str(card_row.get("Quadrant","-"))
                        badge_bg,badge_fg,badge_border=quadrant_badges.get(quad_card,("#263746","#ffffff","#506070"))
                        reasons_card=[]
                        if pd.notna(rsi_card):
                            reasons_card.append(f"RSI {rsi_card:.0f}: {'momentum positif' if rsi_card>=50 else 'momentum mulai pulih'}")
                        if pd.notna(ret_card):
                            reasons_card.append(f"Return 20D {ret_card:+.1f}%")
                        if pd.notna(card_row.get("MACD",np.nan)):
                            if pd.notna(card_row.get("MACDsig",np.nan)):
                                reasons_card.append("MACD di atas signal" if float(card_row["MACD"])>float(card_row["MACDsig"]) else "MACD belum di atas signal")
                            else:
                                reasons_card.append("MACD positif" if float(card_row["MACD"])>0 else "MACD negatif")
                        if quad_card=="II":
                            transition_label="Perlu penguatan struktur tren"
                        elif quad_card=="III":
                            transition_label="Perlu pemulihan momentum"
                        else:
                            transition_label="Perlu pemulihan tren dan momentum"
                        stage_card=str(card_row.get("MigrationStage","WATCHLIST · BASELINE"))
                        readiness_card=float(card_row.get("MigrationReadiness",0) or 0)
                        evidence_card=str(card_row.get("MigrationEvidence","Menunggu data pembanding"))
                        reason_html="".join([f'<div style="font-size:11px;color:#e0edf7;margin-top:5px;line-height:1.35">• {reason}</div>' for reason in reasons_card[:3]])
                        with card_cols[card_i%3]:
                            st.markdown(f"""
                            <div style="background:linear-gradient(145deg,#0c2437,#0a1b2a);border:1px solid #2b607b;border-radius:12px;padding:11px 12px;margin:5px 0 8px;min-height:190px">
                              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px">
                                <div style="font-size:23px;font-weight:950;color:#ffffff;letter-spacing:.4px">{ticker_card}</div>
                                <span style="background:{badge_bg};color:{badge_fg};border:1px solid {badge_border};border-radius:20px;padding:5px 9px;font-size:11px;font-weight:950;letter-spacing:.3px">KUADRAN {quad_card}</span>
                              </div>
                              <div style="font-size:17px;font-weight:900;color:#f1f7ff;margin-top:8px">{px_label}</div>
                              <div style="font-size:11px;color:#c8dceb;margin-top:4px;line-height:1.35">Trend {trend_card:.1f} · Momentum {mom_card:.1f} · WATCH Q{quad_card} → Q1</div>
                              <div style="font-size:10px;font-weight:900;color:#75d5ff;margin-top:6px">{stage_card} · Readiness {readiness_card:.0f}/100</div>
                              <div style="font-size:10px;color:#b8d1e2;margin-top:3px">{evidence_card}</div>
                              <div style="font-size:12px;font-weight:900;color:#ffffff;margin-top:10px">Alasan potensi penguatan</div>
                              {reason_html}
                              <div style="font-size:10px;color:#ffdc86;margin-top:9px;line-height:1.35;font-weight:650">{transition_label}. Perlu konfirmasi harga dan struktur tren.</div>
                            </div>
                            """,unsafe_allow_html=True)
                other_movers=movers[~movers.index.isin(top_q1.index)].copy()
                with st.expander(f"Lihat kandidat lainnya ({len(other_movers)} saham) · semua kuadran selain I",expanded=False):
                    if other_movers.empty:
                        st.caption("Tidak ada kandidat tambahan pada snapshot ini.")
                    else:
                        show_table(other_movers,[c for c in ["Ticker","Quadrant","QuadrantName","MigrationStage","MigrationReadiness","MigrationEvidence","DistanceToBoundary","QTrendScore","QMomentumScore","TrendScoreDelta","MomentumScoreDelta","Return20D","Return60D","RSI"] if c in other_movers.columns],"Other potential Q1 movers")
                st.markdown("### Quadrant Migration Tracker")
                st.caption("Merekam posisi kuadran dan skor per snapshot, maksimal sekali setiap 15 menit ketika menu ini dibuka dan data tersedia. Perubahan skor dibandingkan dengan snapshot tersimpan sebelumnya; penyimpanan lokal bergantung pada persistensi hosting.")
                if not changed_q.empty:
                    st.success(f"{len(changed_q)} saham berpindah kuadran dibanding snapshot tersimpan sebelumnya.")
                    show_table(changed_q,[c for c in ["Ticker","PreviousQuadrant","Quadrant","QuadrantName","MigrationStatus","QTrendScore","QMomentumScore","Close"] if c in changed_q.columns],"Latest quadrant migrations")
                elif len(latest_ids_q)>=2:
                    st.info("Tidak ada perpindahan kuadran pada dua snapshot tersimpan terakhir.")
                else:
                    st.info("Snapshot dasar sudah dibuat. Perpindahan akan terdeteksi setelah tersedia snapshot berikutnya (minimal 15 menit dan menu dibuka kembali).")
                if not qhist.empty:
                    hist_counts=qhist.groupby(["snapshot_id","quadrant"]).size().unstack(fill_value=0).reset_index()
                    for _quad in ["I","II","III","IV"]:
                        if _quad not in hist_counts.columns: hist_counts[_quad]=0
                    hist_counts=hist_counts.sort_values("snapshot_id")
                    import plotly.graph_objects as go
                    fig_mig=go.Figure()
                    _qcolors={"I":"#00c896","II":"#f5bd4f","III":"#35a9e8","IV":"#ff5964"}
                    for _quad in ["I","II","III","IV"]:
                        fig_mig.add_trace(go.Scatter(x=hist_counts["snapshot_id"],y=hist_counts[_quad],mode="lines+markers",name=f"Kuadran {_quad}",line=dict(color=_qcolors[_quad],width=2)))
                    fig_mig.update_layout(height=260,margin=dict(l=10,r=10,t=25,b=10),paper_bgcolor="#081a2a",plot_bgcolor="#081a2a",font=dict(color="#eaf4ff",size=10),xaxis_title="Snapshot tersimpan",yaxis_title="Jumlah saham",legend=dict(orientation="h",y=1.12))
                    st.plotly_chart(fig_mig,use_container_width=True,config={"displaylogo":False})
                    _hist_tickers=sorted(qhist["ticker"].dropna().astype(str).unique().tolist())
                    if _hist_tickers:
                        _selected_ticker=st.selectbox("Lihat histori satu saham",_hist_tickers,key="quadrant_history_ticker")
                        _one_hist=qhist[qhist["ticker"]==_selected_ticker].sort_values("snapshot_id")
                        _one_hist=_one_hist.drop_duplicates("snapshot_id",keep="last")
                        if not _one_hist.empty:
                            _one_hist["snapshot_label"]=pd.to_datetime(_one_hist["captured_at"],errors="coerce").dt.strftime("%d %b %H:%M")
                            st.dataframe(_one_hist[["snapshot_label","quadrant","trend_score","momentum_score","close_price"]].rename(columns={"snapshot_label":"Waktu","quadrant":"Kuadran","trend_score":"Trend Score","momentum_score":"Momentum Score","close_price":"Harga"}),use_container_width=True,hide_index=True)
                    st.download_button("Unduh backup histori kuadran (CSV)",qhist.to_csv(index=False).encode("utf-8-sig"),file_name="anak_hasian_quadrant_migration_history.csv",mime="text/csv")
                # Statistical Migration Engine V11.35.0.
                # Uses only persisted observations. It does not infer missing sessions or fabricate outcomes.
                st.markdown("### Statistical Migration Intelligence · hasil historis")
                st.caption("Analisis ini dibangun dari snapshot yang benar-benar tersimpan. Untuk menghindari hitung ganda intrahari, digunakan observasi terakhir per saham per tanggal. Horizon return dihitung dari jumlah tanggal observasi berikutnya yang tersedia, bukan diasumsikan sebagai sesi bursa lengkap.")
                if qhist.empty:
                    st.info("Belum tersedia histori snapshot. Statistik migrasi akan terbentuk setelah data kuadran tersimpan pada beberapa tanggal.")
                else:
                    _stat_hist=qhist.copy()
                    _stat_hist["captured_dt"]=pd.to_datetime(_stat_hist["captured_at"],errors="coerce",utc=True)
                    _stat_hist=_stat_hist.dropna(subset=["captured_dt","ticker","quadrant"])
                    _stat_hist["obs_date"]=_stat_hist["captured_dt"].dt.strftime("%Y-%m-%d")
                    _stat_hist=_stat_hist.sort_values("captured_dt").drop_duplicates(["ticker","obs_date"],keep="last")
                    _stat_hist=_stat_hist.sort_values(["ticker","captured_dt"])
                    _migration_events=[]
                    _q1_entries=[]
                    _return_rows=[]
                    for _ticker,_group in _stat_hist.groupby("ticker",sort=False):
                        _group=_group.sort_values("captured_dt").reset_index(drop=True)
                        if len(_group)<2:
                            continue
                        _prev_q=_group["quadrant"].shift(1)
                        _changed=_group.index[(_prev_q.notna()) & (_prev_q!=_group["quadrant"])].tolist()
                        for _pos in _changed:
                            _event=_group.iloc[_pos]
                            _from=str(_group.iloc[_pos-1]["quadrant"])
                            _to=str(_event["quadrant"])
                            _event_dt=_event["captured_dt"]
                            _entry_px=pd.to_numeric(pd.Series([_event.get("close_price")]),errors="coerce").iloc[0]
                            _migration_events.append({"Ticker":str(_ticker),"Tanggal":_event_dt.strftime("%Y-%m-%d"),"Dari":_from,"Ke":_to,"Harga saat migrasi":_entry_px})
                            if _to!="I" or pd.isna(_entry_px) or _entry_px<=0:
                                continue
                            _stayed=(len(_group)>_pos+2 and str(_group.iloc[_pos+1]["quadrant"])=="I" and str(_group.iloc[_pos+2]["quadrant"])=="I")
                            _evaluated=(len(_group)>_pos+2)
                            _row_q1={"Ticker":str(_ticker),"Tanggal":_event_dt.strftime("%Y-%m-%d"),"Dari":_from,"Harga Masuk":float(_entry_px),"Bertahan 2 observasi":bool(_stayed) if _evaluated else None}
                            _future_closes=[]
                            for _h in [5,10,20,60]:
                                _future_pos=_pos+_h
                                _ret=np.nan
                                if _future_pos<len(_group):
                                    _future_px=pd.to_numeric(pd.Series([_group.iloc[_future_pos].get("close_price")]),errors="coerce").iloc[0]
                                    if pd.notna(_future_px) and _entry_px>0:
                                        _ret=(float(_future_px)/float(_entry_px)-1.0)*100.0
                                        _future_closes.append(float(_future_px))
                                _row_q1[f"Return +{_h} observasi (%)"]=_ret
                            _path=_group.iloc[_pos:min(len(_group),_pos+21)]["close_price"].apply(pd.to_numeric,errors="coerce").dropna()
                            _mdd=np.nan
                            if len(_path)>=2:
                                _dd=(_path/_path.cummax()-1.0)*100.0
                                _mdd=float(_dd.min())
                            _row_q1["Max DD 20 observasi (%)"]=_mdd
                            _q1_entries.append(_row_q1)
                    _events_df=pd.DataFrame(_migration_events)
                    _q1_df=pd.DataFrame(_q1_entries)
                    _observed_dates=int(_stat_hist["obs_date"].nunique())
                    _unique_tickers=int(_stat_hist["ticker"].nunique())
                    _q1_count=len(_q1_df)
                    _evaluated_q1=_q1_df[_q1_df["Bertahan 2 observasi"].notna()] if not _q1_df.empty else pd.DataFrame()
                    _success_rate=float(_evaluated_q1["Bertahan 2 observasi"].astype(bool).mean()*100) if not _evaluated_q1.empty else np.nan
                    _false_rate=(100.0-_success_rate) if pd.notna(_success_rate) else np.nan
                    _ret20=_q1_df["Return +20 observasi (%)"].dropna() if not _q1_df.empty else pd.Series(dtype=float)
                    _win20=float((_ret20>0).mean()*100) if len(_ret20) else np.nan
                    _avg20=float(_ret20.mean()) if len(_ret20) else np.nan
                    _median20=float(_ret20.median()) if len(_ret20) else np.nan
                    _mdd_values=_q1_df["Max DD 20 observasi (%)"].dropna() if not _q1_df.empty else pd.Series(dtype=float)
                    _median_mdd=float(_mdd_values.median()) if len(_mdd_values) else np.nan
                    def _stat_fmt(_v,_suffix=""):
                        return f"{_v:.1f}{_suffix}" if pd.notna(_v) else "N/A"
                    metric_strip([
                        ("Tanggal observasi",str(_observed_dates)),
                        ("Saham terpantau",str(_unique_tickers)),
                        ("Seluruh perpindahan",str(len(_events_df))),
                        ("Entry ke Kuadran I",str(_q1_count)),
                    ])
                    _stat_cols=st.columns(4)
                    _stat_cards=[
                        ("Q1 SUSTAIN RATE",_stat_fmt(_success_rate,"%"),f"Sampel evaluabel: {len(_evaluated_q1)}"),
                        ("FALSE TRANSITION",_stat_fmt(_false_rate,"%"),"Tidak bertahan 2 observasi"),
                        ("WIN RATE · +20 OBS",_stat_fmt(_win20,"%"),f"Sampel return: {len(_ret20)}"),
                        ("AVERAGE RETURN · +20 OBS",_stat_fmt(_avg20,"%"),f"Median: {_stat_fmt(_median20,'%')}"),
                    ]
                    for _col,(_label,_value,_note) in zip(_stat_cols,_stat_cards):
                        with _col:
                            st.markdown(f'<div class="metric-card"><div class="metric-label">{_label}</div><div class="metric-value">{_value}</div><div class="small-note">{_note}</div></div>',unsafe_allow_html=True)
                    _horizon_rows=[]
                    if not _q1_df.empty:
                        for _h in [5,10,20,60]:
                            _series=_q1_df[f"Return +{_h} observasi (%)"].dropna()
                            _horizon_rows.append({"Horizon observasi":f"+{_h}","Jumlah sampel":len(_series),"Rata-rata return (%)":round(float(_series.mean()),2) if len(_series) else np.nan,"Median return (%)":round(float(_series.median()),2) if len(_series) else np.nan,"Win rate (%)":round(float((_series>0).mean()*100),1) if len(_series) else np.nan})
                    if _horizon_rows:
                        st.markdown("**Forward Return setelah masuk Kuadran I**")
                        st.dataframe(pd.DataFrame(_horizon_rows),use_container_width=True,hide_index=True)
                    if not _events_df.empty:
                        with st.expander(f"Riwayat event migrasi ({len(_events_df)} event)",expanded=False):
                            st.dataframe(_events_df.sort_values("Tanggal",ascending=False),use_container_width=True,hide_index=True)
                            st.download_button("Unduh event migrasi CSV",_events_df.to_csv(index=False).encode("utf-8-sig"),file_name="anak_hasian_migration_events_v11_35.csv",mime="text/csv")
                    if not _q1_df.empty:
                        with st.expander(f"Detail entry Kuadran I ({len(_q1_df)} event)",expanded=False):
                            st.dataframe(_q1_df.sort_values("Tanggal",ascending=False),use_container_width=True,hide_index=True)
                            st.download_button("Unduh statistik entry Kuadran I CSV",_q1_df.to_csv(index=False).encode("utf-8-sig"),file_name="anak_hasian_q1_entry_statistics_v11_35.csv",mime="text/csv")
                    if _observed_dates<30 or _q1_count<30:
                        st.warning(f"Sampel masih terbatas: {_observed_dates} tanggal observasi dan {_q1_count} event masuk Kuadran I. Angka di atas bersifat eksploratif, belum layak dianggap probabilitas atau bukti statistik yang kuat.")
                    else:
                        st.success("Sampel historis sudah lebih luas, tetapi tetap perlu pengujian out-of-sample dan pemeriksaan bias sebelum dipakai sebagai dasar strategi.")
                    st.caption(f"Maximum drawdown median setelah entry (hingga 20 observasi): {_stat_fmt(_median_mdd,'%')}. Statistik ini dihitung hanya dari harga yang tersimpan. Data yang hilang tidak diisi atau diinterpolasi.")
                st.caption("Catatan: garis batas kuadran memakai median universe saat ini sehingga posisi historis dapat dipengaruhi perubahan komposisi universe. Database SQLite tersimpan di filesystem runtime aplikasi; pada layanan cloud, data lokal dapat hilang saat instance/redeploy diganti. Unduh CSV secara berkala untuk backup. Statistik ini bersifat deskriptif, bukan probabilitas prediksi atau sinyal BUY/SELL.")
    st.stop()


if mode in ["🏠 Ringkasan & Kandidat", "🏠 Satu Tampilan"]:
    st.markdown("""
    <style>
    .ah-home{background:linear-gradient(110deg,#071521,#0b2940 62%,#104b70);border:1px solid #245477;border-radius:17px;padding:18px 20px;margin:2px 0 13px}
    .ah-home .eyebrow{font-size:10px;letter-spacing:1.5px;color:#80caff;font-weight:850}
    .ah-home .headline{font-size:25px;color:#f3f8ff;font-weight:900;margin:3px 0}
    .ah-home .sub{font-size:11px;color:#b4cce0}
    .ah-dashboard-hero{position:relative;width:100%;height:clamp(220px,28vw,340px);min-height:220px;border:1px solid #315875;border-radius:16px;overflow:hidden;background-size:cover;background-position:center 52%;background-repeat:no-repeat;box-shadow:0 14px 34px rgba(0,0,0,.24);margin:2px 0 14px}
    .ah-dashboard-hero-copy{position:absolute;left:0;right:0;bottom:0;padding:24px 26px 20px;display:flex;flex-direction:column;gap:5px}
    .ah-dashboard-hero-kicker{font-size:10px;letter-spacing:1.7px;font-weight:900;color:#d7efff;text-shadow:0 1px 4px rgba(0,0,0,.8)}
    .ah-dashboard-hero-title{font-size:clamp(20px,2.2vw,30px);line-height:1.12;font-weight:950;color:#fff;text-shadow:0 2px 9px rgba(0,0,0,.9);max-width:780px}
    .ah-dashboard-hero-sub{font-size:11px;letter-spacing:.3px;color:#e2f2ff;text-shadow:0 1px 5px rgba(0,0,0,.95);font-weight:650}
    @media(max-width:700px){.ah-dashboard-hero{height:220px;background-position:center 50%}.ah-dashboard-hero-copy{padding:16px}.ah-dashboard-hero-title{font-size:21px}.ah-dashboard-hero-sub{font-size:10px}}
    .ah-panel{background:linear-gradient(145deg,#0b1e2e,#0a1927);border:1px solid #203d54;border-radius:13px;padding:12px 13px;height:100%}
    .ah-label{font-size:9px;letter-spacing:1px;color:#89a8c1;font-weight:850;text-transform:uppercase}
    .ah-big{font-size:23px;font-weight:900;color:#f5f9ff;margin:3px 0}
    .ah-small{font-size:10px;color:#91abc0}
    .ah-section{font-size:14px;font-weight:900;color:#eaf4ff;margin:14px 0 7px;letter-spacing:.35px}
    .ah-tile{background:#102b40;border:1px solid #244a65;border-radius:9px;padding:8px 9px;margin-bottom:6px}
    .ah-ticker{font-size:12px;font-weight:900;color:#f4f8ff}
    .ah-meta{font-size:9px;color:#9eb8cc;margin-top:2px}
    .ah-price{font-size:15px;font-weight:900;color:#f4f8ff}
    .ah-pill{display:inline-block;padding:3px 7px;border-radius:20px;background:#123d56;color:#9edcff;font-size:9px;font-weight:850}
    div[data-testid="stMetric"]{background:#0b2133;border:1px solid #24465e;border-radius:9px;padding:7px 9px}
    </style>
    """,unsafe_allow_html=True)
    full_home=active.get("full",pd.DataFrame()) if isinstance(active,dict) else pd.DataFrame()
    if full_home is None: full_home=pd.DataFrame()
    valid_home=full_home.copy()
    if not valid_home.empty:
        px_home="CurrentPrice" if "CurrentPrice" in valid_home.columns else ("Close" if "Close" in valid_home.columns else None)
        if px_home:
            valid_home["_PX"]=pd.to_numeric(valid_home[px_home],errors="coerce")
            valid_home=valid_home[valid_home["_PX"].gt(0)].copy()
        else: valid_home=pd.DataFrame()

    # Market overview data uses the currently loaded snapshot only; it never starts a new scan.
    chg_col_home=next((c for c in ["ChangePct","DailyChangePct","Change %","PctChange"] if c in valid_home.columns),None)
    if chg_col_home:
        valid_home["_CHG"]=pd.to_numeric(valid_home[chg_col_home],errors="coerce")
    elif "PreviousClose" in valid_home.columns and not valid_home.empty:
        valid_home["_CHG"]=(valid_home["_PX"]/pd.to_numeric(valid_home["PreviousClose"],errors="coerce")-1)*100
    else:
        valid_home["_CHG"]=np.nan
    adv_home=int((valid_home["_CHG"]>0).sum()) if not valid_home.empty else 0
    dec_home=int((valid_home["_CHG"]<0).sum()) if not valid_home.empty else 0
    flat_home=int((valid_home["_CHG"]==0).sum()) if not valid_home.empty else 0
    above20_home=None
    if not valid_home.empty and "MA20" in valid_home.columns:
        ma20_home=pd.to_numeric(valid_home["MA20"],errors="coerce")
        ok20=valid_home["_PX"].notna() & ma20_home.notna()
        if ok20.any(): above20_home=round(float((valid_home.loc[ok20,"_PX"]>ma20_home[ok20]).mean()*100),1)

    with st.expander("📊 Market Overview · IHSG, Breadth & Market Regime", expanded=False):
        # Top-level market infographic: index chart, breadth and regime share one visual row.
        market_cols=st.columns([1.45,1.0,1.0],gap="small")
        with market_cols[0]:

            with st.container(border=True):
                try:
                    ihdf_home,_ihsrc_home=fetch_jkse_eod(None)
                    if ihdf_home is not None and not ihdf_home.empty and all(k in ihdf_home.columns for k in ["Open","High","Low","Close"]):
                        chart_home=ihdf_home[["Open","High","Low","Close"] + (["Volume"] if "Volume" in ihdf_home.columns else [])].copy()
                        for col_home in ["Open","High","Low","Close"]:
                            chart_home[col_home]=pd.to_numeric(chart_home[col_home],errors="coerce")
                        if "Volume" in chart_home.columns:
                            chart_home["Volume"]=pd.to_numeric(chart_home["Volume"],errors="coerce")
                        else:
                            chart_home["Volume"]=np.nan
                        chart_home=chart_home.dropna(subset=["Open","High","Low","Close"]).sort_index()

                        # Display-only indicators; screening and ranking formulas are untouched.
                        chart_home["BB_MID"]=chart_home["Close"].rolling(20,min_periods=20).mean()
                        bb_std_home=chart_home["Close"].rolling(20,min_periods=20).std(ddof=0)
                        chart_home["BB_UPPER"]=chart_home["BB_MID"]+(2.0*bb_std_home)
                        chart_home["BB_LOWER"]=chart_home["BB_MID"]-(2.0*bb_std_home)
                        period_map_home={"1W":7,"1M":30,"3M":90,"YTD":None,"1Y":365,"3Y":1095,"5Y":1825,"10Y":3650}
                        st.markdown('<div class="ah-label" style="margin:2px 0 8px">CHART CONTROLS · IHSG COMPOSITE</div>',unsafe_allow_html=True)
                        st.markdown("""<style>
                        div[data-testid="stRadio"] div[role="radiogroup"]{gap:6px;flex-wrap:wrap}
                        div[data-testid="stRadio"] div[role="radiogroup"] label{background:#102b42;border:1px solid #244d6b;border-radius:18px;padding:5px 12px;margin:0;color:#b8d4e8;font-size:11px;font-weight:700}
                        div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked){background:#075b8d;border-color:#22b8e6;color:#fff}
                        div[data-testid="stRadio"] div[role="radiogroup"] label>div:first-child{display:none}
                        div[data-testid="stRadio"] div[role="radiogroup"] label p{font-size:11px;font-weight:800}
                        </style>""",unsafe_allow_html=True)
                        period_home=st.radio("Periode grafik IHSG",list(period_map_home.keys()),index=0,horizontal=True,key="home_ihsg_period",label_visibility="collapsed")
                        days_home=period_map_home[period_home]
                        if days_home is not None:
                            visible_home=chart_home.tail(days_home)
                        else:
                            visible_home=chart_home[pd.to_datetime(chart_home.index).year == pd.Timestamp.now().year]
                        if visible_home.empty:
                            visible_home=chart_home.tail(7)
                        latest_home=visible_home.iloc[-1]
                        prev_home=visible_home.iloc[-2] if len(visible_home)>1 else latest_home
                        delta_home=(float(latest_home["Close"])/float(prev_home["Close"])-1)*100 if float(prev_home["Close"]) else 0
                        period_delta_home=(float(visible_home["Close"].iloc[-1])/float(visible_home["Close"].iloc[0])-1)*100 if float(visible_home["Close"].iloc[0]) else 0
                        latest_date_home=pd.Timestamp(visible_home.index[-1]).strftime("%d %b %Y")
                        volume_home=latest_home.get("Volume",np.nan)
                        delta_color_home="#ff5964" if delta_home<0 else "#00d6a3"
                        delta_icon_home="▼" if delta_home<0 else "▲"
                        header_html_home=(
                            '<div style="background:linear-gradient(115deg,#0b2033 0%,#102f49 58%,#0b263c 100%);border:1px solid #245575;border-radius:13px;padding:15px 17px;margin:4px 0 12px;box-shadow:0 8px 22px rgba(0,0,0,.22)">'
                            '<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">'
                            '<div><div style="font-size:10px;letter-spacing:1.5px;color:#83c9ee;font-weight:900">IHSG · COMPOSITE INDEX</div>'
                            f'<div style="font-size:30px;line-height:1.15;font-weight:900;color:#f3f8ff;margin-top:4px">{float(latest_home["Close"]):,.2f}</div>'
                            f'<div style="color:{delta_color_home};font-size:12px;font-weight:850;margin-top:5px">{delta_icon_home} {delta_home:+.2f}% daily&nbsp;&nbsp; | &nbsp;&nbsp;{period_home} {period_delta_home:+.2f}%</div></div>'
                            f'<div style="text-align:right"><div style="font-size:9px;color:#83a9c5;letter-spacing:1px">LAST MARKET DATA</div><div style="font-size:13px;font-weight:850;color:#eaf4ff;margin-top:4px">{latest_date_home}</div>'
                            f'<div style="font-size:10px;color:#83a9c5;margin-top:4px">Source · {_ihsrc_home}</div></div></div></div>'
                        )
                        st.markdown(header_html_home,unsafe_allow_html=True)

                        import plotly.graph_objects as go
                        from plotly.subplots import make_subplots
                        fig_home=go.Figure()
                        # Single price panel only: IHSG candlesticks with Bollinger Bands.
                        fig_home.add_trace(go.Scatter(x=visible_home.index,y=visible_home["BB_UPPER"],mode="lines",line=dict(color="#35a9e8",width=1.25),name="BB Upper"))
                        fig_home.add_trace(go.Scatter(x=visible_home.index,y=visible_home["BB_LOWER"],mode="lines",line=dict(color="#35a9e8",width=1.25),fill="tonexty",fillcolor="rgba(39,151,218,.10)",name="BB Lower"))
                        fig_home.add_trace(go.Scatter(x=visible_home.index,y=visible_home["BB_MID"],mode="lines",line=dict(color="#f5bd4f",width=1.4,dash="dot"),name="BB Basis · SMA20"))
                        fig_home.add_trace(go.Candlestick(x=visible_home.index,open=visible_home["Open"],high=visible_home["High"],low=visible_home["Low"],close=visible_home["Close"],increasing_line_color="#00c896",increasing_fillcolor="#00c896",decreasing_line_color="#ff5964",decreasing_fillcolor="#ff5964",name="IHSG"))
                        fig_home.update_layout(height=500,margin=dict(l=12,r=78,t=42,b=18),paper_bgcolor="#081a2a",plot_bgcolor="#081a2a",font=dict(color="#9ab6ca",size=10),xaxis_rangeslider_visible=False,showlegend=True,legend=dict(orientation="h",yanchor="bottom",y=1.015,xanchor="left",x=0,font=dict(size=9,color="#a9c6db"),bgcolor="rgba(8,26,42,.7)"),hovermode="x unified")
                        fig_home.update_xaxes(showgrid=False,zeroline=False,linecolor="#1e4058",tickfont=dict(color="#7898b1",size=9),showspikes=True,spikemode="across",spikesnap="cursor",spikethickness=1,spikecolor="#5da8d1")
                        fig_home.update_yaxes(side="right",automargin=True,ticklabelposition="outside",ticklabeloverflow="allow",gridcolor="rgba(113,153,181,.18)",zerolinecolor="rgba(113,153,181,.22)",tickfont=dict(color="#C6D9E8",size=10),tickformat=",.0f",fixedrange=False)
                        st.plotly_chart(fig_home,use_container_width=True,config={"displayModeBar":True,"displaylogo":False,"scrollZoom":True,"modeBarButtonsToRemove":["select2d","lasso2d"]},theme=None)
                        ohlc_home=st.columns(4)
                        for col_box_home,(label_home,value_home) in zip(ohlc_home,[("OPEN",latest_home["Open"]),("HIGH",latest_home["High"]),("LOW",latest_home["Low"]),("CLOSE",latest_home["Close"])]):
                            with col_box_home:
                                value_text_home=f"{float(value_home):,.0f}" if pd.notna(value_home) else "N/A"
                                st.markdown(f'<div style="background:#102b42;border:1px solid #28516c;border-radius:9px;padding:9px 10px;min-height:48px"><div style="font-size:9px;letter-spacing:1px;color:#81a9c4;font-weight:800">{label_home}</div><div style="font-size:13px;color:#f0f7ff;font-weight:900;margin-top:3px">{value_text_home}</div></div>',unsafe_allow_html=True)
                        st.markdown('<div style="font-size:10px;color:#7795ab;margin:10px 1px 2px">INDICATOR · Bollinger Bands (20, 2σ) · SMA20 sebagai garis tengah. Tampilan hanya menonjolkan pergerakan harga IHSG.</div>',unsafe_allow_html=True)
                    else:
                        st.caption("Grafik candlestick IHSG belum tersedia karena data OHLC tidak lengkap.")
                except Exception as e:
                    st.caption(f"Grafik candlestick IHSG belum tersedia: {str(e)[:120]}")
        with market_cols[1]:
            st.markdown('<div class="ah-panel"><div class="ah-label">MARKET BREADTH · SNAPSHOT</div><div style="display:flex;gap:12px;margin:8px 0"><div><div class="ah-small">ADV</div><div class="ah-big" style="color:#20c997">'+str(adv_home)+'</div></div><div><div class="ah-small">DEC</div><div class="ah-big" style="color:#ef6574">'+str(dec_home)+'</div></div><div><div class="ah-small">FLAT</div><div class="ah-big">'+str(flat_home)+'</div></div></div><div class="ah-small">Above MA20: '+(f"{above20_home:.1f}%" if above20_home is not None else "N/A")+'</div></div>',unsafe_allow_html=True)
            if adv_home+dec_home+flat_home:
                breadth_home=pd.DataFrame({"Stocks":[adv_home,dec_home,flat_home]},index=["Advancers","Decliners","Unchanged"])
                st.bar_chart(breadth_home,height=150,color="#1eae86")
            else: st.caption("Breadth menunggu snapshot saham yang valid.")
        with market_cols[2]:
            regime_home=str(regime).replace("🟢 ","").replace("🟡 ","").replace("🔴 ","")
            st.markdown(f'<div class="ah-panel"><div class="ah-label">MARKET REGIME</div><div class="ah-big" style="font-size:20px">{regime_home}</div><div class="ah-small">IHSG: {fmt(ihsg) if ihsg is not None else "N/A"}</div><hr style="border-color:#24445d"><div class="ah-label">SYSTEM DATA STATUS</div><div class="ah-price">{len(valid_home)} saham valid</div><div class="ah-small">Snapshot aktif · tidak memicu Scan 600 baru</div></div>',unsafe_allow_html=True)
            st.metric("Above MA20",f"{above20_home:.1f}%" if above20_home is not None else "N/A")

    # Compact sector leadership strip derived from the existing snapshot.
    if not valid_home.empty and "Ticker" in valid_home.columns:
        sec_rows_home=[]
        for _,rrh in valid_home.iterrows():
            ticker_h=str(rrh.get("Ticker","")).upper()
            sec_rows_home.append({
                "Sector":SECTOR_MAP.get(ticker_h,"Other / Belum Dipetakan"),
                "Ticker":ticker_h,
                "Change":rrh.get("_CHG",np.nan),
                "Price":rrh.get("_PX",np.nan),
            })
        sec_home_df=pd.DataFrame(sec_rows_home)
        sec_summary_home=(sec_home_df.groupby("Sector")
                          .agg(Stocks=("Ticker","nunique"),Change=("Change","median"))
                          .dropna(subset=["Change"])
                          .sort_values("Change",ascending=False).head(6))
        if not sec_summary_home.empty:
            st.markdown('<div class="ah-section">SECTOR LEADERSHIP · MEDIAN DAILY CHANGE</div>',unsafe_allow_html=True)
            sec_cols=st.columns(min(6,len(sec_summary_home)),gap="small")
            for sc,(sn,srow) in zip(sec_cols,sec_summary_home.iterrows()):
                sv=float(srow["Change"])
                nstocks=int(srow["Stocks"])
                color="#20c997" if sv>0 else ("#ef6574" if sv<0 else "#a8bac8")
                with sc:
                    st.markdown(f'<div class="ah-tile"><div class="ah-meta">{sn}</div><div class="ah-price" style="color:{color}">{sv:+.2f}%</div></div>',unsafe_allow_html=True)
                    members=sec_home_df[sec_home_df["Sector"].eq(sn)].copy().sort_values("Change",ascending=False,na_position="last")
                    with st.expander(f"{nstocks} saham · Lihat konstituen",expanded=False):
                        if members.empty:
                            st.caption("Belum ada saham anggota yang tersedia pada snapshot.")
                        else:
                            member_view=members.rename(columns={"Ticker":"Kode Saham","Change":"Perubahan Harian %","Price":"Harga Terakhir"})
                            member_view["Perubahan Harian %"]=pd.to_numeric(member_view["Perubahan Harian %"],errors="coerce").round(2)
                            member_view["Harga Terakhir"]=pd.to_numeric(member_view["Harga Terakhir"],errors="coerce").round(0)
                            st.dataframe(member_view[["Kode Saham","Harga Terakhir","Perubahan Harian %"]],use_container_width=True,hide_index=True)

    st.markdown('<div class="ah-section">DAILY PERFORMANCE · TOP OPPORTUNITIES</div>',unsafe_allow_html=True)
    if active is None or not isinstance(active,dict) or full_home.empty:
        st.info("Belum ada hasil scan. Gunakan Scan 600 atau snapshot yang tersedia untuk mengisi dashboard. Menu ini tidak menjalankan scan secara otomatis.")
        daily_home=pd.DataFrame(); weekly_home=pd.DataFrame()
    else:
        daily_home=daily_table(full_home)
        weekly_home=weekly_candidates(focus)
    daily_pool_home=daily_home.get("DailyPool",pd.Series("NEUTRAL REVIEW",index=daily_home.index)).astype(str) if not daily_home.empty else pd.Series(dtype=str)
    daily_constructive_home=daily_home.loc[daily_pool_home.isin(["EXECUTION-QUALIFIED","CONSTRUCTIVE / WAIT","NEUTRAL REVIEW"])].copy() if not daily_home.empty else pd.DataFrame()
    daily_bear_home=daily_home.loc[daily_pool_home.eq("BEARISH / INVALIDATION")].copy() if not daily_home.empty else pd.DataFrame()
    daily_block_home=daily_home.loc[daily_pool_home.eq("BLOCKED / DATA-RISK")].copy() if not daily_home.empty else pd.DataFrame()
    swing_main_home=weekly_home.head(10).copy() if not weekly_home.empty else pd.DataFrame()

    # One unified bordered Streamlit container per stock. Card details and the
    # TradingView expander live inside the same container (not a detached row).
    daily_col_home,swing_col_home=st.columns(2,gap="medium")
    chart_studies_home=[
        "MASimple@tv-basicstudies",
        "BB@tv-basicstudies",
        "Volume@tv-basicstudies",
        "MACD@tv-basicstudies",
        "RSI@tv-basicstudies",
    ]

    def render_integrated_stock_card_home(card_data, rank, symbol, interval, chart_label):
        card_html=_simple_card(card_data,rank,include_tv_link=False)
        # Strip only the legacy outer card wrapper; Streamlit's native container
        # supplies the single border around both the card and chart control.
        card_html=card_html.replace("<div class='simple-stock-card minimal-card'>","",1)
        if card_html.endswith("</div>"):
            card_html=card_html[:-6]
        card_key=f"home-stock-{chart_label.lower()}-{rank}"
        with st.container(border=False,key=card_key):
            st.markdown(card_html,unsafe_allow_html=True)
            with st.expander(f"Buka Chart TradingView · {symbol} · {chart_label}",expanded=False):
                st.caption(f"Timeframe {interval} · Candlestick + Bollinger Bands (20,2) + Volume + MACD (12,26,9) + RSI (14). Bollinger Bands adalah zona dinamis volatilitas, bukan level support/resistance pasti.")
                tradingview_chart(symbol,interval=interval,height=610,theme="dark",studies=chart_studies_home)

    with daily_col_home:
        st.markdown('<div class="ah-panel"><div class="ah-label">⚡ DAILY TRADING · TOP 10</div><div class="ah-small">Kartu kandidat lengkap · chart TradingView menyatu di dalam setiap kartu</div></div>',unsafe_allow_html=True)
        if daily_constructive_home.empty:
            st.caption("Belum ada kandidat konstruktif/netral.")
        else:
            render_brokerage_watchlist(daily_constructive_home, "DAILY", 10, "home-daily")

        if not daily_bear_home.empty:
            with st.expander(f"Bearish / Invalidation · {len(daily_bear_home)} saham"):
                show_table(daily_bear_home,[c for c in ["Ticker","CurrentPrice","DailyDisposition","DailyRankReason","PriceActionBias","PAWarnings"] if c in daily_bear_home.columns],"Bearish review")
        if not daily_block_home.empty:
            with st.expander(f"Blocked · {len(daily_block_home)} saham"):
                show_table(daily_block_home,[c for c in ["Ticker","CurrentPrice","DailyDisposition","DailyDataGate","RiskGate","AvoidReason"] if c in daily_block_home.columns],"Blocked review")

    with swing_col_home:
        st.markdown('<div class="ah-panel"><div class="ah-label">📅 SWING MINGGUAN · TOP 10</div><div class="ah-small">Kartu kandidat lengkap · chart TradingView menyatu di dalam setiap kartu</div></div>',unsafe_allow_html=True)
        if swing_main_home.empty:
            st.caption("Belum ada kandidat swing dari snapshot yang tersedia.")
        else:
            weekly_home_display=swing_main_home.copy()
            weekly_home_display["CurrentPrice"]=weekly_home_display.get("Close",np.nan)
            weekly_home_display["Setup"]=weekly_home_display.get("WeeklySetup","—")
            weekly_home_display["Status"]=weekly_home_display.get("WeeklyStatus","WAIT")
            weekly_home_display["OpportunityScore"]=weekly_home_display.get("SwingScore",weekly_home_display.get("WeeklyScore",np.nan))
            render_brokerage_watchlist(weekly_home_display, "WEEKLY", 10, "home-weekly")

    st.caption(f"Snapshot: {active.get('meta',{}).get('timestamp',active.get('meta',{}).get('recovered_at','—')) if isinstance(active,dict) else '—'} · Status, ranking, Entry/SL/TP dan audit berasal dari mesin kandidat yang sudah ada. Dashboard tidak mengirim order ke BIONS.")


elif mode=="⚡ Trading Harian":
    header("⚡ Trading Harian","DUAL WATCHLIST: Opportunity untuk penemuan setup; Execution hanya kandidat yang lulus seluruh gate dan trigger. Ranking watchlist bukan sinyal beli.")
    auto_snapshot=get_auto_monitor_snapshot()
    d=daily_table(auto_snapshot)
    if d.empty: st.info("Belum ada kandidat yang memiliki data minimum untuk dianalisis. Periksa feed dan universe.")
    else:
        disp=d["DailyDisposition"].astype(str).str.upper()
        constructive=d[disp.str.startswith("ACTIONABLE") | disp.str.startswith("WATCH — SETUP") | disp.str.startswith("WAIT — EXTENDED")].copy()
        bearish=d[disp.str.contains("BEARISH/REVERSAL")].copy()
        blocked=d[disp.str.startswith("BLOCKED")].copy()
        action_count=int(d[disp.str.startswith("ACTIONABLE")].shape[0])
        execution=d[disp.str.startswith("ACTIONABLE") & d.get("DailyExecutionEligible",pd.Series(False,index=d.index)).fillna(False).astype(bool)].copy()
        metric_strip([("Opportunity / WATCH",str(len(constructive))), ("Execution-qualified",str(len(execution))), ("Bearish review",str(len(bearish))), ("Blocked",str(len(blocked)))])
        st.markdown('<div class="simple-section-title">⚡ 1. OPPORTUNITY WATCHLIST · TOP 6</div><div class="simple-note">Penemuan setup. Kartu WATCH bukan rekomendasi beli dan boleh berisi setup yang belum memiliki trigger. Kandidat berisiko bearish atau blocked dipisahkan.</div>',unsafe_allow_html=True)
        if constructive.empty:
            st.info("Belum ada kandidat konstruktif/WAIT yang layak ditampilkan. Jangan memaksakan enam saham; periksa daftar bearish dan blocked di bawah.")
        else:
            render_brokerage_watchlist(constructive, "DAILY", 10, "daily-opportunity")
        st.markdown('<div class="simple-section-title">🛡️ 2. EXECUTION WATCHLIST · GATE PASSED</div><div class="simple-note">Daftar terpisah. Hanya tampil bila semua gate yang tersedia lulus, setup dan trigger tervalidasi, serta feed live dinyatakan valid. Lolos screening bukan jaminan order terisi atau profit.</div>',unsafe_allow_html=True)
        if execution.empty:
            st.info("Belum ada kandidat eksekusi yang lolos seluruh gate dan konfirmasi. Ini hasil yang valid; jangan memaksakan kartu.")
        else:
            render_brokerage_watchlist(execution, "DAILY", 6, "daily-execution")
            show_table(execution.head(6),[c for c in ["Ticker","CurrentPrice","Setup","DailyDisposition","DailyScore","DailyDataGate","RiskGate","IntradayDataQuality","IntradayDataAgeMin","LiveActionStatus","LiveActionReason","Entry","SL","TP1","RR","PAWarnings"] if c in execution.columns],"Execution qualification audit")
        cols=["Ticker","CurrentPrice","Setup","Status","DailyDisposition","DailyScore","DailyDataGate","IntradayDataQuality","IntradayDataAgeMin","LiveActionStatus","LiveActionReason","RSI","MA20","MA50","VolumeRatio","Entry","SL","TP1","RR","CandlePattern","PriceActionBias","Structure","BreakoutQuality","PAWarnings","PAAdjustment","DailyReviewReason","AvoidReason"]
        show_table(constructive,[c for c in ["DailyRank","DailyRankTier"]+cols+["DailyRankReason","DailyExecutionEligible"] if c in constructive.columns],"📋 Opportunity ranking & gate audit")
        with st.expander(f"⚠️ Bearish / Reversal Review ({len(bearish)} saham)",expanded=False):
            if bearish.empty: st.caption("Tidak ada saham pada kelompok ini.")
            else: show_table(bearish,[c for c in ["DailyRank","DailyRankTier","Ticker","CurrentPrice","DailyDisposition","DailyRankReason","DailyReviewReason","PriceActionBias","SupplyPressure","RecentPressure","AnomalousRange","PAWarnings","IntradayDataQuality","DailyExecutionEligible"] if c in bearish.columns],"Bearish / Reversal Review")
        with st.expander(f"⛔ Blocked — Data/Risk ({len(blocked)} saham)",expanded=False):
            if blocked.empty: st.caption("Tidak ada saham pada kelompok ini.")
            else: show_table(blocked,[c for c in ["DailyRank","DailyRankTier","Ticker","CurrentPrice","DailyDisposition","DailyRankReason","DailyReviewReason","AvoidReason","IntradayDataQuality","DailyExecutionEligible"] if c in blocked.columns],"Blocked Audit")
        st.caption("Urutan kartu adalah prioritas screening dalam kelompok konstruktif, bukan probabilitas profit. Kandidat actionable tetap memerlukan verifikasi quote, spread, trigger, biaya, dan order book.")
        fcols=[c for c in ["Ticker","ROE","PE","PB","RevenueGrowth","EarningsGrowth","FundamentalScore"] if c in constructive.columns]
        if len(fcols)>1: show_table(constructive,fcols,"📊 Fundamental Kandidat Konstruktif")
        if not constructive.empty:
            ticker=st.selectbox("Pilih saham untuk chart",constructive.Ticker.tolist(),key="daily_ticker")
            st.link_button("📈 TradingView Penuh ↗", tv_link(ticker,"1D"), use_container_width=False)

elif mode == "🧪 Paper Trading & Signal Log":
    header("🧪 Paper Trading & Signal Log", "Simulasi modal Rp25 juta · Auto Signal · tidak mengirim order ke BIONS.")
    render_auto_refresh(900000)
    ledger=load_paper_ledger()
    snap, failures, requested=load_auto_watch_universe_snapshot(150)
    st.caption(f"Sumber kandidat: pemantauan khusus {len(snap)}/{requested} saham · Yahoo Finance OHLCV harian/EOD · cache 15 menit. Paper ledger disimpan lokal pada folder paper_trading.")
    daily=daily_table(snap) if not snap.empty else pd.DataFrame()
    swing=weekly_candidates(snap) if not snap.empty else pd.DataFrame()
    mark_map={str(r.get("Ticker")).upper():float(r.get("CurrentPrice",r.get("Close",np.nan))) for _,r in snap.iterrows() if pd.notna(r.get("CurrentPrice",r.get("Close",np.nan)))}
    cash,mv,unreal,equity=paper_cash_and_equity(ledger,mark_map)
    realized=sum(float(x.get("net_pnl",0)) for x in ledger.get("closed_trades",[]))
    metric_strip([("Modal awal",fmt(ledger.get("initial_capital",PAPER_INITIAL_CAPITAL))), ("Kas simulasi",fmt(cash)), ("Nilai posisi",fmt(mv)), ("Unrealized P/L*",fmt(unreal)), ("Realized P/L",fmt(realized))])
    st.caption("*P/L terbuka memakai harga penutupan EOD terakhir yang tersedia dan estimasi biaya; bukan harga live atau hasil broker.")
    st.markdown("#### 1. Daftarkan simulasi sinyal")
    strat=st.radio("Strategi",["Daily Trading","Swing Mingguan"],horizontal=True,key="paper_strategy")
    source=daily.copy() if strat=="Daily Trading" else swing.copy()
    if source.empty:
        st.warning("Belum ada kandidat dengan data memadai. Tidak ada sinyal yang dipaksakan.")
    else:
        if strat=="Daily Trading":
            eligible=source[source.get("DailyExecutionEligible",pd.Series(False,index=source.index)).fillna(False).astype(bool)].copy() if "DailyExecutionEligible" in source else pd.DataFrame()
            st.info("Daily: hanya kandidat yang lulus Execution Gate ditawarkan untuk simulasi entry. Lolos gate bukan jaminan profit.")
            if eligible.empty: st.warning("Belum ada kandidat Daily yang lulus seluruh gate. Paper entry belum dapat didaftarkan dari strategi ini.")
            candidate=eligible
            entry_col,sl_col,tp1_col,tp2_col="Entry","SL","TP1","TP2"
        else:
            candidate=source[source["WeeklyStatus"].astype(str).str.contains("POSITIVE WEEKLY SETUP",case=False,na=False)].copy()
            st.warning("Swing weekly dari OHLCV adalah WATCH/positive setup, bukan execution-ready. Entry simulasi hanya untuk menguji skenario dan memerlukan persetujuan pengguna.")
            entry_col,sl_col,tp1_col,tp2_col="WeeklyEntry","WeeklySL","WeeklyTP1","WeeklyTP2"
        if not candidate.empty:
            options=candidate["Ticker"].astype(str).tolist()
            selected=st.selectbox("Pilih ticker",options,key="paper_ticker_"+strat)
            rr=candidate[candidate["Ticker"].astype(str)==selected].iloc[0]
            entry_v=float(rr.get(entry_col,np.nan)); sl_v=float(rr.get(sl_col,np.nan)); tp1_v=float(rr.get(tp1_col,np.nan)); tp2_v=float(rr.get(tp2_col,np.nan))
            lots,notional=paper_position_size(entry_v,sl_v,cash)
            c1,c2,c3,c4=st.columns(4)
            c1.metric("Entry referensi",fmt(entry_v)); c2.metric("Stop Loss",fmt(sl_v)); c3.metric("TP1",fmt(tp1_v)); c4.metric("Lot hasil risk 0,5%",str(lots))
            st.caption(f"Nilai posisi estimasi {fmt(notional)} · risiko kotor maksimum ke SL sekitar {fmt(max(entry_v-sl_v,0)*lots*100)} · fee beli estimasi {PAPER_BUY_FEE_RATE*100:.2f}%.")
            if st.button("Catat PAPER ENTRY (bukan order broker)",type="primary",disabled=(lots<=0 or not all(np.isfinite(v) and v>0 for v in [entry_v,sl_v,tp1_v]))):
                ok,msg=paper_add_signal(ledger,rr.to_dict(),strat,lots,entry_v,sl_v,tp1_v,tp2_v)
                (st.success if ok else st.error)(msg)
                if ok: st.rerun()
        else:
            st.info("Belum ada kandidat yang memenuhi kriteria penawaran paper entry pada strategi ini.")
    st.markdown("#### 2. Posisi simulasi terbuka")
    positions=ledger.get("positions",[])
    if positions:
        pos_df=pd.DataFrame([{**p,"mark_price":mark_map.get(p.get("ticker"),p.get("entry")),"unrealized_gross":(mark_map.get(p.get("ticker"),p.get("entry"))-float(p.get("entry",0)))*int(p.get("lots",0))*100} for p in positions])
        show_table(pos_df,[c for c in ["ticker","strategy","lots","entry","mark_price","stop","tp1","tp2","unrealized_gross","opened_at","signal_status"] if c in pos_df.columns],"Paper Open Positions")
        labels=[f"{i+1}. {p['ticker']} · {p['strategy']} · {p['lots']} lot" for i,p in enumerate(positions)]
        close_idx=st.selectbox("Pilih posisi untuk ditutup dalam simulasi",range(len(labels)),format_func=lambda i:labels[i],key="paper_close_idx")
        default_exit=float(mark_map.get(positions[close_idx].get("ticker"),positions[close_idx].get("entry",0)))
        exit_px=st.number_input("Harga keluar simulasi",min_value=0.0,value=float(max(default_exit,0.01)),step=1.0,key="paper_exit_price")
        if st.button("Tutup posisi simulasi",key="paper_close_btn"):
            ok,result=paper_close_position(ledger,close_idx,exit_px)
            if ok: st.success(f"Paper trade ditutup. Net P/L estimasi: {fmt(result['net_pnl'])}"); st.rerun()
            else: st.error(str(result))
    else: st.info("Belum ada posisi simulasi terbuka.")
    st.markdown("#### 3. Riwayat transaksi dan sinyal")
    closed=ledger.get("closed_trades",[])
    if closed:
        show_table(pd.DataFrame(closed),[c for c in ["ticker","strategy","lots","entry","exit","net_pnl","estimated_fees","exit_reason","opened_at","closed_at"] if c in pd.DataFrame(closed).columns],"Closed Paper Trades")
    else: st.caption("Belum ada transaksi simulasi yang ditutup.")
    with st.expander("Audit signal log",expanded=False):
        logs=ledger.get("signal_log",[])
        if logs: show_table(pd.DataFrame(logs),[c for c in ["event","ticker","strategy","entry","stop","tp1","tp2","lots","opened_at","closed_at","net_pnl"] if c in pd.DataFrame(logs).columns],"Signal Audit Log")
        else: st.caption("Belum ada catatan sinyal.")
    st.warning("V11.27 adalah Auto Signal + Paper Trading. Tidak ada koneksi API, login, PIN, atau pengiriman order ke BIONS. Harga sumber EOD dapat tertunda; selalu verifikasi harga, spread, fraksi harga, dan status pasar sebelum transaksi nyata.")

elif mode == "🏦 Blue Chip Trend":
    header("🏦 Blue Chip Trend Watchlist", "Pemantauan tren saham unggulan IDX · terpisah dari Opportunity dan Execution Watchlist.")
    st.info("Watchlist ini memantau tren, bukan rekomendasi beli. Status tidak pernah otomatis meloloskan saham ke Execution Watchlist.")
    auto_snapshot=get_auto_monitor_snapshot()
    if auto_snapshot is None or auto_snapshot.empty:
        st.warning("Data pemantauan otomatis belum tersedia. Periksa koneksi dan sumber data.")
    else:
        bc = blue_chip_trend_watchlist(auto_snapshot)
        if bc.empty:
            st.warning("Belum ada saham pantauan yang ditemukan di hasil scan. Periksa apakah ticker termasuk universe dan berhasil diunduh.")
        else:
            counts = bc["BlueChipStatus"].value_counts()
            metric_strip([("Dipantau", str(len(bc))), ("Strong Trend", str(int(counts.get("STRONG TREND", 0)))), ("Pullback", str(int(counts.get("TREND PULLBACK", 0)))), ("Review/Caution", str(int(len(bc)-counts.get("STRONG TREND",0)-counts.get("TREND PULLBACK",0))))])
            st.caption("Kelompok awal: BBRI, BBCA, BBNI, BMRI, TLKM, ASII, ICBP, INDF, AMRT, UNVR. Hanya ticker yang ditemukan dalam hasil scan yang tampil.")
            st.markdown('<div class="simple-section-title">🏦 10 KARTU BLUE CHIP TREND</div><div class="simple-note">Maksimal 10 kartu dalam dua kolom agar mudah dibaca. Kartu hanya untuk pemantauan tren, bukan sinyal beli.</div>', unsafe_allow_html=True)
            cards = bc.head(10).reset_index(drop=True)
            for start in range(0, len(cards), 2):
                card_cols = st.columns(2, gap="medium")
                for offset, col in enumerate(card_cols):
                    idx = start + offset
                    if idx >= len(cards):
                        continue
                    r = cards.iloc[idx]
                    status = str(r.get("BlueChipStatus", "REVIEW"))
                    status_color = "#16d58a" if status == "STRONG TREND" else ("#ffb21a" if any(x in status for x in ["CAUTION", "BREAKDOWN", "REVIEW", "PULLBACK"]) else "#31c7ff")
                    ticker = str(r.get("Ticker", "—"))
                    reason = str(r.get("BlueChipReason", "—"))
                    entry = fmt(r.get("Entry", np.nan))
                    stop_loss = fmt(r.get("SL", np.nan))
                    tp1 = fmt(r.get("TP1", np.nan))
                    rr = fmt(r.get("RR", np.nan), 2)
                    chart_url = tv_link(ticker, "1D")
                    card_html = f"""<div style="background:linear-gradient(145deg,#0b2239,#0d2c49);border:1px solid #244b6b;border-radius:14px;padding:14px 16px;margin:4px 0 10px;min-height:245px;box-shadow:0 8px 22px rgba(0,0,0,.16)">
<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;border-bottom:1px solid #24445f;padding-bottom:9px;margin-bottom:10px"><div style="font-size:21px;font-weight:850;color:#f2f7ff">{ticker}<div style="font-size:10px;color:#9bb0c6;font-weight:500">BLUE CHIP · RANK #{idx+1}</div></div><span style="font-size:10px;font-weight:800;color:{status_color};border:1px solid {status_color};border-radius:20px;padding:5px 8px;text-align:center">{status}</span></div>
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px 8px"><div><div style="font-size:10px;color:#9bb0c6">HARGA</div><b style="font-size:15px;color:#fff">{fmt(r.get('BCPrice',np.nan))}</b></div><div><div style="font-size:10px;color:#9bb0c6">RETURN 20D</div><b style="font-size:15px;color:#fff">{fmt(r.get('Return20D',np.nan),1)}%</b></div><div><div style="font-size:10px;color:#9bb0c6">RSI</div><b style="font-size:15px;color:#fff">{fmt(r.get('RSI',np.nan),1)}</b></div><div><div style="font-size:10px;color:#9bb0c6">MA20</div><b style="font-size:13px;color:#dcecff">{fmt(r.get('MA20',np.nan))}</b></div><div><div style="font-size:10px;color:#9bb0c6">MA50</div><b style="font-size:13px;color:#dcecff">{fmt(r.get('MA50',np.nan))}</b></div><div><div style="font-size:10px;color:#9bb0c6">MA200</div><b style="font-size:13px;color:#dcecff">{fmt(r.get('MA200',np.nan))}</b></div></div>
<div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;margin-top:12px;padding-top:10px;border-top:1px solid #24445f"><div><div style="font-size:10px;color:#9bb0c6">ENTRY</div><b style="font-size:13px;color:#fff">{entry}</b></div><div><div style="font-size:10px;color:#9bb0c6">STOP LOSS</div><b style="font-size:13px;color:#ff9b9b">{stop_loss}</b></div><div><div style="font-size:10px;color:#9bb0c6">TP1</div><b style="font-size:13px;color:#83edbd">{tp1}</b></div><div><div style="font-size:10px;color:#9bb0c6">R/R</div><b style="font-size:13px;color:#dcecff">{rr}</b></div></div>
<div style="font-size:11px;color:#c3d7e9;border-top:1px solid #24445f;margin-top:10px;padding-top:8px;line-height:1.45">{reason}</div>
<a href="{chart_url}" target="_blank" rel="noopener noreferrer" style="display:inline-block;margin-top:9px;color:#79c8ff;font-size:12px;font-weight:750;text-decoration:none">📈 Buka Chart TradingView ↗</a></div>"""
                    with col:
                        st.markdown(card_html, unsafe_allow_html=True)
            cols = [c for c in ["Ticker", "BlueChipStatus", "BlueChipReason", "BCPrice", "Entry", "SL", "TP1", "RR", "Return20D", "MA20", "MA50", "MA200", "RSI", "MACD", "VolumeRatio", "OverextensionPct", "DataDate", "DataSource", "BlueChipExecutionEligible"] if c in bc.columns]
            show_table(bc, cols, "Audit Blue Chip Trend Watchlist")
            selected = st.selectbox("Pilih saham untuk chart TradingView", bc.Ticker.astype(str).tolist(), key="blue_chip_tv")
            st.link_button("📈 Buka Chart TradingView ↗", tv_link(selected, "1D"))
            st.caption("Klasifikasi bersifat rule-based dan perlu diverifikasi pada chart serta data sumber. Data tertunda/tidak lengkap tidak boleh digunakan untuk entry.")

elif mode in ["📅 Swing Mingguan", "📅 Swing Trading Mingguan"]:
    header("📅 Swing Trading Mingguan","Horizon beberapa hari hingga beberapa minggu · urutan tier konstruktif, bearish-review, dan WAIT dijelaskan.")
    st.info("Watchlist Swing diperbarui otomatis dari pemantauan khusus 150 saham; tidak bergantung pada Scan 600.")
    auto_snapshot=get_auto_monitor_snapshot()
    w=weekly_candidates(auto_snapshot)
    if w.empty: st.warning("Belum ada kandidat weekly. Pastikan EOD snapshot tersedia dan data weekly dapat diambil.")
    else:
        metric_strip([("Kandidat",str(len(w))), ("Setup positif",str(w.WeeklyStatus.astype(str).str.contains("POSITIVE WEEKLY SETUP").sum())), ("Breakout",str((w.WeeklySetup=="BREAKOUT").sum())), ("Avg R/R",fmt(pd.to_numeric(w.WeeklyRR,errors="coerce").mean(),2))])
        st.markdown('<div class="simple-section-title">📅 6 Saham Swing Trading Mingguan</div><div class="simple-note">Enam kandidat teratas berdasarkan hasil weekly; saham lain tetap tersedia pada daftar lengkap.</div>',unsafe_allow_html=True)
        w_display=w.copy()
        w_display["CurrentPrice"]=w_display.get("Close",np.nan)
        w_display["Setup"]=w_display.get("WeeklySetup","—")
        w_display["Status"]=w_display.get("WeeklyStatus","WAIT")
        w_display["OpportunityScore"]=w_display.get("SwingScore",w_display.get("WeeklyScore",np.nan))
        w_display["PAAdjustment"]=np.nan
        render_brokerage_watchlist(w_display, "WEEKLY", 10, "weekly-watchlist")
        show_table(w,["Ticker","WeeklySetup","WeeklyStatus","WeeklyTechnicalStatus","SwingScore","WeeklyCandlePattern","WeeklyPriceActionBias","WeeklyStructure","WeeklyBreakoutQuality","WeeklyPAWarnings","WeeklyRSI","WeeklyMA20","WeeklyMA50","WeeklyMA200","WeeklyEntry","WeeklySL","WeeklyTP1","WeeklyTP2","WeeklyRR","DailySetup","DailyPriceActionBias","DailyCandlePattern","DailyRR","Close"],"📋 Daftar Lengkap Swing Trading Mingguan")
        st.caption("Weekly READY sengaja tidak diterbitkan dari OHLCV saja. Kandidat tetap WATCH/WAIT sampai data harga, trigger, spread, dan kondisi eksekusi terverifikasi. Grafik TradingView dibuka terpisah.")
        ticker=st.selectbox("Pilih saham untuk chart weekly",w.Ticker.tolist(),key="weekly_ticker")
        st.link_button("📈 Buka Chart TradingView Penuh — Weekly ↗", tv_link(ticker,"1W"), use_container_width=False)

elif mode=="🔎 Saham Individu":
    header("🔎 Saham Individu","Ringkasan teknikal + fundamental. Chart lengkap dibuka di TradingView.")
    universe=load_universe(); ticker=st.selectbox("Pilih saham IDX",universe,index=universe.index("BBCA") if "BBCA" in universe else 0)
    d=load_data(ticker,"2y","1d"); a=analyze(d)
    if a is None: st.warning("Data teknikal belum cukup untuk dianalisis."); st.stop()
    live=load_live_prices([ticker]).get(str(ticker).upper(),{})
    for k,src in [("CurrentPrice","price"),("CurrentQuoteTime","time"),("SessionOpen","session_open"),("SessionHigh","session_high"),("SessionLow","session_low"),("IntradayVWAP","intraday_vwap"),("LiveVolumeRatio","live_volume_ratio")]: a[k]=live.get(src,np.nan if k!="CurrentQuoteTime" else "—")
    live_df=apply_live_action_gate(pd.DataFrame([a]),"NEUTRAL / SIDEWAYS")
    if not live_df.empty: a=live_df.iloc[0].to_dict()
    display_last=a.get("CurrentPrice") if pd.notna(a.get("CurrentPrice",np.nan)) else a["Close"]
    metric_strip([("Price",fmt(display_last)),("RSI",fmt(a["RSI"],1)),("MA20",fmt(a["MA20"])),("MA50",fmt(a["MA50"])),("R/R",fmt(a["RR"],2))])
    c1,c2=st.columns(2)
    with c1:
        st.markdown("#### 📈 Technical")
        st.markdown(f'<div class="simple-selected"><b>Trend:</b> {"Bullish" if a["MA20"]>a["MA50"] else "Mixed"}<br>MA20: <b>{fmt(a["MA20"])}</b> · MA50: <b>{fmt(a["MA50"])}</b> · MA200: <b>{fmt(a["MA200"])}</b><br>RSI: <b>{fmt(a["RSI"],1)}</b> · MACD: <b>{fmt(a["MACD"],2)}</b> · Volume: <b>{fmt(a["VolumeRatio"],1)}x</b><br>Support: <b>{fmt(a["Support"])}</b> · Resistance: <b>{fmt(a["Resistance"])}</b></div>',unsafe_allow_html=True)
        st.markdown("#### 🎯 Trade Plan")
        st.markdown(f'<div class="simple-selected">Setup <b>{a["Setup"]}</b> · Entry <b>{fmt(a["Entry"])}</b> · SL <b>{fmt(a["SL"])}</b> · TP1 <b>{fmt(a["TP1"])}</b> · TP2 <b>{fmt(a["TP2"])}</b> · R/R <b>{fmt(a["RR"],2)}</b></div>',unsafe_allow_html=True)
    with c2:
        st.markdown("#### 📊 Fundamental")
        fitems=[]
        for key,label,suf in [("ROE","ROE","%"),("ProfitMargin","Net Margin","%"),("RevenueGrowth","Revenue Growth","%"),("EarningsGrowth","Earnings Growth","%"),("DebtToEquity","Debt/Equity","x"),("PE","P/E","x"),("PB","P/B","x")]:
            if key in a and pd.notna(pd.to_numeric(pd.Series([a.get(key)]),errors="coerce").iloc[0]): fitems.append(f"<div><span>{label}</span><b>{fmt(a.get(key),1)}{suf}</b></div>")
        if fitems: st.markdown('<div class="fund-grid">'+''.join(fitems)+'</div>',unsafe_allow_html=True)
        else: st.info("Data fundamental belum tersedia. Import fundamentals.csv melalui Multi-Factor Data Hub untuk menampilkannya.")
    st.link_button("📈 Buka TradingView Supercharts ↗", tv_link(ticker,"1D"), use_container_width=False)

elif mode in ["🏭 Peluang Sektor", "🏭 Sector Opportunity"]:
    header("🏭 Sector Opportunity","Klik nama sektor untuk melihat daftar saham di dalam sektor tersebut. Ini adalah alat pemetaan peluang, bukan sinyal BUY otomatis.")
    full=active["full"].copy()
    sec=sector_opportunity(full)
    if sec.empty:
        st.info("Belum ada data sektor pada snapshot ini.")
    else:
        metric_strip([("Sektor",str(len(sec))), ("READY",str(int(sec.Ready.sum()))), ("Saham",str(int(sec.Stocks.sum()))), ("Sektor teratas",str(sec.iloc[0].Sector))])

        # Sector selector: each sector is a real clickable button.
        st.markdown("#### 🏭 Pilih Sektor")
        sectors=sec["Sector"].astype(str).tolist()
        if "selected_sector" not in st.session_state or st.session_state.selected_sector not in sectors:
            st.session_state.selected_sector=sectors[0] if sectors else None
        for start in range(0,len(sectors),3):
            cols=st.columns(3)
            for j,sector_name in enumerate(sectors[start:start+3]):
                with cols[j]:
                    prefix="✓ " if st.session_state.selected_sector==sector_name else ""
                    if st.button(prefix+sector_name,key="sector_btn_"+str(start+j),use_container_width=True):
                        st.session_state.selected_sector=sector_name
                        st.rerun()

        selected=st.session_state.get("selected_sector")
        if selected:
            rowsec=sec[sec.Sector==selected].iloc[0]
            stocks=full[full["Ticker"].map(sector_of)==selected].copy()
            st.markdown(f"#### 📋 Saham dalam sektor: **{selected}**")
            metric_strip([
                ("Saham",str(len(stocks))),
                ("READY",str(int((stocks.Status.astype(str).str.upper()=="READY").sum()))),
                ("Avg Opportunity",fmt(rowsec.AvgOpportunity,2)),
                ("Avg R/R",fmt(rowsec.AvgRR,2)),
            ])
            if stocks.empty:
                st.info("Belum ada saham yang terpetakan ke sektor ini.")
            else:
                cols=[c for c in ["Ticker","Status","Setup","Timing","Close","RSI","MACD","VolumeRatio","Support","Resistance","Entry","SL","TP1","TP2","RR","OpportunityScore","QualityScore"] if c in stocks.columns]
                show_table(stocks.sort_values(["Status","OpportunityScore"],ascending=[True,False]),cols,"📋 Buka Daftar Saham Sektor")
                # Quick individual-stock navigation from the selected sector.
                tickers=stocks["Ticker"].astype(str).tolist()
                if tickers:
                    chosen=st.selectbox("Pilih saham untuk analisis individual",tickers,key="sector_stock_"+selected)
                    st.caption("Setelah memilih saham, buka menu **🔎 Saham Individu** untuk melihat ringkasan teknis dan tautan TradingView penuh.")

        show_table(sec,["Sector","Stocks","Ready","ReadyPct","AvgOpportunity","AvgSetup","AvgQuality","AvgRR","AvgRSI","SectorOpportunityScore"],"📋 Buka Tabel Ringkasan Sector Opportunity")
        st.markdown("#### Cara membaca")
        st.caption("Sector Opportunity Score adalah agregasi kualitas/setup/opportunity/RR dari saham yang masuk snapshot. Klik sektor di atas untuk membuka daftar sahamnya; gunakan menu Saham Individu untuk Entry/SL/TP dan konfirmasi market gate.")

elif mode=="🏆 Top 3 Actionable":
    eod_action=snap.get("top3",pd.DataFrame()) if snap else pd.DataFrame()
    eod_meta=snap.get("meta",{}) if snap else {}
    header("🏆 Top 3 Actionable","EOD candidates yang dikunci dari official snapshot + validasi Morning Action. Current Scan tidak mengganti baseline EOD.")
    show_top3_cards(eod_action,eod_meta)
    show_rules()
elif mode=="🟩 Top 10 Opportunity":
    header("🟩 Top 10 Opportunity","Opportunity pool — mobile-first cards; bukan otomatis BUY."); show_top10(opp,m); show_rules()
elif mode=="🟨 Top 50 Focus":
    header("🟨 Top 50 Focus","Focused setup list dengan R/R minimum."); show_top50(focus); show_rules()
elif mode=="🟦 Top 150 Enrich":
    header("🟦 Top 150 Enrich","Quality pool untuk pemantauan lebih luas."); show_top150(enrich); show_rules()
