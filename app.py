import streamlit as st
import secrets
import string
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse
import phonenumbers
from phonenumbers import geocoder, carrier, timezone, number_type, PhoneNumberType

st.set_page_config(page_title="Sage Browsing", page_icon="🧭", layout="centered")

st.markdown("""
<style>
#MainMenu, footer, header {visibility: hidden;}
.block-container {max-width: 640px; padding-top: 2rem; padding-bottom: 2.5rem;}
.stButton > button, .stDownloadButton > button {width: 100%; background-color: #10B981; color: #052E16; border: none; border-radius: 8px; font-weight: 700;}
.stButton > button:hover, .stDownloadButton > button:hover {background-color: #34D399; color: #022C22;}
.stTabs [aria-selected="true"] {color: #10B981 !important; border-bottom-color: #10B981 !important;}
.clean-card {background-color: #111827; border: 1px solid #1F2937; border-radius: 10px; padding: 14px 16px; margin-bottom: 10px;}
</style>
""", unsafe_allow_html=True)

COORDS = {
    "CD": (-1.67, 29.22), "RW": (-1.94, 29.87), "UG": (1.37, 32.29), "KE": (-0.02, 37.90),
    "TZ": (-6.36, 34.88), "BI": (-3.37, 29.91), "NG": (9.08, 8.67), "GH": (7.94, -1.02),
    "ZA": (-30.55, 22.93), "US": (37.09, -95.71), "CA": (56.13, -106.34), "GB": (55.37, -3.43),
    "FR": (46.22, 2.21), "BE": (50.50, 4.46), "CN": (35.86, 104.19), "IN": (20.59, 78.96), "AE": (23.42, 53.84)
}

BOOKS = {
    "Le Petit Prince — Antoine de Saint-Exupéry (FR)": "LE PETIT PRINCE\n\n« On ne voit bien qu'avec le cœur. L'essentiel est invisible pour les yeux. »\n\nL'amitié, la responsabilité et la sagesse comptent plus que l'argent et le pouvoir.",
    "The Art of War — Sun Tzu (EN)": "THE ART OF WAR — Sun Tzu\n\n1. Plan well: Know where you stand and never act blindly.\n2. Be ready: Good preparation wins before trouble starts.\n3. Know yourself: When you know yourself and your problem, you stay safe.",
    "As a Man Thinketh — James Allen (EN)": "AS A MAN THINKETH — James Allen\n\nYour thoughts shape your life. Good thoughts bring good results; calm thinking brings wisdom and peace.",
    "Guide Mobile Money (FR / SW / RW)": "CONSEILS SIMPLES — Sage Browsing (Par Prince)\n\n1. Ne donne jamais ton code PIN (M-Pesa, Airtel Money, Orange Money).\n2. Vérifie toujours ton vrai solde avant de renvoyer de l'argent.\n3. Regarde le début du numéro (+243, +250, +234...) pour savoir de quel pays il vient."
}

LANG = {
    "English": {"sub": "Verify phone numbers, stop Mobile Money scams, check links, and read free books offline.", "pop": "📍 Check Where a Number Is From", "note": "Mobile numbers show the country and network, not the exact town or street.", "tabs": ["Rapid Action", "Check SMS", "Link & Password", "Free Books", "Offline App"], "sup": "Support Prince's Free Tool • Mobile Money: +243 XXX XXX XXX"},
    "Français": {"sub": "Vérifie l'origine d'un numéro, bloque les arnaques Mobile Money, contrôle les liens et lis sans internet.", "pop": "📍 Voir d'où vient un numéro", "note": "Un numéro mobile montre le pays et le réseau, pas la ville exacte.", "tabs": ["Action Rapide", "Vérifier SMS", "Lien & Mot de passe", "Livres gratuits", "Sans internet"], "sup": "Soutenir le travail de Prince • Mobile Money : +243 XXX XXX XXX"},
    "Kiswahili": {"sub": "Ona namba inatoka wapi, zuia utapeli wa Mobile Money, kagua links, na soma vitabu bila intaneti.", "pop": "📍 Ona Namba Inatoka Wapi", "note": "Namba ya simu inaonyesha nchi na mtandao, si mji kamili alipo mtu.", "tabs": ["Hatua ya Haraka", "Kagua SMS", "Link & Neno la siri", "Vitabu bure", "Bila intaneti"], "sup": "Saidia Kazi ya Prince • Mobile Money: +243 XXX XXX XXX"},
    "Kinyarwanda": {"sub": "Reba aho nimero ituruka, hagarika ubutekamutwe bwa Mobile Money, genzura links, kandi usome nta interineti.", "pop": "📍 Reba Aho Nimero Ituruka", "note": "Nimero ya telefoni yerekana igihugu n'umuyoboro, si umujyi nyirizina.", "tabs": ["Igikorwa cy'Ihutirwa", "Reba SMS", "Link & Ijambobanga", "Ibitabo ku buntu", "Nta interineti"], "sup": "Shyigikira Prince • Mobile Money: +243 XXX XXX XXX"}
}

