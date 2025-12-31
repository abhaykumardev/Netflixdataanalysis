import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------
# 🎬 Netflix Data Analysis Dashboard
# -----------------------------
st.set_page_config(
    page_title="Netflix Dashboard",
    page_icon="🎬",
    layout="wide"
)

# -----------------------------
# Theme Toggle
# -----------------------------
st.sidebar.title("⚙️ Settings")
dark_mode = st.sidebar.toggle("🌙 Dark Mode", value=True)

# Apply simple CSS style changes dynamically
if dark_mode:
    st.markdown("""
        <style>
        body { background-color: #0E1117; color: #FAFAFA; }
        .stApp { background-color: #0E1117; }
        .stMetric { background-color: #1C1F26 !important; border-radius: 8px; padding: 10px; }
        </style>
    """, unsafe_allow_html=True)
    plotly_template = "plotly_dark"
else:
    st.markdown("""
        <style>
        body { background-color: #FFFFFF; color: #000000; }
        .stApp { background-color: #FFFFFF; }
        .stMetric { background-color: #F8F8F8 !important; border-radius: 8px; padding: 10px; }
        </style>
    """, unsafe_allow_html=True)
    plotly_template = "plotly_white"

# -----------------------------
# Load Data
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/netflix_titles.csv")
    df['date_added'] = pd.to_datetime(df['date_added'].str.strip(), errors='coerce')
    df['year_added'] = df['date_added'].dt.year
    df['release_year'] = pd.to_numeric(df['release_year'], errors='coerce')
    df['country'] = df['country'].fillna('Unknown')
    df['rating'] = df['rating'].fillna('Not Rated')
    return df

df = load_data()

# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.header("🔍 Filter Options")

type_filter = st.sidebar.multiselect(
    "Select Type",
    options=df['type'].unique(),
    default=df['type'].unique()
)

country_filter = st.sidebar.multiselect(
    "Select Country",
    options=df['country'].dropna().unique(),
    default=["India"]
)

year_range = st.sidebar.slider(
    "Select Release Year Range",
    1925, 2025, (1990, 2021)
)


# Apply Filters
filtered_df = df[
    (df['type'].isin(type_filter)) &
    (df['country'].isin(country_filter)) &
    (df['release_year'].between(year_range[0], year_range[1]))
]

# -----------------------------
# Dashboard Header & KPIs
# -----------------------------
st.title("🎥 Netflix Data Analysis Dashboard")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Titles", len(filtered_df))
with col2:
    st.metric("Movies", len(filtered_df[filtered_df['type'] == "Movie"]))
with col3:
    st.metric("TV Shows", len(filtered_df[filtered_df['type'] == "TV Show"]))

st.markdown("---")

# -----------------------------
# Tabs for Visualization
# -----------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Content Over Time",
    "🌍 Top Countries",
    "🍿 Ratings",
    "🎭 Genres & Trends",
    "🔍 Search"
])

# --------------------------------
# Tab 1: Content Over Time
# --------------------------------
with tab1:
    st.subheader("Content Added Over the Years")
    yearly_count = filtered_df.groupby(['release_year', 'type']).size().reset_index(name='count')
    fig = px.line(
        yearly_count,
        x="release_year",
        y="count",
        color="type",
        markers=True,
        title="Number of Titles Released Each Year",
        template=plotly_template
    )
    st.plotly_chart(fig, use_container_width=True)

# --------------------------------
# Tab 2: Top Countries + Map
# --------------------------------
with tab2:
    st.subheader("Top Producing Countries")

    if 'country' in filtered_df.columns and not filtered_df['country'].dropna().empty:
        top_countries = (
            filtered_df['country']
            .dropna()
            .astype(str)
            .str.split(',')
            .explode()
            .str.strip()
            .value_counts()
            .head(10)
            .reset_index()
        )
        top_countries.columns = ['country', 'count']

        fig2 = px.bar(
            top_countries,
            x='count',
            y='country',
            orientation='h',
            title="Top 10 Countries by Number of Titles",
            template=plotly_template
        )
        st.plotly_chart(fig2, use_container_width=True)

        st.subheader("🌎 Global Distribution of Titles")
        country_counts = (
            df['country']
            .dropna()
            .astype(str)
            .str.split(',')
            .explode()
            .str.strip()
            .value_counts()
            .reset_index()
        )
        country_counts.columns = ['country', 'count']

        fig_map = px.choropleth(
            country_counts,
            locations='country',
            locationmode='country names',
            color='count',
            color_continuous_scale='Reds',
            title='Netflix Titles by Country',
            template=plotly_template
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.warning("No valid country data available for the selected filters.")

# --------------------------------
# Tab 3: Ratings Distribution
# --------------------------------
with tab3:
    st.subheader("Ratings Distribution")
    rating_counts = filtered_df['rating'].value_counts().reset_index()
    rating_counts.columns = ['rating', 'count']
    fig3 = px.pie(
        rating_counts,
        values='count',
        names='rating',
        hole=0.4,
        title="Distribution of Ratings",
        template=plotly_template
    )
    st.plotly_chart(fig3, use_container_width=True)

# --------------------------------
# Tab 4: Genres & Trends
# --------------------------------
with tab4:
    st.subheader("🎭 Most Common Genres")
    filtered_df['genre'] = filtered_df['listed_in'].str.split(',').str[0]
    top_genres = filtered_df['genre'].value_counts().head(10).reset_index()
    top_genres.columns = ['genre', 'count']

    fig4 = px.bar(
        top_genres,
        x='count',
        y='genre',
        orientation='h',
        title="Top 10 Genres",
        template=plotly_template
    )
    st.plotly_chart(fig4, use_container_width=True)

    st.subheader("📈 Genre Trends Over Time")
    genre_expanded = filtered_df.assign(listed_in=filtered_df['listed_in'].str.split(',')).explode('listed_in')
    genre_expanded['listed_in'] = genre_expanded['listed_in'].str.strip()
    genre_year = genre_expanded.groupby(['release_year', 'listed_in']).size().reset_index(name='count')
    top_genres = genre_expanded['listed_in'].value_counts().nlargest(5).index
    genre_year = genre_year[genre_year['listed_in'].isin(top_genres)]

    fig5 = px.area(
        genre_year,
        x='release_year',
        y='count',
        color='listed_in',
        title="Top 5 Genres Over Time",
        template=plotly_template
    )
    st.plotly_chart(fig5, use_container_width=True)

# --------------------------------
# Tab 5: Search Titles
# --------------------------------
with tab5:
    st.subheader("🔍 Search Titles")
    search_query = st.text_input("Enter title or keyword:")
    if search_query:
        results = filtered_df[filtered_df['title'].str.contains(search_query, case=False, na=False)]
        st.success(f"Found {len(results)} results:")
        st.dataframe(results[['title', 'type', 'country', 'release_year', 'rating', 'listed_in']])
    else:
        st.info("Type a keyword above to search the dataset.")

# --------------------------------
# Summary Insights + Download
# --------------------------------
st.markdown("---")
st.markdown("### 📊 Summary Insights")

if not filtered_df.empty:
    st.write(f"**Top Country:** {filtered_df['country'].value_counts().idxmax()}")
    st.write(f"**Most Common Genre:** {filtered_df['genre'].value_counts().idxmax()}")
    st.write(f"**Oldest Title Year:** {int(filtered_df['release_year'].min())}")
    st.write(f"**Newest Title Year:** {int(filtered_df['release_year'].max())}")
else:
    st.warning("No data available for the selected filters.")

st.markdown("### 📥 Download Filtered Dataset")
csv = filtered_df.to_csv(index=False).encode('utf-8')
st.download_button(
    label="Download as CSV",
    data=csv,
    file_name='filtered_netflix_data.csv',
    mime='text/csv'
)

st.caption("© 2025 Netflix Data Analysis Dashboard | Built with Streamlit 💻")
