import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Netflix Godmode Analytics", page_icon="🎬", layout="wide", initial_sidebar_state="expanded")

# --- NETFLIX BRAND COLORS ---
NX_RED = '#E50914'
NX_BLACK = '#221F1F'
NX_DARK_GREY = '#333333'
NX_WHITE = '#F5F5F1'

# --- CSS FOR STYLING ---
st.markdown(f"""
    <style>
    .stApp {{ background-color: {NX_BLACK}; color: {NX_WHITE}; }}
    h1, h2, h3 {{ color: {NX_RED}; font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif; }}
    .stMetric {{ background-color: {NX_DARK_GREY}; padding: 15px; border-radius: 5px; border-left: 5px solid {NX_RED}; }}
    </style>
""", unsafe_allow_html=True)

# --- DATA LOADING & CLEANING (CACHED FOR SPEED) ---
@st.cache_data
def load_data():
    # Make sure 'netflix_titles.csv' is in the same folder as this script
    df = pd.read_csv(r'C:\Users\infinix\Downloads\netflix-titles\dataset\netflix_titles.csv')
    
    # Clean Dates
    df['date_added'] = pd.to_datetime(df['date_added'].str.strip(), format="%B %d, %Y", errors='coerce')
    df['year_added'] = df['date_added'].dt.year
    df['month_added'] = df['date_added'].dt.month_name()
    
    # Handle Missing Values (Updated for modern Pandas)
    df['director'] = df['director'].fillna('Unknown')
    df['cast'] = df['cast'].fillna('Unknown')
    df['country'] = df['country'].fillna('Unknown')
    
    # Duration parsing
    df['duration_num'] = df['duration'].str.extract(r'(\d+)').astype(float)
    
    # Country Splitting (Safely cast to string first to prevent float errors)
    df['primary_country'] = df['country'].apply(lambda x: str(x).split(',')[0])
    
    return df

df = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/0/08/Netflix_2015_logo.svg", width=150)
st.sidebar.markdown("### Control Panel")
selected_type = st.sidebar.multiselect("Select Content Type", df['type'].unique(), default=df['type'].unique())
year_range = st.sidebar.slider("Select Year Added Range", int(df['year_added'].min()), int(df['year_added'].max()), (2015, int(df['year_added'].max())))

# Apply Filters
filtered_df = df[(df['type'].isin(selected_type)) & (df['year_added'] >= year_range[0]) & (df['year_added'] <= year_range[1])]

# --- HEADER ---
st.title("🎬 Netflix Global Strategy Dashboard")
st.markdown("*Advanced analytics of Netflix's content distribution, duration economics, and global expansion.*")
st.markdown("---")

# --- ROW 1: EXECUTIVE KPIs ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Titles", f"{len(filtered_df):,}")
col2.metric("Movies", f"{len(filtered_df[filtered_df['type'] == 'Movie']):,}")
col3.metric("TV Shows", f"{len(filtered_df[filtered_df['type'] == 'TV Show']):,}")
col4.metric("Countries Reached", f"{filtered_df['primary_country'].nunique()}")

st.markdown("<br>", unsafe_allow_html=True)

# --- ROW 2: TEMPORAL STRATEGY (THE PIVOT) ---
st.subheader("📈 The Creator Pivot: Volume of Content Added Over Time")
timeline_df = filtered_df.groupby(['year_added', 'type']).size().reset_index(name='count')
fig_timeline = px.area(timeline_df, x='year_added', y='count', color='type', 
                       color_discrete_sequence=[NX_RED, NX_WHITE],
                       title="Content Addition Velocity (Notice the explosive growth post-2015)")
fig_timeline.update_layout(plot_bgcolor=NX_BLACK, paper_bgcolor=NX_BLACK, font_color=NX_WHITE)
st.plotly_chart(fig_timeline, use_container_width=True)

# --- ROW 3: GLOBAL FOOTPRINT & TARGET AUDIENCE ---
col_map, col_rating = st.columns((2, 1))

