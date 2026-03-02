import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from streamlit_app.utils.auth import login, signup, is_logged_in, logout

st.set_page_config(page_title="MathMind AI — Login", page_icon="🔐", layout="centered")

# Already logged in
if is_logged_in():
    st.success(f"✅ Logged in as **{st.session_state.get('user_email')}**")
    st.page_link("pages/2_Tutor.py", label="▶️ Go to Tutor", use_container_width=True)
    if st.button("Log out"):
        logout()
        st.rerun()
    st.stop()

st.title("🔐 Login to MathMind AI")
st.caption("Your personal AI math tutor — Grades 6–12")
st.divider()

tab_login, tab_signup = st.tabs(["Log In", "Sign Up"])

# ── Login Tab ──────────────────────────────────────────────────────────────────
with tab_login:
    st.subheader("Welcome back!")
    email_l = st.text_input("Email", key="login_email", placeholder="you@example.com")
    pass_l  = st.text_input("Password", type="password", key="login_pass")

    if st.button("Log In", type="primary", use_container_width=True, key="btn_login"):
        if not email_l or not pass_l:
            st.error("Please enter your email and password.")
        else:
            with st.spinner("Logging in…"):
                ok, err = login(email_l, pass_l)
            if ok:
                st.success("Logged in! Redirecting…")
                st.page_link("pages/2_Tutor.py", label="▶️ Start Learning")
                st.rerun()
            else:
                st.error(f"Login failed: {err}")

# ── Signup Tab ─────────────────────────────────────────────────────────────────
with tab_signup:
    st.subheader("Create your account")
    email_s  = st.text_input("Email", key="signup_email", placeholder="you@example.com")
    pass_s   = st.text_input("Password", type="password", key="signup_pass",
                              help="Minimum 6 characters")
    pass_s2  = st.text_input("Confirm Password", type="password", key="signup_pass2")
    grade_s  = st.selectbox("Your Grade", options=list(range(6, 13)), index=2, key="signup_grade")

    if st.button("Create Account", type="primary", use_container_width=True, key="btn_signup"):
        if not email_s or not pass_s:
            st.error("Please fill in all fields.")
        elif pass_s != pass_s2:
            st.error("Passwords do not match.")
        elif len(pass_s) < 6:
            st.error("Password must be at least 6 characters.")
        else:
            with st.spinner("Creating your account…"):
                ok, err = signup(email_s, pass_s)
            if ok:
                # Store grade in session state — will be saved to profile by Tutor page
                st.session_state["grade"] = grade_s
                st.success("Account created! Welcome to MathMind AI 🎉")
                st.page_link("pages/2_Tutor.py", label="▶️ Start Learning")
                st.rerun()
            else:
                st.error(f"Signup failed: {err}")
