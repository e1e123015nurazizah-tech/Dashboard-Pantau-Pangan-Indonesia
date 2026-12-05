"""ui.py — tema visual "Pantau Pangan Indonesia".

Prinsip: satu keluarga warna (teal), warna semantik hanya untuk naik/turun, tanpa dekorasi berlebih.
Berisi CSS, template Plotly, komponen HTML, dan peta animasi SVG.
"""
import json

import plotly.graph_objects as go
import plotly.io as pio

# --- palet ------------------------------------------------------------------
INK = "#10302F"        # teks utama
TEAL = "#1B6F6A"       # warna utama
TEAL_D = "#0F4C4A"
TEAL_M = "#5FA39B"
TEAL_L = "#CFE3DF"
SIDEBAR = "#0E3B3F"
BG = "#EDF3F2"
LINE = "#D3E1DE"
GRID = "#E3ECEA"
MUTED = "#5A7573"
UP = "#B5483A"         # harga naik
DOWN = "#2A7F7A"       # harga turun
STEEL = "#2F6690"
OCHRE = "#C8963E"

SCALE_PRICE = ["#E8F3F0", "#A9D1CA", "#5FA39B", "#2A7F7A", "#0E3B3F"]
SCALE_DIV = [[0, DOWN], [0.5, "#F1F4F3"], [1, UP]]

pio.templates["pantau"] = go.layout.Template(layout=dict(
    font=dict(family="Plus Jakarta Sans, Segoe UI, sans-serif", color=INK, size=12.5),
    colorway=[TEAL, UP, STEEL, OCHRE, TEAL_M, "#7A6C9C"],
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    xaxis=dict(gridcolor=GRID, linecolor="#B8CDC9", zeroline=False, title_font=dict(size=12, color=MUTED), tickfont=dict(color=MUTED)),
    yaxis=dict(gridcolor=GRID, linecolor="#B8CDC9", zeroline=False, title_font=dict(size=12, color=MUTED), tickfont=dict(color=MUTED)),
    title=dict(font=dict(size=14, color=INK), x=0.0, xanchor="left"),
    hoverlabel=dict(bgcolor=INK, bordercolor=INK, font=dict(family="Plus Jakarta Sans, sans-serif", color="white", size=12.5)),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=12, color=MUTED)),
    separators=",.",
))
pio.templates.default = "pantau"

