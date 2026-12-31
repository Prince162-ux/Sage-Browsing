import streamlit as st
import pandas as pd
import math, time, hashlib, secrets
from datetime import datetime
from zoneinfo import ZoneInfo
from streamlit_js_eval import get_geolocation, streamlit_js_eval

st.set_page_config(page_title="Sage", layout="centered")
st.markdown(
    """<style>
#MainMenu, footer {visibility: hidden;}
.stApp {background-color: #060A12; color: #F1F5F9;}
.block-container {max-width: 680px; padding-top: 1.4rem; padding-bottom: 2rem;}
.stButton > button, .stDownloadButton > button {width: 100%; background-color: #059669; color: #FFFFFF; font-weight: 700; border-radius: 6px; border: 1px solid #10B981; padding: 0.6rem 1rem;}
.stTabs [data-baseweb="tab"] {background-color: #0D1526; border-radius: 6px 6px 0 0; color: #94A3B8; font-weight: 600;}
.stTabs [aria-selected="true"] {background-color: #064E3B !important; color: #FFFFFF !important; border-bottom: 2px solid #10B981 !important;}
</style>""",
    unsafe_allow_html=True,
)

PROF_PWD = "prof2026"

@st.cache_resource
def get_db():
    return {
        "roster": {
            "2026001": "Alice Mwamba",
            "2026002": "Jean-Luc Kasongo",
            "2026003": "Sarah Bahati",
            "2026004": "David Kabongo",
            "2026005": "Grace Amani",
        },
        "records": {},
        "used_dev": {},
        "dates": [],
        "open": False,
        "lat": None,
        "lon": None,
        "max_m": 60,
        "slots": {},
    }

db = get_db()
tz = ZoneInfo("Africa/Lubumbashi")
today = datetime.now(tz).strftime("%Y-%m-%d")

def get_code(offset=0):
    raw = f"SAGE_{int(time.time() // 10) + offset}".encode()
    return str(int(hashlib.sha256(raw).hexdigest(), 16))[:4]

def get_dist(lat1, lon1, lat2, lon2):
    R = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

c1, c2 = st.columns([2.5, 1])
with c1:
    st.subheader(":green[SAGE] - Créé par Prince")
with c2:
    lang = st.selectbox("Lang", ["Français", "English"], label_visibility="collapsed")
FR = lang == "Français"

tab1, tab2, tab3, tab4 = st.tabs([
    "Présence" if FR else "Presence",
    "Charge" if FR else "Charging",
    "SMS & Liens" if FR else "SMS & Links",
    "Sécurité" if FR else "Security",
])