OFFLINE_HTML = "<!DOCTYPE html><html><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Sage Browsing Offline</title><style>body{font-family:sans-serif;background:#0B0F19;color:#F8FAFC;max-width:600px;margin:auto;padding:20px}h1{color:#10B981}.card{background:#111827;border:1px solid #1F2937;padding:15px;border-radius:10px;margin-bottom:15px}input,textarea{width:100%;box-sizing:border-box;padding:10px;border-radius:6px;border:1px solid #374151;background:#0B0F19;color:#fff;margin:8px 0}button{width:100%;padding:10px;background:#10B981;color:#052E16;border:none;border-radius:6px;font-weight:bold}</style></head><body><h1>🧭 Sage Browsing</h1><p>Offline Edition • Built by Prince</p><div class='card'><h3>Check SMS or Number</h3><textarea id='s' rows='3' placeholder='Paste SMS or number (+243, +234, PIN...)'></textarea><button onclick='c1()'>Check</button><p id='r1'></p></div><div class='card'><h3>Make a Safe Password</h3><button onclick='c2()'>Make Password</button><p id='r2'></p></div><script>function c1(){let m=document.getElementById('s').value.toLowerCase(),w=[];if(/pin|code secret|namba ya siri|umubare w'ibanga/.test(m))w.push('Asks for your secret PIN.');if(/par erreur|kimakosa|wibeshye|by mistake|rudisha|renvoyer/.test(m))w.push('Fake sent-by-mistake message.');if(/\\+(?!243)[0-9]{7,}/.test(m))w.push('Number is from another country!');document.getElementById('r1').innerHTML=w.length?'⚠️ '+w.join(' '):'✓ Looks okay. Never share your PIN.';}function c2(){let c='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%&*',p='';for(let i=0;i<14;i++)p+=c[Math.floor(Math.random()*c.length)];document.getElementById('r2').innerHTML='<b>'+p+'</b>';}</script></body></html>"

@st.dialog("Find Where a Number Is From")
def number_lookup_popup(note_text):
    st.caption("Enter any SIM or online number with its country code (+243..., +250..., +234..., +1...).")
    raw_num = st.text_input("Phone Number", placeholder="+243 99 123 4567", label_visibility="collapsed").strip()
    if st.button("Search Number", key="pop_search"):
        if not raw_num:
            st.caption("Type or paste a phone number first.")
        else:
            try:
                num = phonenumbers.parse(raw_num, "CD")
                if not phonenumbers.is_valid_number(num):
                    st.write("❌ Wrong number format. Start with '+' and country code.")
                else:
                    fmt = phonenumbers.format_number(num, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
                    city_reg = geocoder.description_for_number(num, "en") or "Country-wide number"
                    op = carrier.name_for_number(num, "en") or "Online / Virtual Provider"
                    ntype = number_type(num)
                    tz_list = timezone.time_zones_for_number(num)
                    tz_name = tz_list[0] if tz_list else "UTC"
                    live_time = datetime.now(ZoneInfo(tz_name)).strftime("%H:%M (%Y-%m-%d)")
                    iso = phonenumbers.region_code_for_number(num)
                    line_label = "Online / Virtual Number (VoIP)" if ntype == PhoneNumberType.VOIP else "Standard SIM / Phone Line"

                    st.markdown(f"<div class='clean-card'><strong style='color:#10B981;font-size:1.1rem;'>{fmt}</strong><br><br><strong>Country / Area:</strong> {city_reg} ({iso})<br><strong>Network:</strong> {op}<br><strong>Line Type:</strong> {line_label}<br><strong>Local Time:</strong> {live_time}</div>", unsafe_allow_html=True)
                    st.caption(note_text)
                    if iso in COORDS:
                        st.map([{"lat": COORDS[iso][0], "lon": COORDS[iso][1]}], zoom=4)
            except Exception:
                st.write("❌ Could not read that number. Start with '+' and country code.")

c1, c2 = st.columns([2.3, 1])
with c1:
    st.markdown("## 🧭 Sage Browsing")
with c2:
    st.write("")
    lang = st.selectbox("Lang", ["English", "Français", "Kiswahili", "Kinyarwanda"], label_visibility="collapsed")

t = LANG[lang]
st.caption(t["sub"])

if st.button(t["pop"], key="open_popup"):
    number_lookup_popup(t["note"])

tab1, tab2, tab3, tab4, tab5 = st.tabs(t["tabs"])

with tab1:
    st.markdown("<div class='clean-card'><strong style='color:#10B981;'>1. Pause & Call on a Second Phone</strong><br><span style='color:#D1D5DB;font-size:0.92rem;'>If someone claims a child or relative is in trouble, do not send money first. Call the child, school, or neighbor on another line right now.</span></div>", unsafe_allow_html=True)
    st.markdown("<div class='clean-card'><strong style='color:#10B981;'>2. Deter the Caller</strong><br><span style='color:#D1D5DB;font-size:0.92rem;'>Say calmly: <em>\"I am recording this number and sending the transaction ID to the telecom fraud desk and police right now.\"</em></span></div>", unsafe_allow_html=True)
    st.markdown("<div class='clean-card'><strong style='color:#10B981;'>3. DRC Mobile Money Fraud Lines</strong><br><span style='color:#D1D5DB;font-size:0.92rem;'>Vodacom M-Pesa: <strong>1111 / 1122</strong> &nbsp;•&nbsp; Airtel Money: <strong>121 / 436</strong> &nbsp;•&nbsp; Orange Money: <strong>144 / 1777</strong></span></div>", unsafe_allow_html=True)

    st.markdown("##### Fraud Report Generator")
    scam_num = st.text_input("Suspect Phone Number", placeholder="+243...")
    scam_net = st.selectbox("Network", ["Airtel Money", "Vodacom M-Pesa", "Orange Money", "Africell", "Other"])
    tx_id = st.text_input("Transaction ID / Amount", placeholder="e.g., PP261231.1845 — 50 USD")
    if st.button("Create Fraud Report", key="rep_btn"):
        now_str = datetime.now(ZoneInfo("Africa/Lubumbashi")).strftime("%Y-%m-%d %H:%M CAT")
