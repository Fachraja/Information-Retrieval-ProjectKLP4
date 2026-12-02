# Antarmuka pencarian resep Nusantara (Streamlit). Jalankan: streamlit run app.py
import html
import json
import os
import re

import pandas as pd
import streamlit as st

from mesin_lucene import MU, Mesin, attach, bobot_query, ekspansi
from preprocess import clean_text, preprocess as pre

st.set_page_config(page_title="Cari Resep Nusantara", page_icon="🍲", layout="wide")

# nama metode di layar -> (model similarity, indeks)
METODE = {
    "BM25 (custom preprocessing)": ("bm25", "custom"),
    "LM Dirichlet (custom preprocessing)": ("lmdir", "custom"),
    "BM25 baseline (StandardAnalyzer)": ("bm25", "baseline"),
}

attach()   # Streamlit menjalankan skrip di thread berbeda, thread harus didaftarkan ke JVM


@st.cache_resource(show_spinner="Membuka indeks Lucene...")
def ambil_mesin():
    return Mesin()


@st.cache_data
def daftar_sumber():
    try:
        return sorted({r["sumber"] for r in json.load(open("data/korpus_mentah.json", encoding="utf-8"))})
    except OSError:
        return []


m = ambil_mesin()
ss = st.session_state
ss.setdefault("hasil", None)
ss.setdefault("riwayat", [])
ss.setdefault("putaran", 0)
ss.setdefault("perintah", None)


def highlight(teks, kata):
    teks = html.escape(teks)
    for k in sorted({x for x in kata if len(x) >= 3}, key=len, reverse=True):
        teks = re.sub(f"(?i)({re.escape(html.escape(k))})", r"<mark>\1</mark>", teks)
    return teks


def cari(q, metode, k, sinonim, sumber, bobot=None, catatan=""):
    model, indeks = METODE[metode]
    sin = sinonim and indeks == "custom"
    hasil = m.cari(q, model, indeks, k=k * 4 if sumber else k, sinonim=sin, bobot=bobot)
    if sumber:
        hasil = [h for h in hasil if h["sumber"] in sumber]
    hasil = hasil[:k]
    for i, h in enumerate(hasil, 1):
        h["rank"] = i
    kata = q.split() + (ekspansi(q) if sin else [])
    ss["hasil"] = dict(q=q, metode=metode, indeks=indeks, sin=sin, hasil=hasil, kata=kata, bobot=bobot,
                       token=pre(q), tambahan=ekspansi(q) if sin else [], catatan=catatan)
    ss["putaran"] += 1   # mereset pilihan feedback pada hasil baru
    if q not in ss["riwayat"]:
        ss["riwayat"].insert(0, q)


# sidebar: pengaturan pencarian
st.sidebar.header("Pengaturan")
metode = st.sidebar.selectbox("Metode retrieval", list(METODE))
k = st.sidebar.slider("Jumlah hasil", 3, 30, 10)
baseline = METODE[metode][1] == "baseline"
sinonim = st.sidebar.checkbox("Query expansion (sinonim)", value=False, disabled=baseline,
                              help="Hanya untuk metode custom. Sinonim ditambahkan dengan bobot 0.5.")
sumber = st.sidebar.multiselect("Filter sumber", daftar_sumber())
with st.sidebar.expander("Parameter Rocchio"):
    alpha = st.slider("alpha (query asli)", 0.0, 2.0, 1.0, 0.05)
    beta = st.slider("beta (dokumen relevan)", 0.0, 2.0, 0.75, 0.05)
    gamma = st.slider("gamma (dokumen non-relevan)", 0.0, 1.0, 0.15, 0.05)
st.sidebar.subheader("Riwayat pencarian")
for r in ss["riwayat"][:8]:
    st.sidebar.button(r, key=f"riw_{r}", on_click=lambda x=r: ss.update(perintah=x))

st.title("Cari Resep Nusantara")
st.caption("UAS Penelusuran Informasi | korpus Cookpad dan Resepkoki | Apache Lucene dengan custom preprocessing")

tab_cari, tab_banding, tab_eval, tab_info = st.tabs(["Pencarian", "Bandingkan metode", "Evaluasi", "Tentang"])

