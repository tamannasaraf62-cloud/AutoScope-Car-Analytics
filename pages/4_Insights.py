import streamlit as st
import pandas as pd


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Insights | AutoScope",
    page_icon="💡",
    layout="wide"
)


# ---------------------------------------------------------
# DATA LOADING FUNCTION
# ---------------------------------------------------------
@st.cache_data
def load_data():
    """
    Loads the cleaned car dataset.

    @st.cache_data prevents Streamlit from reading the CSV
    again every time the user interacts with the application.
    """

    data = pd.read_csv("Cars_cleaned.csv")

    # Remove unnecessary index column if it exists
    if "Unnamed: 0" in data.columns:
        data = data.drop(columns=["Unnamed: 0"])

    return data


# ---------------------------------------------------------
# LOAD DATASET
# ---------------------------------------------------------
try:
    df = load_data()

except FileNotFoundError:
    st.error(
        "Cars_cleaned.csv was not found. "
        "Please make sure it is available inside the AutoScope project folder."
    )
    st.stop()

except Exception as error:
    st.error(f"An error occurred while loading the dataset: {error}")
    st.stop()


# ---------------------------------------------------------
# REQUIRED COLUMN VALIDATION
# ---------------------------------------------------------
required_columns = [
    "Name",
    "Location",
    "Year",
    "Kilometers_Driven",
    "Fuel_Type",
    "Transmission",
    "Owner_Type",
    "Colour",
    "Seats",
    "No. of Doors",
    "Price",
    "Mileage_value",
    "Mileage_unit",
    "Engine_value",
    "Engine_unit",
    "Power_value",
    "Power_unit",
    "Car_Age",
    "Company_Name",
    "Model_Name"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        "The following required columns are missing from the dataset: "
        + ", ".join(missing_columns)
    )
    st.stop()


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------
st.title("💡 Business Insights")

st.markdown(
    """
    Explore meaningful patterns and business findings derived from the  
    AutoScope used-car dataset.
    """
)

st.divider()

# ---------------------------------------------------------
# INSIGHT 1: AVERAGE PRICE BY OWNER TYPE
# ---------------------------------------------------------
st.subheader("1. Ownership and Resale Value")

st.markdown(
    """
    This insight examines how the ownership history of a car relates
    to its average resale price.
    """
)

# Calculate average price for each owner type
owner_price_summary = (
    df.groupby("Owner_Type", as_index=False)["Price"]
    .mean()
    .sort_values(by="Price", ascending=False)
)

# Rename the Price column for better presentation
owner_price_summary = owner_price_summary.rename(
    columns={"Price": "Average Price"}
)

# Find the owner type with the highest average price
highest_owner_type = owner_price_summary.iloc[0]["Owner_Type"]
highest_average_price = owner_price_summary.iloc[0]["Average Price"]

# Display highlighted result
st.metric(
    label="Owner Type with Highest Average Price",
    value=highest_owner_type,
    delta=f"Average Price: ₹{highest_average_price:,.2f}"
)

# Create a formatted copy for display
owner_price_display = owner_price_summary.copy()

owner_price_display["Average Price"] = owner_price_display[
    "Average Price"
].apply(lambda price: f"₹{price:,.2f}")

# Display summary table
st.dataframe(
    owner_price_display,
    use_container_width=True,
    hide_index=True
)

# Display business interpretation
st.info(
    f"Cars listed under the '{highest_owner_type}' ownership category "
    f"have the highest average resale price of approximately "
    f"₹{highest_average_price:,.2f}. This suggests that ownership history "
    f"may influence the market value of a used car."
)

st.divider()



# ---------------------------------------------------------
# INSIGHT 2: LOCATION-WISE PRICE ANALYSIS
# ---------------------------------------------------------
st.subheader("2. Location-Based Market Value")

st.markdown(
    """
    This insight compares the average listed price of cars across
    different locations.
    """
)

# Calculate average price and number of cars for each location
location_price_summary = (
    df.groupby("Location", as_index=False)
    .agg(
        Average_Price=("Price", "mean"),
        Cars_Listed=("Name", "count")
    )
    .sort_values(
        by="Average_Price",
        ascending=False
    )
)

