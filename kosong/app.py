import json

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

import ui
from data_prep import BASE, KOM, MIN_COV, PROV, build, label_bulan
from ui import DOWN, INK, MUTED, OCHRE, SCALE_DIV, STEEL, TEAL, TEAL_M, UP, num_id, pct_txt, rp

st.set_page_config(page_title="Pantau Pangan Indonesia", page_icon=":material/query_stats:", layout="wide")
st.markdown(ui.CSS, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------
@st.cache_data(show_spinner="Menyiapkan data…")
def get_data():
    return build()


@st.cache_data
def get_raw_sample():
    return pd.read_csv(BASE / "harga-pangan-bulanan.csv", nrows=5)


@st.cache_resource
def get_geo():
    with open(BASE / "indonesia-prov.geojson", encoding="utf-8") as f:
        return json.load(f)


@st.cache_resource
def get_paths():
    return ui.map_paths(get_geo())


df_all, nas_all, cov, log = get_data()
valid = list(cov[cov >= MIN_COV].index)
dv = df_all[df_all["n_prov"] >= MIN_COV].copy()
nv = nas_all[nas_all["n_prov"] >= MIN_COV].copy()
latest = valid[-1]

COMS = list(KOM.keys())
fmt_com = lambda c: KOM[c][0]
low = lambda c: KOM[c][0].lower()
PROV_NAMES = sorted(PROV.values())
EVENTS = [("2020-03-02", "Kasus COVID-19 pertama di RI"), ("2022-04-28", "Larangan ekspor CPO"),
          ("2022-09-03", "Kenaikan harga BBM")]
BULAN_PANJANG = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
BULAN_PENDEK = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
LINE_COLORS = [UP, STEEL, OCHRE, "#7A6C9C", TEAL_M]
fid = lambda n: f"{n:,}".replace(",", ".")


def panel(name):
    return st.container(key=f"panel_{name}")


def ctrl(name):
    return st.container(key=f"ctrl_{name}")


def md(x):
    st.markdown(x, unsafe_allow_html=True)


def show(fig):
    st.plotly_chart(fig, width="stretch", theme=None)


def fig_style(fig, h=400, t=10, **kw):
    fig.update_layout(height=h, separators=",.", margin=dict(l=8, r=8, t=t, b=8), **kw)
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    return fig


def embed(doc, fallback_height):
    if hasattr(st, "iframe"):
        st.iframe(doc, height="content")
    else:
        components.html(doc, height=fallback_height, scrolling=False)


# ----------------------------------------------------------------------------
# 1. Ringkasan Harga
# ----------------------------------------------------------------------------
def page_ringkasan():
    cur = nv[nv.tanggal == latest].set_index("commodity")
    dcur = dv[dv.tanggal == latest]
    ago = label_bulan(latest - pd.DateOffset(years=1))
    md(ui.page_header("Harga Pangan Indonesia", f"Pantau harga 10 bahan pokok di 34 provinsi, dari bulan ke bulan. Data terbaru: {label_bulan(latest)}."))
    l1, l2, l3 = st.columns(3)
    l1.page_link(P_PETA, label="Lihat peta harga", icon=":material/map:")
    l2.page_link(P_TREN, label="Lihat tren harga", icon=":material/show_chart:")
    l3.page_link(P_BELANJA, label="Hitung biaya belanja", icon=":material/calculate:")

    yo = cur["yoy"].dropna().sort_values()
    gap = (cur["max"] / cur["min"]).sort_values()
    pidx = dcur.groupby("provinsi")["indeks_nas"].mean().sort_values()
    up, dn, g1 = yo.index[-1], yo.index[0], gap.index[-1]
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(ui.kpi("Naik paling tinggi dalam setahun", pct_txt(yo.iloc[-1], 1), KOM[up][0], "up"), unsafe_allow_html=True)
    k2.markdown(ui.kpi("Turun paling dalam dalam setahun", pct_txt(yo.iloc[0], 1), KOM[dn][0], "down"), unsafe_allow_html=True)
    k3.markdown(ui.kpi("Selisih antardaerah terbesar", f"{num_id(gap.iloc[-1])}×", f"{KOM[g1][0]}: termahal vs termurah"), unsafe_allow_html=True)
    k4.markdown(ui.kpi("Provinsi dengan harga tertinggi", pidx.index[-1], f"{pct_txt(pidx.iloc[-1] - 100, 0)} dari rata-rata nasional"), unsafe_allow_html=True)

    gcol, pcol = st.columns([1.15, 1], gap="medium")
    with gcol:
        with panel("anim"):
            md(ui.panel_title("Harga bahan pokok bulan ini", "Per kilogram, dengan perubahan dibanding setahun lalu."))
            st.image(str(BASE.parent / "assets" / "pangan.gif"), width="stretch")
            md(ui.mini_stats([("34", "provinsi"), (str(len(COMS)), "bahan pokok"), (str(len(valid)), "bulan data"), (fid(len(df_all)), "catatan harga")]))
    with pcol:
        with panel("pie"):
            com_p = st.session_state.get("home_pie", "beras")
            yy = dcur[dcur.commodity == com_p]["yoy"].dropna()
            n_big, n_up_, n_dn = int((yy > 10).sum()), int(((yy > 0) & (yy <= 10)).sum()), int((yy <= 0).sum())
            md(ui.panel_title(f"Harga {low(com_p)} naik di {n_big + n_up_} dari {len(yy)} provinsi", f"Dibanding {ago}."))
            st.selectbox("Bahan pokok", COMS, format_func=fmt_com, key="home_pie", label_visibility="collapsed")
            fp_ = go.Figure(go.Pie(labels=["Naik lebih dari 10%", "Naik 0–10%", "Turun atau tetap"], values=[n_big, n_up_, n_dn],
                                   hole=0.5, sort=False, direction="clockwise", marker=dict(colors=[UP, "#E0A89F", DOWN], line=dict(color="#fff", width=2)),
                                   texttemplate="%{value}", textfont=dict(size=14, color="#fff"), textposition="inside",
                                   hovertemplate="%{label}: %{value} provinsi (%{percent})<extra></extra>"))
            fp_.add_annotation(text=f"<b>{len(yy)}</b><br>provinsi", x=0.5, y=0.5, showarrow=False, font=dict(size=14, color=INK))
            fig_style(fp_, 270, t=6, legend=dict(orientation="h", y=-0.06, x=0.5, xanchor="center"), showlegend=True)
            show(fp_)

    with panel("board"):
        md(ui.panel_title("Harga bahan pokok per kilogram", f"{label_bulan(latest)}. Merah (▲) berarti naik, hijau (▼) berarti turun."))
        rows = []
        for c in COMS:
            r = cur.loc[c]
            sp = nv[(nv.commodity == c) & (nv.tanggal > latest - pd.DateOffset(months=24))]["median"].dropna().tolist()
            rows.append(dict(nama=KOM[c][0], kelompok=KOM[c][1], harga=r["median"], mom=r["mom"], yoy=r["yoy"], spark=sp, lo=r["min"], hi=r["max"]))
        md(ui.board_html(rows))

    left, right = st.columns(2, gap="medium")
    items = []
    for c in COMS:
        s = nv[nv.commodity == c].dropna(subset=["median"]).sort_values("tanggal")
        lo_r, hi_r, cv_ = s.loc[s["median"].idxmin()], s.loc[s["median"].idxmax()], float(s.iloc[-1]["median"])
        span = float(hi_r["median"] - lo_r["median"])
        items.append({"n": KOM[c][0], "cur": cv_, "lo": float(lo_r["median"]), "hi": float(hi_r["median"]),
                      "loM": label_bulan(lo_r.tanggal), "hiM": label_bulan(hi_r.tanggal), "pct": (cv_ - float(lo_r["median"])) / span if span else .5})
    with left:
        with panel("pos"):
            md(ui.panel_title("Seberapa mahal dibanding riwayatnya?", f"0% = harga termurah, 100% = harga termahal sejak {label_bulan(valid[0])}."))
            md(ui.position_html(items, label_bulan(valid[0])))
    with right:
        with panel("myprov"):
            mine = st.session_state.get("home_prov", "DKI Jakarta")
            md(ui.panel_title(f"Harga di {mine}", "Dibanding rata-rata nasional."))
            st.selectbox("Provinsi", PROV_NAMES, index=PROV_NAMES.index("DKI Jakarta"), key="home_prov", label_visibility="collapsed")
            pr = dcur[dcur.provinsi == mine].set_index("commodity")
            trows = [dict(nama=KOM[c][0], harga=pr.loc[c, "harga"], diff=pr.loc[c, "indeks_nas"] - 100) for c in COMS if c in pr.index]
            md(ui.prov_table_html(trows))


# ----------------------------------------------------------------------------
# 2. Peta Sebaran Harga
# ----------------------------------------------------------------------------
def page_peta():
    md(ui.page_header("Peta Sebaran Harga", "Makin gelap, makin mahal. Tekan Putar untuk melihat perubahan dari bulan ke bulan."))
    MODES = {
        "Harga (Rp per kg)": dict(col="harga", kind="price", fmt="rp", mode="harga", w0="lebih murah", w1="lebih mahal", r0="Tertinggi", r1="Terendah", nl="Harga tengah nasional"),
        "Perubahan dibanding setahun lalu": dict(col="yoy", kind="div", fmt="pct", mode="yoy", w0="turun", w1="naik", r0="Naik paling banyak", r1="Turun paling banyak", nl="Nasional"),
        "Selisih dari rata-rata nasional": dict(col="diff", kind="div", fmt="pct", mode="diff", w0="di bawah rata-rata", w1="di atas rata-rata", r0="Paling di atas rata-rata", r1="Paling di bawah rata-rata", nl="Rata-rata nasional (0%)"),
    }
    with ctrl("map"):
        m1, m2 = st.columns([1.1, 3])
        com = m1.selectbox("Bahan pokok", COMS, format_func=fmt_com, key="map_com")
        mname = m2.radio("Tampilkan", list(MODES), key="map_metric", horizontal=True)
    M = MODES[mname]
    dm = d_rng[d_rng.commodity == com].copy()
    dm["diff"] = dm["indeks_nas"] - 100
    mths = sorted(dm.tanggal.unique())
    pvt = dm.pivot(index="tanggal", columns="province_code", values=M["col"]).reindex(mths)
    vals = {str(int(c)): [None if pd.isna(x) else round(float(x), 1) for x in pvt[c]] for c in pvt.columns}
    nser = n_rng[n_rng.commodity == com].set_index("tanggal").reindex(mths)
    if M["mode"] == "harga":
        nat = [None if pd.isna(x) else float(x) for x in nser["median"]]
    elif M["mode"] == "yoy":
        nat = [None if pd.isna(x) else round(float(x), 1) for x in nser["yoy"]]
    else:
        nat = [0.0] * len(mths)
    allv = dm[M["col"]].dropna()
    lo, hi = float(allv.quantile(0.02)), float(allv.quantile(0.98))
    if M["kind"] == "div":
        half = max(abs(lo), abs(hi))
        lo, hi = -half, half
    data = {"months": [label_bulan(t) for t in mths], "vals": vals, "nat": nat, "natlabel": M["nl"],
            "names": {str(k): v for k, v in PROV.items()}, "kind": M["kind"], "fmt": M["fmt"], "mode": M["mode"],
            "lo": lo, "hi": hi, "w0": M["w0"], "w1": M["w1"], "r0": M["r0"], "r1": M["r1"], "title": KOM[com][0], "speed": 450}
    last_rows = dm[dm.tanggal == mths[-1]].dropna(subset=["harga"]).sort_values("harga")
    with panel("map"):
        if len(last_rows) >= 2:
            a, b = last_rows.iloc[0], last_rows.iloc[-1]
            md(ui.panel_title(f"Harga {low(com)} tertinggi di {b.provinsi}, terendah di {a.provinsi}",
                              f"{label_bulan(mths[-1])}: {rp(b.harga)} vs {rp(a.harga)} per kg. Klik provinsi untuk detail."))
        embed(ui.map_html(data, get_paths()), 640)


# ----------------------------------------------------------------------------
# 3. Tren Harga
# ----------------------------------------------------------------------------
def page_tren():
    md(ui.page_header("Tren Harga", "Bagaimana harga berubah sejak awal data, dan bahan pokok mana yang naik paling banyak."))
    with ctrl("trend"):
        t1, t2, t3, t4 = st.columns([1.1, 2.2, 1.5, 1.1])
        com_t = t1.selectbox("Bahan pokok", COMS, format_func=fmt_com, key="tr_com")
        provs = t2.multiselect("Bandingkan dengan provinsi", PROV_NAMES, default=["DKI Jakarta", "Sulawesi Selatan", "Papua"], key="tr_prov")
        mode_t = t3.radio("Satuan", ["Harga (Rp per kg)", "Persen perubahan sejak awal"], key="tr_mode")
        show_ev = t4.toggle("Tandai peristiwa", value=True, key="tr_ev")

    nn = n_rng[n_rng.commodity == com_t].sort_values("tanggal")
    sv = nn.dropna(subset=["median"])
    head = f"Harga {low(com_t)}"
    if not sv.empty:
        first, last = sv.iloc[0], sv.iloc[-1]
        peak, trough = sv.loc[sv["median"].idxmax()], sv.loc[sv["median"].idxmin()]
        chg = (last["median"] / first["median"] - 1) * 100
        head = f"Harga {low(com_t)} {'naik' if chg > 0 else 'turun'} {num_id(abs(chg), 0)}% sejak {label_bulan(first.tanggal)}"
        s1, s2, s3, s4 = st.columns(4)
        s1.markdown(ui.kpi(f"Harga {label_bulan(last.tanggal)}", rp(last["median"]), "harga tengah nasional"), unsafe_allow_html=True)
        s2.markdown(ui.kpi(f"Sejak {label_bulan(first.tanggal)}", pct_txt(chg), f"dari {rp(first['median'])}", "up" if chg > 0 else "down"), unsafe_allow_html=True)
        s3.markdown(ui.kpi("Tertinggi", rp(peak["median"]), label_bulan(peak.tanggal)), unsafe_allow_html=True)
        s4.markdown(ui.kpi("Terendah", rp(trough["median"]), label_bulan(trough.tanggal)), unsafe_allow_html=True)

    pct_mode = mode_t.startswith("Persen")
    base_n = sv["median"].iloc[0] if pct_mode and not sv.empty else 1
    tr = (lambda s: (s / base_n - 1) * 100) if pct_mode else (lambda s: s)
    with panel("trend"):
        md(ui.panel_title(head, "Garis tebal: harga tengah nasional. Area: kisaran harga sebagian besar provinsi."))
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=nn.tanggal, y=tr(nn.p90), line=dict(width=0), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=nn.tanggal, y=tr(nn.p10), fill="tonexty", fillcolor="rgba(27,111,106,.14)", line=dict(width=0),
                                 name="Kisaran sebagian besar provinsi", hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=nn.tanggal, y=tr(nn["median"]), name="Harga tengah nasional", line=dict(width=3.5, color=INK), connectgaps=True))
        for k, p in enumerate(provs):
            pdx = d_rng[(d_rng.commodity == com_t) & (d_rng.provinsi == p)].sort_values("tanggal")
            if pdx.empty:
                continue
            b = pdx.harga.iloc[0] if pct_mode else 1
            y = (pdx.harga / b - 1) * 100 if pct_mode else pdx.harga
            fig.add_trace(go.Scatter(x=pdx.tanggal, y=y, name=p, mode="lines", line=dict(width=2, color=LINE_COLORS[k % len(LINE_COLORS)]), connectgaps=True))
        if show_ev:
            for dt, txt in EVENTS:
                if start <= pd.Timestamp(dt) <= end:
                    fig.add_shape(type="line", x0=dt, x1=dt, y0=0, y1=1, yref="paper", line=dict(color="#9DBFBA", dash="dot", width=1.4))
                    fig.add_annotation(x=dt, y=1, yref="paper", text=txt, showarrow=False, textangle=-90, xanchor="right", yanchor="top", font=dict(size=10.5, color=MUTED))
        fig_style(fig, 500, t=56, hovermode="x unified", yaxis_title="Perubahan sejak awal (%)" if pct_mode else "Rupiah per kg",
                  legend=dict(orientation="h", y=1.12),
                  xaxis=dict(rangeslider=dict(visible=True, thickness=0.06),
                             rangeselector=dict(y=1.0, buttons=[dict(count=1, label="1 th", step="year", stepmode="backward"),
                                                                dict(count=3, label="3 th", step="year", stepmode="backward"),
                                                                dict(step="all", label="Semua")])))
        show(fig)

    with panel("rank"):
        span_opt = st.session_state.get("tr_span", f"Sejak {label_bulan(months_rng[0])}")
        if span_opt.startswith("Sejak"):
            pmx = n_rng.pivot(index="tanggal", columns="commodity", values="median")
            ch = {c: (pmx[c].dropna().iloc[-1] / pmx[c].dropna().iloc[0] - 1) * 100 for c in COMS if pmx[c].notna().sum() > 1}
            sub = f"{label_bulan(months_rng[0])} ke {label_bulan(months_rng[-1])}"
        else:
            ye = nv[nv.tanggal == months_rng[-1]].set_index("commodity")["yoy"]
            ch = {c: ye[c] for c in COMS if c in ye.index and pd.notna(ye[c])}
            sub = f"{label_bulan(months_rng[-1])} dibanding setahun sebelumnya"
        cdf = pd.DataFrame({"Bahan pokok": [KOM[c][0] for c in ch], "Perubahan (%)": list(ch.values())}).sort_values("Perubahan (%)")
        md(ui.panel_title(f"{cdf.iloc[-1]['Bahan pokok']} naik paling banyak ({pct_txt(cdf.iloc[-1]['Perubahan (%)'], 0)})", f"Perubahan harga semua bahan pokok, {sub}."))
        st.radio("Periode", [f"Sejak {label_bulan(months_rng[0])}", "Setahun terakhir"], horizontal=True, key="tr_span", label_visibility="collapsed")
        fb = go.Figure(go.Bar(x=cdf["Perubahan (%)"], y=cdf["Bahan pokok"], orientation="h",
                              marker_color=[UP if v > 0 else DOWN for v in cdf["Perubahan (%)"]],
                              text=[pct_txt(v, 0) for v in cdf["Perubahan (%)"]], textposition="outside", cliponaxis=False,
                              hovertemplate="%{y}: %{text}<extra></extra>"))
        fig_style(fb, 350, t=6, xaxis_title="Perubahan harga (%)")
        show(fb)


