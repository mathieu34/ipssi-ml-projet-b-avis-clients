"""
Interface Streamlit — Jour 4, activité 4.4.

L'interface NE charge PAS le modèle : elle APPELLE l'API (séparation front / back).
Lancement (depuis app/, l'API étant démarrée dans un autre terminal) :
    streamlit run webapp/app.py
Variable d'environnement : API_URL (défaut http://127.0.0.1:8000)

Pages (menu à gauche) : Analyse de sentiment, Historique, Statistiques.
L'historique est gardé en mémoire le temps de la session (st.session_state).
"""
from __future__ import annotations

import os
from datetime import datetime

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 10

st.set_page_config(page_title="Review Intelligence — IPSSI", page_icon="✦", layout="centered")

# =====================================================================================
# Habillage professionnel avec mode clair / sombre (purement visuel)
# =====================================================================================
if "sombre" not in st.session_state:
    st.session_state["sombre"] = False

THEMES = {
    "clair": dict(bg="#f8fafc", surface="#ffffff", surface2="#f1f5f9", border="#e2e8f0", text="#0f172a",
                  muted="#64748b", accent="#4f46e5", accent_text="#ffffff", accent_soft="#eef2ff",
                  side="#ffffff", side_active="#eef2ff", pos="#16a34a", pos_soft="#dcfce7",
                  neg="#dc2626", neg_soft="#fee2e2", warn="#b45309", warn_soft="#fef3c7",
                  ombre="0 1px 2px rgba(15,23,42,.06), 0 1px 3px rgba(15,23,42,.08)"),
    "sombre": dict(bg="#0f172a", surface="#1e293b", surface2="#273449", border="#334155", text="#f1f5f9",
                   muted="#94a3b8", accent="#818cf8", accent_text="#0f172a", accent_soft="#312e81",
                   side="#111c33", side_active="#1e293b", pos="#4ade80", pos_soft="#14532d",
                   neg="#f87171", neg_soft="#450a0a", warn="#fbbf24", warn_soft="#422006", ombre="none"),
}
T = THEMES["sombre" if st.session_state["sombre"] else "clair"]