# Select the location with the highest average price
highest_price_location = location_price_summary.iloc[0]["Location"]
highest_location_price = location_price_summary.iloc[0]["Average_Price"]
highest_location_count = location_price_summary.iloc[0]["Cars_Listed"]

# Display important location metrics
location_col1, location_col2 = st.columns(2)

with location_col1:
    st.metric(
        label="Highest-Priced Location",
        value=highest_price_location
    )

with location_col2:
    st.metric(
        label="Average Price",
        value=f"₹{highest_location_price:,.2f}"
    )

# Prepare the location summary table
location_price_display = location_price_summary.rename(
    columns={
        "Average_Price": "Average Price",
        "Cars_Listed": "Cars Listed"
    }
).copy()

location_price_display["Average Price"] = location_price_display[
    "Average Price"
].apply(lambda price: f"₹{price:,.2f}")

st.dataframe(
    location_price_display,
    use_container_width=True,
    hide_index=True
)

# Display business interpretation
st.info(
    f"{highest_price_location} has the highest average listed car price "
    f"of approximately ₹{highest_location_price:,.2f}, based on "
    f"{highest_location_count} cars in the dataset. This shows that "
    f"used-car market values vary across different locations."
)

# ---------------------------------------------------------
# INSIGHT 3: CAR AGE AND PRICE DEPRECIATION
# ---------------------------------------------------------
st.subheader("3. Car Age and Price Depreciation")

st.markdown(
    """
    This insight compares the average prices of relatively newer and
    older cars to understand how vehicle age affects resale value.
    """
)

# Keep only valid Car_Age and Price values
age_price_data = df[["Car_Age", "Price"]].dropna().copy()

if age_price_data.empty:
    st.warning(
        "There are no valid values available in the Car_Age and Price columns."
    )

else:
    # Create age groups based on the actual dataset range: 6 to 27 years
    age_price_data["Age Group"] = pd.cut(
        age_price_data["Car_Age"],
        bins=[5, 10, 15, 20, 27],
        labels=[
            "6–10 Years",
            "11–15 Years",
            "16–20 Years",
            "21–27 Years"
        ],
        include_lowest=True
    )

    # Calculate average price and number of cars in every age group
    age_price_summary = (
        age_price_data.groupby(
            "Age Group",
            observed=True
        )
        .agg(
            Average_Price=("Price", "mean"),
            Number_of_Cars=("Price", "count")
        )
        .reset_index()
    )

    # Select the relatively newest and oldest groups
    newer_group_data = age_price_summary[
        age_price_summary["Age Group"] == "6–10 Years"
    ]

    older_group_data = age_price_summary[
        age_price_summary["Age Group"] == "21–27 Years"
    ]

    # Check whether both groups contain data
    if not newer_group_data.empty and not older_group_data.empty:

        newer_average_price = newer_group_data.iloc[0]["Average_Price"]
        older_average_price = older_group_data.iloc[0]["Average_Price"]

        newer_car_count = newer_group_data.iloc[0]["Number_of_Cars"]
        older_car_count = older_group_data.iloc[0]["Number_of_Cars"]

        # Calculate estimated price decline
        depreciation_percentage = (
            (newer_average_price - older_average_price)
            / newer_average_price
        ) * 100

        # Display important results
        depreciation_col1, depreciation_col2, depreciation_col3 = st.columns(3)

        with depreciation_col1:
            st.metric(
                label="Average Price: 6–10 Years",
                value=f"₹{newer_average_price:,.2f}",
                delta=f"{newer_car_count} cars"
            )

        with depreciation_col2:
            st.metric(
                label="Average Price: 21–27 Years",
                value=f"₹{older_average_price:,.2f}",
                delta=f"{older_car_count} cars"
            )

        with depreciation_col3:
            st.metric(
                label="Estimated Price Decline",
                value=f"{depreciation_percentage:.1f}%"
            )

        # Prepare the summary table
        age_price_display = age_price_summary.rename(
            columns={
                "Age Group": "Car Age Group",
                "Average_Price": "Average Price",
                "Number_of_Cars": "Number of Cars"
            }
        )

        age_price_display["Average Price"] = age_price_display[
            "Average Price"
        ].apply(lambda price: f"₹{price:,.2f}")

        st.dataframe(
            age_price_display,
            use_container_width=True,
            hide_index=True
        )

        # Display business interpretation
        if depreciation_percentage > 0:
            st.info(
                f"Cars aged 21–27 years have an average listed price that is "
                f"approximately {depreciation_percentage:.1f}% lower than cars "
                f"aged 6–10 years. This indicates that vehicle age has a "
                f"significant effect on used-car resale value."
            )

        else:
            st.info(
                "The oldest car group has a higher average price than the "
                "relatively newer group. This may be influenced by premium, "
                "luxury, vintage, or limited-availability cars in the dataset."
            )

    else:
        st.warning(
            "There is not enough data in the 6–10 Years and 21–27 Years "
            "groups to calculate the price difference."
        )

        st.divider()


