import os
import pickle
from functools import lru_cache

import pandas as pd
import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILES = ("movie_dict.pkl", "similarity.pkl")
missing_models = [name for name in MODEL_FILES if not os.path.isfile(os.path.join(BASE_DIR, name))]
if missing_models:
    raise FileNotFoundError("Missing recommendation model files. Run `py build_model.py` first.")

with open(os.path.join(BASE_DIR, "movie_dict.pkl"), "rb") as movie_file:
    movies = pd.DataFrame(pickle.load(movie_file))

with open(os.path.join(BASE_DIR, "similarity.pkl"), "rb") as similarity_file:
    similarity = pickle.load(similarity_file)

app = Flask(__name__)
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
NO_POSTER = "/static/no-poster.svg"


@lru_cache(maxsize=512)
def fetch_poster(movie_id):
    if not TMDB_API_KEY:
        return NO_POSTER

    try:
        response = requests.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}",
            params={"api_key": TMDB_API_KEY, "language": "en-US"},
            timeout=4,
        )
        response.raise_for_status()
        poster_path = response.json().get("poster_path")
        if poster_path:
            return f"https://image.tmdb.org/t/p/w500{poster_path}"
    except (requests.RequestException, ValueError):
        app.logger.warning("Could not fetch poster for movie %s", movie_id)

    return NO_POSTER


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/search")
def search_movies():
    query = request.args.get("q", "").strip()[:100]
    titles = movies["title"].fillna("").astype(str)
    if query:
        matches = titles[titles.str.contains(query, case=False, regex=False)].head(10)
    else:
        matches = titles.head(10)
    return jsonify(matches.tolist())


@app.route("/recommend", methods=["POST"])
def recommend():
    data = request.get_json(silent=True)
    movie_title = data.get("movie", "") if isinstance(data, dict) else ""
    movie_title = movie_title.strip() if isinstance(movie_title, str) else ""
    if not movie_title:
        return jsonify({"error": "Enter a movie title."}), 400

    matches = movies.index[movies["title"] == movie_title]
    if matches.empty:
        return jsonify({"recommendations": []})

    movie_index = matches[0]
    distances = similarity[movie_index]
    nearest = sorted(enumerate(distances), key=lambda item: item[1], reverse=True)[1:6]
    id_column = "movie_id" if "movie_id" in movies.columns else "id"

    recommendations = []
    for index, _score in nearest:
        row = movies.iloc[index]
        movie_id = row[id_column] if id_column in movies.columns else index
        recommendations.append({
            "title": row["title"],
            "poster": fetch_poster(movie_id),
        })

    return jsonify({"recommendations": recommendations})


if __name__ == "__main__":
    app.run(debug=True)
