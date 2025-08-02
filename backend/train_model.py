# train_model.py

import pickle
import numpy as np
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

# Replace with your actual OMDb API key
OMDB_API_KEY = "31e8c3c5"  # 👈 REQUIRED: Add your key here

# List of movie titles to train the model on
movie_titles = [
    "Inception",
    "Interstellar",
    "The Dark Knight",
    "Tenet",
    "The Prestige",
    "The Matrix",
    "Avatar",
    "The Lord of the Rings: The Fellowship of the Ring",
    "Fight Club",
    "Forrest Gump",
]

def fetch_movie_data(title):
    """Fetch data from OMDb API for a single movie"""
    url = f"http://www.omdbapi.com/?t={title}&apikey={OMDB_API_KEY}"
    response = requests.get(url)
    data = response.json()

    if data.get("Response") == "False":
        print(f"❌ Movie not found: {title}")
        return None

    return {
        "title": data.get("Title", ""),
        "genre": data.get("Genre", ""),
        "plot": data.get("Plot", ""),
        "actors": data.get("Actors", "")
    }

def fetch_all_movies():
    """Fetch and filter all movie data"""
    movies = []
    for title in movie_titles:
        print(f"📥 Fetching: {title}")
        movie = fetch_movie_data(title)
        if movie:
            movies.append(movie)
    return movies

# Fetch data
movies = fetch_all_movies()

# Prepare training data
titles = [movie["title"] for movie in movies]
combined_features = [
    f"{movie['genre']} {movie['plot']} {movie['actors']}"
    for movie in movies
]

# TF-IDF and similarity
vectorizer = TfidfVectorizer(stop_words='english')
tfidf_matrix = vectorizer.fit_transform(combined_features)
similarity = cosine_similarity(tfidf_matrix)

# Create model directory if it doesn't exist
os.makedirs("model", exist_ok=True)

# Save model files
with open("model/movies.pkl", "wb") as f:
    pickle.dump(titles, f)

np.save("model/similarity.npy", similarity)

with open("model/movie_features.pkl", "wb") as f:
    pickle.dump(combined_features, f)

print("✅ Model trained and saved.")
