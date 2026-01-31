import pandas as pd
import streamlit as st
import pickle
import os
import requests


TMDB_TOKEN = "1fdd5072000009ca6515fbd88ad22f83"

def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"

    params = {
        "api_key": TMDB_TOKEN
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()
        poster_path = data.get("poster_path")

        if not poster_path:
            return None

        return f"https://image.tmdb.org/t/p/w500{poster_path}"

    except requests.exceptions.RequestException as e:
        print("TMDB error:", e)
        return None

def recommend(movie):
    matches = movies[movies["title"] == movie]

    if matches.empty:
        return [], []

    movie_index = matches.index[0]
    distances = similarity[movie_index]

    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:11]

    recommended_movies = []
    recommended_movies_posters = []

    for idx, _ in movie_list:
        movie_id = movies.iloc[idx].movie_id

        recommended_movies.append(movies.iloc[idx].title)
        recommended_movies_posters.append(fetch_poster(movie_id))

    return recommended_movies, recommended_movies_posters

movies_dict = pickle.load(open('movies.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open('similarity.pkl', 'rb'))

st.title("Movie Recommender System")

selected_movie_name = st.selectbox(
    "Select a movie",
    movies['title'].values)

if st.button('Recommend'):
    names, posters = recommend(selected_movie_name)

    cols = st.columns(5)
    for row in range(0, len(names), 5):
        cols = st.columns(5)

        for i, col in enumerate(cols):
            idx = row + i
            if idx >= len(names):
                break

            with col:
                st.markdown(
                    f"<p style='text-align:center;font-weight:600'>{names[idx]}</p>",
                    unsafe_allow_html=True
                )

                if posters[idx]:
                    st.image(posters[idx], use_container_width=True)
                else:
                    st.caption("Poster not available")
