import streamlit as st
import pandas as pd


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Car Finder | AutoScope",
    page_icon="🔎",
    layout="wide"
)


# ---------------------------------------------------------
# LOAD DATASET
# ---------------------------------------------------------
@st.cache_data
def load_data():
    """
    Load the cleaned car dataset.

    Streamlit caches the dataset so that the CSV file is not
    unnecessarily loaded again after every user interaction.
    """

    data = pd.read_csv("Cars_cleaned.csv")

    # Remove unnecessary index column if present
    if "Unnamed: 0" in data.columns:
        data = data.drop(columns=["Unnamed: 0"])

    return data


try:
    df = load_data()

except FileNotFoundError:
    st.error(
        "Cars_cleaned.csv was not found. Please keep it inside "
        "the main AutoScope project folder."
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
    "Price",
    "Mileage_value",
    "Mileage_unit",
    "Car_Age",
    "Company_Name",
    "Model_Name"
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        "The following required columns are missing from the dataset: "
        + ", ".join(missing_columns)
    )
    st.stop()


# ---------------------------------------------------------
# DATA TYPE CLEANING
# ---------------------------------------------------------
numeric_columns = [
    "Price",
    "Year",
    "Kilometers_Driven",
    "Mileage_value",
    "Car_Age"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# Remove records without a valid price
df = df.dropna(subset=["Price"]).copy()


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------
st.title("🔎 Smart Car Finder")

st.markdown(
    """
    Find suitable cars according to your budget, preferred company,
    fuel type, transmission, location, mileage and maximum vehicle age.
    """
)

st.divider()


# ---------------------------------------------------------
# CREATE TEMPORARY FILTERED DATAFRAME
# ---------------------------------------------------------
filtered_df = df.copy()


# ---------------------------------------------------------
# SEARCH PREFERENCES
# ---------------------------------------------------------
st.subheader("Search Preferences")

st.caption(
    "Choose only the preferences that matter to you. Leaving a "
    "selection empty will include all available options."
)


# ---------------------------------------------------------
# FILTER 1: BUDGET RANGE
# ---------------------------------------------------------
minimum_price = float(df["Price"].min())
maximum_price = float(df["Price"].max())

price_difference = maximum_price - minimum_price

# Create a practical slider step
price_step = max(
    round(price_difference / 100, 2),
    1.0
)

selected_price_range = st.slider(
    label="Select Your Budget Range",
    min_value=minimum_price,
    max_value=maximum_price,
    value=(minimum_price, maximum_price),
    step=price_step,
    format="₹%.2f"
)

selected_minimum_price = selected_price_range[0]
selected_maximum_price = selected_price_range[1]

filtered_df = filtered_df[
    (filtered_df["Price"] >= selected_minimum_price)
    & (filtered_df["Price"] <= selected_maximum_price)
]


# ---------------------------------------------------------
# FILTERS 2–5: CATEGORICAL FILTERS
# ---------------------------------------------------------
filter_col1, filter_col2 = st.columns(2)

with filter_col1:

    # Company filter
    company_options = sorted(
        filtered_df["Company_Name"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    selected_companies = st.multiselect(
        label="Select Company",
        options=company_options,
        placeholder="All companies"
    )

    if selected_companies:
        filtered_df = filtered_df[
            filtered_df["Company_Name"].isin(selected_companies)
        ]

    # Transmission filter
    transmission_options = sorted(
        filtered_df["Transmission"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    selected_transmissions = st.multiselect(
        label="Select Transmission",
        options=transmission_options,
        placeholder="All transmission types"
    )

    if selected_transmissions:
        filtered_df = filtered_df[
            filtered_df["Transmission"].isin(selected_transmissions)
        ]


with filter_col2:

    # Fuel type filter
    fuel_type_options = sorted(
        filtered_df["Fuel_Type"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    selected_fuel_types = st.multiselect(
        label="Select Fuel Type",
        options=fuel_type_options,
        placeholder="All fuel types"
    )

    if selected_fuel_types:
        filtered_df = filtered_df[
            filtered_df["Fuel_Type"].isin(selected_fuel_types)
        ]

    # Location filter
    location_options = sorted(
        filtered_df["Location"]
        .dropna()
        .astype(str)
        .unique()
        .tolist()
    )

    selected_locations = st.multiselect(
        label="Select Location",
        options=location_options,
        placeholder="All locations"
    )

    if selected_locations:
        filtered_df = filtered_df[
            filtered_df["Location"].isin(selected_locations)
        ]


# ---------------------------------------------------------
# FILTERS 6–7: MILEAGE AND CAR AGE
# ---------------------------------------------------------
range_col1, range_col2 = st.columns(2)

with range_col1:

    valid_mileage_values = (
        filtered_df["Mileage_value"]
        .dropna()
    )

    if not valid_mileage_values.empty:

        minimum_available_mileage = float(
            valid_mileage_values.min()
        )

        maximum_available_mileage = float(
            valid_mileage_values.max()
        )

        selected_minimum_mileage = st.slider(
            label="Minimum Required Mileage",
            min_value=minimum_available_mileage,
            max_value=maximum_available_mileage,
            value=minimum_available_mileage,
            step=0.1,
            format="%.1f"
        )

        filtered_df = filtered_df[
            filtered_df["Mileage_value"].fillna(-1)
            >= selected_minimum_mileage
        ]

    else:
        selected_minimum_mileage = None

        st.info(
            "Mileage selection is unavailable for the current filters."
        )


with range_col2:

    valid_age_values = (
        filtered_df["Car_Age"]
        .dropna()
    )

    if not valid_age_values.empty:

        minimum_available_age = int(
            valid_age_values.min()
        )

        maximum_available_age = int(
            valid_age_values.max()
        )

        selected_maximum_age = st.slider(
            label="Maximum Car Age",
            min_value=minimum_available_age,
            max_value=maximum_available_age,
            value=maximum_available_age,
            step=1,
            format="%d years"
        )

        filtered_df = filtered_df[
            filtered_df["Car_Age"].fillna(
                maximum_available_age + 1
            )
            <= selected_maximum_age
        ]

    else:
        selected_maximum_age = None

        st.info(
            "Car-age selection is unavailable for the current filters."
        )


# ---------------------------------------------------------
# SORTING CONTROL
# ---------------------------------------------------------
st.markdown("#### Sort Matching Cars")

sort_col1, sort_col2 = st.columns(2)

with sort_col1:
    sort_option = st.selectbox(
        label="Sort Results By",
        options=[
            "Price",
            "Mileage",
            "Manufacturing Year",
            "Kilometers Driven",
            "Car Age"
        ]
    )

with sort_col2:
    sort_order = st.radio(
        label="Sort Order",
        options=[
            "Ascending",
            "Descending"
        ],
        horizontal=True
    )


sort_column_mapping = {
    "Price": "Price",
    "Mileage": "Mileage_value",
    "Manufacturing Year": "Year",
    "Kilometers Driven": "Kilometers_Driven",
    "Car Age": "Car_Age"
}

selected_sort_column = sort_column_mapping[sort_option]

ascending_order = sort_order == "Ascending"

filtered_df = filtered_df.sort_values(
    by=selected_sort_column,
    ascending=ascending_order,
    na_position="last"
)


# ---------------------------------------------------------
# RESULTS SUMMARY
# ---------------------------------------------------------
st.divider()
st.subheader("Matching Cars")

total_matching_cars = len(filtered_df)

result_col1, result_col2, result_col3 = st.columns(3)

with result_col1:
    st.metric(
        label="Matching Cars",
        value=f"{total_matching_cars:,}"
    )

with result_col2:

    if total_matching_cars > 0:
        average_matching_price = filtered_df["Price"].mean()

        st.metric(
            label="Average Matching Price",
            value=f"₹{average_matching_price:,.2f}"
        )

    else:
        st.metric(
            label="Average Matching Price",
            value="Not Available"
        )

with result_col3:

    if total_matching_cars > 0:
        average_matching_mileage = (
            filtered_df["Mileage_value"].mean()
        )

        if pd.notna(average_matching_mileage):
            st.metric(
                label="Average Mileage",
                value=f"{average_matching_mileage:.2f}"
            )
        else:
            st.metric(
                label="Average Mileage",
                value="Not Available"
            )

    else:
        st.metric(
            label="Average Mileage",
            value="Not Available"
        )


# ---------------------------------------------------------
# DISPLAY MATCHING RESULTS
# ---------------------------------------------------------
if filtered_df.empty:

    st.warning(
        "No cars match the selected preferences. Try increasing your "
        "budget or removing one or more filters."
    )

else:

    st.success(
        f"{total_matching_cars:,} cars match your selected preferences."
    )

    result_columns = [
        "Name",
        "Company_Name",
        "Model_Name",
        "Location",
        "Year",
        "Car_Age",
        "Fuel_Type",
        "Transmission",
        "Owner_Type",
        "Kilometers_Driven",
        "Mileage_value",
        "Mileage_unit",
        "Price"
    ]

    car_results = filtered_df[result_columns].copy()

    car_results = car_results.rename(
        columns={
            "Name": "Car Name",
            "Company_Name": "Company",
            "Model_Name": "Model",
            "Location": "Location",
            "Year": "Year",
            "Car_Age": "Car Age",
            "Fuel_Type": "Fuel Type",
            "Transmission": "Transmission",
            "Owner_Type": "Owner Type",
            "Kilometers_Driven": "Kilometers Driven",
            "Mileage_value": "Mileage",
            "Mileage_unit": "Mileage Unit",
            "Price": "Price"
        }
    )

    # Combine mileage value and unit
    car_results["Mileage"] = car_results.apply(
        lambda row: (
            f"{row['Mileage']:.2f} {row['Mileage Unit']}"
            if pd.notna(row["Mileage"])
            and pd.notna(row["Mileage Unit"])
            else "Not Available"
        ),
        axis=1
    )

    car_results = car_results.drop(
        columns=["Mileage Unit"]
    )

    # Format car age
    car_results["Car Age"] = car_results[
        "Car Age"
    ].apply(
        lambda age: (
            f"{int(age)} years"
            if pd.notna(age)
            else "Not Available"
        )
    )

    # Format kilometres driven
    car_results["Kilometers Driven"] = car_results[
        "Kilometers Driven"
    ].apply(
        lambda value: (
            f"{value:,.0f} km"
            if pd.notna(value)
            else "Not Available"
        )
    )

    # Format price
    car_results["Price"] = car_results[
        "Price"
    ].apply(
        lambda price: f"₹{price:,.2f}"
    )

    st.dataframe(
        car_results,
        use_container_width=True,
        hide_index=True,
        height=500
    )


    # -----------------------------------------------------
    # DOWNLOAD FILTERED RESULTS
    # -----------------------------------------------------
    csv_data = filtered_df[result_columns].to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Matching Cars as CSV",
        data=csv_data,
        file_name="AutoScope_Car_Finder_Results.csv",
        mime="text/csv",
        use_container_width=True
    )


# ---------------------------------------------------------
# PAGE NOTE
# ---------------------------------------------------------
st.caption(
    "Search results are based on the records available in "
    "Cars_cleaned.csv. Prices and vehicle details are descriptive "
    "dataset values and may not represent current market listings."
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