st.markdown(f"""
<style>
.stApp {{ background: {T['bg']}; color: {T['text']}; }}
.stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] p {{ color: {T['text']}; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{ color: {T['muted']} !important; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{ background: {T['side']}; border-right: 1px solid {T['border']}; }}
[data-testid="stSidebar"] * {{ color: {T['text']}; }}
hr {{ border-color: {T['border']} !important; }}

.stApp p.titre {{ font-size: 1.8rem !important; font-weight: 700; letter-spacing: -0.01em; margin: 0; color: {T['text']}; }}
.sous-titre {{ color: {T['muted']} !important; margin: 0.15rem 0 1.2rem; font-size: 0.88rem; }}
.fil {{ color: {T['muted']} !important; font-size: 0.82rem; padding-top: 0.45rem; }}
.fil b {{ color: {T['text']}; }}
.ipssi {{ font-family: "Arial Black", "Segoe UI Black", Impact, sans-serif; font-weight: 900; font-size: 1.25rem;
         letter-spacing: 0.06em; color: {T['text']}; text-align: right; padding-top: 0.2rem; }}
.ipssi span {{ color: {T['accent']}; }}

.carte {{ background: {T['surface']}; border: 1px solid {T['border']}; border-radius: 12px;
          padding: 0.9rem 1.1rem; box-shadow: {T['ombre']}; height: 100%; }}
.carte .etiquette {{ color: {T['muted']}; font-size: 0.76rem; margin-bottom: 0.2rem; }}
.carte .valeur {{ color: {T['text']}; font-size: 1.05rem; font-weight: 650; }}
.carte .grand {{ font-size: 1.7rem; font-weight: 750; color: {T['pos']}; }}
.badge {{ display: inline-block; padding: 0.1rem 0.55rem; border-radius: 999px; font-size: 0.72rem;
          font-weight: 650; margin-top: 0.3rem; vertical-align: middle; }}
.badge.vert {{ background: {T['pos_soft']}; color: {T['pos']}; }}
.badge.orange {{ background: {T['warn_soft']}; color: {T['warn']}; }}
.badge.rouge {{ background: {T['neg_soft']}; color: {T['neg']}; }}

.stTextArea textarea {{ background: {T['surface2']} !important; color: {T['text']} !important;
    border: 1px solid {T['border']} !important; border-radius: 8px !important; }}
.stTextArea textarea:focus {{ border-color: {T['accent']} !important; }}
.stButton > button[kind="primary"] {{ background: {T['accent']}; color: {T['accent_text']}; border: none;
    border-radius: 8px; font-weight: 650; }}
.stButton > button[kind="primary"] p {{ color: {T['accent_text']} !important; font-weight: 650; }}
[data-testid="stSidebar"] a {{ color: {T['accent']} !important; }}
.stButton > button[kind="primary"]:hover {{ filter: brightness(1.08); color: {T['accent_text']}; }}
.stButton > button[kind="secondary"] {{ background: {T['surface2']}; color: {T['text']}; border: 1px solid {T['border']}; }}
[data-testid="stMetric"] {{ background: {T['surface']}; border: 1px solid {T['border']}; border-radius: 12px;
    padding: 0.9rem 1.1rem; box-shadow: {T['ombre']}; }}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] p {{ color: {T['text']}; }}
[data-testid="stAlertContainer"] {{ background: {T['surface']} !important; border: 1px solid {T['border']};
    border-left: 4px solid {T['accent']}; }}
[data-testid="stAlertContainer"] p {{ color: {T['text']} !important; }}

.barre {{ height: 8px; border-radius: 999px; background: {T['surface2']}; border: 1px solid {T['border']};
          overflow: hidden; margin: 0.4rem 0 0.8rem; }}
.barre > div {{ height: 100%; border-radius: 999px; }}
table.histo {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; background: {T['surface']};
               border: 1px solid {T['border']}; border-radius: 12px; overflow: hidden; }}
table.histo th {{ text-align: left; background: {T['surface2']}; color: {T['muted']}; font-weight: 600;
                  padding: 0.55rem 0.7rem; border-bottom: 1px solid {T['border']}; }}
table.histo td {{ padding: 0.55rem 0.7rem; border-bottom: 1px solid {T['border']}; color: {T['text']}; }}
.ligne-stat {{ display: grid; grid-template-columns: 150px 1fr 60px; gap: 0.7rem; align-items: center;
               margin: 0.35rem 0; color: {T['text']}; font-size: 0.88rem; }}
.logo-app {{ display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.3rem; }}
.logo-app .icone {{ width: 36px; height: 36px; border-radius: 9px; display: flex; align-items: center;
    justify-content: center; background: {T['accent']}; color: {T['accent_text']} !important; font-weight: 800; }}
.logo-app .nom {{ font-weight: 750; font-size: 0.9rem; line-height: 1.1; }}
.logo-app .slogan {{ color: {T['muted']} !important; font-size: 0.66rem; letter-spacing: 0.1em; }}
.statut {{ font-size: 0.75rem; font-weight: 650; }}
.statut .point {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 0.35rem; }}
.pied {{ text-align: center; color: {T['muted']} !important; font-size: 0.82rem; margin-top: 3rem;
         padding-top: 1rem; border-top: 1px solid {T['border']}; }}
.pied b {{ color: {T['text']}; }}
</style>
""", unsafe_allow_html=True)

