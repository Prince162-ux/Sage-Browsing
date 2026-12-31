import streamlit as st
import pandas as pd
import math, time, hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
from streamlit_js_eval import get_geolocation

st.set_page_config(page_title="Sage", layout="centered")
st.markdown("""<style>
#MainMenu, footer {visibility: hidden;}
.stApp {background-color: #060A12; color: #F1F5F9;}
.block-container {max-width: 680px; padding-top: 1.5rem; padding-bottom: 2rem;}
.stButton > button, .stDownloadButton > button {width: 100%; background-color: #059669; color: #FFFFFF; font-weight: 700; border-radius: 6px; border: 1px solid #10B981; padding: 0.6rem 1rem; letter-spacing: 0.3px;}
.stButton > button:hover, .stDownloadButton > button:hover {background-color: #047857; border-color: #34D399; color: #FFFFFF;}
.card {background-color: #0D1526; border: 1px solid #1E293B; border-left: 4px solid #059669; padding: 1.1rem; border-radius: 6px; margin-bottom: 1rem; color: #E2E8F0;}
.stTabs [data-baseweb="tab-list"] {gap: 8px; border-bottom: 1px solid #1E293B;}
.stTabs [data-baseweb="tab"] {background-color: #0D1526; border-radius: 6px 6px 0 0; color: #94A3B8; font-weight: 600; padding: 0.5rem 1rem;}
.stTabs [aria-selected="true"] {background-color: #064E3B !important; color: #FFFFFF !important; border-bottom: 2px solid #10B981 !important;}
</style>""", unsafe_allow_html=True)

PROF_PWD = "prof2026"

@st.cache_resource
def get_db():
    return {
        "roster": {"2026001": "Alice Mwamba", "2026002": "Jean-Luc Kasongo", "2026003": "Sarah Bahati", "2026004": "David Kabongo", "2026005": "Grace Amani"},
        "records": {}, "dates": [], "open": False, "lat": None, "lon": None, "max_m": 60
    }

db = get_db()
today = datetime.now(ZoneInfo("Africa/Lubumbashi")).strftime("%Y-%m-%d")