with tab1:
    t_stu, t_prof = st.tabs(["Étudiant" if FR else "Student", "Enseignant" if FR else "Professor"])
    with t_stu:
        st.caption(f"Date : **{today}**")
        if not db["open"]:
            st.warning("L'appel est fermé." if FR else "Check-in is closed.")
        else:
            loc = get_geolocation(component_key="stu_gps")
            dev = streamlit_js_eval(js_expressions="navigator.userAgent + screen.width", key="dev_fp")
            if not loc or "coords" not in loc:
                st.info("Activez le GPS." if FR else "Turn on GPS.")
            else:
                d = get_dist(db["lat"], db["lon"], loc["coords"]["latitude"], loc["coords"]["longitude"])
                if d > db["max_m"]:
                    st.error(f"Vous êtes trop loin ({int(d)}m)." if FR else f"Too far ({int(d)}m).")
                else:
                    mat = st.text_input("Matricule :" if FR else "ID:").strip()
                    if mat in db["roster"]:
                        st.success(f"**{db['roster'][mat]}**")
                        code_in = st.text_input("Code (4 chiffres) :" if FR else "4-Digit Code:", max_chars=4).strip()
                        if st.button("Pointer (V)" if FR else "Mark (V)"):
                            dh = hashlib.sha256(str(dev).encode()).hexdigest()[:16]
                            if code_in not in [get_code(0), get_code(-1)]:
                                st.error("Mauvais code." if FR else "Wrong code.")
                            elif db["used_dev"].get(today, {}).get(dh) not in [None, mat]:
                                st.error("Téléphone déjà utilisé." if FR else "Phone already used.")
                            elif today in db["records"].get(mat, {}):
                                st.info("Déjà pointé (V)." if FR else "Already marked (V).")
                            else:
                                streamlit_js_eval(
                                    js_expressions="navigator.credentials ? navigator.credentials.create({publicKey:{challenge:new Uint8Array(16),rp:{name:'Sage'},user:{id:new Uint8Array(8),name:'u',displayName:'u'},pubKeyCredParams:[{type:'public-key',alg:-7}],authenticatorSelection:{authenticatorAttachment:'platform',userVerification:'required'}}}).then(()=>'OK').catch(()=>'NO') : 'NO'",
                                    key=f"b_{mat}_{int(time.time())}",
                                )
                                db["records"].setdefault(mat, {})[today] = "V"
                                db["used_dev"].setdefault(today, {})[dh] = mat
                                st.success(f"Présence confirmée (V) : **{db['roster'][mat]}**")
                    elif mat:
                        st.error("Matricule inconnu." if FR else "Unknown ID.")

    with t_prof:
        if st.text_input("Mot de passe :" if FR else "Password:", type="password") == PROF_PWD:
            st.info(f"{'Code en direct (10s)' if FR else 'Live Code (10s)'} : **{get_code()}**")
            if st.button("Nouveau code" if FR else "Refresh Code"):
                st.rerun()
            p_loc = get_geolocation(component_key="prof_gps")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Ouvrir (GPS)" if FR else "Open (GPS)"):
                    if p_loc and "coords" in p_loc:
                        db["lat"] = p_loc["coords"]["latitude"]
                        db["lon"] = p_loc["coords"]["longitude"]
                        db["open"] = True
                        if today not in db["dates"]:
                            db["dates"].append(today)
                        st.success("Ouvert." if FR else "Open.")
                    else:
                        st.error("Activez le GPS." if FR else "Turn on GPS.")
            with c2:
                if st.button("Fermer" if FR else "Close"):
                    db["open"] = False
                    st.warning("Fermé." if FR else "Closed.")

            with st.expander("Liste & Sauvegarde (CSV)" if FR else "Roster & Backup (CSV)"):
                up_r = st.file_uploader("Liste (Matricule, Name)", type=["csv"], key="rc")
                if up_r:
                    rdf = pd.read_csv(up_r, dtype=str)
                    if {"Matricule", "Name"}.issubset(rdf.columns):
                        db["roster"] = {
                            str(r["Matricule"]).strip(): str(r["Name"]).strip()
                            for _, r in rdf.iterrows()
                            if pd.notna(r["Matricule"])
                        }
                up_h = st.file_uploader("Ancienne fiche (CSV)", type=["csv"], key="hc")
                if up_h:
                    odf = pd.read_csv(up_h, dtype=str)
                    skip_cols = {"Matricule", "Nom", "Total", "Présence %"}
                    for dt in [c for c in odf.columns if c not in skip_cols]:
                        if dt not in db["dates"]:
                            db["dates"].append(dt)
                        for _, r in odf.iterrows():
                            if r.get(dt) == "V":
                                db["records"].setdefault(str(r["Matricule"]).strip(), {})[dt] = "V"

            dates = sorted(db["dates"]) if db["dates"] else [today]
            ns, rows, tv, pt = len(dates), [], 0, 0
            for m, nm in db["roster"].items():
                row, v = {"Matricule": m, "Nom": nm}, 0
                for dt in dates:
                    mk = db["records"].get(m, {}).get(dt, "X")
                    row[dt] = mk
                    if mk == "V":
                        v += 1
                if row[dates[-1]] == "V":
                    pt += 1
                tv += v
                row["Total"] = f"{v}/{ns}"
                row["Présence %"] = f"{round((v / ns) * 100, 1)}%"
                rows.append(row)
            nst = max(len(db["roster"]), 1)
            today_pct = round((pt / nst) * 100, 1)
            global_pct = round((tv / (nst * ns)) * 100, 1)
            st.info(
                f"Début : **{dates[0]}** | Séances : **{ns}** | Aujourd'hui : **{today_pct}%** | Global : **{global_pct}%**"
            )
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(
                "Télécharger Fiche (CSV)" if FR else "Download Sheet (CSV)",
                df.to_csv(index=False).encode("utf-8-sig"),
                f"Sage_{today}.csv",
                "text/csv",
            )

with tab2:
    s1, s2, s3 = st.tabs([
        "1. Dépôt" if FR else "1. Drop-Off",
        "2. Retrait" if FR else "2. Pickup",
        "3. Liste" if FR else "3. List",
    ])
    with s1:
        sl = st.text_input("Place / Prise :" if FR else "Slot #:", placeholder="Ex: P1").strip().upper()
        ow = st.text_input("Nom du client :" if FR else "Client Name:").strip()
        ph = st.text_input("Téléphone :" if FR else "Phone:", placeholder="Ex: Tecno Bleu").strip()
        py = st.selectbox("Paiement :" if FR else "Payment:", ["Payé", "À payer"] if FR else ["Paid", "Unpaid"])
        cam = st.camera_input("Photo du client" if FR else "Client Photo")
        if st.button("Donner le code" if FR else "Give Code"):
            if not sl or not ow or not cam:
                st.error("Mettez la place, le nom et la photo." if FR else "Add slot, name, and photo.")
            elif db["slots"].get(sl, {}).get("st") == "En charge":
                st.error("Place déjà prise." if FR else "Slot busy.")
            else:
                pin = f"{secrets.randbelow(9000) + 1000}"
