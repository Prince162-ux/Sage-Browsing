import streamlit as st
import pandas as pd
import math, time, hashlib
from datetime import datetime
from streamlit_js_eval import get_geolocation

st.set_page_config(page_title="Sage Browsing", page_icon="🧭", layout="centered")

st.markdown("""
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {max-width: 640px; padding-top: 1.5rem; padding-bottom: 2rem;}
.stButton > button, .stDownloadButton > button {
    width: 100%; background-color: #10B981; color: #052E16;
    font-weight: 700; border-radius: 8px; border: none; padding: 0.55rem 1rem;
}
.stButton > button:hover {background-color: #059669; color: #FFFFFF;}
.card {
    background-color: #0F172A; border-left: 4px solid #10B981;
    padding: 1rem; border-radius: 8px; margin-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)

ROSTER = {
    "2026001": "Alice Mwamba",
    "2026002": "Jean-Luc Kasongo",
    "2026003": "Sarah Bahati",
    "2026004": "David Kabongo",
    "2026005": "Grace Amani",
}
PROFESSOR_PASSWORD = "prof2026"

@st.cache_resource
def get_db():
    return {"log": [], "open": False, "lat": None, "lon": None, "max_m": 40}

db = get_db()
today = datetime.now().strftime("%Y-%m-%d")

def get_code(offset=0):
    w = int(time.time() // 5) + offset
    h = hashlib.sha256(f"SAGE_{w}".encode()).hexdigest()
    return str(int(h, 16))[:4]

def get_dist(lat1, lon1, lat2, lon2):
    R = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

st.markdown("## 🧭 <span style='color:#10B981'>Sage Browsing</span>", unsafe_allow_html=True)
tab1, tab2 = st.tabs(["🛡️ SMS & Link Scanner", "☝️ Classroom Presence"])

# ==========================================
# TAB 1: SMS & LINK SCANNER
# ==========================================
with tab1:
    text = st.text_area("Paste SMS or Link", placeholder="Paste an SMS or web link to check...", height=110, label_visibility="collapsed").strip()
    if st.button("Scan Now") and text:
        m = text.lower()
        rules = [
            (["pin", "code secret", "namba ya siri", "umubare w'ibanga"], "Asks for your secret PIN or password."),
            (["par erreur", "renvoyer", "kimakosa", "rudisha", "by mistake", "wibeshye"], "Fake 'sent by mistake' Mobile Money trap."),
            (["bloqué", "itafungwa", "izafungwa", "urgent", "félicitations", "hongera", "gagnant"], "Uses fake urgency or prize claims."),
            (["http://", "bit.ly", "tinyurl", "t.co", "wa.me/"], "Contains an unencrypted or shortened/redirect link.")
        ]
        flags = [msg for keys, msg in rules if any(k in m for k in keys)]
        if flags:
            st.warning("⚠️ **Suspicious Content Detected:**")
            for f in flags:
                st.write(f"- {f}")
        else:
            st.success("✓ **Looks safe.** Never share your PIN with anyone.")

# ==========================================
# TAB 2: CLASSROOM PRESENCE
# ==========================================
with tab2:
    t_stu, t_prof = st.tabs(["🎓 Student Check-In", "👨‍🏫 Professor"])

    with t_stu:
        st.caption(f"Date: **{today}**")
        if not db["open"]:
            st.warning("🔒 Check-in is currently CLOSED.")
        else:
            loc = get_geolocation(component_key="stu_gps")
            if not loc or "coords" not in loc:
                st.info("📍 Tap **Allow** on your browser to verify you are in class.")
            else:
                d = get_dist(db["lat"], db["lon"], loc["coords"]["latitude"], loc["coords"]["longitude"])
                if d > db["max_m"]:
                    st.error(f"🚫 You are {int(d)}m away. You must be inside the classroom.")
                else:
                    mat = st.text_input("Matricule / Student ID:").strip()
                    if mat in ROSTER:
                        st.success(f"Student: **{ROSTER[mat]}**")
                        seat = st.selectbox("Row / Bench:", ["Row 1", "Row 2", "Row 3", "Row 4", "Row 5", "Back Row"])
                        code_in = st.text_input("4-Digit Board Code:", max_chars=4).strip()

                        if st.button("Check In"):
                            if code_in not in [get_code(0), get_code(-1)]:
                                st.error("❌ Invalid or expired code.")
                            elif any(r["ID"] == mat and r["Date"] == today for r in db["log"]):
                                st.info("✅ Already checked in today.")
                            else:
                                db["log"].append({
                                    "Date": today,
                                    "Time": datetime.now().strftime("%H:%M:%S"),
                                    "ID": mat,
                                    "Name": ROSTER[mat],
                                    "Seat": seat
                                })
                                st.balloons()
                                st.success(f"🎉 Checked in: **{ROSTER[mat]}**")
                    elif mat:
                        st.error("❌ ID not found in roster.")

    with t_prof:
        if st.text_input("Password:", type="password") == PROFESSOR_PASSWORD:
            st.markdown(f"<div class='card'>Live Board Code:<br><span style='font-size:2.2rem;font-weight:bold;color:#10B981'>{get_code()}</span></div>", unsafe_allow_html=True)
            if st.button("🔄 Refresh Code"):
                st.rerun()

            p_loc = get_geolocation(component_key="prof_gps")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🟢 Open Check-In"):
                    if p_loc and "coords" in p_loc:
                        db["lat"], db["lon"], db["open"] = p_loc["coords"]["latitude"], p_loc["coords"]["longitude"], True
                        st.success("Check-in is OPEN.")
                    else:
                        st.error("Allow GPS location first.")
            with c2:
                if st.button("🔴 Close Check-In"):
                    db["open"] = False
                    st.warning("Check-in CLOSED.")

            if db["log"]:
                df = pd.DataFrame(db["log"])
                st.dataframe(df, use_container_width=True)
                st.download_button("⬇️ Download CSV", df.to_csv(index=False).encode(), f"presence_{today}.csv", "text/csv")
