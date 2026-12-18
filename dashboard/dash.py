import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Netflix Content Intelligence",
    page_icon="🎬",
    layout="wide")

# Custom Dashboard Theme
st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #E2F0EE;
    color: #263B38;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #3F605B;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

/* Headings */
h1, h2, h3 {
    color: #263B38 !important;
    font-weight: 700;
}

/* KPI Cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #D2E2DE;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 3px 12px rgba(38,59,56,0.06);
}

[data-testid="stMetricValue"] {
    color: #3F605B !important;
}

[data-testid="stMetricLabel"] {
    color: #526D67 !important;
}

/* Buttons */
.stButton > button {
    background-color: #3F605B;
    color: white;
    border-radius: 8px;
}

/* Dividers */
hr {
    border-color: #C7DAD5;
}

</style>
""", unsafe_allow_html=True)



# Load dataset
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data" / "processed" / "netflix_cleaned.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)

    df["date_added"] = pd.to_datetime(
        df["date_added"], errors="coerce"
    )

    return df


netflix = load_data()

# Check the total number of loaded rows
st.write("Loaded dataset rows:", len(netflix))


# Dashboard title
st.title("🎬 Netflix Content Intelligence")
st.caption("Content Catalogue Analytics Dashboard")
st.info(
    "Explore Netflix's content catalogue through interactive "
    "filters, content trends, genre distribution and country-wise analysis."
)
# Sidebar filters
st.sidebar.header("Dashboard Filters")
if st.sidebar.button("Reset All Filters"):
    for key in ["content_types", "years", "ratings",
                "selected_genres", "selected_countries"]:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()

content_types = st.sidebar.multiselect(
    "Content Type",
    options=sorted(netflix["type"].dropna().unique()),
    default=sorted(netflix["type"].dropna().unique())
)
st.write("Available content types:", netflix["type"].value_counts(dropna=False))

years = st.sidebar.slider(
    "Release Year",
    int(netflix["release_year"].min()),
    int(netflix["release_year"].max()),
    (int(netflix["release_year"].min()),
     int(netflix["release_year"].max()))
)
valid_ratings = sorted(
    rating for rating in netflix["rating"].dropna().unique()
    if not str(rating).strip().endswith("min")
)

ratings = st.sidebar.multiselect(
    "Content Rating",
    options=valid_ratings,
    default=valid_ratings
)
genres = sorted(
    set(
        genre.strip()
        for items in netflix["listed_in"].dropna()
        for genre in items.split(",")
    )
)

selected_genres = st.sidebar.multiselect(
    "Genre",
    options=genres,
    default=genres
)
countries = sorted(
    set(
        country.strip()
        for items in netflix["country"].dropna()
        for country in items.split(",")
        if country.strip() and country.strip() != "Unknown"
    )
)

selected_countries = st.sidebar.multiselect(
    "Country",
    options=countries,
    default=countries
)
# Apply filters
filtered = netflix.copy()

if content_types and len(content_types) < netflix["type"].nunique():
    filtered = filtered[filtered["type"].isin(content_types)]

filtered = filtered[
    filtered["release_year"].between(years[0], years[1]) |
    filtered["release_year"].isna()
]

if ratings and len(ratings) < len(valid_ratings):
    filtered = filtered[
        filtered["rating"].isin(ratings)
    ]

if selected_genres and len(selected_genres) < len(genres):
    filtered = filtered[
        filtered["listed_in"].apply(
            lambda x: any(
                genre.strip() in selected_genres
                for genre in x.split(",")
            ) if pd.notna(x) else False
        )
    ]

if selected_countries and len(selected_countries) < len(countries):
    filtered = filtered[
        filtered["country"].apply(
            lambda x: any(
                country.strip() in selected_countries
                for country in x.split(",")
            ) if pd.notna(x) else False
        )
    ]
# KPI metrics
total_titles = len(filtered)
movie_count = (filtered["type"] == "Movie").sum()
tv_count = (filtered["type"] == "TV Show").sum()

avg_duration = filtered.loc[
    filtered["type"] == "Movie", "duration_num"
].mean()

st.subheader("Catalogue Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Titles", f"{total_titles:,}")
col2.metric("Movies", f"{movie_count:,}")
col3.metric("TV Shows", f"{tv_count:,}")
col4.metric(
    "Average Movie Duration",
    f"{avg_duration:.1f} min" if pd.notna(avg_duration) else "N/A"
)

# Key Insights
st.subheader("Key Insights")

col1, col2, col3 = st.columns(3)

genre_insights = (
    filtered["listed_in"]
    .dropna()
    .str.split(",")
    .explode()
    .str.strip()
    .value_counts()
)

country_insights = (
    filtered["country"]
    .dropna()
    .str.split(",")
    .explode()
    .str.strip()
)

country_insights = country_insights[
    ~country_insights.isin(["Unknown", ""])
].value_counts()

if not filtered.empty:
    col1.metric(
        "Top Genre",
        genre_insights.index[0] if not genre_insights.empty else "N/A"
    )
    col2.metric(
        "Top Country",
        country_insights.index[0] if not country_insights.empty else "N/A"
    )
    col3.metric(
        "Leading Content Type",
        filtered["type"].value_counts().idxmax()
    )
else:
    col1.metric("Top Genre", "N/A")
    col2.metric("Top Country", "N/A")
    col3.metric("Leading Content Type", "N/A")

st.divider()


# Content Type Comparison
st.subheader("Movie vs TV Show Comparison")

comparison_col1, comparison_col2 = st.columns(2)

avg_movie_duration = filtered.loc[
    filtered["type"] == "Movie", "duration_num"
].mean()

avg_tv_seasons = filtered.loc[
    filtered["type"] == "TV Show", "duration_num"
].mean()

comparison_col1.metric(
    "Average Movie Length",
    f"{avg_movie_duration:.1f} minutes"
    if pd.notna(avg_movie_duration) else "N/A"
)

comparison_col2.metric(
    "Average TV Show Seasons",
    f"{avg_tv_seasons:.1f} seasons"
    if pd.notna(avg_tv_seasons) else "N/A"
)
st.divider()

# Content type distribution
st.subheader("Content Distribution")

type_data = (
    filtered["type"]
    .value_counts()
    .rename_axis("Content Type")
    .reset_index(name="Titles")
)

fig1 = px.pie(
    type_data,
    names="Content Type",
    values="Titles",
    hole=0.45,
    title="Movies vs TV Shows",
    color_discrete_sequence=["#3F605B", "#D9A91D"]
)

st.plotly_chart(
    fig1,
    use_container_width=True,
    config={"displayModeBar": True}
)

# Genre analysis
st.subheader("Top 10 Genres")

genre_data = filtered[["show_id", "listed_in"]].copy()
genre_data["genre"] = genre_data["listed_in"].str.split(",")
genre_data = genre_data.explode("genre")
genre_data["genre"] = genre_data["genre"].str.strip()

genre_counts = (
    genre_data.groupby("genre")["show_id"]
    .nunique()
    .sort_values(ascending=False)
    .head(10)
    .reset_index(name="Titles")
)

fig2 = px.bar(
    genre_counts.sort_values("Titles"),
    x="Titles",
    y="genre",
    orientation="h",
    title="Most Represented Genres",
    color_discrete_sequence=["#159FA8"]
)

st.plotly_chart(
    fig2,
    use_container_width=True,
    config={"displayModeBar": True}
)

# Country analysis
st.subheader("Country-wise Content Distribution")

country_data = filtered[["show_id", "country"]].dropna().copy()
country_data["country"] = country_data["country"].str.split(",")
country_data = country_data.explode("country")
country_data["country"] = country_data["country"].str.strip()

country_data = country_data[
    country_data["country"].ne("Unknown")
]

country_counts = (
    country_data.groupby("country")["show_id"]
    .nunique()
    .sort_values(ascending=False)
    .head(10)
    .reset_index(name="Titles")
)

fig3 = px.bar(
    country_counts.sort_values("Titles"),
    x="Titles",
    y="country",
    orientation="h",
    title="Top 10 Countries",
    color_discrete_sequence=["#D9A91D"]
)
st.plotly_chart(
    fig3,
    use_container_width=True,
    config={"displayModeBar": True}
)

# Content addition trends
st.subheader("Netflix Content Addition Trends")

addition_trends = (
    filtered.dropna(subset=["added_year"])
    .groupby("added_year")["show_id"]
    .nunique()
    .reset_index(name="Titles")
)

fig4 = px.line(
    addition_trends,
    x="added_year",
    y="Titles",
    markers=True,
    title="Titles Added by Year",
    line_shape="linear",
    color_discrete_sequence=["#3F605B"]
)

st.plotly_chart(
    fig4,
    use_container_width=True,
    config={"displayModeBar": True}
)

# Movie duration analysis
st.subheader("Movie Duration Analysis")

movie_data = filtered[
    (filtered["type"] == "Movie") &
    (filtered["duration_unit"] == "minutes")
]

fig5 = px.histogram(
    movie_data,
    x="duration_num",
    nbins=30,
    title="Distribution of Movie Durations",
    labels={"duration_num": "Duration (Minutes)"},
    color_discrete_sequence=["#159FA8"]
)
st.plotly_chart(
    fig5,
    use_container_width=True,
    config={"displayModeBar": True}
)

# Data preview
with st.expander("View Filtered Dataset"):
    st.dataframe(filtered, use_container_width=True)

st.caption("Data source: Netflix Titles Dataset")

# Download filtered data
csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label=" Download Filtered Dataset",
    data=csv,
    file_name="netflix_filtered_data.csv",
    mime="text/csv"
)
