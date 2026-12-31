import streamlit as st
import secrets, string, phonenumbers
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse
from phonenumbers import geocoder, carrier, timezone, number_type, PhoneNumberType

st.set_page_config(page_title="Sage Browsing", page_icon="🧭", layout="centered")

# LEARN: Custom CSS gives your app a clean dark slate look with emerald green accents
st.markdown("""
<style>
#MainMenu, footer, header {visibility: hidden;}
.block-container {max-width: 660px; padding-top: 1.8rem; padding-bottom: 2.5rem;}
.stButton > button, .stDownloadButton > button {
    width: 100%; background-color: #10B981; color: #052E16;
    border: none; border-radius: 8px; font-weight: 700;
}
.stButton > button:hover, .stDownloadButton > button:hover {background-color: #34D399; color: #022C22;}
.stTabs [aria-selected="true"] {color: #10B981 !important; border-bottom-color: #10B981 !important;}
.green-card {background-color: #0F172A; border: 1px solid #10B981; border-radius: 10px; padding: 14px; margin-bottom: 10px;}
</style>
""", unsafe_allow_html=True)

# LEARN: Dictionaries map country codes to coordinates and store translations
COORDS = {"CD":(-1.67,29.22),"RW":(-1.94,29.87),"UG":(1.37,32.29),"KE":(-0.02,37.90),"TZ":(-6.36,34.88),"BI":(-3.37,29.91),"NG":(9.08,8.67),"GH":(7.94,-1.02),"ZA":(-30.55,22.93),"US":(37.09,-95.71),"CA":(56.13,-106.34),"GB":(55.37,-3.43),"FR":(46.22,2.21),"BE":(50.50,4.46),"CN":(35.86,104.19),"IN":(20.59,78.96),"AE":(23.42,53.84)}

BOOKS = {
    "Le Petit Prince (FR)": "LE PETIT PRINCE — Antoine de Saint-Exupéry\n\n« On ne voit bien qu'avec le cœur. L'essentiel est invisible pour les yeux. »\n\nL'amitié, la responsabilité et la sagesse comptent plus que l'argent et le pouvoir.",
    "The Art of War (EN)": "THE ART OF WAR — Sun Tzu\n\n1. Plan well: Know where you stand and never act blindly.\n2. Be ready: Good preparation wins before trouble starts.\n3. Know yourself: Wisdom keeps you safe.",
    "Wealth & Business Rules (EN/FR)": "SIMPLE WEALTH RULES — Sage Browsing (By Prince)\n\n1. Never pay a 'registration fee' to get a job or investment.\n2. Separate your business capital from your daily spending.\n3. Always write down every sale and expense.",
    "Guide Mobile Money (FR/SW/RW)": "CONSEILS SIMPLES — Sage Browsing (Par Prince)\n\n1. Ne donne jamais ton code PIN (M-Pesa, Airtel, Orange).\n2. Vérifie ton vrai solde avant de renvoyer de l'argent."
}

LANG = {
    "English": {"sub": "Stop scams, verify deals & jobs, protect your family, and learn offline.", "pop": "📍 Check Where a Number Is From", "note": "Mobile numbers show country & network, not exact town/street.", "tabs": ["Scam & Job Check", "Safe Deal & Family", "Rapid Action", "Free Books", "Offline App"], "sup": "Support Prince's Free Tool • Mobile Money: +243 XXX XXX XXX"},
    "Français": {"sub": "Bloque les arnaques, vérifie les offres d'emploi, protège ta famille et apprends sans internet.", "pop": "📍 Voir d'où vient un numéro", "note": "Un numéro montre le pays et le réseau, pas la ville exacte.", "tabs": ["SMS & Offres", "Accord & Famille", "Action Rapide", "Livres Gratuits", "Sans Internet"], "sup": "Soutenir Prince • Mobile Money : +243 XXX XXX XXX"},
    "Kiswahili": {"sub": "Zuia utapeli, kagua kazi na biashara, linda familia yako, na jifunze bila intaneti.", "pop": "📍 Ona Namba Inatoka Wapi", "note": "Namba inaonyesha nchi na mtandao, si mji kamili.", "tabs": ["SMS & Kazi", "Mkataba & Familia", "Hatua ya Haraka", "Vitabu Bure", "Bila Intaneti"], "sup": "Saidia Prince • Mobile Money: +243 XXX XXX XXX"},
    "Kinyarwanda": {"sub": "Hagarika ubutekamutwe, genzura akazi n'ubucuruzi, rinda umuryango, kandi wige nta interineti.", "pop": "📍 Reba Aho Nimero Ituruka", "note": "Nimero yerekana igihugu n'umuyoboro, si umujyi nyirizina.", "tabs": ["SMS & Akazi", "Amasezerano", "Igikorwa", "Ibitabo", "Nta Interineti"], "sup": "Shyigikira Prince • Mobile Money: +243 XXX XXX XXX"}
}

