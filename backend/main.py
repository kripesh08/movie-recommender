# main.py or app.py
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pickle
import numpy as np
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

app = FastAPI()

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load trained model
titles = pickle.load(open("model/movies.pkl", "rb"))
similarity = np.load("model/similarity.npy")

# For feature comparison
OMDB_API_KEY = "31e8c3c5"  

# Store movie features used in training
with open("model/movie_features.pkl", "rb") as f:
    trained_features = pickle.load(f)

# TF-IDF vectorizer to use same vocabulary
vectorizer = TfidfVectorizer(stop_words='english')
vectorizer.fit(trained_features)  # ensure same vocab as during training

@app.get("/recommend")
def recommend(movie: str = Query(..., description="Movie title")):
    # Step 1: Fetch user movie details from OMDb
    url = f"http://www.omdbapi.com/?t={movie}&apikey={OMDB_API_KEY}"
    response = requests.get(url)
    data = response.json()

    if data.get("Response") == "False":
        raise HTTPException(status_code=404, detail="Movie not found in OMDb")

    # Step 2: Build feature string
    movie_features = f"{data.get('Genre', '')} {data.get('Plot', '')} {data.get('Actors', '')}"

    # Step 3: Vectorize input movie
    movie_vector = vectorizer.transform([movie_features])

    # Step 4: Compare with all stored movies
    all_vectors = vectorizer.transform(trained_features)
    sims = cosine_similarity(movie_vector, all_vectors)

    # Step 5: Get similarity scores and filter out the same title
    sim_scores = list(enumerate(sims[0]))
    
    # Lowercase input movie for comparison
    movie_lower = movie.lower()

    # Exclude the input movie if it exists in your training titles
    filtered_scores = [
        (i, score) for i, score in sim_scores
        if titles[i].lower() != movie_lower
    ]

    # Step 6: Get top 5 after filtering
    filtered_scores = sorted(filtered_scores, key=lambda x: x[1], reverse=True)
    top_indices = [i for i, _ in filtered_scores[:5]]

    recommendations = [{"title": titles[i]} for i in top_indices]

    return {"recommendations": recommendations}