# ----------------------------------------------------------------------------
# 4. Pola Musiman
# ----------------------------------------------------------------------------
def page_musiman():
    md(ui.page_header("Pola Musiman", "Kapan harga biasanya naik atau turun, dan bahan pokok mana yang paling sering berubah."))
    with ctrl("musim"):
        com_m = st.selectbox("Bahan pokok", COMS, format_func=fmt_com, key="ms_com")
    sn = nv[nv.commodity == com_m].dropna(subset=["median"]).copy()
    sn["tahun"], sn["bulan"] = sn.tanggal.dt.year, sn.tanggal.dt.month
    sn = sn[sn.groupby("tahun")["median"].transform("size") >= 10]
    sn["dev"] = (sn["median"] / sn.groupby("tahun")["median"].transform("mean") - 1) * 100
    avg = sn.groupby("bulan")["dev"].mean().reindex(range(1, 13))
    with panel("musim"):
        if avg.notna().any():
            mx, mn = int(avg.idxmax()), int(avg.idxmin())
            md(ui.panel_title(f"Harga {low(com_m)} biasanya tertinggi di {BULAN_PANJANG[mx - 1]}, terendah di {BULAN_PANJANG[mn - 1]}",
                              "Selisih dari rata-rata tahunan (%), dirata-ratakan dari beberapa tahun. Merah = lebih mahal, teal = lebih murah."))
        fm = go.Figure(go.Bar(x=BULAN_PENDEK, y=avg.values, marker_color=[UP if v > 0 else DOWN for v in avg.values],
                              text=[pct_txt(v, 1) for v in avg.values], textposition="outside", cliponaxis=False,
                              hovertemplate="%{x}: %{text} dari rata-rata tahunan<extra></extra>"))
        fig_style(fm, 360, t=20, yaxis_title="Selisih dari rata-rata (%)")
        show(fm)
        with st.expander("Rincian per tahun"):
            pvz = sn.pivot(index="tahun", columns="bulan", values="dev").reindex(columns=range(1, 13))
            fh = px.imshow(pvz.values, x=BULAN_PENDEK, y=pvz.index.astype(str), color_continuous_scale=SCALE_DIV, color_continuous_midpoint=0,
                           aspect="auto", labels=dict(color="%"))
            show(fig_style(fh, 330))

    vol = n_rng.assign(a=n_rng["mom"].abs()).groupby("commodity")["a"].mean().reset_index()
    vol["Bahan pokok"] = vol.commodity.map(fmt_com)
    vol = vol.sort_values("a")
    with panel("volatil"):
        md(ui.panel_title(f"{vol.iloc[-1]['Bahan pokok']} paling sering berubah harganya, {vol.iloc[0]['Bahan pokok']} paling stabil",
                          "Rata-rata besar perubahan harga per bulan (naik atau turun, dalam %)."))
        fv = go.Figure(go.Bar(x=vol["a"], y=vol["Bahan pokok"], orientation="h", marker_color=TEAL,
                              text=[f"{num_id(v)}%" for v in vol["a"]], textposition="outside", cliponaxis=False,
                              hovertemplate="%{y}: rata-rata berubah %{text} per bulan<extra></extra>"))
        fig_style(fv, 340, t=6, xaxis_title="Perubahan harga per bulan (%)")
        show(fv)


