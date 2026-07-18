import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="AutoScope",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_data():
    return pd.read_csv("Cars_cleaned.csv")

df = load_data()

st.title("🚗 AutoScope")
st.write("Welcome to AutoScope - Intelligent Car Analytics Platform")