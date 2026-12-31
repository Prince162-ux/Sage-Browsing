import streamlit as st
import secrets
import string
import re
from urllib.parse import urlparse

st.set_page_config(
    page_title="Sage Browsing — Wise & Safe Web Check",
    page_icon="🧭",
    layout="centered"
)

st.markdown("""
    <style>
    #MainMenu, footer, header {visibility: hidden;}
    .block-container {
        max-width: 660px;
        padding-top: 1.8rem;
        padding-bottom: 2.5rem;
    }
    .stButton > button {
        width: 100%;
        background-color: #16A34A;
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 1rem;
    }
    .stButton > button:hover {
        background-color: #15803D;
        color: #FFFFFF;
    }
    .stTabs [aria-selected="true"] {
        color: #22C55E !important;
        border-bottom-color: #22C55E !important;
    }
    .tip-box {
        background-color: rgba(22, 163, 74, 0.08);
        border-left: 3px solid #22C55E;
        padding: 12px 16px;
        border-radius: 6px;
        margin-top: 12px;
        font-size: 0.92rem;
    }
    </style>
""", unsafe_allow_html=True)

LANG = {
    "English": {
        "subtitle": "Check suspicious SMS & Mobile Money messages, inspect links, or create strong passwords.",
        "tabs": ["📱 SMS / Mobile Money", "🔗 Check a Link", "🔐 Test Password", "✨ Create Password", "💡 Safety Habits"],
        "sms_intro": "Paste a suspicious SMS or WhatsApp message (M-Pesa, Airtel Money, Orange Money, prizes, or bank alerts).",
        "sms_placeholder": "Paste the message here...",
        "sms_btn": "Check This Message",
        "sms_empty": "Paste a message in the box above first.",
        "sms_danger": "🚨 **High Risk — Likely a Scam Message!**",
        "sms_safe": "✅ **No common scam tricks found**, though never share your PIN or OTP code with anyone.",
        "link_intro": "Paste any link before opening it to spot hidden traps.",
        "link_btn": "Check This Link",
        "link_empty": "Paste a link in the box above first.",
        "pwd_intro": "See how fast a hacker could guess a password (use a sample, never your real password).",
        "pwd_btn": "Check Strength",
        "pwd_empty": "Type a sample password above first.",
        "gen_btn": "Create Safe Password",
        "copy_hint": "Tap the copy icon on the right side of the box above.",
        "tips": [
            ("1. Never share your Mobile Money PIN or SMS code", "Real agents from M-Pesa, Airtel Money, or Orange Money will NEVER call or text asking for your PIN or verification code."),
            ("2. Verify 'wrong transfer' texts in your real balance", "Scammers send fake SMS messages pretending they sent you money by mistake. Always dial your official USSD menu to check your real balance before sending anything back."),
            ("3. Turn on 2-Step Verification (2FA)", "Protects your WhatsApp, email, and social accounts even if someone guesses your password.")
        ]
    },
    "Français": {
        "subtitle": "Vérifiez les SMS suspects et Mobile Money, analysez les liens ou créez des mots de passe sûrs.",
        "tabs": ["📱 SMS / Mobile Money", "🔗 Vérifier un Lien", "🔐 Tester Mot de Passe", "✨ Créer Mot de Passe", "💡 Conseils"],
        "sms_intro": "Collez un SMS ou message WhatsApp suspect (M-Pesa, Airtel Money, Orange Money, gain ou banque).",
        "sms_placeholder": "Collez le message ici...",
        "sms_btn": "Analyser ce Message",
        "sms_empty": "Collez d'abord un message dans la case ci-dessus.",
        "sms_danger": "🚨 **Danger Élevé — Forte probabilité d'arnaque !**",
        "sms_safe": "✅ **Aucun piège évident détecté**, mais ne partagez jamais votre code PIN ou code SMS.",
        "link_intro": "Collez un lien avant de l'ouvrir pour repérer les pièges.",
        "link_btn": "Vérifier ce Lien",
        "link_empty": "Collez d'abord un lien ci-dessus.",
        "pwd_intro": "Voyez en combien de temps un pirate pourrait deviner un mot de passe (utilisez un exemple).",
        "pwd_btn": "Vérifier la Force",
        "pwd_empty": "Tapez d'abord un exemple de mot de passe.",
        "gen_btn": "Générer un Mot de Passe",
        "copy_hint": "Appuyez sur l'icône copier à droite de la case ci-dessus.",
        "tips": [
            ("1. Ne partagez jamais votre code PIN Mobile Money", "Les vrais agents M-Pesa, Airtel Money ou Orange Money ne vous demanderont JAMAIS votre code secret par appel ou SMS."),
            ("2. Vérifiez toujours votre vrai solde", "Les arnaqueurs envoient de faux SMS de 'transfert par erreur'. Consultez toujours votre solde réel via le menu USSD officiel avant de renvoyer de l'argent."),
            ("3. Activez la vérification en deux étapes (2FA)", "Protège votre WhatsApp et vos comptes même si quelqu'un trouve votre mot de passe.")
        ]
    },
    "Kiswahili": {
        "subtitle": "Kagua ujumbe wa Mobile Money na SMS za utapeli, chunguza viungo (links), au tengeneza nywila imara.",
        "tabs": ["📱 SMS / Mobile Money", "🔗 Kagua Link", "🔐 Pima Nywila", "✨ Unda Nywila", "💡 Ushauri"],
        "sms_intro": "Bandika ujumbe wa SMS au WhatsApp unaotilia shaka (M-Pesa, Airtel Money, Orange Money, au zawadi).",
        "sms_placeholder": "Bandika ujumbe hapa...",
        "sms_btn": "Kagua Ujumbe Huu",
        "sms_empty": "Tafadhali bandika ujumbe kwenye kisanduku hapo juu kwanza.",
        "sms_danger": "🚨 **Hatari Kubwa — Huu ni Ujumbe wa Utapeli!**",
        "sms_safe": "✅ **Hakuna dalili za wazi za utapeli**, lakini usimpe mtu yeyote namba yako ya siri (PIN).",
        "link_intro": "Bandika link kabla ya kuifungua ili kugundua mitego ya wadukuzi.",
        "link_btn": "Kagua Link Hii",
        "link_empty": "Bandika link hapo juu kwanza.",
        "pwd_intro": "Ona ni kwa haraka gani mdukuzi anaweza kukisia nywila (tumia mfano, si nywila yako halisi).",
        "pwd_btn": "Pima Nguvu ya Nywila",
        "pwd_empty": "Andika mfano wa nywila hapo juu kwanza.",
        "gen_btn": "Tengeneza Nywila Imara",
        "copy_hint": "Bonyeza alama ya kunakili (copy) upande wa kulia hapo juu.",
        "tips": [
            ("1. Usitoe namba yako ya siri (PIN) ya Mobile Money", "Wahudumu halisi wa M-Pesa, Airtel Money, au Orange Money HAWATAWAHI kukuomba PIN yako kwa simu au SMS."),
            ("2. Hakikisha salio lako halisi kabla ya kurudisha pesa", "Matapeli hutuma SMS bandia za 'umetumiwa pesa kimakosa'. Piga menu rasmi ya USSD kuangalia salio lako halisi kwanza."),
            ("3. Washa ulinzi wa hatua mbili (2FA)", "Hulinda WhatsApp na akaunti zako hata kama mtu akijua nywila yako.")
        ]
    }
}

