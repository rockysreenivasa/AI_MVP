import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from streamlit_app.utils.auth import require_login
from streamlit_app.utils import api_client
from streamlit_app.utils.auth import get_supabase, get_user_id
from streamlit_app.utils.ui import apply_theme

st.set_page_config(page_title="MathMind AI — Dashboard", page_icon="📊", layout="centered")
apply_theme()
require_login()

email = st.session_state.get("user_email", "")
user_id = get_user_id()

st.markdown(
    f"""
    <div class="mm-hero">
        <h1>📊 My Dashboard</h1>
        <p class="mm-subtle">Welcome, {email}</p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.divider()

# ── Fetch data ─────────────────────────────────────────────────────────────────
@st.cache_data(ttl=30, show_spinner=False)
def fetch_dashboard_data(uid: str):
    try:
        sb = get_supabase()
        # Profile (streak)
        profile = sb.table("profiles").select("*").eq("id", uid).single().execute()
        profile_data = profile.data or {}

        # Recent sessions
        sessions = (
            sb.table("sessions")
            .select("*")
            .eq("user_id", uid)
            .order("created_at", desc=True)
            .limit(10)
            .execute()
        )

        # Test results
        results = (
            sb.table("test_results")
            .select("*, sessions(topic)")
            .eq("user_id", uid)
            .order("created_at", desc=True)
            .limit(10)
            .execute()
        )

        return {
            "profile": profile_data,
            "sessions": sessions.data or [],
            "results": results.data or [],
        }
    except Exception as e:
        return {"profile": {}, "sessions": [], "results": [], "error": str(e)}


@st.cache_data(ttl=30, show_spinner=False)
def fetch_badges(uid: str):
    try:
        return api_client.get_badges()
    except Exception:
        return []


with st.spinner("Loading your progress…"):
    data = fetch_dashboard_data(user_id)
    badges = fetch_badges(user_id)

# ── Stats row ──────────────────────────────────────────────────────────────────
profile  = data["profile"]
sessions = data["sessions"]
results  = data["results"]

streak      = profile.get("streak_count", 0)
total_sess  = len(sessions)
passed      = sum(1 for r in results if r.get("passed"))
avg_score   = (sum(r.get("score", 0) for r in results) // len(results)) if results else 0

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(
        f'<div class="mm-kpi"><div class="mm-kpi-title">🔥 Streak</div><div class="mm-kpi-value">{streak} days</div></div>',
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        f'<div class="mm-kpi"><div class="mm-kpi-title">📚 Sessions</div><div class="mm-kpi-value">{total_sess}</div></div>',
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        f'<div class="mm-kpi"><div class="mm-kpi-title">✅ Tests Passed</div><div class="mm-kpi-value">{passed}</div></div>',
        unsafe_allow_html=True,
    )
with col4:
    st.markdown(
        f'<div class="mm-kpi"><div class="mm-kpi-title">📈 Avg Score</div><div class="mm-kpi-value">{avg_score}%</div></div>',
        unsafe_allow_html=True,
    )

st.divider()

# ── Badges ─────────────────────────────────────────────────────────────────────
st.markdown('<div class="mm-section-title">🏆 My Badges</div>', unsafe_allow_html=True)
if badges:
    badge_cols = st.columns(min(len(badges), 5))
    for i, b in enumerate(badges):
        badge_data = b.get("badges") or b
        with badge_cols[i % 5]:
            emoji = badge_data.get("emoji", "🏅")
            name  = badge_data.get("name", "Badge")
            desc  = badge_data.get("description", "")
            earned_at = b.get("earned_at", "")[:10] if b.get("earned_at") else ""
            st.markdown(
                f"""
                <div class="mm-card" style="text-align:center;padding:0.8rem;">
                    <div style="font-size:2rem">{emoji}</div>
                    <div class="mm-feature-title" style="font-size:0.85rem">{name}</div>
                    <div class="mm-feature-text" style="font-size:0.75rem">{earned_at}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
else:
    st.info("No badges yet — complete your first mini-test to earn **🏆 First Try Champion**!")

st.divider()

# ── Recent test results ────────────────────────────────────────────────────────
st.markdown('<div class="mm-section-title">📝 Recent Test Results</div>', unsafe_allow_html=True)
if results:
    for r in results[:5]:
        topic   = (r.get("sessions") or {}).get("topic", "Unknown topic") if isinstance(r.get("sessions"), dict) else r.get("topic", "Unknown topic")
        score   = r.get("score", 0)
        passed_ = r.get("passed", False)
        date_   = str(r.get("created_at", ""))[:10]
        icon    = "✅" if passed_ else "❌"
        st.markdown(
            f"""
            <div class="mm-card">
                {icon} <strong>{topic[:60]}</strong> — Score: <strong>{score}%</strong> · {date_}
            </div>
            """,
            unsafe_allow_html=True,
        )
else:
    st.info("No test results yet — start a session in the Tutor!")

st.divider()

# ── Recent sessions ────────────────────────────────────────────────────────────
st.markdown('<div class="mm-section-title">💬 Recent Sessions</div>', unsafe_allow_html=True)
if sessions:
    for s in sessions[:5]:
        topic = s.get("topic", "")[:80]
        grade = s.get("grade", "")
        date_ = str(s.get("created_at", ""))[:10]
        st.markdown(
            f"""
            <div class="mm-card">
                📖 <strong>{topic}</strong> · Grade {grade} · {date_}
            </div>
            """,
            unsafe_allow_html=True,
        )
else:
    st.info("No sessions yet — ask your first question in the Tutor!")

st.divider()
st.page_link("pages/2_Tutor.py", label="▶️ Start a New Session", use_container_width=True)