# ---------------------------------------------------------
# INSIGHT 4: FUEL TYPE AND MILEAGE EFFICIENCY
# ---------------------------------------------------------
st.subheader("4. Fuel Efficiency by Fuel Type")

st.markdown(
    """
    This insight compares the average mileage offered by different
    fuel types while keeping their mileage units separate.
    """
)

# Keep only valid fuel type, mileage value, and mileage unit records
fuel_mileage_data = df[
    ["Fuel_Type", "Mileage_value", "Mileage_unit"]
].dropna().copy()

if fuel_mileage_data.empty:
    st.warning(
        "There are no valid values available for fuel-type mileage analysis."
    )

else:
    # Calculate average mileage and number of cars
    fuel_mileage_summary = (
        fuel_mileage_data.groupby(
            ["Fuel_Type", "Mileage_unit"],
            as_index=False
        )
        .agg(
            Average_Mileage=("Mileage_value", "mean"),
            Number_of_Cars=("Mileage_value", "count")
        )
        .sort_values(
            by="Average_Mileage",
            ascending=False
        )
    )

    # Select the highest average mileage record
    best_mileage_record = fuel_mileage_summary.iloc[0]

    best_fuel_type = best_mileage_record["Fuel_Type"]
    best_mileage_unit = best_mileage_record["Mileage_unit"]
    best_average_mileage = best_mileage_record["Average_Mileage"]
    best_fuel_count = best_mileage_record["Number_of_Cars"]

    # Display important values
    mileage_col1, mileage_col2, mileage_col3 = st.columns(3)

    with mileage_col1:
        st.metric(
            label="Most Fuel-Efficient Type",
            value=best_fuel_type
        )

    with mileage_col2:
        st.metric(
            label="Average Mileage",
            value=f"{best_average_mileage:.2f} {best_mileage_unit}"
        )

    with mileage_col3:
        st.metric(
            label="Cars Analysed",
            value=f"{best_fuel_count:,}"
        )

    # Prepare the table for professional display
    fuel_mileage_display = fuel_mileage_summary.rename(
        columns={
            "Fuel_Type": "Fuel Type",
            "Mileage_unit": "Mileage Unit",
            "Average_Mileage": "Average Mileage",
            "Number_of_Cars": "Number of Cars"
        }
    ).copy()

    fuel_mileage_display["Average Mileage"] = fuel_mileage_display.apply(
        lambda row: (
            f"{row['Average Mileage']:.2f} "
            f"{row['Mileage Unit']}"
        ),
        axis=1
    )

    # Remove the separate unit column because it is now included
    fuel_mileage_display = fuel_mileage_display.drop(
        columns=["Mileage Unit"]
    )

    st.dataframe(
        fuel_mileage_display,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        f"{best_fuel_type} vehicles provide the highest recorded average "
        f"mileage of approximately {best_average_mileage:.2f} "
        f"{best_mileage_unit}, based on {best_fuel_count} cars. "
        f"This helps buyers compare fuel efficiency across vehicle types."
    )

    st.divider()