col_title, col_lang = st.columns([2.2, 1])
with col_title:
    st.title("🧭 Sage Browsing")
with col_lang:
    st.write("")
    selected_lang = st.selectbox("Language", ["English", "Français", "Kiswahili"], label_visibility="collapsed")

t = LANG[selected_lang]
st.write(t["subtitle"])

tab1, tab2, tab3, tab4, tab5 = st.tabs(t["tabs"])

with tab1:
    st.write(t["sms_intro"])
    sms_text = st.text_area("Message", placeholder=t["sms_placeholder"], height=120, label_visibility="collapsed").strip()

    if st.button(t["sms_btn"], key="btn_sms"):
        if not sms_text:
            st.info(t["sms_empty"])
        else:
            msg = sms_text.lower()
            red_flags = []

            pin_words = ["pin", "mot de passe", "code secret", "otp", "namba ya siri", "neno la siri", "code de vérification"]
            if any(w in msg for w in pin_words):
                red_flags.append("Asks for a **PIN, password, or secret verification code**.")

            reversal_words = ["par erreur", "renvoyer", "rembourser", "kimakosa", "rudisha", "by mistake", "send back", "wrong number"]
            if any(w in msg for w in reversal_words):
                red_flags.append("Claims money was **sent by mistake** — check your real USSD balance before sending anything.")

            urgent_words = ["bloqué", "suspendu", "itafungwa", "blocked", "suspended", "24h", "urgent", "félicitations", "hongera", "congratulations", "gagnant", "mshindi"]
            if any(w in msg for w in urgent_words):
                red_flags.append("Uses **fake urgency, account suspension threats, or lottery prizes**.")

            if re.search(r"(\+243|08\d|09\d|07\d)\d{7}", msg):
                red_flags.append("Contains a **regular personal phone number** instead of an official network sender.")

            if "http://" in msg or "bit.ly" in msg or "tinyurl" in msg:
                red_flags.append("Contains an **unencrypted or shortened link** inside the message.")

            if red_flags:
                st.error(t["sms_danger"])
                for flag in red_flags:
                    st.write(f"- {flag}")
            else:
                st.success(t["sms_safe"])

with tab2:
    st.write(t["link_intro"])
    link = st.text_input("Paste link here:", placeholder="https://example.com", label_visibility="collapsed").strip()

    if st.button(t["link_btn"], key="btn_link"):
        if not link:
            st.info(t["link_empty"])
        else:
            url = link if "://" in link else "http://" + link
            parsed = urlparse(url.lower())
            site = parsed.netloc.split(":")[0]
            warnings = []

            if parsed.scheme != "https":
                warnings.append("**No HTTPS lock:** Connection is not encrypted.")
            if "@" in parsed.netloc:
                warnings.append("**Hidden redirect (`@`):** Hides the real destination website.")
            if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", site):
                warnings.append("**Raw IP address:** Uses numbers instead of a real domain name.")
            if site in {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "cutt.ly", "is.gd", "rb.gy"}:
                warnings.append("**Shortened link:** Hides the final destination until clicked.")
            if site.count(".") >= 3:
