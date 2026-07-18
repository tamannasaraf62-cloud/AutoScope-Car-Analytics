import streamlit as st
import pandas as pd


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Recommendations | AutoScope",
    page_icon="⭐",
    layout="wide"
)


# ---------------------------------------------------------
# LOAD DATASET
# ---------------------------------------------------------
@st.cache_data
def load_data():
    """
    Load the cleaned car dataset.

    @st.cache_data prevents Streamlit from repeatedly reading
    the CSV file whenever the user changes a preference.
    """

    data = pd.read_csv("Cars_cleaned.csv")

    # Remove unnecessary index column if it exists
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
    "Seats",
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
# NUMERIC DATA CLEANING
# ---------------------------------------------------------
numeric_columns = [
    "Year",
    "Kilometers_Driven",
    "Seats",
    "Price",
    "Mileage_value",
    "Engine_value",
    "Power_value",
    "Car_Age"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# Price is essential for applying the budget condition
df = df.dropna(subset=["Price"]).copy()


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------
st.title("⭐ Smart Car Recommendations")

st.markdown(
    """
    Tell AutoScope your essential requirements and main buying priority.
    The system will evaluate suitable cars and recommend the top choices
    from the available dataset.
    """
)

st.divider()


# ---------------------------------------------------------
# RECOMMENDATION PREFERENCES
# ---------------------------------------------------------
st.subheader("Choose Your Preferences")

st.caption(
    "Unlike Car Finder, this page does not display every matching car. "
    "It scores suitable cars and recommends the best three options."
)

recommendation_df = df.copy()


# ---------------------------------------------------------
# USER INPUTS
# ---------------------------------------------------------
preference_col1, preference_col2 = st.columns(2)

with preference_col1:

    minimum_dataset_price = float(
        recommendation_df["Price"].min()
    )

    maximum_dataset_price = float(
        recommendation_df["Price"].max()
    )

    median_dataset_price = float(
        recommendation_df["Price"].median()
    )

    maximum_budget = st.number_input(
        label="Maximum Budget",
        min_value=minimum_dataset_price,
        max_value=maximum_dataset_price,
        value=median_dataset_price,
        step=1.0,
        format="%.2f",
        help=(
            "Enter the highest listed price you are willing to consider. "
            "Price values use the same unit as Cars_cleaned.csv."
        )
    )

    main_priority = st.selectbox(
        label="What Is Your Main Priority?",
        options=[
            "Best Overall Value",
            "Best Mileage",
            "Newest Car",
            "Lowest Kilometers Driven",
            "Best Performance",
            "Family-Friendly"
        ],
        help=(
            "Your selected priority changes how AutoScope scores "
            "the eligible cars."
        )
    )


valid_seat_values = recommendation_df["Seats"].dropna()

if valid_seat_values.empty:
    st.error(
        "The Seats column does not contain valid values, so recommendations "
        "cannot be calculated."
    )
    st.stop()

minimum_available_seats = int(valid_seat_values.min())
maximum_available_seats = int(valid_seat_values.max())

default_seats = 5

if default_seats < minimum_available_seats:
    default_seats = minimum_available_seats

if default_seats > maximum_available_seats:
    default_seats = maximum_available_seats

minimum_seats = st.slider(
    label="Minimum Required Seats",
    min_value=minimum_available_seats,
    max_value=maximum_available_seats,
    value=default_seats,
    step=1
)


# ---------------------------------------------------------
# APPLY ESSENTIAL ELIGIBILITY CONDITIONS
# ---------------------------------------------------------
recommendation_df = recommendation_df[
    recommendation_df["Price"] <= maximum_budget
].copy()

recommendation_df = recommendation_df[
    recommendation_df["Seats"].fillna(0) >= minimum_seats
].copy()


# ---------------------------------------------------------
# ELIGIBLE CAR SUMMARY
# ---------------------------------------------------------
summary_col1, summary_col2, summary_col3 = st.columns(3)

with summary_col1:
    st.metric(
        label="Cars Considered",
        value=f"{len(recommendation_df):,}"
    )

with summary_col2:
    st.metric(
        label="Selected Priority",
        value=main_priority
    )

with summary_col3:
    st.metric(
        label="Maximum Budget",
        value=f"₹{maximum_budget:,.2f} Lakh"
    )


# ---------------------------------------------------------
# NORMALIZATION FUNCTION
# ---------------------------------------------------------
def normalize_series(series):
    """
    Convert a numeric series to values between 0 and 1.

    A value near 1 represents a stronger result for that feature.
    Missing values receive a neutral score of 0.
    """

    clean_series = pd.to_numeric(
        series,
        errors="coerce"
    )

    minimum_value = clean_series.min()
    maximum_value = clean_series.max()

    # Avoid division by zero when all values are identical
    if (
        pd.isna(minimum_value)
        or pd.isna(maximum_value)
        or maximum_value == minimum_value
    ):
        return pd.Series(
            0.5,
            index=series.index
        )

    normalized = (
        clean_series - minimum_value
    ) / (
        maximum_value - minimum_value
    )

    return normalized.fillna(0)


# ---------------------------------------------------------
# RECOMMENDATION ENGINE
# ---------------------------------------------------------
st.divider()
st.subheader("Top Personalized Recommendations")

if recommendation_df.empty:

    st.warning(
        "No cars match these requirements. Increase your maximum budget, "
        "reduce the minimum number of seats, or choose 'Any' for fuel "
        "and transmission."
    )

else:

    scored_df = recommendation_df.copy()

    # Higher normalized value means better for these columns
    scored_df["Mileage_Score"] = normalize_series(
        scored_df["Mileage_value"]
    )

    scored_df["Year_Score"] = normalize_series(
        scored_df["Year"]
    )

    scored_df["Power_Score"] = normalize_series(
        scored_df["Power_value"]
    )

    scored_df["Seats_Score"] = normalize_series(
        scored_df["Seats"]
    )

    # For price, age and kilometres, lower values are preferred.
    scored_df["Price_Score"] = 1 - normalize_series(
        scored_df["Price"]
    )

    scored_df["Age_Score"] = 1 - normalize_series(
        scored_df["Car_Age"]
    )

    scored_df["Kilometers_Score"] = 1 - normalize_series(
        scored_df["Kilometers_Driven"]
    )


    # -----------------------------------------------------
    # PRIORITY-BASED SCORING RULES
    # -----------------------------------------------------
    if main_priority == "Best Overall Value":

        scored_df["Recommendation_Score"] = (
            0.30 * scored_df["Price_Score"]
            + 0.25 * scored_df["Mileage_Score"]
            + 0.20 * scored_df["Age_Score"]
            + 0.15 * scored_df["Kilometers_Score"]
            + 0.10 * scored_df["Power_Score"]
        )

        recommendation_reason = (
            "balances affordable price, good mileage, lower age, "
            "lower usage and useful performance"
        )


    elif main_priority == "Best Mileage":

        scored_df["Recommendation_Score"] = (
            0.65 * scored_df["Mileage_Score"]
            + 0.15 * scored_df["Price_Score"]
            + 0.10 * scored_df["Age_Score"]
            + 0.10 * scored_df["Kilometers_Score"]
        )

        recommendation_reason = (
            "prioritizes higher mileage while still considering "
            "price, age and vehicle usage"
        )


    elif main_priority == "Newest Car":

        scored_df["Recommendation_Score"] = (
            0.55 * scored_df["Year_Score"]
            + 0.25 * scored_df["Age_Score"]
            + 0.10 * scored_df["Kilometers_Score"]
            + 0.10 * scored_df["Price_Score"]
        )

        recommendation_reason = (
            "prioritizes a newer manufacturing year and lower vehicle age"
        )


    elif main_priority == "Lowest Kilometers Driven":

        scored_df["Recommendation_Score"] = (
            0.60 * scored_df["Kilometers_Score"]
            + 0.20 * scored_df["Age_Score"]
            + 0.10 * scored_df["Price_Score"]
            + 0.10 * scored_df["Year_Score"]
        )

        recommendation_reason = (
            "prioritizes lower recorded kilometres and lower vehicle age"
        )


    elif main_priority == "Best Performance":

        scored_df["Recommendation_Score"] = (
            0.65 * scored_df["Power_Score"]
            + 0.15 * scored_df["Year_Score"]
            + 0.10 * scored_df["Age_Score"]
            + 0.10 * scored_df["Price_Score"]
        )

        recommendation_reason = (
            "prioritizes higher recorded power while considering "
            "year, age and price"
        )


    else:  # Family-Friendly

        scored_df["Recommendation_Score"] = (
            0.40 * scored_df["Seats_Score"]
            + 0.20 * scored_df["Mileage_Score"]
            + 0.15 * scored_df["Age_Score"]
            + 0.15 * scored_df["Price_Score"]
            + 0.10 * scored_df["Kilometers_Score"]
        )

        recommendation_reason = (
            "prioritizes seating capacity, mileage, affordability "
            "and practical vehicle condition"
        )


    # -----------------------------------------------------
    # SELECT TOP 3 DISTINCT CAR NAMES
    # -----------------------------------------------------
    top_recommendations = (
        scored_df.sort_values(
            by="Recommendation_Score",
            ascending=False
        )
        .drop_duplicates(
            subset=["Name"],
            keep="first"
        )
        .head(3)
        .reset_index(drop=True)
    )


    if top_recommendations.empty:

        st.warning(
            "Suitable cars were found, but there was not enough valid "
            "information to calculate recommendations."
        )

    else:

        st.info(
            f"These recommendations use **{main_priority}** as the main "
            f"decision factor. The scoring system {recommendation_reason}."
        )


        # -------------------------------------------------
        # DISPLAY TOP RECOMMENDATION CARDS
        # -------------------------------------------------
        recommendation_columns = st.columns(
            len(top_recommendations)
        )

        medal_labels = [
            "🥇 Best Match",
            "🥈 Second Match",
            "🥉 Third Match"
        ]

        for index, car in top_recommendations.iterrows():

            with recommendation_columns[index]:

                st.markdown(
                    f"### {medal_labels[index]}"
                )

                st.success(
                    f"**{car['Name']}**"
                )

                st.write(
                    f"**Company:** {car['Company_Name']}"
                )

                st.write(
                    f"**Model:** {car['Model_Name']}"
                )

                st.write(
                    f"**Location:** {car['Location']}"
                )

                st.write(
                    f"**Price:** ₹{car['Price']:,.2f} Lakh"
                )

                if pd.notna(car["Mileage_value"]):
                    mileage_unit = (
                        car["Mileage_unit"]
                        if pd.notna(car["Mileage_unit"])
                        else ""
                    )

                    st.write(
                        f"**Mileage:** "
                        f"{car['Mileage_value']:.2f} "
                        f"{mileage_unit}"
                    )

                else:
                    st.write(
                        "**Mileage:** Not Available"
                    )

                if pd.notna(car["Car_Age"]):
                    st.write(
                        f"**Car Age:** "
                        f"{int(car['Car_Age'])} years"
                    )

                else:
                    st.write(
                        "**Car Age:** Not Available"
                    )

                if pd.notna(car["Kilometers_Driven"]):
                    st.write(
                        f"**Kilometers Driven:** "
                        f"{car['Kilometers_Driven']:,.0f} km"
                    )

                else:
                    st.write(
                        "**Kilometers Driven:** "
                        "Not Available"
                    )

                st.write(
                    f"**Fuel Type:** {car['Fuel_Type']}"
                )

                st.write(
                    f"**Transmission:** "
                    f"{car['Transmission']}"
                )

                st.caption(
                    f"Recommendation score: "
                    f"{car['Recommendation_Score'] * 100:.1f}/100"
                )


        # -------------------------------------------------
        # EXPLAIN THE BEST MATCH
        # -------------------------------------------------
        best_car = top_recommendations.iloc[0]

        st.divider()
        st.subheader("Why This Is the Best Match")

        reason_points = []

        if main_priority == "Best Overall Value":
            reason_points = [
                f"Listed price: ₹{best_car['Price']:,.2f} lakh",
                (
                    f"Mileage: {best_car['Mileage_value']:.2f} "
                    f"{best_car['Mileage_unit']}"
                    if pd.notna(best_car["Mileage_value"])
                    else "Mileage information is unavailable"
                ),
                (
                    f"Car age: {int(best_car['Car_Age'])} years"
                    if pd.notna(best_car["Car_Age"])
                    else "Car-age information is unavailable"
                ),
                (
                    f"Kilometers driven: "
                    f"{best_car['Kilometers_Driven']:,.0f} km"
                    if pd.notna(best_car["Kilometers_Driven"])
                    else "Kilometres information is unavailable"
                )
            ]

        elif main_priority == "Best Mileage":
            reason_points = [
                (
                    f"Recorded mileage: "
                    f"{best_car['Mileage_value']:.2f} "
                    f"{best_car['Mileage_unit']}"
                    if pd.notna(best_car["Mileage_value"])
                    else "Mileage information is unavailable"
                ),
                f"Listed price remains within ₹{maximum_budget:,.2f}",
                f"Fuel type: {best_car['Fuel_Type']}"
            ]

        elif main_priority == "Newest Car":
            reason_points = [
                (
                    f"Manufacturing year: {int(best_car['Year'])}"
                    if pd.notna(best_car["Year"])
                    else "Manufacturing year is unavailable"
                ),
                (
                    f"Car age: {int(best_car['Car_Age'])} years"
                    if pd.notna(best_car["Car_Age"])
                    else "Car-age information is unavailable"
                ),
                f"Listed price: ₹{best_car['Price']:,.2f}"
            ]

        elif main_priority == "Lowest Kilometers Driven":
            reason_points = [
                (
                    f"Kilometers driven: "
                    f"{best_car['Kilometers_Driven']:,.0f} km"
                    if pd.notna(best_car["Kilometers_Driven"])
                    else "Kilometres information is unavailable"
                ),
                (
                    f"Car age: {int(best_car['Car_Age'])} years"
                    if pd.notna(best_car["Car_Age"])
                    else "Car-age information is unavailable"
                ),
                f"Listed price: ₹{best_car['Price']:,.2f}"
            ]

        elif main_priority == "Best Performance":
            reason_points = [
                (
                    f"Recorded power: "
                    f"{best_car['Power_value']:.2f} "
                    f"{best_car['Power_unit']}"
                    if pd.notna(best_car["Power_value"])
                    else "Power information is unavailable"
                ),
                (
                    f"Engine: {best_car['Engine_value']:.2f} "
                    f"{best_car['Engine_unit']}"
                    if pd.notna(best_car["Engine_value"])
                    else "Engine information is unavailable"
                ),
                f"Listed price: ₹{best_car['Price']:,.2f}"
            ]

        else:
            reason_points = [
                (
                    f"Seating capacity: {int(best_car['Seats'])} seats"
                    if pd.notna(best_car["Seats"])
                    else "Seating information is unavailable"
                ),
                (
                    f"Mileage: {best_car['Mileage_value']:.2f} "
                    f"{best_car['Mileage_unit']}"
                    if pd.notna(best_car["Mileage_value"])
                    else "Mileage information is unavailable"
                ),
                f"Listed price: ₹{best_car['Price']:,.2f}",
                (
                    f"Car age: {int(best_car['Car_Age'])} years"
                    if pd.notna(best_car["Car_Age"])
                    else "Car-age information is unavailable"
                )
            ]

        reason_text = "\n".join(
            f"- {point}"
            for point in reason_points
        )

        st.success(
            f"""
**{best_car['Name']}** is ranked first for **{main_priority}**
because it achieved the strongest combined score among cars matching
your essential requirements.

{reason_text}
"""
        )


        # -------------------------------------------------
        # COMPACT RECOMMENDATION TABLE
        # -------------------------------------------------
        st.divider()
        st.subheader("Recommendation Summary")

        summary_columns = [
            "Name",
            "Company_Name",
            "Model_Name",
            "Location",
            "Price",
            "Mileage_value",
            "Fuel_Type",
            "Transmission",
            "Seats",
            "Car_Age",
            "Kilometers_Driven",
            "Recommendation_Score"
        ]

        recommendation_summary = top_recommendations[
            summary_columns
        ].copy()

        recommendation_summary.insert(
            0,
            "Rank",
            range(1, len(recommendation_summary) + 1)
        )

        recommendation_summary = recommendation_summary.rename(
            columns={
                "Name": "Car Name",
                "Company_Name": "Company",
                "Model_Name": "Model",
                "Price": "Price",
                "Mileage_value": "Mileage",
                "Fuel_Type": "Fuel Type",
                "Transmission": "Transmission",
                "Seats": "Seats",
                "Car_Age": "Car Age",
                "Kilometers_Driven": "Kilometers Driven",
                "Recommendation_Score": "Match Score"
            }
        )

        recommendation_summary["Price"] = (
            recommendation_summary["Price"]
            .apply(lambda value: f"₹{value:,.2f} Lakh")
        )

        recommendation_summary["Mileage"] = (
            recommendation_summary["Mileage"]
            .apply(
                lambda value: (
                    f"{value:.2f}"
                    if pd.notna(value)
                    else "Not Available"
                )
            )
        )

        recommendation_summary["Car Age"] = (
            recommendation_summary["Car Age"]
            .apply(
                lambda value: (
                    f"{int(value)} years"
                    if pd.notna(value)
                    else "Not Available"
                )
            )
        )

        recommendation_summary["Kilometers Driven"] = (
            recommendation_summary["Kilometers Driven"]
            .apply(
                lambda value: (
                    f"{value:,.0f} km"
                    if pd.notna(value)
                    else "Not Available"
                )
            )
        )

        recommendation_summary["Match Score"] = (
            recommendation_summary["Match Score"]
            .apply(lambda value: f"{value * 100:.1f}/100")
        )

        st.dataframe(
            recommendation_summary,
            use_container_width=True,
            hide_index=True
        )


# ---------------------------------------------------------
# PAGE NOTE
# ---------------------------------------------------------
st.caption(
    "Recommendations are generated using transparent rule-based scoring "
    "from Cars_cleaned.csv. They are descriptive suggestions and do not "
    "represent current market availability, mechanical inspection, or "
    "financial advice."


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