def get_code(offset=0):
    w = int(time.time() // 10) + offset
    return str(int(hashlib.sha256(f"SAGE_{w}".encode()).hexdigest(), 16))[:4]

def get_dist(lat1, lon1, lat2, lon2):
    R = 6371000
    p1, p2, dp, dl = math.radians(lat1), math.radians(lat2), math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

c1, c2 = st.columns([2.5, 1])
with c1: st.markdown("## <span style='color:#10B981;letter-spacing:1px'>SAGE</span>", unsafe_allow_html=True)
with c2: lang = st.selectbox("Lang", ["Français", "English"], label_visibility="collapsed")
FR = (lang == "Français")

tab1, tab2, tab3 = st.tabs(["Présence" if FR else "Presence", "Scanner SMS & Liens" if FR else "SMS & Link Scanner", "Sécurité" if FR else "Security"])

with tab1:
    t_stu, t_prof = st.tabs(["Étudiant" if FR else "Student", "Enseignant / Fiche" if FR else "Professor / Sheet"])
    with t_stu:
        st.caption(f"Date : **{today}**")
        if not db["open"]:
            st.warning("L'appel est fermé." if FR else "Check-in is closed.")
        else:
            loc = get_geolocation(component_key="stu_gps")
            if not loc or "coords" not in loc:
                st.info("Autorisez le GPS pour pointer." if FR else "Allow GPS to check in.")
            else:
                d = get_dist(db["lat"], db["lon"], loc["coords"]["latitude"], loc["coords"]["longitude"])
                if d > db["max_m"]:
                    st.error(f"Vous êtes à {int(d)}m (limite : {db['max_m']}m)." if FR else f"You are {int(d)}m away (limit: {db['max_m']}m).")
                else:
                    mat = st.text_input("Matricule :" if FR else "Student ID:").strip()
                    if mat in db["roster"]:
                        st.success(f"**{db['roster'][mat]}**")
                        code_in = st.text_input("Code à 4 chiffres :" if FR else "4-Digit Code:", max_chars=4).strip()
                        if st.button("Pointer (V)" if FR else "Mark (V)"):
                            if code_in not in [get_code(0), get_code(-1)]:
                                st.error("Code invalide ou expiré." if FR else "Invalid or expired code.")
                            elif today in db["records"].get(mat, {}):
                                st.info("Déjà pointé (V) aujourd'hui." if FR else "Already marked (V) today.")
                            else:
                                db["records"].setdefault(mat, {})[today] = "V"
                                st.success(f"Présence confirmée (V) : **{db['roster'][mat]}**" if FR else f"Marked (V): **{db['roster'][mat]}**")
                    elif mat:
                        st.error("Matricule introuvable." if FR else "ID not found.")

    with t_prof:
        if st.text_input("Mot de passe :" if FR else "Password:", type="password") == PROF_PWD:
            st.markdown(f"<div class='card'>{'Code en direct (10s)' if FR else 'Live Code (10s)'}:<br><span style='font-size:2.4rem;font-weight:800;color:#34D399;letter-spacing:3px'>{get_code()}</span></div>", unsafe_allow_html=True)
            if st.button("Actualiser le code" if FR else "Refresh Code"): st.rerun()

            p_loc = get_geolocation(component_key="prof_gps")
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Ouvrir (GPS)" if FR else "Open (GPS)"):
                    if p_loc and "coords" in p_loc:
                        db["lat"], db["lon"], db["open"] = p_loc["coords"]["latitude"], p_loc["coords"]["longitude"], True
                        if today not in db["dates"]: db["dates"].append(today)
                        st.success("Appel ouvert." if FR else "Check-in open.")
                    else: st.error("Autorisez le GPS." if FR else "Allow GPS first.")
            with col2:
                if st.button("Fermer" if FR else "Close"):
                    db["open"] = False
                    st.warning("Appel fermé." if FR else "Check-in closed.")

            with st.expander("Importer Liste ou Historique (CSV)" if FR else "Upload Roster or History (CSV)"):
                up_r = st.file_uploader("Liste étudiants (CSV : Matricule, Name)", type=["csv"], key="r_csv")
                if up_r is not None:
                    rdf = pd.read_csv(up_r, dtype=str)
                    if "Matricule" in rdf.columns and "Name" in rdf.columns:
                        db["roster"] = {str(r["Matricule"]).strip(): str(r["Name"]).strip() for _, r in rdf.iterrows() if pd.notna(r["Matricule"])}
                        st.success(f"{len(db['roster'])} étudiants chargés.")
                up_h = st.file_uploader("Restaurer fiche précédente (CSV)", type=["csv"], key="h_csv")
                if up_h is not None:
                    odf = pd.read_csv(up_h, dtype=str)
                    dcols = [c for c in odf.columns if c not in {"Matricule", "Nom", "Total", "Présence %"}]
                    for dt in dcols:
                        if dt not in db["dates"]: db["dates"].append(dt)
                    db["dates"].sort()
                    for _, r in odf.iterrows():
                        mid = str(r["Matricule"]).strip()
                        for dt in dcols:
                            if r.get(dt) == "V": db["records"].setdefault(mid, {})[dt] = "V"
                    st.success("Historique restauré.")

            dates = sorted(db["dates"]) if db["dates"] else [today]
            n_sess, rows, tot_v, pres_today = len(dates), [], 0, 0
            for mat, name in db["roster"].items():
                row, v = {"Matricule": mat, "Nom": name}, 0
                for dt in dates:
                    mk = db["records"].get(mat, {}).get(dt, "X")
                    row[dt] = mk
                    if mk == "V": v += 1
                if row[dates[-1]] == "V": pres_today += 1
                tot_v += v
                row["Total"] = f"{v}/{n_sess}"
                row["Présence %"] = f"{round((v / n_sess) * 100, 1)}%"
                rows.append(row)

            n_stu = max(len(db["roster"]), 1)
            st.markdown(f"<div class='card'>Début : <b>{dates[0]}</b> | Séances : <b>{n_sess}</b><br>Aujourd'hui : <span style='color:#34D399;font-weight:700'>{round((pres_today/n_stu)*100,1)}%</span> ({pres_today}/{len(db['roster'])}) | Global : <span style='color:#34D399;font-weight:700'>{round((tot_v/(n_stu*n_sess))*100,1)}%</span></div>", unsafe_allow_html=True)
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button("Télécharger la Fiche (CSV)" if FR else "Download Sheet (CSV)", df.to_csv(index=False).encode("utf-8-sig"), f"Sage_{today}.csv", "text/csv")

with tab2:
    txt = st.text_area("SMS ou Lien", placeholder="Collez un SMS ou un lien..." if FR else "Paste an SMS or link...", height=100, label_visibility="collapsed").strip()
    if st.button("Analyser" if FR else "Scan") and txt:
        m = txt.lower()
        rules = [
            (["pin", "code secret", "namba ya siri", "umubare w'ibanga"], "Demande votre code PIN secret." if FR else "Asks for your secret PIN."),
            (["par erreur", "renvoyer", "kimakosa", "rudisha", "by mistake", "wibeshye"], "Piège du faux transfert envoyé par erreur." if FR else "Fake wrong-transfer trap."),
            (["bloqué", "itafungwa", "izafungwa", "urgent", "félicitations", "hongera", "gagnant"], "Fausse urgence ou faux gain." if FR else "Fake urgency or prize claim."),
            (["http://", "bit.ly", "tinyurl", "t.co", "wa.me/"], "Lien non sécurisé ou raccourci." if FR else "Unencrypted or shortened link.")
        ]
        flags = [msg for keys, msg in rules if any(k in m for k in keys)]
        if flags:
            st.warning("Contenu suspect :" if FR else "Suspicious content:")
            for f in flags: st.write(f"- {f}")
        else:
            st.success("Aucun signe d'arnaque." if FR else "No obvious scam signs.")

with tab3:
    st.info("**2FA :** Activez la double authentification sur WhatsApp, Gmail et réseaux sociaux." if FR else "**2FA:** Enable Two-Factor Authentication on WhatsApp, Gmail, and social accounts.")