with col_map:
    st.subheader("🌍 Global Production Footprint")
    country_df = filtered_df[filtered_df['primary_country'] != 'Unknown']['primary_country'].value_counts().reset_index()
    country_df.columns = ['country', 'count']
    fig_map = px.choropleth(country_df, locations="country", locationmode='country names', color="count",
                            color_continuous_scale=[NX_BLACK, NX_RED], 
                            title="Content Volume by Primary Production Country")
    fig_map.update_layout(geo=dict(showframe=False, showcoastlines=False, projection_type='equirectangular', bgcolor=NX_BLACK),
                          plot_bgcolor=NX_BLACK, paper_bgcolor=NX_BLACK, font_color=NX_WHITE, margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig_map, use_container_width=True)

with col_rating:
    st.subheader("🔞 Target Audience (Ratings)")
    rating_df = filtered_df['rating'].value_counts().reset_index().head(7)
    fig_donut = px.pie(rating_df, values='count', names='rating', hole=0.6,
                       color_discrete_sequence=px.colors.sequential.Reds_r)
    fig_donut.update_layout(plot_bgcolor=NX_BLACK, paper_bgcolor=NX_BLACK, font_color=NX_WHITE, margin=dict(l=0, r=0, t=30, b=0))
    # Add annotation in center
    fig_donut.add_annotation(text="TV-MA Leads", x=0.5, y=0.5, font_size=20, showarrow=False, font_color=NX_WHITE)
    st.plotly_chart(fig_donut, use_container_width=True)

# --- ROW 4: THE ATTENTION ECONOMY (DEEP DIVE) ---
st.markdown("---")
st.subheader("⏳ The Attention Economy: Content Duration")
col_dur1, col_dur2 = st.columns(2)

with col_dur1:
    movies_df = filtered_df[filtered_df['type'] == 'Movie']
    fig_box = px.box(movies_df, x='year_added', y='duration_num', 
                     title="Movie Duration Trends Over Time (Mins)",
                     color_discrete_sequence=[NX_RED])
    fig_box.update_layout(plot_bgcolor=NX_BLACK, paper_bgcolor=NX_BLACK, font_color=NX_WHITE)
    st.plotly_chart(fig_box, use_container_width=True)

with col_dur2:
    tv_df = filtered_df[filtered_df['type'] == 'TV Show']
    tv_seasons = tv_df['duration_num'].value_counts().reset_index()
    tv_seasons.columns = ['Seasons', 'Count']
    tv_seasons['Seasons'] = tv_seasons['Seasons'].astype(str) + " Season(s)"
    
    fig_bar = px.bar(tv_seasons.head(5), x='Seasons', y='Count', 
                     title="The 'One-and-Done' TV Strategy (Top 5 Lengths)",
                     color_discrete_sequence=[NX_RED])
    fig_bar.update_layout(plot_bgcolor=NX_BLACK, paper_bgcolor=NX_BLACK, font_color=NX_WHITE)
    st.plotly_chart(fig_bar, use_container_width=True)

# --- ROW 5: CONTENT DNA (GENRES) ---
st.markdown("---")
st.subheader("🧬 Content DNA: Top Genre Combinations")
# Expand listed_in column
genres_df = filtered_df.assign(genre=filtered_df['listed_in'].str.split(', ')).explode('genre')
top_genres = genres_df['genre'].value_counts().reset_index().head(15)
top_genres.columns = ['Genre', 'Count']

fig_tree = px.treemap(top_genres, path=['Genre'], values='Count',
                      color='Count', color_continuous_scale=[NX_DARK_GREY, NX_RED],
                      title="Treemap of Top 15 Content Genres")
fig_tree.update_layout(plot_bgcolor=NX_BLACK, paper_bgcolor=NX_BLACK, font_color=NX_WHITE)
st.plotly_chart(fig_tree, use_container_width=True)

st.markdown("<p style='text-align: center; color: grey;'>Dashboard engineered by AI Godmode Analytics</p>", unsafe_allow_html=True)