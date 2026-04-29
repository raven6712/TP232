import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sqlite3
from datetime import datetime, date, time
import os

# ─────────────────────────────────────────────
# CONFIG PAGE
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Coupures d'Électricité",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CSS CUSTOM
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Syne', times new roman;
}

/* Fond général */
.stApp {
    background: #000000;
    color: #000000;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 2px solid #1e3a5f;
}

/* Titres */
h1, h2, h3 {
    font-family: 'Syne', time new roman;
    font-weight: 800;
}

/* Cartes métriques */
.metric-card {
    background: linear-gradient(135deg, #111827, #1a2540);
    border: 1px solid #1e3a5f;
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    box-shadow: 0 4px 24px rgba(0,0,0,0.4);
}
.metric-value {
    font-size: 2.5rem;
    font-weight: 800;
    color: #f59e0b;
    font-family: 'Space Mono', monospace;
}
.metric-label {
    font-size: 0.85rem;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-top: 6px;
}
.metric-icon {
    font-size: 2rem;
    margin-bottom: 8px;
}

/* Hero banner */
.hero {
    background: linear-gradient(135deg, #1e3a5f 0%, #0f2d4a 50%, #0a1628 100%);
    border: 1px solid #2563eb33;
    border-radius: 20px;
    padding: 40px;
    margin-bottom: 32px;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: "⚡";
    position: absolute;
    right: 40px;
    top: 20px;
    font-size: 6rem;
    opacity: 0.08;
}
.hero h1 {
    font-size: 2.5rem;
    color: #f59e0b;
    margin: 0;
}
.hero p {
    color: #94a3b8;
    margin-top: 8px;
    font-size: 1.05rem;
}

/* Boutons */
.stButton > button {
    background: linear-gradient(135deg, #f59e0b, #d97706);
    color: #0a0a0f;
    font-weight: 700;
    border: none;
    border-radius: 10px;
    padding: 12px 32px;
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    letter-spacing: 1px;
    transition: all 0.3s ease;
    width: 100%;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #fbbf24, #f59e0b);
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(245,158,11,0.3);
}

/* Inputs */
.stTextInput > div > div > input,
.stSelectbox > div > div,
.stNumberInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #111827 !important;
    border: 1px solid #1e3a5f !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-family: 'Syne', sans-serif !important;
}

/* Succès */
.stSuccess {
    background: #064e3b22 !important;
    border: 1px solid #059669 !important;
    border-radius: 10px !important;
}

/* Section headers */
.section-title {
    font-size: 1.4rem;
    font-weight: 800;
    color: #f59e0b;
    border-left: 4px solid #f59e0b;
    padding-left: 16px;
    margin: 24px 0 16px 0;
    font-family: 'Syne', sans-serif;
}

/* Badge alerte */
.alert-badge {
    background: #7f1d1d33;
    border: 1px solid #ef4444;
    color: #fca5a5;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 700;
    display: inline-block;
}

/* Séparateur */
hr { border-color: #1e3a5f; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #111827;
    border-radius: 12px;
    padding: 4px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    color: #94a3b8;
    border-radius: 8px;
    font-family: 'Syne', sans-serif;
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    background: #1e3a5f !important;
    color: #f59e0b !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0d1117; }
::-webkit-scrollbar-thumb { background: #1e3a5f; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# BASE DE DONNÉES SQLite
# ─────────────────────────────────────────────
DB_PATH = "powertrack.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS coupures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_coupure TEXT NOT NULL,
            heure_debut TEXT NOT NULL,
            heure_fin TEXT,
            duree_minutes REAL,
            quartier TEXT NOT NULL,
            ville TEXT NOT NULL,
            cause TEXT,
            intensite TEXT,
            appareils_touches TEXT,
            pertes_estimees REAL,
            commentaire TEXT,
            signale_par TEXT,
            timestamp_saisie TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def insert_coupure(data: dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO coupures
        (date_coupure, heure_debut, heure_fin, duree_minutes, quartier, ville,
         cause, intensite, appareils_touches, pertes_estimees, commentaire, signale_par)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["date_coupure"], data["heure_debut"], data["heure_fin"],
        data["duree_minutes"], data["quartier"], data["ville"],
        data["cause"], data["intensite"], data["appareils_touches"],
        data["pertes_estimees"], data["commentaire"], data["signale_par"]
    ))
    conn.commit()
    conn.close()

def load_data() -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM coupures ORDER BY date_coupure DESC, heure_debut DESC", conn)
    conn.close()
    return df

def seed_demo_data():
    """Insère des données de démonstration si la base est vide."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM coupures")
    count = c.fetchone()[0]
    conn.close()
    if count == 0:
        demo = [
            ("2026-04-20", "08:00", "10:30", 150, "Commune I",    "YAOUNDE", "Maintenance",      "Totale",   "Frigo, TV",    500,  "Longue coupure matinale",    "Mamadou K."),
            ("2026-04-21", "14:00", "16:00", 120, "Commune II",   "YAOUNDE", "Surcharge réseau", "Partielle","Climatiseur",  200,  "Chaleur intense",            "Fatoumata D."),
            ("2026-04-21", "19:00", "23:00", 240, "Localisation",   "YAOUNDE", "Panne technique",  "Totale",   "Tout",         1500, "Soirée sans courant",        "Ibrahim S."),
            ("2026-04-22", "06:00", "07:30", 90,  "Commune III",  "YAOUNDE", "Inconnue",         "Totale",   "Frigo",        150,  "",                           "Aminata C."),
            ("2026-04-22", "12:00", "13:00", 60,  "commune IV", "YAOUNDE", "Maintenance",      "Partielle","TV, Ventilo",  50,   "",                           "Seydou B."),
            ("2026-04-23", "00:00", "05:00", 300, "Commune IV",   "YAOUNDE", "Panne technique",  "Totale",   "Tout",         2000, "Nuit blanche",               "Rokia T."),
            ("2026-04-23", "10:00", "11:00", 60,  "Commune I", "YAOUNDE", "Surcharge réseau", "Partielle","Frigo",        800,   "",                           "Oumar D."),
            ("2026-04-24", "15:00", "18:00", 180, "Commune V",    "YAOUNDE", "Maintenance",      "Totale",   "Frigo, Pompe", 800,  "Eau aussi coupée",           "Djeneba F."),
            ("2026-04-24", "20:00", "22:00", 120, "Commune II",     "Yaounde", "Panne technique",  "Totale",   "Tout",         600,  "",                           "Boubacar M."),
            ("2026-04-25", "07:00", "09:00", 120, "Commune I",    "YAOUNDE", "Inconnue",         "Partielle","Ventilo, TV",  120,  "",                           "Mariam K."),
            ("2026-04-26", "11:00", "14:00", 180, "Commune II",   "YAOUNDE", "Surcharge réseau", "Totale",   "Frigo, Clim",  750,  "Forte chaleur",              "Lassina T."),
            ("2026-04-27", "16:00", "20:00", 240, "Localisation",  "YAOUNDE", "Panne technique",  "Totale",   "Tout",         1200, "4h sans courant",            "Awa S."),
        ]
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.executemany("""
            INSERT INTO coupures
            (date_coupure, heure_debut, heure_fin, duree_minutes, quartier, ville,
             cause, intensite, appareils_touches, pertes_estimees, commentaire, signale_par)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, demo)
        conn.commit()
        conn.close()

# ─────────────────────────────────────────────
# INIT
# ─────────────────────────────────────────────
init_db()
seed_demo_data()

# ─────────────────────────────────────────────
# SIDEBAR NAVIGATION
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 20px 0;'>
        <div style='font-size:3rem'>⚡</div>
        <div style='font-family:Syne,sans-serif; font-weight:800; font-size:1.4rem; color:#f59e0b;'>PowerTrack</div>
        <div style='color:#64748b; font-size:0.8rem; letter-spacing:2px;'>• YAOUNDE</div>
    </div>
    <hr style='border-color:#1e3a5f; margin: 8px 0 24px 0;'>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["🏠 Tableau de bord", "📝 Signaler une coupure", "📊 Analyses avancées", "🗂️ Données brutes"],
        label_visibility="collapsed"
    )

    st.markdown("<hr style='border-color:#1e3a5f;'>", unsafe_allow_html=True)
    df_all = load_data()
    total = len(df_all)
    st.markdown(f"""
    <div style='text-align:center; color:#64748b; font-size:0.85rem;'>
        <div style='color:#f59e0b; font-size:1.5rem; font-weight:800; font-family:Space Mono,monospace;'>{total}</div>
        signalements enregistrés
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# PAGE 1 : TABLEAU DE BORD
# ─────────────────────────────────────────────
if page == "🏠 Tableau de bord":

    st.markdown("""
    <div class='hero'>
        <h1>⚡ PowerTrack</h1>
        <p>Plateforme de collecte et d'analyse des coupures d'électricité — CAMEROUN</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_data()

    if df.empty:
        st.info("Aucune donnée encore. Signalez votre première coupure !")
    else:
        df["duree_minutes"] = pd.to_numeric(df["duree_minutes"], errors="coerce")
        df["pertes_estimees"] = pd.to_numeric(df["pertes_estimees"], errors="coerce")
        df["date_coupure"] = pd.to_datetime(df["date_coupure"])

        # KPIs
        total_coupures = len(df)
        duree_moy = df["duree_minutes"].mean()
        quartier_top = df["quartier"].value_counts().idxmax()
        pertes_total = df["pertes_estimees"].sum()
        coupures_totales = (df["intensite"] == "Totale").sum()

        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-icon'>📋</div>
                <div class='metric-value'>{total_coupures}</div>
                <div class='metric-label'>Signalements</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-icon'>⏱️</div>
                <div class='metric-value'>{duree_moy:.0f}<span style='font-size:1rem'>min</span></div>
                <div class='metric-label'>Durée Moyenne</div>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-icon'>📍</div>
                <div class='metric-value' style='font-size:1.4rem'>{quartier_top}</div>
                <div class='metric-label'>Zone la + touchée</div>
            </div>""", unsafe_allow_html=True)
        with c4:
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-icon'>💸</div>
                <div class='metric-value' style='font-size:1.4rem'>{pertes_total:,.0f}</div>
                <div class='metric-label'>Pertes (FCFA)</div>
            </div>""", unsafe_allow_html=True)
        with c5:
            st.markdown(f"""
            <div class='metric-card'>
                <div class='metric-icon'>🔴</div>
                <div class='metric-value'>{coupures_totales}</div>
                <div class='metric-label'>Coupures totales</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Graphiques principaux
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("<div class='section-title'>Coupures par quartier</div>", unsafe_allow_html=True)
            q_count = df["quartier"].value_counts().reset_index()
            q_count.columns = ["Quartier", "Nombre"]
            fig1 = px.bar(
                q_count, x="Nombre", y="Quartier", orientation="h",
                color="Nombre", color_continuous_scale=["#1e3a5f", "#f59e0b"],
                template="plotly_dark"
            )
            fig1.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                showlegend=False,
                coloraxis_showscale=False,
                margin=dict(l=0, r=0, t=10, b=0),
                height=300,
                yaxis=dict(tickfont=dict(color="#e2e8f0")),
                xaxis=dict(tickfont=dict(color="#94a3b8"), gridcolor="#1e3a5f"),
            )
            fig1.update_traces(marker_line_width=0)
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            st.markdown("<div class='section-title'>Causes des coupures</div>", unsafe_allow_html=True)
            cause_count = df["cause"].value_counts().reset_index()
            cause_count.columns = ["Cause", "Nombre"]
            fig2 = px.pie(
                cause_count, values="Nombre", names="Cause",
                color_discrete_sequence=["#f59e0b", "#2563eb", "#10b981", "#ef4444"],
                template="plotly_dark", hole=0.5
            )
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=10, b=0),
                height=300,
                legend=dict(font=dict(color="#e2e8f0"))
            )
            st.plotly_chart(fig2, use_container_width=True)

        # Évolution temporelle
        st.markdown("<div class='section-title'>Évolution temporelle des coupures</div>", unsafe_allow_html=True)
        df_time = df.groupby("date_coupure").agg(
            nb_coupures=("id", "count"),
            duree_totale=("duree_minutes", "sum")
        ).reset_index()
        fig3 = make_subplots(specs=[[{"secondary_y": True}]])
        fig3.add_trace(go.Bar(
            x=df_time["date_coupure"], y=df_time["nb_coupures"],
            name="Nombre", marker_color="#2563eb", opacity=0.8
        ), secondary_y=False)
        fig3.add_trace(go.Scatter(
            x=df_time["date_coupure"], y=df_time["duree_totale"],
            name="Durée totale (min)", line=dict(color="#f59e0b", width=3),
            mode="lines+markers", marker=dict(size=8)
        ), secondary_y=True)
        fig3.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(13,17,23,0.8)",
            template="plotly_dark",
            height=280,
            margin=dict(l=0, r=0, t=10, b=0),
            legend=dict(font=dict(color="#e2e8f0"), bgcolor="rgba(0,0,0,0)"),
            xaxis=dict(gridcolor="#1e3a5f"),
            yaxis=dict(gridcolor="#1e3a5f"),
        )
        st.plotly_chart(fig3, use_container_width=True)

# ─────────────────────────────────────────────
# PAGE 2 : FORMULAIRE DE SIGNALEMENT
# ─────────────────────────────────────────────
elif page == "📝 Signaler une coupure":

    st.markdown("""
    <div class='hero'>
        <h1>📝 Signaler une coupure</h1>
        <p>Remplissez le formulaire pour enregistrer votre signalement</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("form_signalement", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("<div class='section-title'>📍 Localisation</div>", unsafe_allow_html=True)
            ville = st.selectbox("Ville", ["YAOUNDE", "OBALA", "ODZA", "BAFIA", "MAKENENE", "MVAN", "Autre"])
            quartier = st.text_input("Quartier / Commune *", placeholder="Ex: Commune III, Localisation...")

            st.markdown("<div class='section-title'>📅 Date & Heure</div>", unsafe_allow_html=True)
            date_coupure = st.date_input("Date de la coupure *", value=date.today())
            heure_debut = st.time_input("Heure de début *", value=time(8, 0))
            heure_fin = st.time_input("Heure de fin (si rétablie)", value=time(10, 0))

        with col2:
            st.markdown("<div class='section-title'>⚡ Détails de la coupure</div>", unsafe_allow_html=True)
            cause = st.selectbox("Cause supposée", [
                "Inconnue", "Panne technique", "Maintenance programmée",
                "Surcharge réseau", "Intempéries", "Travaux", "Autre"
            ])
            intensite = st.selectbox("Intensité", ["Totale", "Partielle"])
            appareils = st.multiselect("Appareils affectés", [
                "Réfrigérateur", "Climatiseur", "Télévision", "Ventilateur",
                "Pompe à eau", "Ordinateur", "Éclairage", "Tout"
            ])

            st.markdown("<div class='section-title'>💸 Impact économique</div>", unsafe_allow_html=True)
            pertes = st.number_input("Pertes estimées (FCFA)", min_value=0, value=0, step=500)
            commentaire = st.text_area("Commentaire libre", placeholder="Décrivez l'impact sur votre quotidien...")
            signale_par = st.text_input("Votre nom (facultatif)", placeholder="Ex: Mamadou K.")

        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button("⚡ Enregistrer le signalement")

        if submitted:
            if not quartier:
                st.error("⚠️ Le quartier est obligatoire.")
            else:
                h_debut = heure_debut.strftime("%H:%M")
                h_fin = heure_fin.strftime("%H:%M") if heure_fin else None

                # Calcul durée
                duree = None
                if heure_fin:
                    dt_debut = datetime.combine(date_coupure, heure_debut)
                    dt_fin = datetime.combine(date_coupure, heure_fin)
                    delta = dt_fin - dt_debut
                    if delta.total_seconds() > 0:
                        duree = delta.total_seconds() / 60

                insert_coupure({
                    "date_coupure": str(date_coupure),
                    "heure_debut": h_debut,
                    "heure_fin": h_fin,
                    "duree_minutes": duree,
                    "quartier": quartier,
                    "ville": ville,
                    "cause": cause,
                    "intensite": intensite,
                    "appareils_touches": ", ".join(appareils) if appareils else "Non précisé",
                    "pertes_estimees": pertes,
                    "commentaire": commentaire,
                    "signale_par": signale_par or "Anonyme"
                })
                st.success("✅ Signalement enregistré avec succès ! Merci pour votre contribution.")
                st.balloons()

# ─────────────────────────────────────────────
# PAGE 3 : ANALYSES AVANCÉES
# ─────────────────────────────────────────────
elif page == "📊 Analyses avancées":

    st.markdown("""
    <div class='hero'>
        <h1>📊 Analyses Descriptives</h1>
        <p>Statistiques approfondies sur les coupures d'électricité</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_data()
    if df.empty:
        st.info("Pas encore de données à analyser.")
    else:
        df["duree_minutes"] = pd.to_numeric(df["duree_minutes"], errors="coerce")
        df["pertes_estimees"] = pd.to_numeric(df["pertes_estimees"], errors="coerce")
        df["date_coupure"] = pd.to_datetime(df["date_coupure"])
        df["heure_debut_h"] = df["heure_debut"].str[:2].astype(int)
        df["jour_semaine"] = df["date_coupure"].dt.day_name()

        # Stats descriptives sur la durée
        st.markdown("<div class='section-title'>📐 Statistiques descriptives — Durée (minutes)</div>", unsafe_allow_html=True)
        stats = df["duree_minutes"].describe().to_frame().T
        stats.columns = ["N", "Moyenne", "Écart-type", "Min", "Q1", "Médiane", "Q3", "Max"]
        st.dataframe(stats.style.format("{:.1f}").background_gradient(cmap="Blues"), use_container_width=True)

        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)

        with col1:
            # Distribution des durées
            st.markdown("<div class='section-title'>Distribution des durées</div>", unsafe_allow_html=True)
            fig_hist = px.histogram(
                df.dropna(subset=["duree_minutes"]), x="duree_minutes",
                nbins=15, color_discrete_sequence=["#2563eb"],
                template="plotly_dark",
                labels={"duree_minutes": "Durée (min)", "count": "Fréquence"}
            )
            fig_hist.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(13,17,23,0.8)",
                height=280, margin=dict(l=0,r=0,t=10,b=0),
                xaxis=dict(gridcolor="#1e3a5f"), yaxis=dict(gridcolor="#1e3a5f")
            )
            st.plotly_chart(fig_hist, use_container_width=True)

        with col2:
            # Durée par cause (boxplot)
            st.markdown("<div class='section-title'>Durée selon la cause</div>", unsafe_allow_html=True)
            fig_box = px.box(
                df.dropna(subset=["duree_minutes"]), x="cause", y="duree_minutes",
                color="cause",
                color_discrete_sequence=["#f59e0b", "#2563eb", "#10b981", "#ef4444", "#8b5cf6"],
                template="plotly_dark",
                labels={"duree_minutes": "Durée (min)", "cause": ""}
            )
            fig_box.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(13,17,23,0.8)",
                height=280, margin=dict(l=0,r=0,t=10,b=0), showlegend=False,
                xaxis=dict(gridcolor="#1e3a5f", tickangle=-20),
                yaxis=dict(gridcolor="#1e3a5f")
            )
            st.plotly_chart(fig_box, use_container_width=True)

        # Heatmap heure vs intensité
        st.markdown("<div class='section-title'>🕐 Coupures par tranche horaire</div>", unsafe_allow_html=True)
        heure_count = df.groupby(["heure_debut_h", "intensite"]).size().reset_index(name="count")
        fig_heat = px.bar(
            heure_count, x="heure_debut_h", y="count", color="intensite",
            color_discrete_map={"Totale": "#ef4444", "Partielle": "#f59e0b"},
            template="plotly_dark",
            labels={"heure_debut_h": "Heure de début", "count": "Nombre", "intensite": "Intensité"}
        )
        fig_heat.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(13,17,23,0.8)",
            height=260, margin=dict(l=0,r=0,t=10,b=0),
            xaxis=dict(gridcolor="#1e3a5f", tickmode="linear", dtick=1),
            yaxis=dict(gridcolor="#1e3a5f"),
            legend=dict(font=dict(color="#e2e8f0"), bgcolor="rgba(0,0,0,0)")
        )
        st.plotly_chart(fig_heat, use_container_width=True)

        # Pertes économiques par quartier
        st.markdown("<div class='section-title'>💸 Pertes économiques par quartier (FCFA)</div>", unsafe_allow_html=True)
        pertes_q = df.groupby("quartier")["pertes_estimees"].sum().sort_values(ascending=True).reset_index()
        fig_pertes = px.bar(
            pertes_q, x="pertes_estimees", y="quartier", orientation="h",
            color="pertes_estimees", color_continuous_scale=["#1e3a5f", "#ef4444"],
            template="plotly_dark",
            labels={"pertes_estimees": "Pertes (FCFA)", "quartier": ""}
        )
        fig_pertes.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(13,17,23,0.8)",
            height=300, margin=dict(l=0,r=0,t=10,b=0),
            coloraxis_showscale=False,
            xaxis=dict(gridcolor="#1e3a5f"), yaxis=dict(tickfont=dict(color="#e2e8f0"))
        )
        st.plotly_chart(fig_pertes, use_container_width=True)

# ─────────────────────────────────────────────
# PAGE 4 : DONNÉES BRUTES
# ─────────────────────────────────────────────
elif page == "🗂️ Données brutes":

    st.markdown("""
    <div class='hero'>
        <h1>🗂️ Données brutes</h1>
        <p>Consultez et exportez toutes les données collectées</p>
    </div>
    """, unsafe_allow_html=True)

    df = load_data()
    if df.empty:
        st.info("Aucune donnée disponible.")
    else:
        # Filtres
        st.markdown("<div class='section-title'>🔍 Filtres</div>", unsafe_allow_html=True)
        f1, f2, f3 = st.columns(3)
        with f1:
            quartiers = ["Tous"] + sorted(df["quartier"].unique().tolist())
            filtre_q = st.selectbox("Quartier", quartiers)
        with f2:
            causes = ["Toutes"] + sorted(df["cause"].dropna().unique().tolist())
            filtre_c = st.selectbox("Cause", causes)
        with f3:
            intensites = ["Toutes"] + sorted(df["intensite"].dropna().unique().tolist())
            filtre_i = st.selectbox("Intensité", intensites)

        df_filtre = df.copy()
        if filtre_q != "Tous":
            df_filtre = df_filtre[df_filtre["quartier"] == filtre_q]
        if filtre_c != "Toutes":
            df_filtre = df_filtre[df_filtre["cause"] == filtre_c]
        if filtre_i != "Toutes":
            df_filtre = df_filtre[df_filtre["intensite"] == filtre_i]

        st.markdown(f"<br><span style='color:#94a3b8'>{len(df_filtre)} enregistrement(s) trouvé(s)</span>", unsafe_allow_html=True)

        cols_display = ["date_coupure", "heure_debut", "heure_fin", "duree_minutes",
                        "quartier", "ville", "cause", "intensite", "pertes_estimees", "signale_par"]
        st.dataframe(
            df_filtre[cols_display].rename(columns={
                "date_coupure": "Date", "heure_debut": "Début", "heure_fin": "Fin",
                "duree_minutes": "Durée (min)", "quartier": "Quartier", "ville": "Ville",
                "cause": "Cause", "intensite": "Intensité",
                "pertes_estimees": "Pertes (FCFA)", "signale_par": "Signalé par"
            }),
            use_container_width=True, height=400
        )

        # Export CSV
        csv = df_filtre.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Télécharger les données (CSV)",
            data=csv,
            file_name=f"powertrack_données_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
            mime="text/csv"
        )