# ----------------------------------------------------------------------------
# 5. Perbandingan Antarpulau
# ----------------------------------------------------------------------------
def page_pulau():
    md(ui.page_header("Perbandingan Antarpulau", "Beda harga antarwilayah pada satu bulan, dan seberapa lebar jaraknya dari waktu ke waktu."))
    with ctrl("disp"):
        d1, d2 = st.columns([1.1, 2])
        com_d = d1.selectbox("Bahan pokok", COMS, format_func=fmt_com, key="ds_com")
        ref_i = d2.select_slider("Bulan", options=list(range(len(months_rng))), value=len(months_rng) - 1,
                                 format_func=lambda i: label_bulan(months_rng[i]), key="ds_month")
    ref_t = months_rng[ref_i]
    bx = d_rng[(d_rng.commodity == com_d) & (d_rng.tanggal == ref_t)]
    mean_p = bx.groupby("pulau")["harga"].mean().sort_values(ascending=False)
    with panel("pulau"):
        if len(mean_p) >= 2:
            md(ui.panel_title(f"Harga {low(com_d)} tertinggi di {mean_p.index[0]}, terendah di {mean_p.index[-1]}",
                              f"{label_bulan(ref_t)}. Batang: rata-rata pulau. Titik: tiap provinsi."))
        fp = go.Figure()
        fp.add_trace(go.Bar(x=mean_p.index, y=mean_p.values, marker_color=TEAL, name="Rata-rata pulau",
                            text=[rp(v) for v in mean_p.values], textposition="inside", insidetextanchor="start", textfont=dict(color="white", size=12),
                            hovertemplate="%{x}: %{text}<extra></extra>"))
        fp.add_trace(go.Scatter(x=bx.pulau, y=bx.harga, mode="markers", name="Provinsi", text=bx.provinsi,
                                marker=dict(size=9, color="white", line=dict(width=1.8, color=INK)),
                                hovertemplate="<b>%{text}</b><br>Rp %{y:,.0f}<extra></extra>"))
        fp.update_xaxes(categoryorder="array", categoryarray=list(mean_p.index))
        fig_style(fp, 410, t=10, yaxis_title="Rupiah per kg", legend=dict(orientation="h", y=1.08, x=1, xanchor="right"))
        show(fp)
    gp = n_rng[n_rng.commodity == com_d].dropna(subset=["max", "min"]).sort_values("tanggal")
    gp = gp.assign(selisih=gp["max"] - gp["min"])
    with panel("gap"):
        if len(gp):
            l_ = gp.iloc[-1]
            md(ui.panel_title(f"Selisih provinsi termahal dan termurah: {rp(l_.selisih)} per kg",
                              f"{label_bulan(l_.tanggal)}: {rp(l_['max'])} vs {rp(l_['min'])}. Garis menunjukkan selisih tiap bulan."))
        fg = go.Figure(go.Scatter(x=gp.tanggal, y=gp.selisih, fill="tozeroy", line=dict(color=TEAL, width=2.4), fillcolor="rgba(27,111,106,.14)",
                                  hovertemplate="%{x|%b %Y}: selisih Rp %{y:,.0f} per kg<extra></extra>"))
        fig_style(fg, 310, t=6, yaxis_title="Selisih (Rp per kg)", hovermode="x unified", yaxis_tickformat=",.0f")
        show(fg)


