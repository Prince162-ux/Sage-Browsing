import streamlit as st, secrets, string, phonenumbers
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urlparse
from phonenumbers import geocoder, carrier, timezone, number_type, PhoneNumberType

st.set_page_config(page_title="Sage Browsing", page_icon="🧭", layout="centered")
st.markdown("<style>#MainMenu,footer,header{visibility:hidden}.block-container{max-width:650px;padding-top:1.8rem}.stButton>button,.stDownloadButton>button{width:100%;background:#10B981;color:#052E16;border:none;border-radius:8px;font-weight:700}.stTabs [aria-selected='true']{color:#10B981!important;border-bottom-color:#10B981!important}.green-card{background:#0F172A;border:1px solid #10B981;border-radius:10px;padding:14px;margin-bottom:10px}</style>", unsafe_allow_html=True)

COORDS = {"CD":(-1.67,29.22),"RW":(-1.94,29.87),"UG":(1.37,32.29),"KE":(-0.02,37.90),"TZ":(-6.36,34.88),"BI":(-3.37,29.91),"NG":(9.08,8.67),"GH":(7.94,-1.02),"ZA":(-30.55,22.93),"US":(37.09,-95.71),"CA":(56.13,-106.34),"GB":(55.37,-3.43),"FR":(46.22,2.21),"BE":(50.50,4.46),"CN":(35.86,104.19),"IN":(20.59,78.96),"AE":(23.42,53.84)}
BOOKS = {"Le Petit Prince (FR)":"LE PETIT PRINCE\n\n« On ne voit bien qu'avec le cœur. L'essentiel est invisible pour les yeux. »\n\nL'amitié, la responsabilité et la sagesse comptent plus que l'argent.","The Art of War (EN)":"THE ART OF WAR — Sun Tzu\n\n1. Plan well: Know where you stand.\n2. Be ready: Preparation wins before trouble starts.\n3. Know yourself: Wisdom keeps you safe.","Guide Mobile Money":"CONSEILS SIMPLES (Par Prince)\n\n1. Ne donne jamais ton code PIN (M-Pesa, Airtel, Orange).\n2. Vérifie ton vrai solde avant de renvoyer de l'argent."}
LANG = {
    "English": {"sub":"Verify numbers, stop scams, check links & read books offline.","pop":"📍 Check Where a Number Is From","note":"Mobile numbers show country & network, not exact town/street.","tabs":["Rapid Action","Check SMS","Link & Password","Free Books","Offline App"],"sup":"Support Prince • Mobile Money: +243 XXX XXX XXX"},
    "Français": {"sub":"Vérifie l'origine d'un numéro, bloque les arnaques et lis sans internet.","pop":"📍 Voir d'où vient un numéro","note":"Un numéro montre le pays et le réseau, pas la ville exacte.","tabs":["Action Rapide","Vérifier SMS","Lien & Mot de passe","Livres gratuits","Sans internet"],"sup":"Soutenir Prince • Mobile Money : +243 XXX XXX XXX"},
    "Kiswahili": {"sub":"Ona namba inatoka wapi, zuia utapeli na soma vitabu bila intaneti.","pop":"📍 Ona Namba Inatoka Wapi","note":"Namba inaonyesha nchi na mtandao, si mji kamili.","tabs":["Hatua ya Haraka","Kagua SMS","Link & Neno la siri","Vitabu bure","Bila intaneti"],"sup":"Saidia Prince • Mobile Money: +243 XXX XXX XXX"},
    "Kinyarwanda": {"sub":"Reba aho nimero ituruka, hagarika ubutekamutwe kandi usome nta interineti.","pop":"📍 Reba Aho Nimero Ituruka","note":"Nimero yerekana igihugu n'umuyoboro, si umujyi nyirizina.","tabs":["Igikorwa cy'Ihutirwa","Reba SMS","Link & Ijambobanga","Ibitabo ku buntu","Nta interineti"],"sup":"Shyigikira Prince • Mobile Money: +243 XXX XXX XXX"}
}
OFFLINE_HTML = "<!DOCTYPE html><html><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Sage Browsing</title><style>body{font-family:sans-serif;background:#0B0F19;color:#F8FAFC;max-width:600px;margin:auto;padding:20px}h1{color:#10B981}.card{background:#0F172A;border:1px solid #10B981;padding:15px;border-radius:10px;margin-bottom:15px}input,textarea{width:100%;box-sizing:border-box;padding:10px;border-radius:6px;border:1px solid #374151;background:#0B0F19;color:#fff;margin:8px 0}button{width:100%;padding:10px;background:#10B981;color:#052E16;border:none;border-radius:6px;font-weight:bold}</style></head><body><h1>🧭 Sage Browsing</h1><p>Offline Edition • Built by Prince</p><div class='card'><h3>Check SMS</h3><textarea id='s' rows='3' placeholder='Paste SMS or number...'></textarea><button onclick='c1()'>Check</button><p id='r1'></p></div><div class='card'><h3>Safe Password</h3><button onclick='c2()'>Make Password</button><p id='r2'></p></div><script>function c1(){let m=document.getElementById('s').value.toLowerCase(),w=[];if(/pin|code secret|namba ya siri|umubare w'ibanga/.test(m))w.push('Asks for PIN.');if(/par erreur|kimakosa|wibeshye|by mistake|rudisha/.test(m))w.push('Fake wrong-transfer scam.');if(/\\+(?!243)[0-9]{7,}/.test(m))w.push('Foreign country code!');document.getElementById('r1').innerHTML=w.length?'⚠️ '+w.join(' '):'✓ Looks okay.';}function c2(){let c='ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789!@#$%&*',p='';for(let i=0;i<14;i++)p+=c[Math.floor(Math.random()*c.length)];document.getElementById('r2').innerHTML='<b>'+p+'</b>';}</script></body></html>"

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
with t1:
    st.markdown("<div class='green-card'><strong style='color:#10B981'>1. Pause & Call Second Phone:</strong> Call the child, school, or neighbor before sending money.</div><div class='green-card'><strong style='color:#10B981'>2. DRC Fraud Lines:</strong> Vodacom: <b>1111</b> • Airtel: <b>121</b> • Orange: <b>144</b></div>", unsafe_allow_html=True)
    sn = st.text_input("Suspect Number", placeholder="+243...")
    net = st.selectbox("Network", ["Airtel Money", "Vodacom M-Pesa", "Orange Money", "Africell", "Other"])
    tx = st.text_input("Transaction ID / Amount", placeholder="e.g., PP261231 — 50 USD")
    if st.button("Create Fraud Report", key="rep"):
        now_s = datetime.now(ZoneInfo("Africa/Lubumbashi")).strftime("%Y-%m-%d %H:%M CAT")
        st.code(f"FRAUD REPORT — SAGE BROWSING\nTime: {now_s}\nNumber: {sn or 'N/A'}\nNetwork: {net}\nDetails: {tx or 'Attempted scam'}", language="text")
with t2:
    sms = st.text_area("SMS", placeholder="Paste suspicious message...", height=100, label_visibility="collapsed").strip()
    if st.button("Check Message", key="b1") and sms:
        m = sms.lower()
        flags = [msg for ks, msg in [(["pin","code secret","namba ya siri","umubare w'ibanga"],"Asks for secret PIN."),(["par erreur","renvoyer","kimakosa","rudisha","by mistake","wibeshye"],"Fake wrong-transfer trap."),(["bloqué","itafungwa","izafungwa","urgent","félicitations","hongera","gagnant"],"Fake urgency or prize.")] if any(k in m for k in ks)]
        for match in phonenumbers.PhoneNumberMatcher(sms, "CD"):
            flags.append(f"Contains personal number **{phonenumbers.format_number(match.number, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}** ({geocoder.description_for_number(match.number, 'en') or 'Unknown'}).")
        if flags:
            st.write("⚠️ **High Risk — Likely a Scam:**")
            for f in flags: st.write(f"- {f}")
        else: st.write("✓ **No obvious scam signs found.** Never share your PIN.")
with t3:
    link = st.text_input("URL", placeholder="https://example.com", label_visibility="collapsed").strip()
    if st.button("Check Link", key="b2") and link:
        p = urlparse((link if "://" in link else "http://" + link).lower())
        site = p.netloc.split(":")[0]
        st.write(f"⚠️ Be careful with `{site}`." if (p.scheme != "https" or "@" in p.netloc or site in {"bit.ly","tinyurl.com","t.co"}) else f"✓ `{site}` uses HTTPS.")
    st.divider()
    ln = st.slider("Password Length", 10, 20, 14)
    if st.button("Make Safe Password", key="b3"): st.code("".join(secrets.choice(string.ascii_letters + string.digits + "!@#$%&*") for _ in range(ln)), language="text")
with t4:
    bt = st.selectbox("Book", list(BOOKS.keys()), label_visibility="collapsed")
    st.text_area("Reader", value=BOOKS[bt], height=200, label_visibility="collapsed")
    st.download_button("Save Book (.txt)", data=BOOKS[bt], file_name="SageBrowsing_Book.txt")
with t5:
    st.write("Save this file once, then open it anytime with **data and Wi-Fi turned OFF**.")
    st.download_button("Save Offline App (.html)", data=OFFLINE_HTML, file_name="SageBrowsing_Offline.html", mime="text/html")

st.divider()
st.caption(f"{t['sup']}  •  Built by Prince")