# ----------------------------------------------------------------------------
# CSS
# ----------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
:root{--ink:#10302F;--teal:#1B6F6A;--teald:#0F4C4A;--line:#D3E1DE;--muted:#5A7573;--up:#B5483A;--down:#2A7F7A;--side:#0E3B3F}
html,body,.stApp,.stMarkdown,p,label,input,textarea,button,li,td,th,[data-baseweb]{font-family:'Plus Jakarta Sans','Segoe UI',system-ui,sans-serif}
[data-testid="stIconMaterial"],span[class*="material"]{font-family:"Material Symbols Rounded","Material Icons"!important}
.stApp{background:#EDF3F2}
h1,h2,h3,h4,h5{font-family:'Plus Jakarta Sans',sans-serif!important;color:var(--ink);letter-spacing:-.01em;font-weight:700}
header[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:3.2rem;padding-bottom:3rem;max-width:1280px}

/* sidebar */
section[data-testid="stSidebar"]{background:var(--side);border-right:none}
section[data-testid="stSidebar"] *{color:#D9E8E5}
section[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.14)}
section[data-testid="stSidebar"] label p{color:#9FBFBA!important;font-size:.78rem;font-weight:600;text-transform:none}
[data-testid="stSidebarNav"]::before{content:"Pantau Pangan Indonesia";display:block;font-weight:700;font-size:1.12rem;color:#fff;
  padding:1.4rem 1.1rem .2rem;letter-spacing:-.01em}
[data-testid="stSidebarNav"]::before{margin-bottom:.4rem}
[data-testid="stSidebarNav"] a,[data-testid="stSidebarNavLink"]{border-radius:8px;margin:1px 8px;padding:.5rem .7rem;font-weight:500;color:#C5DAD6!important}
[data-testid="stSidebarNav"] a:hover,[data-testid="stSidebarNavLink"]:hover{background:rgba(255,255,255,.07)}
[data-testid="stSidebarNavLink"][aria-current="page"],[data-testid="stSidebarNav"] a[aria-current="page"]{background:rgba(255,255,255,.14);color:#fff!important;font-weight:600}
[data-testid="stSidebarNav"] [data-testid="stNavSectionHeader"],[data-testid="stNavSectionHeader"]{color:#7FA8A2!important;font-size:.7rem;font-weight:600;letter-spacing:.07em;text-transform:uppercase;padding:.9rem 1.1rem .2rem}
section[data-testid="stSidebar"] [data-baseweb="slider"] div[role="slider"]{background:#fff!important;border-color:#fff!important}
section[data-testid="stSidebar"] details{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12)!important;border-radius:8px}

/* judul halaman */
.ph{margin:.1rem 0 1.1rem}
.ph h1{font-size:1.75rem;margin:0;line-height:1.2}
.ph p{margin:.25rem 0 0;color:var(--muted);font-size:.96rem;max-width:80ch;line-height:1.5}

/* panel & toolbar */
div[class*="st-key-panel"]{background:#fff;border:1px solid var(--line);border-radius:10px;padding:1.1rem 1.3rem;margin-bottom:.2rem}
div[class*="st-key-ctrl"]{background:#fff;border:1px solid var(--line);border-radius:10px;padding:.75rem 1.1rem .35rem}
.pt{font-size:1.02rem;font-weight:700;color:var(--ink);margin:0 0 .15rem}
.ps{color:var(--muted);font-size:.88rem;margin:0 0 .7rem;line-height:1.5}

.stPageLink,div[data-testid="stPageLink"]{margin:0}
div[data-testid="stPageLink"] a{background:#fff;border:1px solid var(--line);border-radius:10px;padding:.6rem 1rem;font-weight:600;color:var(--teal)!important;justify-content:flex-start}
div[data-testid="stPageLink"] a:hover{border-color:var(--teal);background:#F3FAF8}

/* catatan */
.note{border-left:3px solid #9DBFBA;background:rgba(27,111,106,.06);border-radius:0 8px 8px 0;padding:.65rem .95rem;margin:.5rem 0 .9rem;color:#2D4B49;font-size:.92rem;line-height:1.55}
.note b.k{color:var(--teal);font-weight:700;margin-right:.35rem}
.note.f{border-left-color:var(--teal);background:rgba(27,111,106,.09);color:var(--ink)}

/* kartu angka */
.kpi{background:#fff;border:1px solid var(--line);border-radius:10px;padding:.9rem 1.05rem;height:100%;min-height:124px}
.kpi .l{color:var(--muted);font-size:.8rem;font-weight:600}
.kpi .v{font-size:1.6rem;font-weight:700;color:var(--ink);line-height:1.25;margin-top:.15rem;font-variant-numeric:tabular-nums}
.kpi .v.up{color:var(--up)}.kpi .v.down{color:var(--down)}
.kpi .n{color:var(--muted);font-size:.83rem;margin-top:.1rem;line-height:1.4}

.ms{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:.9rem;padding-top:.8rem;border-top:1px solid #E6EFED}
.ms b{display:block;font-size:1.25rem;font-weight:700;color:var(--ink);font-variant-numeric:tabular-nums}
.ms span{font-size:.78rem;color:var(--muted)}

/* tabel harga */
.board{width:100%;border-collapse:collapse;font-size:.95rem}
.board th{text-align:left;font-weight:600;color:var(--muted);font-size:.78rem;padding:.45rem .5rem;border-bottom:1px solid #B8CDC9;white-space:nowrap}
.board td{padding:.55rem .5rem;border-bottom:1px solid #E6EFED;vertical-align:middle}
.board tbody tr:hover td{background:#F5F9F8}
.board td.num,.board th.num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.board .nm{text-align:left;font-weight:600;color:var(--ink);white-space:nowrap}
.board tr.grp td{padding:.85rem .5rem .25rem;font-size:.74rem;font-weight:700;color:var(--teal);text-transform:uppercase;letter-spacing:.06em;border-bottom:1px solid #B8CDC9}
.board .price{font-weight:600;color:var(--ink)}
.board small{color:var(--muted)}
.pill{display:inline-block;white-space:nowrap;padding:.1rem .5rem;border-radius:5px;font-weight:600;font-size:.8rem;font-variant-numeric:tabular-nums}
.pill.up{background:#F7E6E2;color:#8F2F22}.pill.down{background:#DDEEEB;color:#14575A}.pill.flat{background:#EAF0EF;color:var(--muted)}

/* posisi harga (bar beranimasi halus) */
.pos{display:grid;grid-template-columns:104px 1fr 92px 52px;gap:12px;align-items:center;padding:.72rem 0;border-bottom:1px solid #E6EFED;font-size:.9rem}
.pos:last-child{border-bottom:none}
.pos .n{font-weight:600}
.pos .t{position:relative;height:8px;border-radius:4px;background:#E1EDEA}
.pos .t i{position:absolute;left:0;top:0;bottom:0;border-radius:4px;background:var(--teal);animation:grow 1.1s cubic-bezier(.2,.8,.2,1) both}
@keyframes grow{from{width:0!important}}
.pos .p{text-align:right;font-weight:600;font-variant-numeric:tabular-nums}
.pos .q{text-align:right;color:var(--muted);font-variant-numeric:tabular-nums;font-size:.82rem}
.poshead{display:grid;grid-template-columns:104px 1fr 92px 52px;gap:12px;font-size:.72rem;color:var(--muted);font-weight:600;padding-bottom:.35rem;border-bottom:1px solid #B8CDC9}
.poshead span:nth-child(3),.poshead span:nth-child(4){text-align:right}
.poshead .sc{display:flex;justify-content:space-between}

/* alur pengolahan */
.flow{margin:.2rem 0 0}
.fl{display:grid;grid-template-columns:2rem 1fr auto;gap:.9rem;align-items:start;padding:.65rem 0;position:relative}
.fl::before{content:"";position:absolute;left:.95rem;top:2.4rem;bottom:-.5rem;width:2px;background:#D3E1DE}
.fl:last-child::before{display:none}
.fl .no{width:2rem;height:2rem;border-radius:50%;background:var(--teal);color:#fff;font-weight:700;font-size:.85rem;display:grid;place-items:center;z-index:1}
.fl h5{margin:0;font-size:.97rem}
.fl p{margin:.1rem 0 0;color:#3F5F5C;font-size:.9rem;line-height:1.5}
.fl .res{background:#EEF4F3;border:1px solid var(--line);border-radius:6px;padding:.25rem .6rem;font-weight:600;color:var(--ink);font-size:.82rem;white-space:nowrap}
.gl{display:grid;grid-template-columns:210px 1fr;border-top:1px solid #B8CDC9}
.gl div{padding:.6rem .5rem;border-bottom:1px solid #E6EFED;line-height:1.5;font-size:.92rem}
.gl .w{font-weight:600;color:var(--ink)}

/* widget */
div[data-testid="stSelectbox"] label p,div[data-testid="stMultiSelect"] label p,div[data-testid="stRadio"] > label p,
div[data-testid="stSlider"] label p,div[data-testid="stNumberInput"] label p,div[data-testid="stToggle"] label p{font-weight:600;color:var(--ink);font-size:.85rem}
section[data-testid="stSidebar"] label p{color:#9FBFBA!important}
.stDownloadButton button{background:var(--teal);color:#fff;border:none;border-radius:8px;font-weight:600;padding:.5rem 1.1rem}
.stDownloadButton button:hover{background:var(--teald);color:#fff}
details[data-testid="stExpander"]{background:#fff;border:1px solid var(--line)!important;border-radius:10px}
</style>
"""


# ----------------------------------------------------------------------------
# Komponen HTML
# ----------------------------------------------------------------------------
def rp(x):
    return "–" if x is None or x != x else "Rp " + f"{x:,.0f}".replace(",", ".")


def pct_txt(x, d=1):
    return "–" if x is None or x != x else f"{x:+.{d}f}%".replace(".", ",").replace("-", "−")


def num_id(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def page_header(title, subtitle):
    return f'<div class="ph"><h1>{title}</h1><p>{subtitle}</p></div>'


def note(text, label="Cara membaca", findings=False):
    return f'<div class="note{" f" if findings else ""}"><b class="k">{label}</b>{text}</div>'


def temuan(text):
    return note(text, label="Temuan", findings=True)


def panel_title(title, sub=""):
    return f'<div class="pt">{title}</div>' + (f'<div class="ps">{sub}</div>' if sub else "")


def kpi(label, value, note_="", tone=""):
    return f'<div class="kpi"><div class="l">{label}</div><div class="v {tone}">{value}</div><div class="n">{note_}</div></div>'


def mini_stats(items):
    return '<div class="ms">' + "".join(f"<div><b>{v}</b><span>{l}</span></div>" for v, l in items) + "</div>"


def pill(x):
    if x is None or x != x:
        return '<span class="pill flat">–</span>'
    if abs(x) < 0.05:
        return '<span class="pill flat">tetap</span>'
    cls, arrow = ("up", "▲") if x > 0 else ("down", "▼")
    return f'<span class="pill {cls}">{arrow} {num_id(abs(x))}%</span>'


def sparkline(vals, w=96, h=26, color=TEAL):
    vals = [v for v in vals if v == v]
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1
    pts = [(i / (len(vals) - 1) * (w - 6) + 3, h - 4 - (v - lo) / span * (h - 8)) for i, v in enumerate(vals)]
    d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    x, y = pts[-1]
    return (f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><polyline points="{d}" fill="none" stroke="{color}" '
            f'stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/><circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{color}"/></svg>')


def board_html(rows):
    out = ['<table class="board"><thead><tr><th>Bahan pokok</th><th class="num">Harga per kg</th>'
           '<th class="num">Vs bulan lalu</th><th class="num">Vs setahun lalu</th><th>Tren 24 bulan</th>'
           '<th class="num">Kisaran antarprovinsi (Rp)</th></tr></thead><tbody>']
    last = None
    for r in rows:
        if r["kelompok"] != last:
            out.append(f'<tr class="grp"><td colspan="6">{r["kelompok"]}</td></tr>')
            last = r["kelompok"]
        col = UP if (r["yoy"] == r["yoy"] and r["yoy"] and r["yoy"] > 0) else DOWN
        out.append(
            f'<tr><td class="nm">{r["nama"]}</td><td class="num price">{rp(r["harga"])}</td>'
            f'<td class="num">{pill(r["mom"])}</td><td class="num">{pill(r["yoy"])}</td>'
            f'<td>{sparkline(r["spark"], color=col)}</td>'
            f'<td class="num"><small>{rp(r["lo"]).replace("Rp ", "")} – {rp(r["hi"]).replace("Rp ", "")}</small></td></tr>')
    out.append("</tbody></table>")
    return "".join(out)


def position_html(items, since):
    head = (f'<div class="poshead"><span></span><div class="sc"><span>Termurah sejak {since}</span><span>Termahal</span></div>'
            '<span>Harga/kg</span><span>Posisi</span></div>')
    rows = "".join(
        f'<div class="pos" title="Terendah {rp(i["lo"])} ({i["loM"]}); tertinggi {rp(i["hi"])} ({i["hiM"]})"><span class="n">{i["n"]}</span>'
        f'<div class="t"><i style="width:{max(2, i["pct"] * 100):.0f}%"></i></div><span class="p">{rp(i["cur"])}</span>'
        f'<span class="q">{i["pct"] * 100:.0f}%</span></div>' for i in items)
    return head + rows


def prov_table_html(rows):
    out = ['<table class="board"><thead><tr><th>Bahan pokok</th><th class="num">Harga per kg</th><th class="num">Vs rata-rata nasional</th></tr></thead><tbody>']
    for r in rows:
        out.append(f'<tr><td class="nm">{r["nama"]}</td><td class="num price">{rp(r["harga"])}</td><td class="num">{pill(r["diff"])}</td></tr>')
    out.append("</tbody></table>")
    return "".join(out)


def flow_html(steps):
    return '<div class="flow">' + "".join(
        f'<div class="fl"><div class="no">{i + 1}</div><div><h5>{t}</h5><p>{d}</p></div><div class="res">{r}</div></div>'
        for i, (t, d, r) in enumerate(steps)) + "</div>"


def glossary_html(items):
    return '<div class="gl">' + "".join(f'<div class="w">{w}</div><div>{d}</div>' for w, d in items) + "</div>"


# ----------------------------------------------------------------------------
# Peta SVG
# ----------------------------------------------------------------------------
def map_paths(geo, k=19.57, lon0=94.5, lat0=6.5, tol=0.7):
    out = []
    for f in geo["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        d, xs = [], []
        for poly in polys:
            for ring in poly:
                pts = [((lo - lon0) * k, (lat0 - la) * k) for lo, la in ring]
                keep = [pts[0]]
                for p in pts[1:-1]:
                    if abs(p[0] - keep[-1][0]) + abs(p[1] - keep[-1][1]) >= tol:
                        keep.append(p)
                if len(keep) < 3:
                    continue
                d.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in keep) + "Z")
                xs += [p[0] for p in keep]
        if d:
            out.append({"code": int(f["properties"]["kode"]), "d": "".join(d), "cx": round(sum(xs) / len(xs), 1)})
    return out


MAP = r"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{--ink:#10302F;--teal:#1B6F6A;--line:#D3E1DE;--muted:#5A7573}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Plus Jakarta Sans','Segoe UI',system-ui,sans-serif;color:var(--ink);background:#fff}
.bar{display:flex;align-items:center;gap:14px;padding:2px 2px 12px}
#play{font:600 14px 'Plus Jakarta Sans',sans-serif;background:var(--teal);color:#fff;border:none;border-radius:8px;padding:9px 18px;cursor:pointer;min-width:104px}
#play:hover{background:#0F4C4A}
#lab{font:700 22px 'Plus Jakarta Sans',sans-serif;min-width:128px;letter-spacing:-.01em}
#sl{flex:1;accent-color:var(--teal);height:6px}
.grid{display:grid;grid-template-columns:1fr 300px;gap:20px}
.mapwrap{position:relative;background:#F1F6F5;border-radius:10px;padding:6px;border:1px solid var(--line)}
svg#map{width:100%;height:auto;display:block}
.prov{fill:#DDE6E4;stroke:#fff;stroke-width:.8;transition:fill .35s;cursor:pointer}
.prov:hover{stroke:var(--ink);stroke-width:1.6}
.prov.sel{stroke:var(--ink);stroke-width:2.4}
.tip{position:absolute;pointer-events:none;background:var(--ink);color:#fff;padding:7px 11px;border-radius:6px;font-size:12.5px;line-height:1.45;opacity:0;transition:opacity .1s;white-space:nowrap;z-index:5}
.tip b{font-weight:700}
.leg{position:absolute;left:14px;bottom:12px;width:240px;font-size:11.5px;color:var(--muted);background:rgba(255,255,255,.9);border:1px solid var(--line);border-radius:6px;padding:6px 8px}
.leg .g{height:8px;border-radius:2px;margin-bottom:3px}
.leg .r{display:flex;justify-content:space-between;font-weight:600;color:var(--ink)}
.leg .w{display:flex;justify-content:space-between}
.hint{position:absolute;right:10px;top:10px;font-size:11.5px;color:var(--muted);background:rgba(255,255,255,.9);border:1px solid var(--line);border-radius:6px;padding:3px 10px}
.side h4{font-size:13.5px;font-weight:700;margin:2px 0 6px}
.rk{display:grid;grid-template-columns:112px 1fr 70px;gap:6px;align-items:center;padding:4px;font-size:12.5px;cursor:pointer;border-radius:5px}
.rk:hover{background:#EEF4F3}
.rk i{display:block;height:8px;border-radius:3px}
.rk b{text-align:right;font-weight:600;font-variant-numeric:tabular-nums}
.back{font-size:12.5px;font-weight:600;color:var(--teal);cursor:pointer;margin-bottom:8px}
.big{font-size:28px;font-weight:700;line-height:1.15;letter-spacing:-.02em}
.sub{color:var(--muted);font-size:12.5px;margin:3px 0 10px;line-height:1.5}
.d{font-weight:700}.up{color:#8F2F22}.dn{color:#14575A}
@media (max-width:780px){.grid{grid-template-columns:1fr}}
</style></head><body>
<div class="bar"><button id="play">▶ Putar</button><span id="lab"></span><input id="sl" type="range" min="0" value="0"></div>
<div class="grid">
 <div class="mapwrap" id="mw"><svg id="map" viewBox="0 0 920 352"></svg><div class="tip" id="tip"></div>
  <div class="leg"><div class="g" id="lg"></div><div class="r"><span id="l0"></span><span id="l1"></span></div><div class="w"><span id="w0"></span><span id="w1"></span></div></div>
  <div class="hint">Klik provinsi untuk detail</div></div>
 <div class="side" id="side"></div>
</div>
<script>
const D=__DATA__,P=__PATHS__,N=D.months.length;
const STOPS=D.kind==='price'?['#E8F3F0','#A9D1CA','#5FA39B','#2A7F7A','#0E3B3F']:['#2A7F7A','#F1F4F3','#B5483A'];
const hex=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
function ramp(t){t=Math.max(0,Math.min(1,t));const s=t*(STOPS.length-1),i=Math.min(Math.floor(s),STOPS.length-2),f=s-i,a=hex(STOPS[i]),b=hex(STOPS[i+1]);
 return 'rgb('+a.map((v,k)=>Math.round(v+(b[k]-v)*f)).join(',')+')'}
const rp=n=>'Rp '+Math.round(n).toLocaleString('id-ID');
const pc=v=>(v>=0?'+':'−')+Math.abs(v).toFixed(1).replace('.',',')+'%';
function f(v){if(v==null)return 'belum ada data';return D.fmt==='rp'?rp(v):pc(v)}
const ns='http://www.w3.org/2000/svg',svg=document.getElementById('map'),tip=document.getElementById('tip'),mw=document.getElementById('mw');
let i=N-1,sel=null,timer=null,els={};
const sl=document.getElementById('sl');sl.max=N-1;sl.value=i;
P.forEach(p=>{const e=document.createElementNS(ns,'path');e.setAttribute('d',p.d);e.classList.add('prov');els[p.code]=e;svg.appendChild(e);
 e.addEventListener('mouseenter',()=>{svg.appendChild(e);const v=(D.vals[p.code]||[])[i];tip.innerHTML='<b>'+D.names[p.code]+'</b><br>'+f(v);tip.style.opacity=1});
 e.addEventListener('mousemove',ev=>{const r=mw.getBoundingClientRect();let x=ev.clientX-r.left+14,y=ev.clientY-r.top+14;if(x>r.width-170)x-=190;tip.style.left=x+'px';tip.style.top=y+'px'});
 e.addEventListener('mouseleave',()=>tip.style.opacity=0);
 e.addEventListener('click',()=>{sel=p.code;render()})});
document.getElementById('lg').style.background='linear-gradient(90deg,'+STOPS.join(',')+')';
document.getElementById('l0').textContent=f(D.lo);document.getElementById('l1').textContent=f(D.hi);
document.getElementById('w0').textContent=D.w0;document.getElementById('w1').textContent=D.w1;
function chart(code){const s=D.vals[code]||[],w=300,h=112,all=s.concat(D.nat).filter(v=>v!=null),lo=Math.min(...all),hi=Math.max(...all),sp=(hi-lo)||1;
 const X=k=>6+k/(N-1)*(w-12),Y=v=>h-8-(v-lo)/sp*(h-18);
 const path=a=>{let d='',pen=false;a.forEach((v,k)=>{if(v==null){pen=false;return}d+=(pen?'L':'M')+X(k).toFixed(1)+','+Y(v).toFixed(1);pen=true});return d};
 return '<svg width="'+w+'" height="'+h+'"><path d="'+path(D.nat)+'" fill="none" stroke="#9DBFBA" stroke-width="2"/><path d="'+path(s)+'" fill="none" stroke="#1B6F6A" stroke-width="2.4"/>'+
  '<line x1="'+X(i)+'" x2="'+X(i)+'" y1="0" y2="'+h+'" stroke="#10302F" stroke-dasharray="3 3"/></svg>'}
function render(){
 document.getElementById('lab').textContent=D.months[i];sl.value=i;
 Object.keys(els).forEach(c=>{const v=(D.vals[c]||[])[i];els[c].style.fill=v==null?'#DDE6E4':ramp((v-D.lo)/((D.hi-D.lo)||1));els[c].classList.toggle('sel',+c===sel)});
 const side=document.getElementById('side');
 if(sel==null){
  const ent=Object.entries(D.vals).map(([c,a])=>[c,a[i]]).filter(e=>e[1]!=null).sort((a,b)=>b[1]-a[1]);
  const mx=Math.max(...ent.map(e=>Math.abs(e[1])))||1;
  const row=(e,col)=>'<div class="rk" onclick="sel='+e[0]+';render()"><span>'+D.names[e[0]]+'</span><span><i style="width:'+Math.max(4,Math.abs(e[1])/mx*100)+'%;background:'+col+'"></i></span><b>'+f(e[1]).toString().replace('Rp ','')+'</b></div>';
  side.innerHTML='<h4>'+D.r0+', '+D.months[i]+'</h4>'+ent.slice(0,6).map(e=>row(e,'#0F4C4A')).join('')+'<h4 style="margin-top:14px">'+D.r1+'</h4>'+ent.slice(-6).reverse().map(e=>row(e,'#7DB3AC')).join('');
 }else{
  const v=(D.vals[sel]||[])[i],n=D.nat[i];let cmp='';
  if(v!=null&&D.mode==='harga'&&n!=null){const d=(v/n-1)*100;cmp='<span class="d '+(d>0?'up':'dn')+'">'+pc(d)+'</span> dibanding harga tengah nasional ('+rp(n)+')'}
  else if(v!=null&&D.mode==='yoy'){cmp=v>=0?'Naik dibanding bulan yang sama tahun lalu':'Turun dibanding bulan yang sama tahun lalu'}
  else if(v!=null&&D.mode==='diff'){cmp=v>=0?'Di atas harga tengah nasional':'Di bawah harga tengah nasional'}
  side.innerHTML='<div class="back" onclick="sel=null;render()">← Kembali ke peringkat</div><h4 style="font-size:16px">'+D.names[sel]+'</h4><div class="big">'+f(v)+'</div><div class="sub">'+D.title+', '+D.months[i]+'<br>'+cmp+'</div>'+chart(sel)+
   '<div class="sub" style="margin-top:4px"><span style="color:#1B6F6A">━</span> '+D.names[sel]+' &nbsp; <span style="color:#9DBFBA">━</span> '+D.natlabel+'</div>';
 }}
function play(){if(timer){clearInterval(timer);timer=null;document.getElementById('play').textContent='▶ Putar';return}
 if(i>=N-1)i=0;document.getElementById('play').textContent='⏸ Jeda';
 timer=setInterval(()=>{i++;if(i>=N-1){i=N-1;clearInterval(timer);timer=null;document.getElementById('play').textContent='▶ Putar'}render()},D.speed)}
document.getElementById('play').onclick=play;sl.oninput=()=>{i=+sl.value;render()};
render();
</script></body></html>"""


def map_html(data: dict, paths: list) -> str:
    j = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    return MAP.replace("__DATA__", j(data)).replace("__PATHS__", j(paths))