# ----------------------------------------------------------------------------
# 6. Kalkulator Belanja
# ----------------------------------------------------------------------------
def page_belanja():
    md(ui.page_header("Kalkulator Belanja", "Isi kebutuhan sebulan dalam kilogram. Angka awal hanya contoh."))
    defaults = dict(beras=10, gula_pasir=1, minyak_goreng=2, telur_ayam=2, daging_ayam=2, daging_sapi=0.5,
                    bawang_merah=1, bawang_putih=0.5, cabai_merah=0.5, cabai_rawit=0.25)
    qty = {}
    with ctrl("basket"):
        for row in (COMS[:5], COMS[5:]):
            for cc, c in zip(st.columns(5), row):
                qty[c] = cc.number_input(f"{KOM[c][0]} (kg)", 0.0, 100.0, float(defaults[c]), 0.25, key=f"q_{c}")
        kc1, kc2 = st.columns([2, 1])
        mi = kc1.select_slider("Harga bulan", options=list(range(len(valid))), value=len(valid) - 1,
                               format_func=lambda i: label_bulan(valid[i]), key="bk_month")
        mine_b = kc2.selectbox("Provinsi Anda", PROV_NAMES, index=PROV_NAMES.index("DKI Jakarta"), key="bk_prov")

    pv = dv[dv.tanggal == valid[mi]].pivot(index="provinsi", columns="commodity", values="harga")[COMS].dropna()
    cost = (pv * pd.Series(qty)).sum(axis=1).sort_values()
    if cost.empty or cost.max() == 0:
        st.info("Isi minimal satu bahan pokok dengan jumlah lebih dari 0.")
        return
    med = cost.median()
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(ui.kpi("Rata-rata nasional", rp(med), "per bulan"), unsafe_allow_html=True)
    k2.markdown(ui.kpi(f"Termurah: {cost.index[0]}", rp(cost.iloc[0]), pct_txt((cost.iloc[0] / med - 1) * 100, 0), "down"), unsafe_allow_html=True)
    k3.markdown(ui.kpi(f"Termahal: {cost.index[-1]}", rp(cost.iloc[-1]), pct_txt((cost.iloc[-1] / med - 1) * 100, 0), "up"), unsafe_allow_html=True)
    if mine_b in cost.index:
        k4.markdown(ui.kpi(f"Provinsi Anda: {mine_b}", rp(cost[mine_b]), pct_txt((cost[mine_b] / med - 1) * 100, 0) + " dari rata-rata"), unsafe_allow_html=True)
    else:
        k4.markdown(ui.kpi(f"Provinsi Anda: {mine_b}", "–", "data belum lengkap"), unsafe_allow_html=True)
    with panel("basket"):
        if mine_b in cost.index:
            md(ui.panel_title(f"Belanja di {mine_b} sekitar {rp(cost[mine_b])} per bulan, {num_id(abs(cost[mine_b] / med - 1) * 100, 0)}% "
                              f"{'di atas' if cost[mine_b] > med else 'di bawah'} rata-rata nasional",
                              f"Harga {label_bulan(valid[mi])}. Batang gelap: provinsi Anda."))
        order = list(cost.index[::-1])
        fig = go.Figure(go.Bar(x=cost.values[::-1], y=order, orientation="h",
                               marker_color=[INK if p == mine_b else TEAL_M for p in order],
                               hovertemplate="%{y}: Rp %{x:,.0f}<extra></extra>"))
        fig.add_vline(x=med, line_dash="dash", line_color=INK, annotation_text="Rata-rata nasional", annotation_font_size=11)
        fig.update_yaxes(autorange="reversed", categoryorder="array", categoryarray=order)
        fig_style(fig, 760, t=6, xaxis_title="Biaya belanja sebulan (Rp)")
        show(fig)


