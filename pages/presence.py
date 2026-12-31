import streamlit as st
from streamlit_js_eval import get_geolocation, streamlit_js_eval
import pandas as pd
import math
import time
import hashlib
from datetime import datetime

# ==========================================
# 1. YOUR CLASS LIST (Edit names & IDs here)
# ==========================================
ROSTER = {
    "2026001": "Alice Mwamba",
    "2026002": "Jean-Luc Kasongo",
    "2026003": "Sarah Bahati",
    "2026004": "David Kabongo",
    "2026005": "Grace Amani",
}

PROFESSOR_PASSWORD = "prof2026"  # Password for the professor tab

# ==========================================
# 2. DATABASE IN MEMORY (Works immediately)
# ==========================================
@st.cache_resource
def get_database():
    return {
        "saved_fingerprints": {},  # Saves each student's fingerprint key on Day 1
        "attendance_log": [],      # Saves every check-in with date & time
        "is_open": False,          # Professor opens/closes check-in
        "prof_lat": None,          # Professor's classroom GPS latitude
        "prof_lon": None,          # Professor's classroom GPS longitude
        "max_meters": 40           # Students must be within 40 meters of professor
    }

db = get_database()
today = datetime.now().strftime("%Y-%m-%d")

# ==========================================
# 3. SECURITY FUNCTIONS (5-Sec Code & GPS)
# ==========================================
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
# 4. WEBSITE SCREEN
# ==========================================
st.title("☝️ Classroom Fingerprint Presence")
tab_student, tab_prof = st.tabs(["🎓 Student Check-In", "👨‍🏫 Professor Control"])

# --- STUDENT SCREEN ---
with tab_student:
    st.write(f"**Date:** {today}")

    if not db["is_open"]:
        st.warning("🔒 Check-in is CLOSED. Wait for the professor to open it.")
    else:
        # Step A: Check student's GPS location
        loc = get_geolocation()
        if not loc or "coords" not in loc:
            st.info("📍 Please tap **Allow** when your phone asks for Location (GPS).")
            st.stop()

        dist = calculate_distance(
            db["prof_lat"], db["prof_lon"],
            loc["coords"]["latitude"], loc["coords"]["longitude"]
        )
        if dist > db["max_meters"]:
            st.error(f"🚫 You are {int(dist)} meters away! You must be inside the classroom.")
            st.stop()

        # Step B: Student enters ID
        mat = st.text_input("1. Enter your Matricule / ID:").strip()

        if mat in ROSTER:
            st.success(f"Student: **{ROSTER[mat]}**")

            # Step C: Scan Fingerprint (or use PIN if older phone)
            if "my_fp_key" not in st.session_state:
                st.session_state.my_fp_key = ""

            fp_script = f"""
            (async () => {{
                if (!window.PublicKeyCredential) return "NO_SENSOR";
                try {{
                    const cred = await navigator.credentials.create({{
                        publicKey: {{
                            challenge: new Uint8Array(16),
                            rp: {{ name: "Sage Attendance" }},
                            user: {{ id: new TextEncoder().encode("{mat}"), name: "{mat}", displayName: "{mat}" }},
                            pubKeyCredParams: [{{ type: "public-key", alg: -7 }}],
                            authenticatorSelection: {{ authenticatorAttachment: "platform", userVerification: "required" }},
                            timeout: 30000
                        }}
                    }});
                    return cred ? "FP_" + cred.id.slice(0, 12) : "NO_SENSOR";
                }} catch (e) {{
                    return "NO_SENSOR";
                }}
            }})()
            """

            if st.button("☝️ Tap to Scan Phone Fingerprint"):
                result = streamlit_js_eval(js_expressions=fp_script, key=f"scan_{mat}_{time.time()}")
                if result and result.startswith("FP_"):
                    st.session_state.my_fp_key = result
                    st.success("✅ Fingerprint scanned!")
                elif result == "NO_SENSOR":
                    st.warning("⚠️ Phone has no fingerprint sensor. Enter a 4-digit secret PIN below instead.")

            with st.form("checkin_box"):
                key_input = st.text_input(
                    "2. Fingerprint Key (auto-filled) OR your 4-digit Secret PIN:",
                    value=st.session_state.my_fp_key,
                    type="password"
                ).strip()

                col1, col2 = st.columns(2)
                with col1:
                    row_num = st.selectbox("3. Your Row / Bench:", [f"Row {i}" for i in range(1, 25)])
                with col2:
                    board_code = st.text_input("4. Live 5-Second Code on Board:", max_chars=4).strip()

                done = st.form_submit_button("✅ Mark Me Present", type="primary", use_container_width=True)

            if done:
                valid_codes = [get_live_code(0), get_live_code(-1)]

                if len(key_input) < 4:
                    st.error("❌ Scan your fingerprint or type a 4-digit secret PIN first.")
                elif board_code not in valid_codes:
                    st.error("❌ Wrong or expired code! Look at the board and try again.")
                else:
                    # Save fingerprint key on Day 1
                    if mat not in db["saved_fingerprints"]:
                        db["saved_fingerprints"][mat] = key_input

                    # Check if fingerprint matches Day 1
                    if db["saved_fingerprints"][mat] != key_input:
                        st.error("🚫 Fingerprint does not match this student's registered phone!")
                    else:
                        already = any(
                            r["Date"] == today and r["Matricule"] == mat
                            for r in db["attendance_log"]
                        )
                        if already:
                            st.info(f"✅ {ROSTER[mat]}, you are already marked present today!")
                        else:
                            db["attendance_log"].append({
                                "Date": today,
                                "Time": datetime.now().strftime("%H:%M:%S"),
                                "Matricule": mat,
                                "Name": ROSTER[mat],
                                "Row": row_num
                            })
                            st.session_state.my_fp_key = ""
                            st.success(f"🎉 Presence recorded for {ROSTER[mat]} ({row_num})!")
        elif mat != "":
            st.error("❌ Matricule not found in class list.")

# --- PROFESSOR SCREEN ---
with tab_prof:
    pw = st.text_input("Enter Professor Password:", type="password")
    if pw == PROFESSOR_PASSWORD:
        prof_gps = get_geolocation(component_key="prof_loc")

        col1, col2, col3 = st.columns(3)
        with col1:
            if not db["is_open"]:
                if st.button("🔓 OPEN Check-In", type="primary", use_container_width=True):
                    if prof_gps and "coords" in prof_gps:
                        db["prof_lat"] = prof_gps["coords"]["latitude"]
                        db["prof_lon"] = prof_gps["coords"]["longitude"]
                        db["is_open"] = True
                        st.rerun()
                    else:
                        st.error("⚠️ Tap 'Allow' for GPS location on your phone/laptop first!")
            else:
                if st.button("🔒 CLOSE Check-In", use_container_width=True):
                    db["is_open"] = False
                    st.rerun()

        today_records = [r for r in db["attendance_log"] if r["Date"] == today]

        with col2:
            st.metric("Present Today", f"{len(today_records)} / {len(ROSTER)}")

        with col3:
            if db["is_open"]:
                st.error(f"BOARD CODE: **{get_live_code()}**")
                if st.button("🔄 New Code"):
                    st.rerun()

        if today_records:
            df = pd.DataFrame(today_records)
            st.write("**Count per Row:**", df["Row"].value_counts().to_dict())
            st.dataframe(df, use_container_width=True, hide_index=True)

            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download Attendance (CSV)", csv, f"attendance_{today}.csv", "text/csv")
