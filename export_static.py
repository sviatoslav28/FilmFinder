import json
import os
import pickle
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
TMDB_API_KEY = os.getenv("TMDB_API_KEY")


def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"
    for attempt in range(4):
        try:
            response = requests.get(
                url,
                params={"api_key": TMDB_API_KEY, "language": "en-US"},
                timeout=8,
            )
            if response.status_code == 401:
                raise RuntimeError("TMDB_API_KEY is invalid or unauthorized.")
            if response.status_code == 404:
                return None
            if response.status_code == 429 or response.status_code >= 500:
                delay = int(response.headers.get("Retry-After", "1"))
                time.sleep(min(delay, 10) * (attempt + 1))
                continue
            response.raise_for_status()
            return response.json().get("poster_path")
        except requests.RequestException:
            if attempt == 3:
                return None
            time.sleep(attempt + 1)
    return None


def main():
    with open(BASE_DIR / "movie_dict.pkl", "rb") as movie_file:
        movies = pickle.load(movie_file)
    with open(BASE_DIR / "similarity.pkl", "rb") as similarity_file:
        similarity = pickle.load(similarity_file)

    titles = list(movies["title"].values())
    movie_ids = list(movies["movie_id"].values())
    posters = {}
    if TMDB_API_KEY:
        with ThreadPoolExecutor(max_workers=5) as pool:
            poster_paths = pool.map(fetch_poster, movie_ids)
            posters = {
                movie_id: f"https://image.tmdb.org/t/p/w500{poster_path}"
                for movie_id, poster_path in zip(movie_ids, poster_paths)
                if poster_path
            }
    else:
        print("TMDB_API_KEY is missing; exported recommendations will use placeholder posters.")

    catalog = []
    for index, title in enumerate(titles):
        nearest = sorted(enumerate(similarity[index]), key=lambda item: item[1], reverse=True)
        recommendations = [
            {
                "title": titles[other_index],
                "poster": posters.get(movie_ids[other_index]),
            }
            for other_index, _score in nearest
            if other_index != index
        ][:5]
        catalog.append({"title": title, "recommendations": recommendations})

    output = BASE_DIR / "static" / "recommendations.json"
    output.write_text(json.dumps(catalog, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Exported recommendations for {len(catalog)} movies to {output}.")


if __name__ == "__main__":
    main()
