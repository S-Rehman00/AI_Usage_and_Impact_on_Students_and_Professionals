from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st


DATA_FILE = Path(__file__).with_name(
    "AI_Usage_and_Impact_on_Students_and_Professionals.csv"
)

NUMERIC_COLUMNS = (
    "Age",
    "Monthly_Income",
    "AI_Usage_Hours_Per_Day",
    "Monthly_AI_Cost",
    "Productivity_Score",
    "Accuracy_Rating",
    "Satisfaction_Score",
    "Time_Saved_Hours_Per_Week",
    "Work_or_Study_Hours_Per_Day",
)

REQUIRED_COLUMNS = {
    "User_Type",
    "Country",
    "AI_Tool",
    "AI_Purpose",
    "Would_Recommend",
    *NUMERIC_COLUMNS,
}


@st.cache_data(show_spinner=False)
def load_data(csv_bytes: bytes) -> pd.DataFrame:
    data = pd.read_csv(BytesIO(csv_bytes), encoding="utf-8-sig")
    missing_columns = REQUIRED_COLUMNS.difference(data.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"The CSV is missing required columns: {missing}")

    for column in NUMERIC_COLUMNS:
        number_text = data[column].astype("string").str.extract(
            r"([-+]?(?:\d+(?:\.\d*)?|\.\d+))",
            expand=False,
        )
        data[column] = pd.to_numeric(number_text, errors="coerce")

    category_columns = (
        "User_Type",
        "Country",
        "AI_Tool",
        "AI_Purpose",
        "Would_Recommend",
    )
    for column in category_columns:
        data[column] = (
            data[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
            .fillna("Unknown")
        )

    user_type_names = {"student": "Student", "professional": "Professional"}
    data["User_Type"] = (
        data["User_Type"].str.casefold().map(user_type_names).fillna(data["User_Type"])
    )
    country_names = {
        "australia": "Australia",
        "brazil": "Brazil",
        "canada": "Canada",
        "france": "France",
        "germany": "Germany",
        "india": "India",
        "kenya": "Kenya",
        "nigeria": "Nigeria",
        "pakistan": "Pakistan",
        "philippines": "Philippines",
        "u.k.": "United Kingdom",
        "united kingdom": "United Kingdom",
        "united states": "United States",
        "united states of america": "United States",
    }
    data["Country"] = (
        data["Country"]
        .str.casefold()
        .map(country_names)
        .fillna(data["Country"].str.title())
    )
    tool_names = {
        "chat gpt": "ChatGPT",
        "chatgpt": "ChatGPT",
        "claude": "Claude",
        "copilot": "Microsoft Copilot",
        "deepseek": "DeepSeek",
        "gemini": "Google Gemini",
        "google gemini": "Google Gemini",
        "grammarly": "Grammarly",
        "meta ai": "Meta AI",
        "microsoft copilot": "Microsoft Copilot",
        "perplexity ai": "Perplexity AI",
    }
    data["AI_Tool"] = (
        data["AI_Tool"]
        .str.casefold()
        .map(tool_names)
        .fillna(data["AI_Tool"].str.title())
    )
    data["AI_Purpose"] = data["AI_Purpose"].str.title()
    data["Would_Recommend"] = data["Would_Recommend"].str.capitalize()
    return data


def main() -> None:
    st.set_page_config(
        page_title="AI Usage & Impact Dashboard",
        page_icon="📊",
        layout="wide",
    )
    st.title("AI Usage & Impact Dashboard")
    st.caption(
        "Explore how students and professionals use AI tools and how they rate "
        "their impact."
    )

    with st.sidebar:
        st.header("Dashboard filters")
        uploaded_file = st.file_uploader("Upload a CSV", type="csv")

    try:
        csv_bytes = (
            uploaded_file.getvalue()
            if uploaded_file is not None
            else DATA_FILE.read_bytes()
        )
        data = load_data(csv_bytes)
    except FileNotFoundError:
        st.error(f"Could not find the data file: {DATA_FILE.name}")
        st.stop()
    except (OSError, UnicodeDecodeError, pd.errors.ParserError, ValueError) as error:
        st.error(f"Unable to load the CSV: {error}")
        st.stop()

    with st.sidebar:
        user_types = ["All"] + sorted(data["User_Type"].unique().tolist())
        selected_user_type = st.selectbox("User type", user_types)

        countries = sorted(data["Country"].unique().tolist())
        selected_countries = st.multiselect(
            "Countries",
            countries,
            default=countries,
        )

        tools = sorted(data["AI_Tool"].unique().tolist())
        selected_tools = st.multiselect("AI tools", tools, default=tools)

        ages = data["Age"].dropna()
        if not ages.empty:
            min_age, max_age = int(ages.min()), int(ages.max())
            selected_ages = st.slider(
                "Age range",
                min_value=min_age,
                max_value=max_age,
                value=(min_age, max_age),
            )
        else:
            selected_ages = None

    filtered = data
    if selected_user_type != "All":
        filtered = filtered[filtered["User_Type"] == selected_user_type]
    filtered = filtered[filtered["Country"].isin(selected_countries)]
    filtered = filtered[filtered["AI_Tool"].isin(selected_tools)]
    if selected_ages is not None and selected_ages != (min_age, max_age):
        filtered = filtered[
            filtered["Age"].between(selected_ages[0], selected_ages[1])
        ]

    if filtered.empty:
        st.info("No records match these filters. Try changing your selections.")
        st.stop()

    recommended = filtered["Would_Recommend"].eq("Yes")
    recommendation_count = filtered["Would_Recommend"].isin(
        ["Yes", "No", "Maybe"]
    ).sum()
    recommendation_rate = (
        f"{recommended.sum() / recommendation_count:.0%}"
        if recommendation_count
        else "—"
    )

    metric_columns = st.columns(4)
    metric_columns[0].metric("Respondents", f"{len(filtered):,}")
    metric_columns[1].metric(
        "Avg. AI use / day",
        f"{filtered['AI_Usage_Hours_Per_Day'].mean():.1f} hrs"
        if filtered["AI_Usage_Hours_Per_Day"].notna().any()
        else "—",
    )
    metric_columns[2].metric(
        "Avg. productivity",
        f"{filtered['Productivity_Score'].mean():.1f} / 10"
        if filtered["Productivity_Score"].notna().any()
        else "—",
    )
    metric_columns[3].metric("Recommend AI", recommendation_rate)

    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("Respondents by user type")
        user_type_counts = filtered["User_Type"].value_counts().rename("Respondents")
        st.bar_chart(user_type_counts, horizontal=True, height=260)

        st.subheader("Most-used AI tools")
        tool_counts = (
            filtered.loc[filtered["AI_Tool"] != "Unknown", "AI_Tool"]
            .value_counts()
            .head(10)
            .rename("Respondents")
        )
        if tool_counts.empty:
            st.caption("No AI tool data is available for this selection.")
        else:
            st.bar_chart(tool_counts, horizontal=True, height=320)

    with right:
        st.subheader("Main AI purposes")
        purpose_counts = (
            filtered.loc[filtered["AI_Purpose"] != "Unknown", "AI_Purpose"]
            .value_counts()
            .head(10)
            .rename("Respondents")
        )
        if purpose_counts.empty:
            st.caption("No purpose data is available for this selection.")
        else:
            st.bar_chart(purpose_counts, horizontal=True, height=320)

        st.subheader("Would respondents recommend AI?")
        recommendation_counts = (
            filtered["Would_Recommend"]
            .value_counts()
            .reindex(["Yes", "Maybe", "No", "Unknown"], fill_value=0)
            .rename("Respondents")
        )
        st.bar_chart(recommendation_counts, horizontal=True, height=220)

    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("Daily AI use vs. productivity")
        scatter_data = filtered.dropna(
            subset=["AI_Usage_Hours_Per_Day", "Productivity_Score"]
        )
        if scatter_data.empty:
            st.caption("Not enough complete data to show this relationship.")
        else:
            st.scatter_chart(
                scatter_data,
                x="AI_Usage_Hours_Per_Day",
                y="Productivity_Score",
                color="User_Type",
                height=320,
            )

    with right:
        st.subheader("Average time saved per week")
        time_saved = (
            filtered.dropna(subset=["Time_Saved_Hours_Per_Week"])
            .groupby("User_Type")["Time_Saved_Hours_Per_Week"]
            .mean()
            .rename("Hours saved")
        )
        if time_saved.empty:
            st.caption("No time-saved data is available for this selection.")
        else:
            st.bar_chart(time_saved, horizontal=True, height=320)

    st.caption(
        "Source: supplied survey CSV. Missing numeric values are excluded from "
        "averages; AI usage hours are parsed from values such as “1 hrs”. "
        "Income and cost units are not specified in the source data."
    )


if __name__ == "__main__":
    main()
