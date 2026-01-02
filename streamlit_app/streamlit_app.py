import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="Snowflake CI/CD Demo",
    page_icon="❄️",
    layout="wide"
)

st.title("❄️ Hello Snowflake!")
st.write("This Streamlit app was deployed via GitHub Actions with OIDC authentication!")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Deployment Info")
    st.info(f"""
    - **Deployed at**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    - **Authentication**: OIDC (Workload Identity Federation)
    - **CI/CD**: GitHub Actions
    """)

with col2:
    st.subheader("🚀 Features")
    st.success("""
    - ✅ Automated testing on PRs
    - ✅ Staging environment deployment
    - ✅ Manual approval for production
    - ✅ No stored credentials
    """)

st.divider()

st.subheader("🧪 Interactive Demo")
name = st.text_input("Enter your name:", placeholder="Your name here")
if name:
    st.balloons()
    st.write(f"👋 Welcome to Snowflake, {name}!")

st.divider()

with st.expander("📝 View deployment workflow"):
    st.code("""
    1. Developer pushes code to GitHub
    2. GitHub Actions triggers workflow
    3. Automated tests run
    4. Deploy to staging (automatic)
    5. Manual approval gate
    6. Deploy to production
    """, language="text")
