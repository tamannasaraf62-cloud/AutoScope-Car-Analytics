import streamlit as st
import pandas as pd


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Car Comparison | AutoScope",
    page_icon="⚖️",
    layout="wide"
)


# ---------------------------------------------------------
# LOAD DATASET
# ---------------------------------------------------------
@st.cache_data
def load_data():
    """
    Loads the cleaned car dataset and removes the unnecessary
    index column if it exists.
    """

    data = pd.read_csv("Cars_cleaned.csv")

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
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        "The following required columns are missing: "
        + ", ".join(missing_columns)
    )
    st.stop()


# ---------------------------------------------------------
# PAGE HEADER
# ---------------------------------------------------------
st.title("⚖️ Car Comparison")

st.markdown(
    """
    Select cars from the AutoScope dataset and compare their
    specifications, performance details, and listed prices side by side.
    """
)

st.divider()

# ---------------------------------------------------------
# CAR SELECTION CONTROLS
# ---------------------------------------------------------
st.subheader("Select Cars to Compare")

# Create a working copy for comparison
comparison_df = df.copy().reset_index(drop=True)

# Create a unique internal ID for every dataset row
comparison_df["Car_ID"] = comparison_df.index

# Create a readable label for each car
comparison_df["Car_Label"] = comparison_df.apply(
    lambda row: (
        f"{row['Name']} ({int(row['Year'])})"
        if pd.notna(row["Year"])
        else row["Name"]
    ),
    axis=1
)

car_options = comparison_df["Car_ID"].tolist()

selection_col1, selection_col2 = st.columns(2)

with selection_col1:
    selected_car_1_id = st.selectbox(
        label="Select Car 1",
        options=car_options,
        format_func=lambda car_id: comparison_df.loc[
            comparison_df["Car_ID"] == car_id,
            "Car_Label"
        ].iloc[0],
        key="selected_car_1"
    )

with selection_col2:
    default_second_index = 1 if len(car_options) > 1 else 0

    selected_car_2_id = st.selectbox(
        label="Select Car 2",
        options=car_options,
        index=default_second_index,
        format_func=lambda car_id: comparison_df.loc[
            comparison_df["Car_ID"] == car_id,
            "Car_Label"
        ].iloc[0],
        key="selected_car_2"
    )

# Retrieve complete rows for the selected cars
selected_car_1 = comparison_df.loc[
    comparison_df["Car_ID"] == selected_car_1_id
].iloc[0]

selected_car_2 = comparison_df.loc[
    comparison_df["Car_ID"] == selected_car_2_id
].iloc[0]

# Prevent comparison of the exact same dataset row
if selected_car_1_id == selected_car_2_id:
    st.warning(
        "You selected the same car in both boxes. "
        "Please choose two different cars for comparison."
    )
else:
    st.success(
        f"Ready to compare {selected_car_1['Name']} with "
        f"{selected_car_2['Name']}."
    )

# ---------------------------------------------------------
# COLOURED QUICK COMPARISON SUMMARY
# ---------------------------------------------------------
st.divider()
st.subheader("🏆 Quick Comparison Summary")


def get_winner(
    value_1,
    value_2,
    car_1_name,
    car_2_name,
    higher_is_better=True
):
    """
    Compare two numeric values and return the winning car name.

    higher_is_better=True:
        Higher value wins.

    higher_is_better=False:
        Lower value wins.
    """

    if pd.isna(value_1) or pd.isna(value_2):
        return "Not Available"

    if value_1 == value_2:
        return "Tie"

    if higher_is_better:
        return car_1_name if value_1 > value_2 else car_2_name

    return car_1_name if value_1 < value_2 else car_2_name


car_1_name = str(selected_car_1["Name"])
car_2_name = str(selected_car_2["Name"])


# Compare important buying factors
comparison_results = [
    {
        "category": "Lower Price",
        "winner": get_winner(
            selected_car_1["Price"],
            selected_car_2["Price"],
            car_1_name,
            car_2_name,
            higher_is_better=False
        ),
        "car_1_value": f"₹{selected_car_1['Price']:,.2f}",
        "car_2_value": f"₹{selected_car_2['Price']:,.2f}"
    },
    {
        "category": "Higher Mileage",
        "winner": get_winner(
            selected_car_1["Mileage_value"],
            selected_car_2["Mileage_value"],
            car_1_name,
            car_2_name,
            higher_is_better=True
        ),
        "car_1_value": (
            f"{selected_car_1['Mileage_value']:.2f} "
            f"{selected_car_1['Mileage_unit']}"
            if pd.notna(selected_car_1["Mileage_value"])
            else "Not Available"
        ),
        "car_2_value": (
            f"{selected_car_2['Mileage_value']:.2f} "
            f"{selected_car_2['Mileage_unit']}"
            if pd.notna(selected_car_2["Mileage_value"])
            else "Not Available"
        )
    },
    {
        "category": "Newer Model Year",
        "winner": get_winner(
            selected_car_1["Year"],
            selected_car_2["Year"],
            car_1_name,
            car_2_name,
            higher_is_better=True
        ),
        "car_1_value": (
            str(int(selected_car_1["Year"]))
            if pd.notna(selected_car_1["Year"])
            else "Not Available"
        ),
        "car_2_value": (
            str(int(selected_car_2["Year"]))
            if pd.notna(selected_car_2["Year"])
            else "Not Available"
        )
    },
    {
        "category": "Lower Kilometers Driven",
        "winner": get_winner(
            selected_car_1["Kilometers_Driven"],
            selected_car_2["Kilometers_Driven"],
            car_1_name,
            car_2_name,
            higher_is_better=False
        ),
        "car_1_value": (
            f"{selected_car_1['Kilometers_Driven']:,.0f} km"
            if pd.notna(selected_car_1["Kilometers_Driven"])
            else "Not Available"
        ),
        "car_2_value": (
            f"{selected_car_2['Kilometers_Driven']:,.0f} km"
            if pd.notna(selected_car_2["Kilometers_Driven"])
            else "Not Available"
        )
    },
    {
        "category": "Lower Car Age",
        "winner": get_winner(
            selected_car_1["Car_Age"],
            selected_car_2["Car_Age"],
            car_1_name,
            car_2_name,
            higher_is_better=False
        ),
        "car_1_value": (
            f"{int(selected_car_1['Car_Age'])} years"
            if pd.notna(selected_car_1["Car_Age"])
            else "Not Available"
        ),
        "car_2_value": (
            f"{int(selected_car_2['Car_Age'])} years"
            if pd.notna(selected_car_2["Car_Age"])
            else "Not Available"
        )
    }
]