# ----------------------------------------------------------------------------
# 7. Data dan Metodologi
# ----------------------------------------------------------------------------
def page_data():
    md(ui.page_header("Data dan Metodologi", f"Sumber, pengolahan, dan istilah. {fid(log['Baris data mentah'])} catatan harga, {label_bulan(cov.index.min())} – {label_bulan(cov.index.max())}."))
    n0, n_null, n_dup, n_neg = log["Baris data mentah"], log["Nilai kosong"], log["Duplikat dibuang"], log["Harga <= 0 dibuang"]
    n_low_m = int((cov < MIN_COV).sum())
    n_low_rows = log["Baris di bulan kurang lengkap"]

    with panel("flow"):
        md(ui.panel_title("Tahapan pengolahan data", f"Dari {fid(n0)} baris mentah menjadi {fid(len(dv))} baris yang dipakai untuk analisis."))
        steps = [
            ("Membaca data", "Lima kolom: bulan, tanggal, kode provinsi, bahan pokok, harga per kg.", f"{fid(n0)} baris"),
            ("Memeriksa nilai kosong", "Baris yang tidak lengkap dibuang.", f"{fid(n_null)} ditemukan"),
            ("Menghapus data ganda", "Satu bulan, provinsi, dan bahan pokok hanya boleh tercatat sekali.", f"{fid(n_dup)} dihapus"),
            ("Memeriksa harga tidak wajar", "Harga nol atau negatif dibuang.", f"{fid(n_neg)} dihapus"),
            ("Standardisasi nama", "Kode provinsi menjadi nama dan pulau; kode bahan pokok menjadi nama baku.", "34 provinsi, 10 bahan"),
            ("Memeriksa kelengkapan bulanan", "Menghitung provinsi yang tercatat tiap bulan.", f"{n_low_m} bulan kurang lengkap"),
            ("Menyaring bulan", f"Bulan dengan kurang dari {MIN_COV} provinsi tidak dipakai agar angka nasional tidak menyesatkan.", f"{len(valid)} bulan dipakai"),
            ("Menghitung harga tengah nasional", "Median, terendah, tertinggi, dan kisaran 80% provinsi per bahan pokok per bulan.", "10 bahan × 98 bulan"),
            ("Menghitung perubahan", "Persen perubahan vs bulan lalu dan setahun lalu, serta selisih dari rata-rata nasional.", "3 kolom baru"),
            ("Menyiapkan peta", "Batas 34 provinsi (GeoJSON) disederhanakan dan dicocokkan dengan kode provinsi.", "34 wilayah"),
        ]
        md(ui.flow_html(steps))
        st.caption(f"{fid(n_low_rows)} baris pada bulan yang kurang lengkap tetap disimpan, tetapi tidak dipakai untuk angka nasional.")

    c1, c2 = st.columns([1.15, 1], gap="medium")
    with c1:
        with panel("sample"):
            md(ui.panel_title("Sebelum dan sesudah diolah"))
            st.dataframe(get_raw_sample(), hide_index=True, width="stretch")
            smp = df_all.head(5).rename(columns={"tanggal": "Bulan", "provinsi": "Provinsi", "pulau": "Pulau", "komoditas": "Bahan pokok",
                                                 "harga": "Harga/kg", "mom": "Vs bulan lalu (%)", "yoy": "Vs setahun lalu (%)", "indeks_nas": "Indeks vs nasional"})
            st.dataframe(smp[["Bulan", "Provinsi", "Pulau", "Bahan pokok", "Harga/kg", "Vs bulan lalu (%)", "Vs setahun lalu (%)", "Indeks vs nasional"]],
                         hide_index=True, width="stretch")
    with c2:
        with panel("cov"):
            md(ui.panel_title("Provinsi yang tercatat tiap bulan", f"Bulan dengan kurang dari {MIN_COV} provinsi (merah) tidak dipakai."))
            cv = cov.reset_index()
            cv["status"] = np.where(cv.n_prov >= MIN_COV, "Dipakai", "Tidak dipakai")
            f = px.bar(cv, x="tanggal", y="n_prov", color="status", color_discrete_map={"Dipakai": TEAL, "Tidak dipakai": UP},
                       labels={"n_prov": "Jumlah provinsi", "tanggal": ""})
            fig_style(f, 270, legend_title=None, legend=dict(orientation="h", y=-0.2))
            show(f)

    g1, g2 = st.columns(2, gap="medium")
    with g1:
        with panel("glos"):
            md(ui.panel_title("Istilah"))
            md(ui.glossary_html([
                ("Harga tengah (median)", "Harga di tengah jika provinsi diurutkan dari termurah ke termahal."),
                ("Rata-rata nasional", "Harga tengah 34 provinsi."),
                ("Vs setahun lalu", "Persen perubahan dibanding bulan yang sama tahun lalu."),
                ("Kisaran sebagian besar provinsi", "Rentang harga tanpa 10% termurah dan 10% termahal."),
                ("Selisih dari rata-rata nasional", "Persen harga provinsi di atas (+) atau di bawah (−) harga tengah nasional."),
            ]))
    with g2:
        with panel("limit"):
            md(ui.panel_title("Catatan"))
            st.markdown(
                "- Harga per provinsi per bulan, bukan harga di satu pasar tertentu.\n"
                "- Belum mencakup pemekaran provinsi di Papua; kode provinsi mengikuti Kemendagri.\n"
                "- Peristiwa pada grafik tren adalah referensi umum, bukan bagian dari data.\n"
                "- Jumlah kebutuhan pada Kalkulator Belanja hanyalah contoh.")

    with panel("table"):
        md(ui.panel_title("Data olahan", "Sesuai periode yang dipilih."))
        show_df = d_rng.rename(columns={"tanggal": "Bulan", "provinsi": "Provinsi", "pulau": "Pulau", "komoditas": "Bahan pokok",
                                        "harga": "Harga per kg", "mom": "Vs bulan lalu (%)", "yoy": "Vs setahun lalu (%)", "indeks_nas": "Indeks vs nasional"})
        show_df = show_df[["Bulan", "Provinsi", "Pulau", "Bahan pokok", "Harga per kg", "Vs bulan lalu (%)", "Vs setahun lalu (%)", "Indeks vs nasional"]]
        st.dataframe(show_df, width="stretch", height=300, hide_index=True)
        st.download_button("Unduh CSV", show_df.to_csv(index=False).encode("utf-8"), "pantau_pangan_olahan.csv", "text/csv")