# ---------------------------------------------------------
# INSIGHT 5: TRANSMISSION AND PRICE PREMIUM
# ---------------------------------------------------------
st.subheader("5. Transmission and Price Premium")

st.markdown(
    """
    This insight compares the average listed prices of cars with
    different transmission types.
    """
)

# Keep only valid transmission and price records
transmission_price_data = df[
    ["Transmission", "Price"]
].dropna().copy()

if transmission_price_data.empty:
    st.warning(
        "There are no valid values available for transmission price analysis."
    )

else:
    # Calculate average price and number of cars by transmission type
    transmission_price_summary = (
        transmission_price_data.groupby(
            "Transmission",
            as_index=False
        )
        .agg(
            Average_Price=("Price", "mean"),
            Number_of_Cars=("Price", "count")
        )
        .sort_values(
            by="Average_Price",
            ascending=False
        )
    )

    # Select the transmission type with the highest average price
    highest_transmission_record = transmission_price_summary.iloc[0]

    highest_transmission = highest_transmission_record["Transmission"]
    highest_transmission_price = highest_transmission_record["Average_Price"]
    highest_transmission_count = highest_transmission_record["Number_of_Cars"]

    # Display important values
    transmission_col1, transmission_col2, transmission_col3 = st.columns(3)

    with transmission_col1:
        st.metric(
            label="Highest-Priced Transmission",
            value=highest_transmission
        )

    with transmission_col2:
        st.metric(
            label="Average Price",
            value=f"₹{highest_transmission_price:,.2f}"
        )

    with transmission_col3:
        st.metric(
            label="Cars Analysed",
            value=f"{highest_transmission_count:,}"
        )

    # Prepare the table for display
    transmission_price_display = transmission_price_summary.rename(
        columns={
            "Transmission": "Transmission Type",
            "Average_Price": "Average Price",
            "Number_of_Cars": "Number of Cars"
        }
    ).copy()

    transmission_price_display["Average Price"] = (
        transmission_price_display["Average Price"]
        .apply(lambda price: f"₹{price:,.2f}")
    )

    st.dataframe(
        transmission_price_display,
        use_container_width=True,
        hide_index=True
    )

    # Calculate automatic versus manual price difference when both exist
    transmission_names = (
        transmission_price_summary["Transmission"]
        .astype(str)
        .str.lower()
        .tolist()
    )

    if "automatic" in transmission_names and "manual" in transmission_names:

        automatic_price = transmission_price_summary.loc[
            transmission_price_summary["Transmission"]
            .astype(str)
            .str.lower() == "automatic",
            "Average_Price"
        ].iloc[0]

        manual_price = transmission_price_summary.loc[
            transmission_price_summary["Transmission"]
            .astype(str)
            .str.lower() == "manual",
            "Average_Price"
        ].iloc[0]

        if manual_price > 0:
            price_premium_percentage = (
                (automatic_price - manual_price)
                / manual_price
            ) * 100

            if price_premium_percentage > 0:
                st.info(
                    f"Automatic cars have an average listed price that is "
                    f"approximately {price_premium_percentage:.1f}% higher "
                    f"than manual cars. This may reflect greater demand, "
                    f"premium features, or a larger share of high-end models."
                )

            elif price_premium_percentage < 0:
                st.info(
                    f"Automatic cars have an average listed price that is "
                    f"approximately {abs(price_premium_percentage):.1f}% lower "
                    f"than manual cars in this dataset."
                )

            else:
                st.info(
                    "Automatic and manual cars have nearly the same "
                    "average listed price in this dataset."
                )

    else:
        st.info(
            f"{highest_transmission} cars have the highest average listed "
            f"price of approximately ₹{highest_transmission_price:,.2f}. "
            f"Transmission type appears to influence used-car market value."
        )

        st.divider()


# ---------------------------------------------------------
# INSIGHT 6: SEATING CAPACITY AND MARKET PRICE
# ---------------------------------------------------------
st.subheader("6. Seating Capacity and Market Value")

st.markdown(
    """
    This insight compares the average listed price of cars with
    different seating capacities.
    """
)

# Keep only valid seating capacity and price records
seat_price_data = df[
    ["Seats", "Price"]
].dropna().copy()

if seat_price_data.empty:
    st.warning(
        "There are no valid values available for seating-capacity analysis."
    )

else:
    # Convert seats into whole numbers for clean presentation
    seat_price_data["Seats"] = seat_price_data["Seats"].astype(int)

    # Calculate average price and number of cars for each seating capacity
    seat_price_summary = (
        seat_price_data.groupby(
            "Seats",
            as_index=False
        )
        .agg(
            Average_Price=("Price", "mean"),
            Number_of_Cars=("Price", "count")
        )
        .sort_values(
            by="Average_Price",
            ascending=False
        )
    )

    # Select the seating capacity with the highest average price
    highest_seat_record = seat_price_summary.iloc[0]

    highest_seat_capacity = int(highest_seat_record["Seats"])
    highest_seat_price = highest_seat_record["Average_Price"]
    highest_seat_count = int(highest_seat_record["Number_of_Cars"])

    # Display important values
    seat_col1, seat_col2, seat_col3 = st.columns(3)

    with seat_col1:
        st.metric(
            label="Highest-Priced Seating Capacity",
            value=f"{highest_seat_capacity} Seats"
        )

    with seat_col2:
        st.metric(
            label="Average Price",
            value=f"₹{highest_seat_price:,.2f}"
        )

    with seat_col3:
        st.metric(
            label="Cars Analysed",
            value=f"{highest_seat_count:,}"
        )

    # Prepare the table for display
    seat_price_display = seat_price_summary.rename(
        columns={
            "Seats": "Seating Capacity",
            "Average_Price": "Average Price",
            "Number_of_Cars": "Number of Cars"
        }
    ).copy()

    seat_price_display["Seating Capacity"] = (
        seat_price_display["Seating Capacity"]
        .apply(lambda seats: f"{int(seats)} Seats")
    )

    seat_price_display["Average Price"] = (
        seat_price_display["Average Price"]
        .apply(lambda price: f"₹{price:,.2f}")
    )

    st.dataframe(
        seat_price_display,
        use_container_width=True,
        hide_index=True
    )

    # Business interpretation
    st.info(
        f"Cars with {highest_seat_capacity} seats have the highest average "
        f"listed price of approximately ₹{highest_seat_price:,.2f}, based on "
        f"{highest_seat_count} cars. This may indicate that certain larger "
        f"or premium vehicle categories command higher market prices."
    )

    st.divider()


# ---------------------------------------------------------
# EXECUTIVE SUMMARY
# ---------------------------------------------------------
st.subheader("Executive Summary")

st.markdown(
    """
    The following summary combines the most important findings from
    the AutoScope used-car dataset.
    """
)

summary_col1, summary_col2 = st.columns(2)

with summary_col1:
    st.success(
        f"""
        **Ownership Insight**

        The **{highest_owner_type}** ownership category has the highest
        average listed price of approximately **₹{highest_average_price:,.2f}**.
        """
    )

    st.success(
        f"""
        **Age and Depreciation Insight**

        Cars aged **21–27 years** have an average price approximately
        **{depreciation_percentage:.1f}% lower** than cars aged 6–10 years.
        """
    )

    st.success(
        f"""
        **Transmission Insight**

        **{highest_transmission}** cars have the highest average listed
        price of approximately **₹{highest_transmission_price:,.2f}**.
        """
    )

with summary_col2:
    st.info(
        f"""
        **Location Insight**

        **{highest_price_location}** has the highest average listed car
        price of approximately **₹{highest_location_price:,.2f}**.
        """
    )

    st.info(
        f"""
        **Fuel Efficiency Insight**

        **{best_fuel_type}** vehicles provide the highest average mileage
        of approximately **{best_average_mileage:.2f} {best_mileage_unit}**.
        """
    )

    st.info(
        f"""
        **Seating Capacity Insight**

        Cars with **{highest_seat_capacity} seats** have the highest
        average listed price of approximately **₹{highest_seat_price:,.2f}**.
        """
    )

st.caption(
    "These findings are based on the available records in Cars_cleaned.csv "
    "and represent descriptive analysis rather than future price predictions."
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