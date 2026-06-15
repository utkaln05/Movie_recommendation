import streamlit as st
import pandas as pd
from recommender import Recommender

st.set_page_config(page_title="Movie Recommender", layout='wide')

st.title("Movie Recommendation UI")

st.markdown("Use the sidebar to select a movie and get similar recommendations.")

@st.cache_data
def load_rec():
    return Recommender()

rec = load_rec()

movie_list = sorted(rec.indices.index.tolist())

selected = st.sidebar.selectbox('Choose a movie', movie_list)
num = st.sidebar.slider('Number of recommendations', 1, 20, 10)

if st.sidebar.button('Recommend'):
    with st.spinner('Computing recommendations...'):
        res = rec.get_recommendations(selected, top_n=num)

        if res is None or (hasattr(res, 'empty') and res.empty):
            st.warning('No recommendations found for the selected title.')
        else:
            for idx, row in res.iterrows():
                st.subheader(f"{row['title']} ({row['score']:.3f})")
                if 'poster_path' in row and pd.notna(row['poster_path']):
                    poster = row['poster_path']
                    # TMDB poster path may be partial; try to show full URL when possible
                    if poster.startswith('/'):
                        poster_url = f"https://image.tmdb.org/t/p/w200{poster}"
                    else:
                        poster_url = poster
                    st.image(poster_url, width=120)
                if 'overview' in row and row['overview']:
                    st.write(row['overview'])
                cols = st.columns(3)
                cols[0].write(f"**Votes:** {row.get('vote_count', '')}")
                cols[1].write(f"**Avg:** {row.get('vote_average', '')}")
                cols[2].write(f"**TMDB id:** {row.get('id','')}")
