import streamlit as st
import phonenumbers
import pandas as pd
import math, time, hashlib
from datetime import datetime
from zoneinfo import ZoneInfo
from phonenumbers import geocoder, carrier, timezone, number_type, PhoneNumberType
from streamlit_js_eval import get_geolocation, streamlit_js_eval

st.set_page_config(page_title="Sage Browsing", page_icon="🧭", layout="centered")

st.markdown("""
<style>
#MainMenu, footer {visibility: hidden;}
.block-container {max-width: 660px; padding-top: 1.8rem; padding-bottom: 2.5rem;}
.stButton > button, .stDownloadButton > button {
    width: 100%; background-color: #10B981; color: #052E16;
    font-weight: 700; border-radius: 8px; border: none; padding: 0.55rem 1rem;
}
.stButton > button:hover {background-color: #059669; color: #FFFFFF;}
.green-card {
    background-color: #0F172A; border-left: 4px solid #10B981;
    padding: 1rem; border-radius: 8px; margin-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 1. CLASSROOM PRESENCE SETTINGS & DATABASE
# ==========================================
ROSTER = {
    "2026001": "Alice Mwamba",
    "2026002": "Jean-Luc Kasongo",
    "2026003": "Sarah Bahati",
    "2026004": "David Kabongo",
    "2026005": "Grace Amani",
}
PROFESSOR_PASSWORD = "prof2026"

@st.cache_resource
def get_database():
    return {
        "saved_fingerprints": {},
        "attendance_log": [],
        "is_open": False,
        "prof_lat": None,
        "prof_lon": None,
        "max_meters": 40
    }

db = get_database()
today = datetime.now().strftime("%Y-%m-%d")

def get_live_code(offset=0):
    window = int(time.time() // 5) + offset
    secret = hashlib.sha256(f"SAGE_CLASS_{window}".encode()).hexdigest()
    return str(int(secret, 16))[:4]

def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

# ==========================================
# 2. LANGUAGE & LOCATION DATA
# ==========================================
COORDS = {
    "CD": (-1.67, 29.22), "RW": (-1.94, 29.87), "UG": (1.37, 32.29),
    "KE": (-0.02, 37.90), "TZ": (-6.36, 34.88), "BI": (-3.37, 29.91),
    "NG": (9.08, 8.67),   "GH": (7.94, -1.02),  "ZA": (-30.55, 22.93),
    "US": (37.09, -95.71),"CA": (56.13, -106.34),"GB": (55.37, -3.43),
    "FR": (46.22, 2.21),  "BE": (50.50, 4.46),  "CN": (35.86, 104.19),
    "IN": (20.59, 78.96), "AE": (23.42, 53.84)
}

LANG = {
    "English": {
        "sub": "Verify messages, check phone origins, and manage classroom attendance.",
        "pop": "📍 Check Phone Number Origin",
        "note": "Mobile numbers show country & network, not exact street address.",
        "tabs": ["🛡️ Scam & Job Check", "☝️ Classroom Presence"]
    },
    "Français": {
        "sub": "Vérifiez les messages, l'origine des numéros et la présence en classe.",
        "pop": "📍 Vérifier l'origine d'un numéro",
        "note": "Un numéro indique le pays et l'opérateur, pas l'adresse exacte.",
        "tabs": ["🛡️ Vérification SMS & Offres", "☝️ Présence en Classe"]
    },
    "Kiswahili": {
        "sub": "Kagua ujumbe, asili ya namba za simu, na mahudhurio ya darasani.",
        "pop": "📍 Kagua Asili ya Namba",
        "note": "Namba inaonyesha nchi na mtandao, si anwani kamili.",
        "tabs": ["🛡️ Ukaguzi wa SMS & Kazi", "☝️ Mahudhurio Darasani"]
    },
    "Kinyarwanda": {
        "sub": "Genzura ubutumwa, inkomoko ya nimero, n'ubwitabire mu ishuri.",
        "pop": "📍 Reba Inkomoko ya Nimero",
        "note": "Nimero yerekana igihugu n'umuyoboro, si aho umuntu aherereye neza.",
        "tabs": ["🛡️ Igenzura ry'Ubutumwa", "☝️ Kwitabira Ishuri"]
    }
}

@st.dialog("Phone Number Origin")
def lookup_popup(note):
    raw = st.text_input("Phone Number", placeholder="+243 99 123 4567").strip()
    if st.button("Search", key="p1") and raw:
        try:
            n = phonenumbers.parse(raw, "CD")
            if not phonenumbers.is_valid_number(n):
                st.error("❌ Invalid number. Include '+' and country code.")
            else:
                fmt = phonenumbers.format_number(n, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
                reg = geocoder.description_for_number(n, "en") or "Country-wide"
                op = carrier.name_for_number(n, "en") or "Unknown network"
                line = "VoIP / Internet" if number_type(n) == PhoneNumberType.VOIP else "Mobile / Fixed line"
                tz = timezone.time_zones_for_number(n)
                t_now = datetime.now(ZoneInfo(tz[0])).strftime("%H:%M") if tz else "Unknown"
                iso = phonenumbers.region_code_for_number(n)
                st.markdown(f"<div class='green-card'><strong style='color:#10B981'>{fmt}</strong><br>Country/Area: {reg} ({iso})<br>Network: {op}<br>Line: {line}<br>Local Time: {t_now}</div>", unsafe_allow_html=True)
                st.caption(note)
                if iso in COORDS:
                    st.map([{"lat": COORDS[iso][0], "lon": COORDS[iso][1]}], zoom=4)
        except Exception:
            st.error("❌ Could not read number. Include '+' and country code.")

# ==========================================
# 3. HEADER & NAVIGATION TABS
# ==========================================
c1, c2 = st.columns([2.3, 1])
with c1:
    st.markdown("## 🧭 <span style='color:#10B981'>Sage Browsing</span>", unsafe_allow_html=True)
with c2:
    lang = st.selectbox("Lang", ["English", "Français", "Kiswahili", "Kinyarwanda"], label_visibility="collapsed")

t = LANG[lang]
st.caption(t["sub"])
if st.button(t["pop"], key="op"):
    lookup_popup(t["note"])

tab_scam, tab_presence = st.tabs(t["tabs"])

# ==========================================
# TAB 1: SCAM & JOB CHECK
# ==========================================
with tab_scam:
    st.markdown("##### 📱 Analyze SMS, Job Offer, or Link")
    sms = st.text_area("SMS", placeholder="Paste suspicious message, job offer, or link here...", height=110, label_visibility="collapsed").strip()
    if st.button("Analyze Now", key="b1") and sms:
        m = sms.lower()
        checks = [
            (["pin", "code secret", "namba ya siri", "umubare w'ibanga"], "Asks for your secret PIN or password."),
            (["par erreur", "renvoyer", "kimakosa", "rudisha", "by mistake", "wibeshye"], "Fake 'sent by mistake' Mobile Money trap."),
            (["frais d'inscription", "registration fee", "visa fee", "pay to start", "payer pour travailler"], "Fake Job / Visa Trap: Legitimate employers never ask workers to pay upfront fees."),
            (["double your money", "doubler votre argent", "100% profit", "guaranteed return", "investir et gagner"], "Investment Trap: Promises of fast guaranteed profit are fraudulent."),
            (["bloqué", "itafungwa", "izafungwa", "urgent", "félicitations", "hongera", "gagnant"], "Uses artificial urgency or fake prize claims.")
        ]
        flags = [msg for ks, msg in checks if any(k in m for k in ks)]
        for match in phonenumbers.PhoneNumberMatcher(sms, "CD"):
            flags.append(f"Contains phone number **{phonenumbers.format_number(match.number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}** ({geocoder.description_for_number(match.number, 'en') or 'Unknown'}).")
        if "http://" in m or "bit.ly" in m or "tinyurl" in m:
            flags.append("Contains an unencrypted or shortened link.")
        if flags:
            st.warning("⚠️ **High Risk — Potential Scam Detected:**")
            for f in flags:
                st.write(f"- {f}")
        else:
            st.success("✓ **No obvious scam indicators found.** Always verify independently before sending money.")

# ==========================================
# TAB 2: CLASSROOM PRESENCE
# ==========================================
with tab_presence:
    st.subheader("☝️ Classroom Fingerprint Presence")
    tab_student, tab_prof = st.tabs(["🎓 Student Check-In", "👨‍🏫 Professor Control"])

    with tab_student:
        st.write(f"**Date:** {today}")
        if not db["is_open"]:
            st.warning("🔒 Check-in is CLOSED. Wait for the professor to open it.")
        else:
            loc = get_geolocation(component_key="stu_loc")
            if not loc or "coords" not in loc:
                st.info("📍 Please tap **Allow** when your phone asks for Location (GPS).")
            else:
                dist = calculate_distance(db["prof_lat"], db["prof_lon"], loc["coords"]["latitude"], loc["coords"]["longitude"])
                if dist > db["max_meters"]:
                    st.error(f"🚫 You are {int(dist)} meters away! You must be inside the classroom.")
                else:
                    mat = st.text_input("1. Enter your Matricule / ID:").strip()
                    if mat in ROSTER:
                        st.success(f"Student: **{ROSTER[mat]}**")
                        row_seat = st.selectbox("2. Select your Row / Bench:", ["Row 1", "Row 2", "Row 3", "Row 4", "Row 5", "Back Row"])
                        live_input = st.text_input("3. Enter 4-digit Live Board Code:", max_chars=4).strip()

                        if st.button("Scan Fingerprint & Check In"):
                            valid_codes = [get_live_code(0), get_live_code(-1)]
                            if live_input not in valid_codes:
                                st.error("❌ Wrong or expired board code! Look at the screen and try again.")
                            else:
                                already_logged = any(r["Matricule"] == mat and r["Date"] == today for r in db["attendance_log"])
                                if already_logged:
                                    st.info("✅ You are already marked present today!")
                                else:
