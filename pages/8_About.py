import streamlit as st
import pandas as pd


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="About | AutoScope",
    page_icon="ℹ️",
    layout="wide"
)


# ---------------------------------------------------------
# LOAD DATASET
# ---------------------------------------------------------
@st.cache_data
def load_data():

    data = pd.read_csv("Cars_cleaned.csv")

    if "Unnamed: 0" in data.columns:
        data = data.drop(columns=["Unnamed: 0"])

    return data


df = load_data()


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------
st.title("ℹ️ About AutoScope")

st.markdown(
    """
AutoScope is a professional **Used Car Analytics Dashboard**
developed using **Python, Pandas, Plotly, and Streamlit**.

The dashboard helps users explore used car data, discover
market trends, compare vehicles, and receive intelligent
recommendations through an interactive interface.
"""
)

st.divider()

# ---------------------------------------------------------
# PROJECT OBJECTIVES
# ---------------------------------------------------------
st.subheader("Project Objectives")

st.markdown(
    """
    AutoScope was developed with the following objectives:
    """
)

objective_col1, objective_col2 = st.columns(2)

with objective_col1:
    st.info(
        """
        **Data Exploration**

        Provide a clear overview of the cleaned used-car dataset,
        including important vehicle and market attributes.
        """
    )

    st.info(
        """
        **Market Analysis**

        Identify meaningful patterns related to price, mileage,
        car age, ownership, location, and vehicle specifications.
        """
    )

    st.info(
        """
        **Vehicle Search**

        Help users find cars that match their selected budget and
        practical preferences.
        """
    )

with objective_col2:
    st.info(
        """
        **Car Comparison**

        Allow users to compare two vehicles side by side using
        important specifications and buying factors.
        """
    )

    st.info(
        """
        **Personalized Recommendations**

        Rank suitable cars according to the user's budget, seating
        needs, and main buying priority.
        """
    )

    st.info(
        """
        **Decision Support**

        Convert raw vehicle data into understandable findings that
        support more informed used-car decisions.
        """
    )

st.divider()

# ---------------------------------------------------------
# KEY FEATURES
# ---------------------------------------------------------
st.subheader("Key Features")

feature_col1, feature_col2 = st.columns(2)

with feature_col1:
    st.success(
        """
        **Dashboard**

        Displays important dataset statistics, sidebar filters,
        KPI cards, and a preview of the available car records.
        """
    )

    st.success(
        """
        **Visualizations**

        Presents professional charts for company popularity,
        price distribution, fuel type, transmission, mileage,
        manufacturing year, and car models.
        """
    )

    st.success(
        """
        **Business Insights**

        Converts dataset patterns into understandable findings
        related to ownership, location, age, mileage, transmission,
        and seating capacity.
        """
    )

with feature_col2:
    st.success(
        """
        **Smart Car Finder**

        Allows users to search and filter cars using budget,
        company, fuel type, transmission, location, mileage,
        and vehicle age.
        """
    )

    st.success(
        """
        **Car Comparison**

        Compares two selected cars side by side and identifies
        category winners for important buying factors.
        """
    )

    st.success(
        """
        **Smart Recommendations**

        Scores suitable cars according to the user's maximum budget,
        minimum seats, and selected buying priority.
        """
    )

st.divider()

# ---------------------------------------------------------
# TECHNOLOGY STACK
# ---------------------------------------------------------
st.subheader("Technology Stack")

tech_col1, tech_col2, tech_col3, tech_col4 = st.columns(4)

with tech_col1:
    st.info(
        """
        **Python**

        Used for application logic, calculations,
        filtering, scoring, and data processing.
        """
    )

with tech_col2:
    st.info(
        """
        **Pandas**

        Used to load, clean, transform, filter,
        and analyze the car dataset.
        """
    )

with tech_col3:
    st.info(
        """
        **Plotly**

        Used to create interactive and
        professional data visualizations.
        """
    )

with tech_col4:
    st.info(
        """
        **Streamlit**

        Used to build the multipage dashboard
        and interactive user interface.
        """
    )

st.divider()
# ---------------------------------------------------------
# DATASET INFORMATION
# ---------------------------------------------------------
st.subheader("Dataset Information")

metric_col1, metric_col2, metric_col3 = st.columns(3)

with metric_col1:
    st.metric("Total Cars", len(df))

with metric_col2:
    st.metric("Total Features", df.shape[1])

with metric_col3:
    st.metric("Companies", df["Company_Name"].nunique())


metric_col4, metric_col5, metric_col6 = st.columns(3)

with metric_col4:
    st.metric("Fuel Types", df["Fuel_Type"].nunique())

with metric_col5:
    st.metric("Transmission Types", df["Transmission"].nunique())

with metric_col6:
    st.metric("Locations", df["Location"].nunique())


st.divider()

# ---------------------------------------------------------
# DEVELOPER INFORMATION
# ---------------------------------------------------------
st.subheader("Developer Information")

st.info(
    """
### 👩‍💻 Developed By

**Tamanna Saraf**

**B.Tech – Artificial Intelligence & Machine Learning**

Technocrats Institute of Technology (TIT), Bhopal

---

### 📌 Project

**AutoScope – Used Car Analytics Dashboard**

A professional multipage Streamlit application developed for
used car data analysis, visualization, comparison, and
personalized recommendations.

---

### 🎯 Purpose

This project demonstrates practical skills in:

- Python Programming
- Data Analysis with Pandas
- Interactive Dashboards using Streamlit
- Data Visualization with Plotly
- Business Insight Generation
- Rule-Based Recommendation Systems
"""
)

st.divider()

# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown(
    """
<div style="text-align:center; color:gray; font-size:15px;">
Built with ❤️ using <b>Python</b>, <b>Pandas</b>, <b>Plotly</b>, and <b>Streamlit</b><br><br>
© 2026 AutoScope | Used Car Analytics Dashboard
</div>
""",
    unsafe_allow_html=True
)