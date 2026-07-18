import streamlit as st

st.title("🚗 AutoScope")

st.markdown("## Intelligent Car Analytics Platform")

st.write(
    """
Welcome to **AutoScope**, a professional car analytics platform designed to help users
analyze, compare, and explore vehicle data through interactive dashboards.

### Key Features

- 📊 Interactive Dashboard
- 🔍 Smart Car Search
- 📈 Trend Analysis
- ⚖️ Car Comparison
- 💡 Recommendation Engine
- 📑 Detailed Reports

Use the sidebar to navigate through the application.
"""
)

st.info("📌 Select a page from the sidebar to begin.")

# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#6c757d; font-size:15px;">
        <b>Developed by Tamanna Saraf</b><br>
        B.Tech (Artificial Intelligence & Machine Learning)<br>
        Technocrats Institute of Technology (TIT), Bhopal
    </div>
    """,
    unsafe_allow_html=True,
)