import streamlit as st
import secrets
import string
import re
from urllib.parse import urlparse

st.set_page_config(page_title="Sage Browsing", page_icon="🧭", layout="centered")

st.markdown("""
<style>
#MainMenu, footer, header {visibility: hidden;}
.block-container {max-width: 650px; padding-top: 1.8rem;}
.stButton > button {width: 100%; background-color: #16A34A; color: white; border: none; border-radius: 8px; font-weight: 600;}
.stButton > button:hover {background-color: #15803D; color: white;}
.stTabs [aria-selected="true"] {color: #22C55E !important; border-bottom-color: #22C55E !important;}
</style>
""", unsafe_allow_html=True)

LANG = {
    "English": {
        "sub": "Check suspicious SMS & Mobile Money messages, inspect links, or create strong passwords.",
        "tabs": ["📱 SMS / Mobile Money", "🔗 Check Link", "🔐 Password Test", "✨ Create Password", "💡 Tips"],
        "sms_p": "Paste a suspicious SMS or WhatsApp message (M-Pesa, Airtel Money, Orange Money)...",
        "btn": "Check Now",
        "empty": "Please enter something above first.",
        "danger": "🚨 **High Risk — Likely a Scam!**",
        "safe": "✅ **No obvious scam signs found.** Never share your PIN or SMS code.",
        "tips": [
            "**1. Never share your PIN:** Real M-Pesa, Airtel Money, or Orange Money agents will never ask for your PIN.",
            "**2. Check your real USSD balance:** Never trust a 'wrong transfer' SMS without checking your real balance first.",
            "**3. Turn on 2FA:** Protects your WhatsApp and email even if someone guesses your password."
        ]
    },
    "Français": {
        "sub": "Vérifiez les SMS suspects et Mobile Money, analysez les liens ou créez des mots de passe sûrs.",
        "tabs": ["📱 SMS / Mobile Money", "🔗 Vérifier Lien", "🔐 Tester Mot de Passe", "✨ Créer Mot de Passe", "💡 Conseils"],
        "sms_p": "Collez un SMS ou message WhatsApp suspect (M-Pesa, Airtel Money, Orange Money)...",
        "btn": "Analyser",
        "empty": "Veuillez d'abord remplir la case ci-dessus.",
        "danger": "🚨 **Danger Élevé — Forte probabilité d'arnaque !**",
        "safe": "✅ **Aucun piège évident détecté.** Ne partagez jamais votre code PIN.",
        "tips": [
            "**1. Ne partagez jamais votre PIN :** Les vrais agents M-Pesa, Airtel ou Orange Money ne demandent jamais votre code secret.",
            "**2. Vérifiez votre vrai solde USSD :** Ne renvoyez jamais d'argent suite à un SMS de 'transfert par erreur' sans vérifier.",
            "**3. Activez la 2FA :** Protège votre WhatsApp et vos comptes."
        ]
    },
    "Kiswahili": {
        "sub": "Kagua ujumbe wa Mobile Money na SMS za utapeli, chunguza viungo (links), au unda nywila imara.",
        "tabs": ["📱 SMS / Mobile Money", "🔗 Kagua Link", "🔐 Pima Nywila", "✨ Unda Nywila", "💡 Ushauri"],
        "sms_p": "Bandika ujumbe wa SMS au WhatsApp unaotilia shaka (M-Pesa, Airtel Money, Orange Money)...",
        "btn": "Kagua Sasa",
        "empty": "Tafadhali jaza kisanduku hapo juu kwanza.",
        "danger": "🚨 **Hatari Kubwa — Huu ni Ujumbe wa Utapeli!**",
        "safe": "✅ **Hakuna dalili za wazi za utapeli.** Usimpe mtu yeyote namba yako ya siri (PIN).",
        "tips": [
            "**1. Usitoe PIN yako:** Wahudumu halisi wa M-Pesa, Airtel, au Orange Money hawatawahi kukuomba PIN yako.",
            "**2. Angalia salio halisi (USSD):** Usirudishe pesa kwa SMS ya 'kimakosa' kabla ya kuangalia salio lako halisi.",
            "**3. Washa 2FA:** Hulinda WhatsApp na akaunti zako."
        ]
    }
}

c1, c2 = st.columns([2.2, 1])
with c1:
    st.title("🧭 Sage Browsing")
with c2:
    st.write("")
    lang = st.selectbox("Lang", ["English", "Français", "Kiswahili"], label_visibility="collapsed")

t = LANG[lang]
st.write(t["sub"])

tab1, tab2, tab3, tab4, tab5 = st.tabs(t["tabs"])

with tab1:
    sms = st.text_area("SMS", placeholder=t["sms_p"], height=110, label_visibility="collapsed").strip()
    if st.button(t["btn"], key="b1"):
        if not sms:
            st.info(t["empty"])
        else:
            m = sms.lower()
            flags = []
            if any(w in m for w in ["pin", "mot de passe", "code secret", "otp", "namba ya siri", "neno la siri"]):
                flags.append("Asks for a **PIN, password, or secret code**.")
            if any(w in m for w in ["par erreur", "renvoyer", "kimakosa", "rudisha", "by mistake", "send back"]):
                flags.append("Claims money was **sent by mistake** — verify your real balance first.")
            if any(w in m for w in ["bloqué", "suspendu", "itafungwa", "blocked", "urgent", "félicitations", "hongera", "gagnant", "mshindi"]):
                flags.append("Uses **fake urgency, suspension threats, or lottery prizes**.")
            if re.search(r"(\+243|08\d|09\d|07\d)\d{7}", m):
                flags.append("Contains a **personal phone number** instead of an official network sender.")
            if "http://" in m or "bit.ly" in m or "tinyurl" in m:
                flags.append("Contains a **suspicious or shortened link**.")

            if flags:
                st.error(t["danger"])
                for f in flags:
                    st.write(f"- {f}")
            else:
                st.success(t["safe"])

with tab2:
    link = st.text_input("URL", placeholder="https://example.com", label_visibility="collapsed").strip()
    if st.button(t["btn"], key="b2"):
        if not link:
            st.info(t["empty"])
        else:
            url = link if "://" in link else "http://" + link
            parsed = urlparse(url.lower())
            site = parsed.netloc.split(":")[0]
            warns = []
            if parsed.scheme != "https":
                warns.append("**No HTTPS lock:** Connection is not encrypted.")
            if "@" in parsed.netloc:
                warns.append("**Hidden redirect (`@`):** Hides the real website.")
            if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", site):
                warns.append("**Raw IP address:** Uses numbers instead of a domain name.")
            if site in {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "cutt.ly", "is.gd", "rb.gy"}:
                warns.append("**Shortened link:** Hides where it really goes.")
            if site.count(".") >= 3:
                warns.append("**Extra subdomains:** Stack of extra words before the real domain.")
            if any(w in site for w in ["g00gle", "paypa1", "faceb00k", "amaz0n", "free-gift", "verify"]):
                warns.append("**Lookalike address:** Imitates a known brand.")
            elif "-" in site:
                warns.append("**Hyphen in domain:** Check spelling carefully.")

            if warns:
                st.error(f"⚠️ **`{site or link}`:**")
                for w in warns:
                    st.write(f"- {w}")
            else:
                st.success(f"✅ **`{site}`** — HTTPS OK!")

with tab3:
    pwd = st.text_input("PWD", type="password", placeholder="Sample password...", label_visibility="collapsed")
    if st.button(t["btn"], key="b3"):
        if not pwd:
            st.info(t["empty"])
        elif pwd.lower() in {"123456", "password", "12345678", "qwerty", "abc123", "111111", "admin"}:
            st.error("🚨 **0/100 — Cracked Instantly**")
        else:
            v = sum([any(c.isupper() for c in pwd), any(c.islower() for c in pwd), any(c.isdigit() for c in pwd), any(c in string.punctuation for c in pwd)])
            if len(pwd) < 8 or v <= 1:
                st.error("⚠️ **Weak — Cracked in Seconds / Minutes**")
            elif len(pwd) < 12 or v <= 2:
                st.warning("🟡 **Fair — Cracked in Days / Weeks**")
            else:
                st.success("💪 **Strong — Centuries to Crack**")

with tab4:
    mode = st.radio("Mode", ["Random (A9#kL2$p)", "Memorable (Kivu-Tiger-River-482)"], horizontal=True, label_visibility="collapsed")
    if mode.startswith("Random"):
        length = st.slider("Length", 10, 22, 14)
        if st.button(t["btn"], key="b4a"):
            chars = string.ascii_letters + string.digits + "!@#$%&*"
            st.code("".join(secrets.choice(chars) for _ in range(length)), language="text")
    else:
        if st.button(t["btn"], key="b4b"):
            words = ["Kivu", "Virunga", "River", "Tiger", "Falcon", "Cedar", "Silver", "Ocean", "Summit", "Bridge", "Forest", "Compass", "Anchor", "Horizon"]
            w = [secrets.choice(words) for _ in range(3)]
            st.code(f"{w[0]}-{w[1]}-{w[2]}-{secrets.randbelow(900) + 100}", language="text")

with tab5:
    for tip in t["tips"]:
        st.markdown(tip)

st.divider()
st.caption("🧭 Sage Browsing • Built by Prince")