# =====================================================================================
# Appel de l'API (4.4.c : erreurs gérées, jamais de plantage)
# =====================================================================================
def appeler_api(methode: str, chemin: str, donnees: dict | None = None, afficher_erreur: bool = True):
    """Appel HTTP avec messages d'erreur compréhensibles. Renvoie le JSON, ou None en cas d'erreur."""
    # Cas 1 : l'API ne répond pas du tout (arrêtée, mauvaise adresse...) -> message clair, on renvoie None
    try:
        r = requests.request(methode, f"{API_URL}{chemin}", json=donnees, timeout=TIMEOUT)
    except requests.exceptions.RequestException:
        if afficher_erreur:
            st.error(f"API injoignable à l'adresse {API_URL}. "
                     "Lancez-la dans un autre terminal (depuis app/) : uvicorn api.main:app --reload", icon="🚫")
        return None

    # Cas 2 : la requête ne respecte pas le contrat (texte trop court, trop long, vide...) -> 422
    if r.status_code == 422:
        if afficher_erreur:
            st.error("Saisie refusée par l'API :", icon="🚫")
            for erreur in r.json().get("detail", []):
                champ = " → ".join(str(x) for x in erreur.get("loc", []))
                st.write(f"- **{champ}** : {erreur.get('msg')}")
        return None

    # Cas 3 : toute autre erreur (400 règle métier, 503 modèle absent, 500 erreur interne...)
    if r.status_code >= 400:
        if afficher_erreur:
            try:
                detail = r.json().get("detail", "erreur inconnue")
            except ValueError:                      # réponse qui n'est pas du JSON
                detail = r.text[:200] or "erreur inconnue"
            st.error(f"Erreur {r.status_code} : {detail}", icon="🚫")
        return None

    # Tout va bien (200) : on renvoie la réponse de l'API sous forme de dictionnaire
    return r.json()


def pourcent(x: float, decimales: int = 1) -> str:
    """Pourcentage au format français : 0.948 -> '94,8 %'."""
    return f"{x * 100:.{decimales}f} %".replace(".", ",")


def niveau_confiance(proba: float) -> tuple[str, str]:
    """Confiance = distance à 0,5 : 0,95 ou 0,05 -> élevée ; autour de 0,5 -> faible."""
    certitude = max(proba, 1 - proba)
    if certitude >= 0.80:
        return "Confiance élevée", "vert"
    if certitude >= 0.60:
        return "Confiance moyenne", "orange"
    return "Confiance faible", "rouge"


# Historique des analyses de la session (gardé tant que l'onglet du navigateur reste ouvert)
if "historique" not in st.session_state:
    st.session_state["historique"] = []


# =====================================================================================
# Menu latéral : logo, statut de l'API, navigation
# =====================================================================================
with st.sidebar:
    st.markdown('<div class="logo-app"><div class="icone">R</div><div>'
                '<div class="nom">REVIEW INTELLIGENCE</div><div class="slogan">CUSTOMER EXPERIENCE AI</div>'
                '</div></div>', unsafe_allow_html=True)
    etat = appeler_api("GET", "/health")
    if etat and etat.get("model_loaded"):
        couleur_statut, texte_statut = T["pos"], f"API en ligne · modèle v{etat.get('model_version')}"
    elif etat:
        couleur_statut, texte_statut = T["warn"], "API en ligne · modèle absent"
    else:
        couleur_statut, texte_statut = T["neg"], "API hors ligne"
    st.markdown(f'<span class="statut"><span class="point" style="background:{couleur_statut}"></span>'
                f'{texte_statut}</span>', unsafe_allow_html=True)
    st.divider()
    page = st.radio("MENU PRINCIPAL", ["Analyse de sentiment", "Historique", "Statistiques"])
    st.divider()
    st.caption(f"API : {API_URL}")

# Barre du haut : fil d'Ariane, bouton clair / sombre, marque IPSSI
haut_g, haut_m, haut_d = st.columns([5, 2, 1.3])
haut_g.markdown(f'<div class="fil">Accueil / <b>{page}</b></div>', unsafe_allow_html=True)
haut_m.toggle("Mode sombre", key="sombre")          # changer la valeur relance la page avec l'autre thème
haut_d.markdown('<div class="ipssi"><span>.</span>IPSSI</div>', unsafe_allow_html=True)

