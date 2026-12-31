import streamlit as st
import secrets
import string
import re
from urllib.parse import urlparse

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Sage Browsing — Web & Credential Security",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ==========================================
# MINIMALIST PRO CYBERSECURITY CSS
# ==========================================
st.markdown("""
    <style>
    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 2.5rem;
        max-width: 720px;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .hero-badge {
        display: inline-block;
        background: rgba(16, 185, 129, 0.12);
        color: #10B981;
        border: 1px solid rgba(16, 185, 129, 0.3);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        margin-bottom: 10px;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #F9FAFB;
        margin: 0;
        line-height: 1.2;
    }
    .hero-subtitle {
        font-size: 1rem;
        color: #9CA3AF;
        margin-top: 8px;
        margin-bottom: 20px;
        line-height: 1.5;
    }

    .pro-card {
        background-color: #111827;
        border: 1px solid #1F2937;
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 12px;
    }
    .verdict-box {
        border-radius: 10px;
        padding: 16px 18px;
        margin-top: 14px;
        margin-bottom: 12px;
        border-left: 4px solid;
    }
    .verdict-safe {
        background: rgba(16, 185, 129, 0.08);
        border-color: #10B981;
    }
    .verdict-warn {
        background: rgba(245, 158, 11, 0.08);
        border-color: #F59E0B;
    }
    .verdict-danger {
        background: rgba(239, 68, 68, 0.09);
        border-color: #EF4444;
    }

    .stButton > button {
        width: 100%;
        background-color: #10B981;
        color: #064E3B;
        font-weight: 700;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1rem;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background-color: #34D399;
        color: #022C22;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid #1F2937;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 16px;
        font-weight: 600;
        color: #9CA3AF;
    }
    .stTabs [aria-selected="true"] {
        color: #10B981 !important;
    }

    .pro-footer {
        text-align: center;
        color: #6B7280;
        font-size: 0.85rem;
        margin-top: 36px;
        padding-top: 18px;
        border-top: 1px solid #1F2937;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# HEADER SECTION
# ==========================================
st.markdown("""
    <div style="text-align: center;">
        <div class="hero-badge">● CLIENT-SIDE SECURITY SUITE</div>
        <h1 class="hero-title">🛡️ Sage Browsing</h1>
        <p class="hero-subtitle">
            Verify suspicious links, audit credential resilience, and generate cryptographic passwords.<br>
            <span style="font-size: 0.85rem; color: #6B7280;">Zero data stored • Built by <strong style="color: #D1D5DB;">Prince</strong></span>
        </p>
    </div>
""", unsafe_allow_html=True)

# ==========================================
# NAVIGATION TABS
# ==========================================
tab_link, tab_pass, tab_gen, tab_guide = st.tabs([
    "Link Inspector",
    "Password Audit",
    "Key Generator",
    "Security Guide"
])

# ==========================================
# TAB 1: LINK INSPECTOR
# ==========================================
with tab_link:
    st.markdown("#### Inspect a URL Before You Click")
    st.caption("Paste any link to analyze its domain structure, encryption protocol, and phishing indicators.")
    
    raw_url = st.text_input("Target URL", placeholder="https://example.com", label_visibility="collapsed").strip()
    
    if st.button("Run Security Scan", key="scan_btn"):
        if not raw_url:
            st.warning("Enter a URL above to begin inspection.")
        else:
            check_url = raw_url if "://" in raw_url else "http://" + raw_url
            parsed = urlparse(check_url.lower())
            domain = parsed.netloc
            
            risk = 0
            findings = []

            if parsed.scheme != "https":
                risk += 40
                findings.append(("HIGH", "Unencrypted Connection (HTTP)", "Traffic is not protected by TLS/SSL encryption and can be intercepted."))
            else:
                findings.append(("OK", "HTTPS Encryption Active", "Connection uses standard transport encryption."))

            if "@" in domain:
                risk += 55
                findings.append(("HIGH", "Credential/Redirect Trick (@)", "Browsers ignore text before '@' and redirect to a hidden host."))

            host_only = domain.split(":")[0]
            if re.match(r"^\d{1,3}(\.\d{1,3}){3}$", host_only):
                risk += 50
                findings.append(("HIGH", "Raw IP Address Host", "Trusted services use registered domain names rather than bare IP addresses."))

            if "xn--" in host_only:
                risk += 50
                findings.append(("HIGH", "Internationalized Spoof Domain (Punycode)", "Uses disguised Unicode characters to imitate a legitimate brand."))

            shorteners = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "ow.ly", "cutt.ly", "rb.gy"}
            if host_only in shorteners:
                risk += 30
                findings.append(("WARN", "Obfuscated Short Link", "Masks the true destination server. Expand before trusting."))

            if host_only.count(".") >= 3:
                risk += 25
                findings.append(("WARN", "Excessive Subdomains", "Attackers chain multiple subdomains to make fake domains look official."))
            if "-" in host_only:
                risk += 15
                findings.append(("WARN", "Hyphenated Domain Name", "Verify spelling carefully—phishing domains frequently add hyphens to brand names."))

            spoof_patterns = ["g00gle", "paypa1", "faceb00k", "amaz0n", "micr0soft", "netfl1x", "verify-account", "secure-login", "wallet-connect"]
            if any(p in host_only for p in spoof_patterns):
                risk += 55
                findings.append(("HIGH", "Known Phishing / Typosquat Pattern", "Domain closely imitates a high-value brand or login lure."))

            safety_score = max(0, 100 - risk)

            if risk >= 40:
                st.markdown(f"""
                    <div class="verdict-box verdict-danger">
                        <strong style="color: #F87171; font-size: 1.05rem;">⛔ High Risk Detected — Trust Score: {safety_score}/100</strong><br>
                        <span style="color: #D1D5DB; font-size: 0.9rem;">Do not enter credentials, payment details, or personal data on <code>{host_only or raw_url}</code>.</span>
                    </div>
                """, unsafe_allow_html=True)
            elif risk > 0:
                st.markdown(f"""
                    <div class="verdict-box verdict-warn">
                        <strong style="color: #FBBF24; font-size: 1.05rem;">⚠️ Proceed With Caution — Trust Score: {safety_score}/100</strong><br>
                        <span style="color: #D1D5DB; font-size: 0.9rem;">Unusual link characteristics found on <code>{host_only}</code>. Verify the source independently.</span>
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div class="verdict-box verdict-safe">
                        <strong style="color: #34D399; font-size: 1.05rem;">✅ No Common Traps Detected — Trust Score: {safety_score}/100</strong><br>
                        <span style="color: #D1D5DB; font-size: 0.9rem;"><code>{host_only}</code> passed structural checks. Always confirm exact domain spelling.</span>
                    </div>
                """, unsafe_allow_html=True)

            with st.expander("View Technical Breakdown", expanded=True):
                for level, title, desc in findings:
                    icon = "🔴" if level == "HIGH" else ("🟡" if level == "WARN" else "🟢")
                    st.markdown(f"{icon} **{title}** — {desc}")

# ==========================================
# TAB 2: PASSWORD AUDIT
# ==========================================
with tab_pass:
    st.markdown("#### Audit Password Resilience")
    st.caption("Evaluate length, character diversity, and resistance against automated brute-force attacks. Use sample passwords only.")
    
    pwd = st.text_input("Test Password", type="password", placeholder="Enter a sample password to test...", label_visibility="collapsed")
    
    if st.button("Evaluate Strength", key="pwd_btn"):
        if not pwd:
            st.warning("Enter a sample password above to evaluate.")
        else:
            score = 0
            checks = []

            banned = {"123456", "password", "12345678", "qwerty", "abc123", "111111", "admin", "letmein", "welcome", "iloveyou", "monkey"}

            if pwd.lower() in banned:
                score = 5
                checks.append(("🔴", "Compromised Password", "Appears in top leaked credential databases—cracked in under 1 millisecond."))
            else:
                if len(pwd) >= 14:
                    score += 35
                    checks.append(("🟢", f"Strong Length ({len(pwd)} chars)", "Exceeds modern 14-character security recommendations."))
