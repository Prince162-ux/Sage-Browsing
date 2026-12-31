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

# Clean Green & Dark Styling
st.markdown("""
    <style>
    #MainMenu, footer, header {visibility: hidden;}
    .block-container {
        max-width: 640px;
        padding-top: 2rem;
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
        transition: background-color 0.2s ease;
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

# Header
st.title("🧭 Sage Browsing")
st.write("Check a link before you open it, see how long a password would take to crack, or create a safe one in seconds.")

tab1, tab2, tab3, tab4 = st.tabs([
    "🔗 Check a Link",
    "🔐 Test a Password",
    "✨ Create a Password",
    "💡 Quick Habits"
])

# ==========================================
# TAB 1: LINK CHECKER
# ==========================================
with tab1:
    st.write("Paste any link from a message, email, or website to check for common traps.")
    link = st.text_input("Paste link here:", placeholder="https://example.com", label_visibility="collapsed").strip()

    if st.button("Check This Link", key="btn_link"):
        if not link:
            st.info("Paste a link in the box above first.")
        else:
            url = link if "://" in link else "http://" + link
            parsed = urlparse(url.lower())
            site = parsed.netloc.split(":")[0]
            warnings = []

            if parsed.scheme != "https":
                warnings.append("**No HTTPS lock:** Data you type on this page is not encrypted.")

            if "@" in parsed.netloc:
                warnings.append("**Hidden redirect (`@`):** Browsers ignore everything before `@` and send you somewhere else.")

            if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", site):
                warnings.append("**Raw IP address:** Real websites use a normal name instead of plain numbers.")

            if site in {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "cutt.ly", "is.gd", "rb.gy"}:
                warnings.append("**Shortened link:** Hides the real destination website until you click it.")

            if site.count(".") >= 3:
                warnings.append("**Extra subdomains:** Scammers often stack extra words before the real website name.")

            fakes = ["g00gle", "paypa1", "faceb00k", "amaz0n", "micr0soft", "netfl1x", "free-gift", "verify-account", "secure-login"]
            if any(word in site for word in fakes):
                warnings.append("**Lookalike address:** Uses altered spelling or urgent words common in scam links.")
            elif "-" in site:
                warnings.append("**Hyphen in website name:** Check the spelling carefully to make sure it is the official site.")

            if warnings:
                st.error(f"⚠️ **Be careful with `{site or link}`:**")
                for w in warnings:
                    st.write(f"- {w}")
            else:
                st.success(f"✅ **`{site}` looks clean!**")
                st.caption("It uses HTTPS and passed basic safety checks. Always double-check the spelling before logging in.")

# ==========================================
# TAB 2: PASSWORD TESTER + CRACK TIME ESTIMATE
# ==========================================
with tab2:
    st.write("See how fast a hacker's computer could guess a password.")
    pwd = st.text_input("Sample password:", type="password", placeholder="Type a sample password...", label_visibility="collapsed")
    st.caption("Privacy note: Never test your real bank, mobile money, or email password—use a similar example.")

    if st.button("Check Strength", key="btn_pwd"):
        if not pwd:
            st.info("Type a sample password above first.")
        else:
            common = {"123456", "password", "12345678", "qwerty", "abc123", "111111", "admin", "letmein", "welcome", "iloveyou"}
            tips = []

            if pwd.lower() in common:
                st.error("🚨 **Very Weak — Cracked Instantly**")
                st.write("This password is on every hacker's automatic guessing list.")
            else:
                has_upper = any(c.isupper() for c in pwd)
                has_lower = any(c.islower() for c in pwd)
                has_digit = any(c.isdigit() for c in pwd)
                has_symbol = any(c in string.punctuation for c in pwd)

                variety = sum([has_upper, has_lower, has_digit, has_symbol])

                if not has_upper:
                    tips.append("Add at least one capital letter (`A–Z`).")
                if not has_lower:
                    tips.append("Add lowercase letters (`a–z`).")
                if not has_digit:
                    tips.append("Add a few numbers (`0–9`).")
                if not has_symbol:
                    tips.append("Add a symbol like `!`, `@`, `#`, or `$`.")
                if len(pwd) < 12:
                    tips.append("Make it at least **12 characters** long.")

                if len(pwd) < 8 or variety <= 1:
                    st.error("⚠️ **Weak — Cracked in Seconds to Minutes**")
                elif len(pwd) < 12 or variety <= 2:
                    st.warning("🟡 **Fair — Cracked in a Few Days or Weeks**")
                else:
                    st.success("💪 **Strong — Would Take Centuries to Guess**")

                if tips:
                    st.write("**How to make it stronger:**")
                    for t in tips:
                        st.write(f"- {t}")

# ==========================================
# TAB 3: PASSWORD & PASSPHRASE GENERATOR
# ==========================================
with tab3:
    style = st.radio(
        "Choose what kind of password you want:",
        ["Random Characters (Maximum Strength)", "Memorable Words (Easy to Type)"],
        horizontal=True
    )

    if style == "Random Characters (Maximum Strength)":
        length = st.slider("Password length:", 10, 22, 14)
        if st.button("Create Safe Password", key="btn_gen_rand"):
            chars = string.ascii_letters + string.digits + "!@#$%&*"
            new_pwd = "".join(secrets.choice(chars) for _ in range(length))
            st.code(new_pwd, language="text")
            st.caption("Tap the copy icon on the right side of the box above.")
    else:
        st.write("Combines three random words with a number—very hard to crack, easy for you to remember.")
        if st.button("Create Memorable Passphrase", key="btn_gen_words"):
            words = [
                "River", "Tiger", "Falcon", "Cedar", "Silver", "Ocean", "Summit",
                "Bridge", "Lantern", "Canyon", "Harbor", "Forest", "Pebble", "Thunder",
                "Meadow", "Compass", "Anchor", "Glacier", "Breeze", "Horizon"
            ]
            chosen = [secrets.choice(words) for _ in range(3)]
            number = secrets.randbelow(900) + 100
            passphrase = f"{chosen[0]}-{chosen[1]}-{chosen[2]}-{number}"
            st.code(passphrase, language="text")
            st.caption("Tap the copy icon on the right side of the box above.")

# ==========================================
# TAB 4: SIMPLE HABITS THAT STOP HACKERS
# ==========================================
with tab4:
    st.markdown("""
    <div class="tip-box">
        <strong>1. Turn on 2-Step Verification (2FA)</strong><br>
        Even if someone steals your password, they still cannot enter your account without the code sent to your phone.
    </div>
    <div class="tip-box">
        <strong>2. Never reuse your main password</strong><br>
        Keep a unique password for your email, banking, and mobile money so one leaked app never puts your money at risk.
    </div>
    <div class="tip-box">
        <strong>3. Read links right before the first "/"</strong><br>
        In <code>https://verify-user.net</code>, the real site is <code>verify-user.net</code>—always check the name right before the first single slash.
    </div>
    """, unsafe_allow_html=True)

# Footer
st.divider()
st.caption("🧭 Sage Browsing • Built by Prince")