# 4.4.d — Limites du modèle, affichées en permanence (sur toutes les pages)
st.info("Ce modèle classe la polarité (positif / négatif) ; il ne détecte pas les faux avis. "
        "Avis en anglais uniquement.", icon="ℹ️")


# =====================================================================================
# Page 1 : Analyse de sentiment (4.4.a et 4.4.b)
# =====================================================================================
if page == "Analyse de sentiment":
    st.markdown('<p class="titre">Analyse des avis clients</p>', unsafe_allow_html=True)
    st.markdown('<p class="sous-titre">Intelligence artificielle · Classification de sentiment</p>',
                unsafe_allow_html=True)

    # Cartes "Modèle" et "Performance test" : la fiche du modèle est lue VIA l'API (GET /model-info)
    fiche = appeler_api("GET", "/model-info", afficher_erreur=False) if etat else None
    c1, c2 = st.columns(2)
    if fiche:
        c1.markdown(f'<div class="carte"><div class="etiquette">Modèle</div>'
                    f'<div class="valeur">Régression logistique · v{fiche.get("model_version", "?")}</div>'
                    f'<span class="badge vert">Chargé</span></div>', unsafe_allow_html=True)
        acc = fiche.get("test_metrics", {}).get("accuracy")
        acc_txt = pourcent(acc, 2) if acc is not None else "—"
        c2.markdown(f'<div class="carte"><div class="etiquette">Performance test</div>'
                    f'<div class="grand">{acc_txt}</div><div class="etiquette">Accuracy</div></div>',
                    unsafe_allow_html=True)
    else:
        c1.markdown('<div class="carte"><div class="etiquette">Modèle</div>'
                    '<div class="valeur">Indisponible</div><span class="badge rouge">Non chargé</span></div>',
                    unsafe_allow_html=True)
        c2.markdown('<div class="carte"><div class="etiquette">Performance test</div>'
                    '<div class="valeur">—</div><div class="etiquette">Accuracy</div></div>',
                    unsafe_allow_html=True)
    st.write("")

    # 4.4.a — Saisie : l'API attend un seul champ "text" (entre 3 et 5 000 caractères)
    texte = st.text_area(
        "Saisir un avis client (en anglais)",
        value="Great product, works perfectly and arrived on time. I recommend it!",   # avis d'exemple
        height=140,
    )
    donnees = {"text": texte}             # le nom du champ doit être EXACTEMENT celui du contrat de l'API

    # 4.4.b — Au clic, appel de POST /predict et affichage compréhensible
    if st.button("Analyser le sentiment →", type="primary", width="stretch"):
        resultat = appeler_api("POST", "/predict", donnees)
        if resultat:                     # None = une erreur a déjà été affichée par appeler_api
            positif = resultat["sentiment"] == "positive"
            proba = resultat["positive_probability"]
            confiance, couleur_badge = niveau_confiance(proba)

            st.markdown(f'#### Résultat de l\'analyse <span class="badge {couleur_badge}">{confiance}</span>',
                        unsafe_allow_html=True)
            col1, col2 = st.columns(2)
            col1.metric("Sentiment", "Positif 👍" if positif else "Négatif 👎")
            col2.metric("Probabilité « positif »", pourcent(proba))

            # Barre : probabilité de la classe prédite (verte si positif, rouge si négatif)
            couleur = T["pos"] if positif else T["neg"]
            certitude = proba if positif else 1 - proba
            st.markdown(f'<div class="barre"><div style="width:{certitude:.1%};background:{couleur};"></div></div>',
                        unsafe_allow_html=True)
            st.caption(f"Le modèle estime à {pourcent(certitude)} que cet avis est "
                       f"{'positif' if positif else 'négatif'}.")

            # Les avertissements métier de l'API (texte trop court, avis ambigu...)
            for alerte in resultat.get("warnings", []):
                st.warning(alerte, icon="⚠️")

            st.caption(f"Version du modèle : {resultat['model_version']}")

            # On garde l'analyse dans l'historique de la session
            st.session_state["historique"].append({
                "heure": datetime.now().strftime("%H:%M:%S"),
                "avis": texte if len(texte) <= 80 else texte[:77] + "...",
                "sentiment": "positif" if positif else "négatif",
                "probabilité positif": proba,
                "confiance": confiance,
                "avertissements": ", ".join(resultat.get("warnings", [])) or "—",
            })


# =====================================================================================
# Page 2 : Historique des analyses de la session
# =====================================================================================
elif page == "Historique":
    st.markdown('<p class="titre">Historique</p>', unsafe_allow_html=True)
    st.markdown('<p class="sous-titre">Les analyses faites pendant cette session (la plus récente en haut).</p>',
                unsafe_allow_html=True)
    historique = st.session_state["historique"]
    if not historique:
        st.write("Aucune analyse pour l'instant : allez sur **Analyse de sentiment** et cliquez sur le bouton.")
    else:
        # Tableau en HTML : il suit automatiquement le thème clair / sombre
        lignes = ""
        for h in historique[::-1]:
            couleur = T["pos"] if h["sentiment"] == "positif" else T["neg"]
            avis = h["avis"].replace("<", "&lt;").replace(">", "&gt;")    # on n'interprète pas le HTML saisi
            lignes += (f'<tr><td>{h["heure"]}</td><td>{avis}</td>'
                       f'<td style="color:{couleur};font-weight:650">{h["sentiment"]}</td>'
                       f'<td>{pourcent(h["probabilité positif"])}</td><td>{h["confiance"]}</td>'
                       f'<td>{h["avertissements"]}</td></tr>')
        st.markdown('<table class="histo"><tr><th>Heure</th><th>Avis</th><th>Sentiment</th>'
                    f'<th>Proba. positif</th><th>Confiance</th><th>Avertissements</th></tr>{lignes}</table>',
                    unsafe_allow_html=True)
        st.write("")
        if st.button("Effacer l'historique"):
            st.session_state["historique"] = []
            st.rerun()


# =====================================================================================
# Page 3 : Statistiques sur les analyses de la session
# =====================================================================================
else:
    st.markdown('<p class="titre">Statistiques</p>', unsafe_allow_html=True)
    st.markdown('<p class="sous-titre">Synthèse des avis analysés pendant cette session.</p>',
                unsafe_allow_html=True)
    historique = st.session_state["historique"]
    if not historique:
        st.write("Pas encore de données : analysez quelques avis pour voir les statistiques.")
    else:
        df = pd.DataFrame(historique)
        n = len(df)
        part_pos = (df["sentiment"] == "positif").mean()
        c1, c2, c3 = st.columns(3)
        c1.metric("Avis analysés", n)
        c2.metric("Part de positifs", pourcent(part_pos, 0))
        c3.metric("Probabilité moyenne", pourcent(df['probabilité positif'].mean()))

        def barres(titre: str, comptes: pd.Series, couleurs: dict) -> None:
            """Petit graphique en barres horizontales, aux couleurs du thème."""
            html = f"<h4>{titre}</h4>"
            for nom, nb in comptes.items():
                part = nb / n
                html += (f'<div class="ligne-stat"><span>{nom}</span>'
                         f'<div class="barre" style="margin:0"><div style="width:{part:.0%};'
                         f'background:{couleurs.get(nom, T["accent"])}"></div></div>'
                         f'<span>{nb} ({pourcent(part, 0)})</span></div>')
            st.markdown(html, unsafe_allow_html=True)

        st.write("")
        barres("Répartition des sentiments", df["sentiment"].value_counts(),
               {"positif": T["pos"], "négatif": T["neg"]})
        barres("Niveau de confiance", df["confiance"].value_counts(),
               {"Confiance élevée": T["pos"], "Confiance moyenne": T["warn"], "Confiance faible": T["neg"]})


# Pied de page : auteurs du projet
st.markdown('<div class="pied">Application développée par <b>Mathieu, Navid et Meddy</b> · '
            'IPSSI · Projet B — Avis clients</div>', unsafe_allow_html=True)
