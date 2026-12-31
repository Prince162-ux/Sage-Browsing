import streamlit as st

st.title("🛡️ Sage Browsing")
st.write("Check if a password is strong or if a link looks suspicious.")
st.caption("⚠️ Note: Do not enter your real bank or email passwords here—use test examples only.")

option = st.radio("What do you want to check?", ["Password", "Link"])

if option == "Password":
    password = st.text_input("Enter a password to test:", type="password")
    
    if st.button("Check Password"):
        if len(password) < 8:
            st.error("WARNING: Weak password! Use at least 8 characters.")
        elif password.isalpha() or password.isdigit():
            st.warning("WARNING: Medium password! Mix both letters and numbers.")
        else:
            st.success("GOOD: Your password has decent length and variety.")

elif option == "Link":
    link = st.text_input("Paste the link to check:").lower()
    
    if st.button("Check Link"):
        if not link.startswith("https://"):
            st.error("WARNING: Unsecure link! It does not use HTTPS.")
        elif "@" in link or "-" in link:
            st.warning("CAUTION: Suspicious characters found. Verify the website name carefully.")
        else:
            st.success("SAFE-LOOKING: Uses HTTPS, though always double-check the spelling.")
