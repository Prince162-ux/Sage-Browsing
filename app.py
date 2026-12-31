import streamlit as st
import pandas as pd
import math, time, hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
from streamlit_js_eval import get_geolocation

st.set_page_config(page_title="Sage", layout="centered")
st.markdown("""<style>
#MainMenu, footer {visibility: hidden;}
.block-container {max-width: 700px; padding-top: 1.4rem; padding-bottom: 2rem;}
.stButton > button, .stDownloadButton > button {width: 100%; background-color: #10B981; color: #052E16; font-weight: 700; border-radius: 8px; border: none; padding: 0.55rem 1rem;}
.stButton > button:hover {background-color: #059669; color: #FFFFFF;}
.card {background-color: #0F172A; border-left: 4px solid #10B981; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;}
</style>""", unsafe_allow_html=True)

PROF_PWD = "prof2026"

@st.cache_resource
def get_db():
    return {
        "roster": {"2026001": "Alice Mwamba", "2026002": "Jean-Luc Kasongo", "2026003": "Sarah Bahati", "2026004": "David Kabongo", "2026005": "Grace Amani"},
        "course": "Algorithmique & Programmation",
        "faculty": "ULPGL Goma - FSTA / Bac 1",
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
with c1: st.markdown("## <span style='color:#10B981'>Sage</span>", unsafe_allow_html=True)
with c2: lang = st.selectbox("Lang", ["Français", "English"], label_visibility="collapsed")
FR = (lang == "Français")
st.caption(f"**{db['faculty']}** — {db['course']}")

tab1, tab2 = st.tabs(["Présence Auditoire" if FR else "Auditorium Presence", "Scanner SMS & Liens" if FR else "SMS & Link Scanner"])

with tab1:
    t_stu, t_prof = st.tabs(["Étudiant (Pointer)" if FR else "Student Check-In", "Enseignant / Fiche" if FR else "Professor / Sheet"])
    with t_stu:
        st.caption(f"Date : **{today}**")
        if not db["open"]:
            st.warning("L'appel est FERMÉ. Attendez l'ouverture par l'enseignant." if FR else "Check-in is CLOSED. Wait for the professor.")
        else:
            loc = get_geolocation(component_key="stu_gps")
            if not loc or "coords" not in loc:
                st.info("Autorisez le GPS pour confirmer votre présence." if FR else "Allow GPS to verify your presence.")
            else:
                d = get_dist(db["lat"], db["lon"], loc["coords"]["latitude"], loc["coords"]["longitude"])
                if d > db["max_m"]:
                    st.error(f"Vous êtes à {int(d)}m (limite : {db['max_m']}m)." if FR else f"You are {int(d)}m away (limit: {db['max_m']}m).")
                else:
                    mat = st.text_input("Numéro Matricule :" if FR else "Matricule ID:").strip()
                    if mat in db["roster"]:
                        st.success(f"{'Étudiant(e)' if FR else 'Student'}: **{db['roster'][mat]}**")
                        code_in = st.text_input("Code à 4 chiffres :" if FR else "4-Digit Code:", max_chars=4).strip()
                        if st.button("Valider ma présence (V)" if FR else "Mark Presence (V)"):
                            if code_in not in [get_code(0), get_code(-1)]:
                                st.error("Code incorrect ou expiré." if FR else "Invalid or expired code.")
                            elif today in db["records"].get(mat, {}):
                                st.info("Déjà pointé (V) aujourd'hui." if FR else "Already marked (V) today.")
                            else:
                                db["records"].setdefault(mat, {})[today] = "V"
                                st.success(f"Présence confirmée (V) : **{db['roster'][mat]}**" if FR else f"Presence confirmed (V): **{db['roster'][mat]}**")
                    elif mat:
                        st.error("Matricule introuvable." if FR else "Matricule not found.")

    with t_prof:
        if st.text_input("Mot de passe Enseignant :" if FR else "Professor Password:", type="password") == PROF_PWD:
            with st.expander("Paramètres du Cours & Liste (CSV)" if FR else "Course Settings & Roster (CSV)"):
                db["faculty"] = st.text_input("Institution / Faculté :", value=db["faculty"])
                db["course"] = st.text_input("Intitulé du Cours :" if FR else "Course Title:", value=db["course"])
                db["max_m"] = st.slider("Rayon GPS (m) :" if FR else "GPS Radius (m):", 20, 150, db["max_m"])
                up_r = st.file_uploader("Importer liste (CSV : Matricule, Name)", type=["csv"], key="r_csv")
                if up_r is not None:
                    rdf = pd.read_csv(up_r, dtype=str)
                    if "Matricule" in rdf.columns and "Name" in rdf.columns:
                        db["roster"] = {str(r["Matricule"]).strip(): str(r["Name"]).strip() for _, r in rdf.iterrows() if pd.notna(r["Matricule"])}
                        st.success(f"{len(db['roster'])} étudiants chargés.")

            st.markdown(f"<div class='card'>{'Code en direct (10s)' if FR else 'Live Code (10s)'}:<br><span style='font-size:2.3rem;font-weight:bold;color:#10B981'>{get_code()}</span></div>", unsafe_allow_html=True)
            if st.button("Actualiser le code" if FR else "Refresh Code"): st.rerun()

            p_loc = get_geolocation(component_key="prof_gps")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Ouvrir l'appel (GPS)" if FR else "Open Check-In (GPS)"):
                    if p_loc and "coords" in p_loc:
                        db["lat"], db["lon"], db["open"] = p_loc["coords"]["latitude"], p_loc["coords"]["longitude"], True
                        if today not in db["dates"]: db["dates"].append(today)
                        st.success("Appel OUVERT." if FR else "Check-in OPEN.")
                    else: st.error("Autorisez le GPS d'abord." if FR else "Allow GPS first.")
            with c2:
                if st.button("Fermer l'appel" if FR else "Close Check-In"):
                    db["open"] = False
                    st.warning("Appel FERMÉ." if FR else "Check-in CLOSED.")

            up_h = st.file_uploader("Restaurer séances précédentes (CSV)" if FR else "Restore Previous Sessions (CSV)", type=["csv"], key="h_csv")
            if up_h is not None:
                odf = pd.read_csv(up_h, dtype=str)
                dcols = [c for c in odf.columns if c not in {"Matricule", "Nom / Name", "Total (V)", "Présence %", "Statut"}]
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
                row, v = {"Matricule": mat, "Nom / Name": name}, 0
                for dt in dates:
                    mk = db["records"].get(mat, {}).get(dt, "X")
                    row[dt] = mk
                    if mk == "V": v += 1
                if row[dates[-1]] == "V": pres_today += 1
                tot_v += v
                pct = round((v / n_sess) * 100, 1)
                row["Total (V)"], row["Présence %"], row["Statut"] = f"{v}/{n_sess}", f"{pct}%", ("Admis" if pct >= 75.0 else "Refusé (<75%)")
                rows.append(row)

            n_stu = max(len(db["roster"]), 1)
            st.markdown(f"<div class='card'><b>{db['faculty']}</b> — {db['course']}<br>Début : {dates[0]} | Séances : {n_sess}<br>Aujourd'hui : <span style='color:#10B981;font-weight:bold'>{round((pres_today/n_stu)*100,1)}%</span> ({pres_today}/{len(db['roster'])}) | Taux global : <span style='color:#10B981;font-weight:bold'>{round((tot_v/(n_stu*n_sess))*100,1)}%</span></div>", unsafe_allow_html=True)
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button("Télécharger la Fiche Sage (CSV)" if FR else "Download Sage Sheet (CSV)", df.to_csv(index=False).encode("utf-8-sig"), f"Sage_Presence_{today}.csv", "text/csv")

with tab2:
    txt = st.text_area("SMS ou Lien", placeholder="Collez un SMS ou un lien web à vérifier..." if FR else "Paste an SMS or web link...", height=110, label_visibility="collapsed").strip()
    if st.button("Analyser" if FR else "Scan Now") and txt:
        m = txt.lower()
        rules = [
            (["pin", "code secret", "namba ya siri", "umubare w'ibanga"], "Demande votre code PIN secret." if FR else "Asks for your secret PIN."),
            (["par erreur", "renvoyer", "kimakosa", "rudisha", "by mistake", "wibeshye"], "Piège du faux transfert envoyé par erreur." if FR else "Fake wrong-transfer trap."),
            (["bloqué", "itafungwa", "izafungwa", "urgent", "félicitations", "hongera", "gagnant"], "Fausse urgence ou faux gain." if FR else "Fake urgency or prize claim."),
            (["http://", "bit.ly", "tinyurl", "t.co", "wa.me/"], "Lien non sécurisé ou raccourci." if FR else "Unencrypted or shortened link.")
        ]
        flags = [msg for keys, msg in rules if any(k in m for k in keys)]
        if flags:
            st.warning("Contenu suspect détecté :" if FR else "Suspicious content detected:")
