import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(page_title="Astrotourism Dashboard", layout="wide")

st.title("🌌 Astrotourism & Weather Analytics Dashboard")
st.markdown("Explore optimal stargazing destinations alongside hotel availability and pricing.")

# Load Data
@st.cache_data
def load_data():
    df_hotels = pd.read_csv('global-hotels.csv')
    df_weather2 = pd.read_csv('weather.csv')

    # Clean Hotels Data
    df_hotels['Score'] = pd.to_numeric(df_hotels['Score'], errors='coerce')
    df_hotels['Price_Clean'] = (
        df_hotels['Price']
        .astype(str)
        .str.replace('$', '', regex=False)
        .str.replace(',', '', regex=False)
        .str.extract(r'(\d+\.?\d*)')[0]
        .astype(float)
    )

    # Clean Weather Data
    weather_cols = ['temperature', 'cloudCover', 'humidity', 'uvIndex', 'precipProbability']
    for col in weather_cols:
        df_weather2[col] = pd.to_numeric(
            df_weather2[col].astype(str).str.extract(r'(\d+\.?\d*)')[0], 
            errors='coerce'
        )

    return df_hotels, df_weather2

df_hotels, df_weather = load_data()

# Sidebar Filters
st.sidebar.header("Filter Options")
available_countries = [c for c in df_hotels['Country'].dropna().unique()]
selected_country = st.sidebar.multiselect(
    "Select Country:",
    options=available_countries,
    default=available_countries[:3] if available_countries else []
)

filtered_hotels = df_hotels[df_hotels['Country'].isin(selected_country)]

# Key Metrics Top Bar
col1, col2, col3 = st.columns(3)
col1.metric("Total Hotels Listed", len(filtered_hotels))
avg_price = filtered_hotels['Price_Clean'].mean()
col2.metric("Avg Nightly Rate ($)", f"${avg_price:.2f}" if pd.notnull(avg_price) else "$0.00")
avg_score = filtered_hotels['Score'].mean()
col3.metric("Avg Review Score", f"{avg_score:.2f}" if pd.notnull(avg_score) else "N/A")

st.markdown("---")

# Visualizations Layout
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Hotel Price Distribution")
    if not filtered_hotels.empty:
        price_summary = filtered_hotels.groupby('Country')['Price_Clean'].mean().reset_index()
        fig1 = px.bar(
            price_summary,
            x='Country',
            y='Price_Clean',
            color='Price_Clean',
            title='Avg Nightly Hotel Price by Country ($)'
        )
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info("Select at least one country in the sidebar to display price data.")

with col_right:
    st.subheader("Stargazing Conditions")
    clean_weather = df_weather.dropna(subset=['cloudCover', 'temperature'])
    fig2 = px.scatter(
        clean_weather,
        x='temperature',
        y='cloudCover',
        color='city',
        title='Cloud Cover vs. Temperature Across Destinations'
    )
    st.plotly_chart(fig2, use_container_width=True)

st.success("Dashboard successfully loaded!")