# ----------------------------------------------------------------------------
# Navigasi (sidebar) dan filter global
# ----------------------------------------------------------------------------
P_HOME = st.Page(page_ringkasan, title="Ringkasan Harga", icon=":material/dashboard:", url_path="ringkasan", default=True)
P_PETA = st.Page(page_peta, title="Peta Sebaran Harga", icon=":material/map:", url_path="peta")
P_TREN = st.Page(page_tren, title="Tren Harga", icon=":material/show_chart:", url_path="tren")
P_MUSIM = st.Page(page_musiman, title="Pola Musiman", icon=":material/calendar_month:", url_path="musiman")
P_PULAU = st.Page(page_pulau, title="Perbandingan Antarpulau", icon=":material/compare_arrows:", url_path="antarpulau")
P_BELANJA = st.Page(page_belanja, title="Kalkulator Belanja", icon=":material/calculate:", url_path="belanja")
P_DATA = st.Page(page_data, title="Data dan Metodologi", icon=":material/menu_book:", url_path="data")

pg = st.navigation({"Ringkasan": [P_HOME], "Analisis": [P_PETA, P_TREN, P_MUSIM, P_PULAU], "Alat": [P_BELANJA], "Referensi": [P_DATA]})

with st.sidebar:
    st.divider()
    i0, i1 = st.select_slider("Periode", options=list(range(len(valid))), value=(0, len(valid) - 1),
                              format_func=lambda i: label_bulan(valid[i]))
    start, end = valid[i0], valid[i1]
    st.caption("Berlaku untuk halaman analisis.")

d_rng = dv[(dv.tanggal >= start) & (dv.tanggal <= end)]
n_rng = nv[(nv.tanggal >= start) & (nv.tanggal <= end)]
months_rng = [m for m in valid if start <= m <= end]

pg.run()