with tab_cari:
    with st.form("form_cari"):
        c1, c2 = st.columns([5, 1])
        q = c1.text_input("Query", placeholder="contoh: rendang daging sapi", label_visibility="collapsed")
        kirim = c2.form_submit_button("Cari", type="primary")
    if kirim and q.strip():
        cari(q.strip(), metode, k, sinonim, sumber)
    elif ss["perintah"]:
        cari(ss["perintah"], metode, k, sinonim, sumber)
        ss["perintah"] = None

    r = ss["hasil"]
    if r is None:
        st.info("Ketik query lalu tekan Cari.")
    elif not r["hasil"]:
        st.warning("Tidak ada hasil. Query mungkin kosong setelah preprocessing atau tidak ada dokumen yang cocok.")
    else:
        st.markdown(f"**{len(r['hasil'])} hasil** untuk *{html.escape(r['q'])}* | metode: {r['metode']}"
                    f"{' + sinonim' if r['sin'] else ''}{r['catatan']}")
        if r["indeks"] == "custom":
            with st.expander("Lihat hasil preprocessing query"):
                st.write("Token setelah preprocessing:", r["token"])
                if r["tambahan"]:
                    st.write("Sinonim yang ditambahkan:", r["tambahan"])
                if r["bobot"]:
                    st.write("Query setelah Rocchio (term: bobot):",
                             {t: round(w, 3) for t, w in sorted(r["bobot"].items(), key=lambda x: -x[1])})
            st.caption("Opsional: tandai hasil Relevan atau Tidak relevan di bawah, lalu klik Terapkan Rocchio.")
        for h in r["hasil"]:
            with st.container(border=True):
                st.markdown(
                    f"**{h['rank']}.** <a href='{html.escape(h['url'])}' target='_blank'>{highlight(h['judul'], r['kata'])}</a>"
                    f" <span style='color:gray'>(skor {h['skor']:.3f} | {html.escape(h['sumber'])} | {h['id']})</span>",
                    unsafe_allow_html=True)
                st.markdown(f"<span style='color:#555'>{highlight(h['cuplikan'][:260], r['kata'])}...</span>",
                            unsafe_allow_html=True)
                if r["indeks"] == "custom":
                    st.radio("Penilaian", ["-", "Relevan", "Tidak relevan"], horizontal=True, label_visibility="collapsed",
                             key=f"fb_{ss['putaran']}_{h['id']}")
        if r["indeks"] == "custom" and st.button("Terapkan Rocchio"):
            pilih = {h["id"]: ss.get(f"fb_{ss['putaran']}_{h['id']}", "-") for h in r["hasil"]}
            rel = [i for i, v in pilih.items() if v == "Relevan"]
            non = [i for i, v in pilih.items() if v == "Tidak relevan"]
            if not rel:
                st.warning("Tandai minimal satu hasil sebagai Relevan.")
            else:
                baru = m.rocchio(r["q"], rel, non, alpha, beta, gamma)
                cari(r["q"], metode, k, False, sumber, bobot=baru,
                     catatan=f" | setelah Rocchio (relevan: {len(rel)}, non-relevan: {len(non)})")
                st.rerun()

with tab_banding:
    st.write("Query yang sama dijalankan pada dua model dan baseline, 5 hasil teratas masing-masing.")
    qb = st.text_input("Query untuk dibandingkan", value=(ss["hasil"] or {}).get("q", ""), key="q_banding")
    if qb.strip():
        kol = st.columns(3)
        for (nama, (model, indeks)), c in zip(METODE.items(), kol):
            c.markdown(f"**{nama}**")
            for h in m.cari(qb.strip(), model, indeks, k=5):
                c.markdown(f"{h['rank']}. [{h['judul']}]({h['url']})  \nskor {h['skor']:.3f}")

with tab_eval:
    f_csv, f_png = "evaluasi/hasil_evaluasi.csv", "evaluasi/grafik_evaluasi.png"
    if os.path.exists(f_csv):
        st.dataframe(pd.read_csv(f_csv, encoding="utf-8-sig"), hide_index=True)
        st.caption("P@10, Recall, dan F1 pada top-10; MAP pada top-15. Recall terhadap dokumen relevan hasil pooling.")
        if os.path.exists(f_png):
            st.image(f_png)
    else:
        st.info("Belum ada hasil evaluasi. Jalankan bagian 14 di notebook terlebih dahulu.")

with tab_info:
    st.markdown(f"""
**Korpus:** {m.reader('custom').numDocs()} resep unik hasil crawling mandiri.

**Preprocessing (identik untuk indexing dan query):** cleaning (HTML, URL, emoji, takaran, angka),
case folding, tokenisasi, stopword bawaan dan stopword domain resep, stemming Sastrawi.
Token yang dihasilkan diindeks dengan `WhitespaceAnalyzer`.

**Model:** BM25 (k1=1.2, b=0.75) dan LM Dirichlet (mu={MU:g}), serta baseline BM25 dengan `StandardAnalyzer`.

**Query expansion:** kamus sinonim 20 kelompok. **Relevance feedback:** Rocchio dari term vector Lucene.
""")
    st.subheader("Coba preprocessing")
    contoh = st.text_area("Teks mentah", "Rendang Daging Sapi: 500 gram daging, 2 sdm cabai merah, 3 siung bawang putih!")
    st.write("Setelah cleaning:", clean_text(contoh))
    st.write("Setelah stopword dan stemming:", pre(contoh))
