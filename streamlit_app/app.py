import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

st.set_page_config(
    page_title="MathMind AI",
    page_icon="🧮",
    layout="centered",
    initial_sidebar_state="auto",
)

from streamlit_app.utils.auth import is_logged_in

# ── Landing page ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .hero { text-align: center; padding: 3rem 1rem 1rem; }
    .hero h1 { font-size: 3rem; margin-bottom: 0.25rem; }
    .hero p  { font-size: 1.2rem; color: #555; margin-bottom: 2rem; }
    .feature-grid { display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap; margin-top: 1.5rem; }
    .feature-card { background: #f0f4ff; border-radius: 12px; padding: 1.2rem 1.5rem;
                    width: 200px; text-align: center; }
    .feature-card .icon { font-size: 2rem; }
    .feature-card p { font-size: 0.9rem; margin: 0.5rem 0 0; color: #333; }
</style>

<div class="hero">
    <h1>🧮 MathMind AI</h1>
    <p>Your personal AI math tutor for Grades 6 – 12</p>
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)
with col1:
    st.info("🧠 **Adaptive Explanations**\nGrade-calibrated, step-by-step answers to any math question")
with col2:
    st.info("📝 **Mini-Tests**\nProve your understanding with a 5-question test and instant feedback")
with col3:
    st.info("🏆 **Badges & Streaks**\nEarn rewards and track your daily learning streak")

st.divider()

if is_logged_in():
    st.success(f"Welcome back! You're logged in as **{st.session_state.get('user_email', '')}**")
    col_a, col_b = st.columns(2)
    with col_a:
        st.page_link("pages/2_Tutor.py", label="▶️ Start Learning", use_container_width=True)
    with col_b:
        st.page_link("pages/3_Dashboard.py", label="📊 My Dashboard", use_container_width=True)
else:
    st.page_link("pages/1_Login.py", label="🚀 Get Started — Login or Sign Up", use_container_width=True)
