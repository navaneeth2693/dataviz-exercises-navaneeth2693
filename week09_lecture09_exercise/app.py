import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# Page configuration, title and data source
st.set_page_config(page_title="World Happiness Report", page_icon="🌐", layout='wide')
st.title("🌍 World Happiness Dashboard")
st.caption("Source: World Happiness Report 2023 | Kaggle")

# Data Ingestion
DATA = Path(__file__).parent / "world_happiness_2023.csv"
df = pd.read_csv(DATA)

df.columns = ['Country','Region','Score','GDP','Social_Support',
              'Life_Expectancy','Freedom','Generosity','Corruption']

# Side bar filters
with st.sidebar:
    st.header("Filters")
    regions = ['All Regions'] + sorted(df['Region'].unique().tolist())
    selected_region = st.selectbox("Region", regions)
    top_n = st.slider("Show top N", 5, 25, 15)
    

# filter data by region and top_n
filtered = df if selected_region == 'All Regions' else df[df['Region'] == selected_region]
top = filtered.nlargest(top_n, 'Score').sort_values('Score')

# KPI row 
col1, col2, col3 = st.columns(3)
col1.metric("Countries", len(filtered))
col2.metric("Avg Score", f"{filtered['Score'].mean():.2f}",
            f"{filtered['Score'].mean()-df['Score'].mean():+.2f} vs global")
col3.metric("Happiest", filtered.nlargest(1,'Score')['Country'].values[0])

st.divider()

# create top bar chart
fig = px.bar(top, x='Score', y='Country', orientation='h',
             labels={'Score': 'Happiness Score (0–10)', 'Country': ''},
             template='plotly_white', 
             title=f'Happiest {len(top)} Countries in 2023 - {selected_region}',
             height=600)

fig.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                  xaxis=dict(range=[0, 8.0]))


st.plotly_chart(fig, width='stretch') 


# NEW CHART: Regional average compared with the global average
# Calculate the baseline BEFORE applying the region filter.
global_mean = df['Score'].mean()
regional = df.groupby('Region', as_index=False)['Score'].mean()
regional['Difference'] = regional['Score'] - global_mean

# A symmetric colour range puts zero at the neutral centre of RdBu.
# Keep this range fixed when the region filter changes.
colour_limit = regional['Difference'].abs().max()
regional_filtered = regional if selected_region == 'All Regions' else regional[regional['Region'] == selected_region]
regional_filtered = regional_filtered.sort_values('Difference')

st.divider()
fig2 = px.bar(
    regional_filtered, x='Difference', y='Region', orientation='h',
    color='Difference', color_continuous_scale='RdBu',
    range_color=[-colour_limit, colour_limit],
    labels={'Difference': 'Difference from global average (score points)',
            'Region': '', 'Score': 'Regional average'},
    hover_data={'Score': ':.3f', 'Difference': ':+.3f'},
    template='plotly_white',
    title='Regional happiness compared with the global average',
    height=600
)
fig2.update_layout(
    title_font=dict(family='Arial', size=13, color='slategrey'),
    xaxis=dict(range=[-colour_limit * 1.15, colour_limit * 1.15]),
    coloraxis_colorbar=dict(title='Score gap'),
    margin=dict(t=115)
)
fig2.add_vline(x=0, line_dash='dash', line_color='slategrey')
fig2.add_annotation(
    x=0, y=1.06, xref='x', yref='paper',
    text=f'Midpoint: 0 = global average ({global_mean:.3f})',
    showarrow=False, font=dict(size=12, color='slategrey')
)
st.plotly_chart(fig2, width='stretch')
st.caption('Red = below the global average; blue = above. '
           'Global average uses all countries in the supplied CSV. Regional means give each country equal weight. '
           'The region filter applies to both charts; Top N applies only to the first chart.')


if st.button("Send balloons!"):
    st.balloons()

st.divider()
st.caption("Built with Streamlit + Plotly")