# LEARN: Self-contained Offline HTML + JavaScript app (includes Scam Check + Shop Profit Calculator)
OFFLINE_HTML = "<!DOCTYPE html><html><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Sage Browsing Offline</title><style>body{font-family:sans-serif;background:#0B0F19;color:#F8FAFC;max-width:600px;margin:auto;padding:20px}h1{color:#10B981}.card{background:#0F172A;border:1px solid #10B981;padding:15px;border-radius:10px;margin-bottom:15px}input,textarea{width:100%;box-sizing:border-box;padding:10px;border-radius:6px;border:1px solid #374151;background:#0B0F19;color:#fff;margin:6px 0}button{width:100%;padding:10px;background:#10B981;color:#052E16;border:none;border-radius:6px;font-weight:bold}</style></head><body><h1>🧭 Sage Browsing</h1><p>Offline Safety & Business App • Built by Prince</p><div class='card'><h3>1. Check SMS, Job, or Investment</h3><textarea id='s' rows='3' placeholder='Paste SMS, job offer, or investment message...'></textarea><button onclick='c1()'>Check Now</button><p id='r1'></p></div><div class='card'><h3>2. Shop Daily Profit Calculator</h3><input id='rev' type='number' placeholder='Total Sales Today ($ or FC)'><input id='exp' type='number' placeholder='Total Costs Today ($ or FC)'><button onclick='c2()'>Calculate Profit</button><p id='r2'></p></div><script>function c1(){let m=document.getElementById('s').value.toLowerCase(),w=[];if(/pin|code secret|namba ya siri|umubare w'ibanga/.test(m))w.push('Asks for secret PIN.');if(/par erreur|kimakosa|wibeshye|by mistake|rudisha/.test(m))w.push('Fake wrong-transfer trap.');if(/frais d.inscription|registration fee|visa fee|double your money|doubler|100% profit/.test(m))w.push('Fake job/investment fee trap!');if(/\\+(?!243)[0-9]{7,}/.test(m))w.push('Foreign country code!');document.getElementById('r1').innerHTML=w.length?'⚠️ '+w.join(' '):'✓ Looks okay. Never pay upfront fees.';}function c2(){let r=parseFloat(document.getElementById('rev').value)||0,e=parseFloat(document.getElementById('exp').value)||0,p=r-e;document.getElementById('r2').innerHTML=p>=0?'✅ Net Profit: <b>'+p+'</b>':'⚠️ Loss: <b>'+p+'</b>';}</script></body></html>"

@st.dialog("Find Where a Number Is From")
def lookup_popup(note):
    raw = st.text_input("Phone Number", placeholder="+243 99 123 4567").strip()
    if st.button("Search", key="p1") and raw:
        try:
            n = phonenumbers.parse(raw, "CD")
            if not phonenumbers.is_valid_number(n): st.write("❌ Invalid number. Include '+' and country code.")
            else:
                fmt = phonenumbers.format_number(n, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
                reg = geocoder.description_for_number(n, "en") or "Country-wide"
                op = carrier.name_for_number(n, "en") or "Online / Virtual"
                line = "Online / Virtual (VoIP)" if number_type(n) == PhoneNumberType.VOIP else "Standard SIM"
                tz = (timezone.time_zones_for_number(n) or ["UTC"])[0]
                t_now = datetime.now(ZoneInfo(tz)).strftime("%H:%M (%Y-%m-%d)")
                iso = phonenumbers.region_code_for_number(n)
                st.markdown(f"<div class='green-card'><strong style='color:#10B981'>{fmt}</strong><br>Country/Area: {reg} ({iso})<br>Network: {op}<br>Line: {line}<br>Local Time: {t_now}</div>", unsafe_allow_html=True)
                st.caption(note)
                if iso in COORDS: st.map([{"lat": COORDS[iso][0], "lon": COORDS[iso][1]}], zoom=4)
        except Exception: st.write("❌ Could not read number. Include '+' and country code.")

c1, c2 = st.columns([2.3, 1])
with c1: st.markdown("## 🧭 <span style='color:#10B981'>Sage Browsing</span>", unsafe_allow_html=True)
with c2: lang = st.selectbox("Lang", ["English", "Français", "Kiswahili", "Kinyarwanda"], label_visibility="collapsed")
t = LANG[lang]
st.caption(t["sub"])
if st.button(t["pop"], key="op"): lookup_popup(t["note"])

t1, t2, t3, t4, t5 = st.tabs(t["tabs"])

# TAB 1: SCAM, FAKE JOB & INVESTMENT SHIELD + LINK CHECK
with t1:
    st.markdown("##### 📱 Check SMS, Job Offer, or Investment")
    sms = st.text_area("SMS", placeholder="Paste suspicious SMS, job offer, investment promise, or link...", height=100, label_visibility="collapsed").strip()
    if st.button("Analyze Message / Offer", key="b1") and sms:
        m = sms.lower()
        # LEARN: A list of tuples (keywords, warning_message) checks all scam types cleanly
        checks = [
            (["pin","code secret","namba ya siri","umubare w'ibanga"], "Asks for your secret PIN or password."),
            (["par erreur","renvoyer","kimakosa","rudisha","by mistake","wibeshye"], "Fake 'sent by mistake' Mobile Money trap."),
            (["frais d'inscription","registration fee","visa fee","pay to start","payer pour travailler"], "Fake Job / Visa Trap: Real employers never ask workers to pay fees first."),
            (["double your money","doubler votre argent","100% profit","guaranteed return","investir et gagner"], "Ponzi / Investment Trap: Promises of fast guaranteed profit are scams."),
            (["bloqué","itafungwa","izafungwa","urgent","félicitations","hongera","gagnant"], "Uses fake fear or lottery prizes.")
        ]
        flags = [msg for ks, msg in checks if any(k in m for k in ks)]
        for match in phonenumbers.PhoneNumberMatcher(sms, "CD"):
            flags.append(f"Contains personal number **{phonenumbers.format_number(match.number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}** ({geocoder.description_for_number(match.number, 'en') or 'Unknown'}).")
        if "http://" in m or "bit.ly" in m or "tinyurl" in m:
            flags.append("Contains an unencrypted or hidden shortened link.")
        if flags:
            st.write("⚠️ **High Risk — Likely a Scam:**")
            for f in flags: st.write(f"- {f}")
        else: st.write("✓ **No obvious scam signs found.** Never share your PIN or pay upfront fees.")
