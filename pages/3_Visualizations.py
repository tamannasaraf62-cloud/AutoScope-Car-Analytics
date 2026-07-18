import streamlit as st
import pandas as pd
import plotly.express as px


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Visualizations | AutoScope",
    page_icon="📈",
    layout="wide"
)


# ---------------------------------------------------------
# LOAD DATASET
# ---------------------------------------------------------
@st.cache_data
def load_data():
    """
    Load the cleaned car dataset.

    @st.cache_data stores the loaded dataset temporarily,
    so Streamlit does not read the CSV repeatedly.
    """
    try:
        data = pd.read_csv("Cars_cleaned.csv")

        # Remove the unwanted saved index column, if present.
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
        st.error(f"An error occurred while loading the dataset: {error}")
        return None


df = load_data()


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------
st.title("📈 Car Data Visualizations")

st.write(
    """
    Explore important patterns, distributions and comparisons  
    from the **AutoScope cleaned car dataset**.
    """
)

st.divider()


# ---------------------------------------------------------
# PAGE CONTENT
# ---------------------------------------------------------
if df is not None:

    st.success(
        f"Dataset loaded successfully with {len(df):,} car records."
    )

    st.subheader("Visualization Workspace")

    # ---------------------------------------------------------
    # TOP 10 CAR COMPANIES
    # ---------------------------------------------------------

    st.subheader("Top 10 Car Companies")

    st.write(
        """
        This chart shows the ten car companies with the highest
        number of cars in the dataset.
        """
    )

    company_count = (
        df["Company_Name"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    company_count.columns = ["Company", "Number of Cars"]

    company_fig = px.bar(
        company_count,
        x="Number of Cars",
        y="Company",
        orientation="h",
        title="Top 10 Companies by Number of Cars",
        text="Number of Cars"
    )

    company_fig.update_layout(
        title_x=0.5,
        xaxis_title="Number of Cars",
        yaxis_title="Company",
        yaxis=dict(
            categoryorder="total ascending"
        )
    )

    company_fig.update_traces(
        textposition="outside"
    )

    st.plotly_chart(
        company_fig,
        use_container_width=True,
        key="top_10_company_chart"
    )
    # ---------------------------------------------------------
    # CAR PRICE DISTRIBUTION
    # ---------------------------------------------------------

    # ---------------------------------------------------------
# CAR PRICE DISTRIBUTION
# ---------------------------------------------------------

    st.subheader("Car Price Distribution")

    st.write(
        """
        This histogram shows how car prices are distributed
        across the dataset.
        """
    )

    fig = px.histogram(
        df,
        x="Price",
        nbins=20,
        title="Distribution of Car Prices"
    )

    fig.update_layout(
        xaxis_title="Price (Lakh ₹)",
        yaxis_title="Number of Cars",
        title_x=0.5
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="price_histogram"
    )
    # ---------------------------------------------------------
    # FUEL TYPE DISTRIBUTION
    # ---------------------------------------------------------

    # ---------------------------------------------------------
    # FUEL TYPE DISTRIBUTION
    # ---------------------------------------------------------

    st.subheader("Fuel Type Distribution")

    st.write(
        """
        This chart shows the number of cars available
        for each fuel type.
        """
    )

    fuel_count = (
        df["Fuel_Type"]
        .value_counts()
        .reset_index()
    )

    fuel_count.columns = ["Fuel Type", "Count"]

    fig = px.bar(
        fuel_count,
        x="Count",
        y="Fuel Type",
        orientation="h",
        title="Number of Cars by Fuel Type",
        text="Count"
    )

    fig.update_layout(
        title_x=0.5,
        xaxis_title="Number of Cars",
        yaxis_title="Fuel Type"
    )

    fig.update_traces(
        textposition="outside"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="fuel_type_bar"
    )

    # ---------------------------------------------------------
    # TRANSMISSION TYPE DISTRIBUTION
    # ---------------------------------------------------------

    st.subheader("Transmission Type Distribution")

    st.write(
        """
        This chart shows the proportion of manual and automatic
        transmission cars available in the dataset.
        """
    )

    transmission_count = (
        df["Transmission"]
        .value_counts()
        .reset_index()
    )

    transmission_count.columns = ["Transmission Type", "Count"]

    transmission_fig = px.pie(
        transmission_count,
        names="Transmission Type",
        values="Count",
        title="Manual vs Automatic Cars",
        hole=0.45
    )

    transmission_fig.update_traces(
        textposition="inside",
        textinfo="label+percent",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Number of Cars: %{value}<br>"
            "Percentage: %{percent}"
            "<extra></extra>"
        )
    )

    transmission_fig.update_layout(
        title_x=0.5,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.15,
            xanchor="center",
            x=0.5
        )
    )

    st.plotly_chart(
        transmission_fig,
        use_container_width=True,
        key="transmission_donut_chart"
    )
    
    # ---------------------------------------------------------
    # AVERAGE PRICE BY COMPANY
    # ---------------------------------------------------------

    st.subheader("Average Price by Company")

    st.write(
        """
        This chart compares the average car price of different companies.
        It helps identify which brands are generally more expensive.
        """
    )

    average_price_company = (
        df.groupby("Company_Name")["Price"]
        .mean()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    average_price_company.columns = ["Company", "Average Price"]

    avg_price_fig = px.bar(
        average_price_company,
        x="Average Price",
        y="Company",
        orientation="h",
        title="Top 10 Companies by Average Car Price",
        text="Average Price"
    )

    avg_price_fig.update_layout(
        title_x=0.5,
        xaxis_title="Average Price (Lakh ₹)",
        yaxis_title="Company",
        yaxis=dict(
            categoryorder="total ascending"
        )
    )

    avg_price_fig.update_traces(
        texttemplate="₹%{text:.2f} L",
        textposition="outside",
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Average Price: ₹%{x:.2f} Lakh"
            "<extra></extra>"
        )
    )

    st.plotly_chart(
        avg_price_fig,
        use_container_width=True,
        key="average_price_company_chart"
    )

    # ---------------------------------------------------------
    # MILEAGE VS PRICE
    # ---------------------------------------------------------

    st.subheader("Mileage vs Price")

    # Keep only valid mileage and price values
    scatter_df = df[
        (df["Mileage_value"] > 0) &
        (df["Price"] > 0)
    ].copy()

    scatter_fig = px.scatter(
        scatter_df,
        x="Mileage_value",
        y="Price",
        color="Fuel_Type",
        hover_data=[
            "Company_Name",
            "Model_Name",
            "Transmission"
        ],
        title="Mileage vs Price"
    )

    scatter_fig.update_layout(
        title_x=0.5,
        xaxis_title="Mileage",
        yaxis_title="Price (Lakh ₹)"
    )

    st.plotly_chart(
        scatter_fig,
        use_container_width=True,
        key="mileage_price_scatter"
    )

    # ---------------------------------------------------------
    # AVERAGE PRICE BY MANUFACTURING YEAR
    # ---------------------------------------------------------

    st.subheader("Average Price by Manufacturing Year")

    st.write(
        """
        This line chart shows how the average price of cars changes
        according to their manufacturing year.
        """
    )

    year_price_data = (
        df.groupby("Year")["Price"]
        .mean()
        .reset_index()
        .sort_values("Year")
    )

    year_price_fig = px.line(
        year_price_data,
        x="Year",
        y="Price",
        markers=True,
        title="Average Car Price by Manufacturing Year"
    )

    year_price_fig.update_layout(
        title_x=0.5,
        xaxis_title="Manufacturing Year",
        yaxis_title="Average Price (Lakh ₹)"
    )

    year_price_fig.update_traces(
        hovertemplate=(
            "<b>Year: %{x}</b><br>"
            "Average Price: ₹%{y:.2f} Lakh"
            "<extra></extra>"
        )
    )

    st.plotly_chart(
        year_price_fig,
        use_container_width=True,
        key="average_price_by_year_chart"
    )

    # ---------------------------------------------------------
    # TOP 10 MOST POPULAR CAR MODELS
    # ---------------------------------------------------------

    st.subheader("Top 10 Most Popular Car Models")

    st.write(
        """
        This chart shows the 10 car models that appear most frequently
        in the dataset.
        """
    )

    model_count = (
        df["Model_Name"]
        .value_counts()
        .head(10)
        .reset_index()
    )

    model_count.columns = ["Model", "Count"]

    model_fig = px.bar(
        model_count,
        x="Count",
        y="Model",
        orientation="h",
        text="Count",
        title="Top 10 Most Popular Car Models"
    )

    model_fig.update_layout(
        title_x=0.5,
        xaxis_title="Number of Cars",
        yaxis_title="Car Model",
        yaxis=dict(categoryorder="total ascending")
    )

    model_fig.update_traces(
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Cars: %{x}<extra></extra>"
    )

    st.plotly_chart(
        model_fig,
        use_container_width=True,
        key="top_models_chart"
    )
else:
    st.warning(
        "The visualizations cannot be displayed because "
        "the dataset was not loaded."
    )


# Your complete Dashboard code above


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------
st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#6c757d; font-size:14px;">
        <b>AutoScope – Used Car Analytics Dashboard</b><br>
        Developed by <b>Tamanna Saraf</b> |
        B.Tech (AI & ML) |
        Technocrats Institute of Technology, Bhopal
    </div>
    """,
    unsafe_allow_html=True,
)