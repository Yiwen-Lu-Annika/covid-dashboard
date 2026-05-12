import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="COVID-19 Country Dashboard", layout="wide")

st.title("COVID-19 Country Dashboard")
st.write(
    "This app uses the Johns Hopkins CSSE COVID-19 time-series data to display "
    "confirmed cases or deaths for user-selected countries."
)

st.info(
    "Note: The CSSEGISandData COVID-19 repository was archived in March 2023, "
    "so this app shows historical COVID-19 data rather than current daily updates."
)

CONFIRMED_URL = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_confirmed_global.csv"
DEATHS_URL = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_deaths_global.csv"


@st.cache_data
def load_data(url):
    df = pd.read_csv(url)
    date_cols = df.columns[4:]
    long_df = df.melt(
        id_vars=["Province/State", "Country/Region", "Lat", "Long"],
        value_vars=date_cols,
        var_name="Date",
        value_name="Count"
    )
    long_df["Date"] = pd.to_datetime(long_df["Date"])
    country_df = (
        long_df
        .groupby(["Country/Region", "Date"], as_index=False)["Count"]
        .sum()
    )
    return country_df


data_choice = st.sidebar.selectbox(
    "Select data type:",
    ["Confirmed cases", "Deaths"]
)
if data_choice == "Confirmed cases":
    df = load_data(CONFIRMED_URL)
else:
    df = load_data(DEATHS_URL)
all_countries = sorted(df["Country/Region"].unique())
selected_countries = st.sidebar.multiselect(
    "Select countries:",
    all_countries,
    default=["US", "China", "Italy"]
)
count_type = st.sidebar.radio(
    "Select count type:",
    ["Cumulative", "Daily"]
)

if selected_countries:
    plot_df = df[df["Country/Region"].isin(selected_countries)].copy()
    if count_type == "Daily":
        plot_df["Count"] = (
            plot_df
            .sort_values("Date")
            .groupby("Country/Region")["Count"]
            .diff()
            .fillna(0)
        )
        plot_df["Count"] = plot_df["Count"].clip(lower=0)

    fig = px.line(
        plot_df,
        x="Date",
        y="Count",
        color="Country/Region",
        title=f"{count_type} {data_choice} by Country",
        labels={
            "Count": f"{count_type} {data_choice}",
            "Country/Region": "Country"
        }
    )

    fig.update_layout(
        xaxis_title="Date",
        yaxis_title=f"{count_type} {data_choice}",
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)
    st.subheader("Data Preview")
    st.dataframe(plot_df.head(20))
    st.subheader("Summary")
    latest_date = plot_df["Date"].max()
    latest_df = plot_df[plot_df["Date"] == latest_date]
    st.write(f"Latest date in selected data: **{latest_date.date()}**")
    st.dataframe(
        latest_df[["Country/Region", "Count"]]
        .rename(columns={"Country/Region": "Country"})
        .sort_values("Count", ascending=False)
    )
else:
    st.warning("Please select at least one country from the sidebar.")