# Count category wins
car_1_wins = sum(
    result["winner"] == car_1_name
    for result in comparison_results
)

car_2_wins = sum(
    result["winner"] == car_2_name
    for result in comparison_results
)

ties = sum(
    result["winner"] == "Tie"
    for result in comparison_results
)


# Display score cards
score_col1, score_col2, score_col3 = st.columns(3)

with score_col1:
    st.metric(
        label=f"{car_1_name} Wins",
        value=car_1_wins
    )

with score_col2:
    st.metric(
        label=f"{car_2_name} Wins",
        value=car_2_wins
    )

with score_col3:
    st.metric(
        label="Tied Categories",
        value=ties
    )


# Display coloured comparison cards
# ---------------------------------------------------------
# DISPLAY COMPARISON WINNERS
# ---------------------------------------------------------

st.markdown("### 🏅 Category Winners")

col1, col2 = st.columns(2)

for index, result in enumerate(comparison_results):

    category = result["category"]
    winner = result["winner"]

    if winner == "Tie":

        message = f"""
**{category}**

🤝 Tie
"""

    elif winner == "Not Available":

        message = f"""
**{category}**

⚠️ Not Available
"""

    else:

        message = f"""
**{category}**

🏆 **Winner:** {winner}
"""

    if index % 2 == 0:

        with col1:
            st.success(message)

    else:

        with col2:
            st.success(message)
# Display overall result
if car_1_wins > car_2_wins:
    st.success(
        f"🏆 **Overall result:** {car_1_name} wins "
        f"{car_1_wins} out of {len(comparison_results)} categories."
    )

elif car_2_wins > car_1_wins:
    st.success(
        f"🏆 **Overall result:** {car_2_name} wins "
        f"{car_2_wins} out of {len(comparison_results)} categories."
    )

else:
    st.info(
        "🤝 **Overall result:** Both cars perform equally across "
        "the selected comparison categories."
    )

    # ---------------------------------------------------------
# CAR COMPARISON TABLE
# ---------------------------------------------------------

if selected_car_1_id != selected_car_2_id:

    st.divider()

    st.subheader("Side-by-Side Comparison")

    comparison_table = pd.DataFrame({

        "Feature": [

            "Company",

            "Model",

            "Location",

            "Manufacturing Year",

            "Price",

            "Fuel Type",

            "Transmission",

            "Owner Type",

            "Mileage",

            "Engine",

            "Power",

            "Seats",

            "Number of Doors",

            "Kilometers Driven",

            "Car Age"

        ],

        selected_car_1["Name"]: [

            selected_car_1["Company_Name"],

            selected_car_1["Model_Name"],

            selected_car_1["Location"],

            selected_car_1["Year"],

            f"₹{selected_car_1['Price']:,.2f}",

            selected_car_1["Fuel_Type"],

            selected_car_1["Transmission"],

            selected_car_1["Owner_Type"],

            f"{selected_car_1['Mileage_value']} {selected_car_1['Mileage_unit']}",

            f"{selected_car_1['Engine_value']} {selected_car_1['Engine_unit']}",

            f"{selected_car_1['Power_value']} {selected_car_1['Power_unit']}",

            selected_car_1["Seats"],

            selected_car_1["No. of Doors"],

            f"{selected_car_1['Kilometers_Driven']:,}",

            f"{selected_car_1['Car_Age']} Years"

        ],

        selected_car_2["Name"]: [

            selected_car_2["Company_Name"],

            selected_car_2["Model_Name"],

            selected_car_2["Location"],

            selected_car_2["Year"],

            f"₹{selected_car_2['Price']:,.2f}",

            selected_car_2["Fuel_Type"],

            selected_car_2["Transmission"],

            selected_car_2["Owner_Type"],

            f"{selected_car_2['Mileage_value']} {selected_car_2['Mileage_unit']}",

            f"{selected_car_2['Engine_value']} {selected_car_2['Engine_unit']}",

            f"{selected_car_2['Power_value']} {selected_car_2['Power_unit']}",

            selected_car_2["Seats"],

            selected_car_2["No. of Doors"],

            f"{selected_car_2['Kilometers_Driven']:,}",

            f"{selected_car_2['Car_Age']} Years"

        ]

    })

    st.dataframe(
        comparison_table,
        use_container_width=True,
        hide_index=True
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