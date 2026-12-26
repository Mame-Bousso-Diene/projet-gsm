import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from gsm_calc import dimension, erlang_b, erlang_capacity

st.set_page_config(page_title="Dimensionnement GSM", layout="wide")
st.title("Outil de dimensionnement GSM")

with st.sidebar:
    st.header("Zone et abonnés")
    surface = st.number_input("Surface (km²)", 1.0, 100000.0, 200.0)
    population = st.number_input("Population", 1000, 50000000, 100000)
    penetration = st.slider("Pénétration", 0.05, 1.5, 0.6)
    trafic = st.number_input("Trafic par abonné (Erl)", 0.005, 0.1, 0.025, format="%.3f")
    zone = st.selectbox("Type de zone", ["Urbain", "Suburbain", "Rural"])
    grande_ville = st.checkbox("Grande ville (COST231, +3 dB)", False)

    st.header("Radio")
    freq = st.selectbox("Fréquence (MHz)", [900, 1800])
    h_bts = st.number_input("Hauteur BTS (m)", 10.0, 200.0, 30.0)
    h_ms = st.number_input("Hauteur MS (m)", 1.0, 3.0, 1.5)
    p_bts = st.number_input("Puissance BTS (dBm)", 30.0, 50.0, 43.0)
    p_ms = st.number_input("Puissance MS (dBm)", 25.0, 36.0, 33.0)
    g_bts = st.number_input("Gain antenne BTS (dBi)", 0.0, 25.0, 17.0)
    g_ms = st.number_input("Gain antenne MS (dBi)", -5.0, 5.0, 0.0)
    perte_feeder = st.number_input("Pertes feeder (dB)", 0.0, 10.0, 3.0)
    perte_combineur = st.number_input("Pertes combineur (dB)", 0.0, 10.0, 3.0)
    perte_corps = st.number_input("Pertes corps (dB)", 0.0, 6.0, 3.0)
    gain_div = st.number_input("Gain diversité (dB)", 0.0, 6.0, 3.0)
    sens_bts = st.number_input("Sensibilité BTS (dBm)", -120.0, -90.0, -110.0)
    sens_ms = st.number_input("Sensibilité MS (dBm)", -110.0, -90.0, -102.0)
    marge_fading = st.number_input("Marge fading (dB)", 0.0, 20.0, 8.0)
    marge_pen = st.number_input("Marge pénétration (dB)", 0.0, 30.0, 15.0)
    marge_int = st.number_input("Marge interférence (dB)", 0.0, 10.0, 2.0)

    st.header("Fréquences et capacité")
    bande = st.number_input("Bande allouée par sens (MHz)", 1.0, 25.0, 5.0)
    K = st.selectbox("Motif de réutilisation K", [3, 4, 7, 9, 12], index=4)
    secteurs = st.selectbox("Secteurs par site", [1, 3], index=1)
    gos = st.number_input("GoS (blocage)", 0.001, 0.1, 0.02, format="%.3f")
    n_sdcch = st.number_input("Slots SDCCH par secteur", 0, 4, 1)

if st.button("Calculer", type="primary"):
    p = dict(surface=surface, population=population, penetration=penetration,
             trafic_abonne=trafic, zone=zone, grande_ville=grande_ville,
             freq=freq, h_bts=h_bts, h_ms=h_ms, p_bts=p_bts, p_ms=p_ms,
             g_bts=g_bts, g_ms=g_ms, perte_feeder=perte_feeder,
             perte_combineur=perte_combineur, perte_corps=perte_corps,
             gain_div=gain_div, sens_bts=sens_bts, sens_ms=sens_ms,
             marge_fading=marge_fading, marge_penetration=marge_pen,
             marge_interf=marge_int, bande_mhz=bande, K=K,
             secteurs=secteurs, gos=gos, n_sdcch=n_sdcch)
    r = dimension(p)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("MAPL (dB)", f"{r['mapl']:.1f}")
    c2.metric("Rayon (km)", f"{r['rayon_km']:.2f}")
    c3.metric("Sites finaux", r["sites"])
    c4.metric("Limitation", r["limitation"])

    detail = {
        "MAPL montante (dB)": round(r["mapl_ul"], 1),
        "MAPL descendante (dB)": round(r["mapl_dl"], 1),
        "Surface d'un site (km²)": round(r["surface_site"], 2),
        "Sites (couverture)": r["sites_couv"],
        "Abonnés": r["abonnes"],
        "Trafic total (Erl)": round(r["trafic_total"], 1),
        "Porteuses disponibles": r["porteuses_dispo"],
        "Porteuses par secteur": r["porteuses_secteur"],
        "Canaux TCH max par secteur": r["tch_max"],
        "Erlang max par secteur": round(r["erl_secteur_max"], 2),
        "Sites (capacité)": r["sites_cap"],
        "Trafic requis par secteur (Erl)": round(r["erl_secteur_req"], 2),
        "TRX par secteur": r["trx_secteur"],
        "TRX total": r["trx_total"],
    }
    df = pd.DataFrame(detail.items(), columns=["Paramètre", "Valeur"])
    st.dataframe(df, use_container_width=True)
    st.download_button("Exporter en CSV", df.to_csv(index=False).encode("utf-8"),
                       "resultats_gsm.csv", "text/csv")

    g1, g2 = st.columns(2)
    with g1:   # Courbe d'Erlang B
        fig, ax = plt.subplots()
        for n in (7, 14, 22, 30):
            xs = [i * 0.5 for i in range(1, 80)]
            ax.plot(xs, [erlang_b(a, n) for a in xs], label=f"N = {n}")
        ax.axhline(gos, color="red", ls="--", label="GoS")
        ax.set_xlabel("Trafic offert (Erl)"); ax.set_ylabel("Blocage")
        ax.set_ylim(0, 0.2); ax.legend(); ax.grid(True)
        ax.set_title("Courbes d'Erlang B")
        st.pyplot(fig)
    with g2:   # Couverture vs capacité
        fig2, ax2 = plt.subplots()
        ax2.bar(["Couverture", "Capacité"], [r["sites_couv"], r["sites_cap"]],
                color=["#1f77b4", "#ff7f0e"])
        ax2.set_ylabel("Nombre de sites")
        ax2.set_title("Sites requis : couverture vs capacité")
        st.pyplot(fig2)