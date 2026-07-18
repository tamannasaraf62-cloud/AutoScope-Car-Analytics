import streamlit as st
import pandas as pd


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Dashboard | AutoScope",
    page_icon="📊",
    layout="wide"
)


# ---------------------------------------------------------
# LOAD DATASET
# ---------------------------------------------------------
@st.cache_data
def load_data():
    """
    Load the cleaned car dataset.

    @st.cache_data temporarily stores the dataset so that
    Streamlit does not read the CSV after every interaction.
    """
    try:
        data = pd.read_csv("Cars_cleaned.csv")

        # Remove an unnecessary saved index column, if present.
        if "Unnamed: 0" in data.columns:
            data = data.drop(columns=["Unnamed: 0"])

        return data

    except FileNotFoundError:
        st.error(
            "Cars_cleaned.csv was not found. "
            "Make sure it is inside the main AutoScope folder."
        )
        return None

    except Exception as error:
        st.error(
            f"An error occurred while loading the dataset: {error}"
        )
        return None


df = load_data()


# ---------------------------------------------------------
# DASHBOARD HEADER
# ---------------------------------------------------------
st.title("📊 Car Analytics Dashboard")

st.write(
    """
    Explore important statistics and patterns from the  
    **AutoScope cleaned car dataset** using interactive filters.
    """
)

st.divider()


# ---------------------------------------------------------
# DASHBOARD CONTENT
# ---------------------------------------------------------
if df is not None:

    # -----------------------------------------------------
    # SIDEBAR FILTERS
    # -----------------------------------------------------
    st.sidebar.header("Dashboard Filters")

    st.sidebar.write(
        "Select one or more options to explore specific cars."
    )

    company_options = sorted(
        df["Company_Name"].dropna().unique().tolist()
    )

    fuel_options = sorted(
        df["Fuel_Type"].dropna().unique().tolist()
    )

    transmission_options = sorted(
        df["Transmission"].dropna().unique().tolist()
    )

    selected_companies = st.sidebar.multiselect(
        "Select Company",
        options=company_options
    )

    selected_fuels = st.sidebar.multiselect(
        "Select Fuel Type",
        options=fuel_options
    )

    selected_transmissions = st.sidebar.multiselect(
        "Select Transmission",
        options=transmission_options
    )


    # -----------------------------------------------------
    # CREATE FILTERED DATASET
    # -----------------------------------------------------
    filtered_df = df.copy()

    if selected_companies:
        filtered_df = filtered_df[
            filtered_df["Company_Name"].isin(selected_companies)
        ]

    if selected_fuels:
        filtered_df = filtered_df[
            filtered_df["Fuel_Type"].isin(selected_fuels)
        ]

    if selected_transmissions:
        filtered_df = filtered_df[
            filtered_df["Transmission"].isin(
                selected_transmissions
            )
        ]


    # -----------------------------------------------------
    # FILTER STATUS
    # -----------------------------------------------------
    if len(filtered_df) == len(df):
        st.success(
            f"Showing all {len(df):,} cars from the dataset."
        )
    else:
        st.info(
            f"Showing {len(filtered_df):,} cars after applying filters."
        )


    # -----------------------------------------------------
    # CHECK WHETHER FILTERS RETURNED DATA
    # -----------------------------------------------------
    if not filtered_df.empty:

        # -------------------------------------------------
        # KPI CALCULATIONS
        # -------------------------------------------------
        total_cars = len(filtered_df)

        average_price = filtered_df["Price"].mean()

        average_mileage = filtered_df["Mileage_value"].mean()

        average_engine = filtered_df["Engine_value"].mean()


        # -------------------------------------------------
        # MAIN KPI CARDS
        # -------------------------------------------------
        st.subheader("Key Performance Indicators")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                label="🚗 Total Cars",
                value=f"{total_cars:,}"
            )

        with col2:
            st.metric(
                label="💰 Average Price",
                value=f"₹ {average_price:,.2f} Lakh"
            )

        with col3:
            st.metric(
                label="⛽ Average Mileage",
                value=f"{average_mileage:.2f} km/l"
            )

        with col4:
            st.metric(
                label="⚙️ Average Engine",
                value=f"{average_engine:,.0f} CC"
            )

        st.divider()


        # -------------------------------------------------
        # ADDITIONAL DATASET SUMMARY
        # -------------------------------------------------
        st.subheader("Dataset Summary")

        summary_col1, summary_col2, summary_col3 = st.columns(3)

        with summary_col1:
            st.metric(
                label="🏢 Companies",
                value=filtered_df["Company_Name"].nunique()
            )

        with summary_col2:
            st.metric(
                label="📍 Locations",
                value=filtered_df["Location"].nunique()
            )

        with summary_col3:
            st.metric(
                label="🚘 Car Models",
                value=filtered_df["Model_Name"].nunique()
            )

        st.divider()


        # -------------------------------------------------
        # FUEL TYPE BAR CHART
        # -------------------------------------------------
        st.subheader("Cars by Fuel Type")

        st.write(
            """
            This bar chart shows how many cars are available  
            under each fuel category.
            """
        )

        fuel_type_counts = (
            filtered_df["Fuel_Type"]
            .value_counts()
            .reset_index()
        )

        fuel_type_counts.columns = [
            "Fuel Type",
            "Number of Cars"
        ]

        st.bar_chart(
            fuel_type_counts,
            x="Fuel Type",
            y="Number of Cars",
            use_container_width=True
        )

        st.divider()


        # -------------------------------------------------
        # FILTERED DATASET PREVIEW
        # -------------------------------------------------
        st.subheader("Filtered Dataset Preview")

        st.write(
            "The table below displays the first ten records "
            "matching the selected filters."
        )

        st.dataframe(
            filtered_df.head(10),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning(
            "No cars match the selected filters. "
            "Please change or remove one of the filters."
        )

else:
    st.warning(
        "The dashboard cannot be displayed because the dataset "
        "was not loaded."
    )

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