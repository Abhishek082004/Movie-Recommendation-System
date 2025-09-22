import streamlit as st
import pandas as pd
import requests
import pickle
import time

# Load your movie data and similarity matrix
with open('movie_data.pkl', 'rb') as file:
    movies, cosine_sim = pickle.load(file)

def get_recommendations(title, cosine_sim=cosine_sim):
    idx = movies[movies['title'] == title].index[0]
    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    sim_scores = sim_scores[1:11]  # Top 10 similar movies
    movie_indices = [i[0] for i in sim_scores]
    return movies[['title', 'movie_id']].iloc[movie_indices]

def fetch_poster(movie_id, retries=3, timeout=10, backoff=2):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=3b5d03c4a4b71de9f1318d33a3e7e7f8&language=en-US"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "application/json"
    }
    for attempt in range(retries):
        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            if response.status_code != 200:
                st.write(f"TMDB returned status code {response.status_code} for movie ID {movie_id}")
                time.sleep(backoff ** attempt)
                continue
            data = response.json()
            poster_path = data.get("poster_path")
            if poster_path:
                return f"https://image.tmdb.org/t/p/w500{poster_path}"
            else:
                return "https://via.placeholder.com/150?text=No+Image"
        except requests.exceptions.Timeout:
            st.write(f"Attempt {attempt + 1} - Timeout fetching poster for movie ID {movie_id}")
        except requests.exceptions.ConnectionError:
            st.write(f"Attempt {attempt + 1} - Connection error for movie ID {movie_id}")
        except requests.exceptions.RequestException as e:
            st.write(f"Attempt {attempt + 1} - Error fetching poster for movie ID {movie_id}: {e}")
        time.sleep(backoff ** attempt)
    # After retries, return placeholder
    return "https://via.placeholder.com/150?text=No+Image"

st.title("Movie Recommendation System")

selected_movie = st.selectbox("Select a movie:", movies['title'].values)

if st.button('Recommend'):
    recommendations = get_recommendations(selected_movie)
    st.write("Top 10 recommended movies:")

    # Create a 2x5 grid layout for posters and titles
    for i in range(0, 10, 5):
        cols = st.columns(5)
        for col, j in zip(cols, range(i, i + 5)):
            if j < len(recommendations):
                movie_title = recommendations.iloc[j]['title']
                movie_id = recommendations.iloc[j]['movie_id']
                poster_url = fetch_poster(movie_id)
                with col:
                    st.image(poster_url, width=130)
                    st.write(movie_title)
                    if "No+Image" in poster_url:
                        st.caption("Poster not available")
                time.sleep(0.3)  # small delay to reduce request rate






