import ast
import pickle
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity


BASE_DIR = Path(__file__).resolve().parent


def dataset_file(name):
    candidates = (
        BASE_DIR / "data" / name,
        BASE_DIR / name / name,
        BASE_DIR / name,
    )
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(
        f"Missing {name}. Download the TMDB 5000 dataset and put the CSV files in the data folder."
    )


def parse_names(value, limit=None):
    items = ast.literal_eval(value)
    if limit is not None:
        items = items[:limit]
    return [item["name"].replace(" ", "") for item in items]


def parse_director(value):
    for person in ast.literal_eval(value):
        if person.get("job") == "Director":
            return person["name"].replace(" ", "")
    return ""


def main():
    print("Loading TMDB movie data...")
    credits = pd.read_csv(dataset_file("tmdb_5000_credits.csv"))
    movies = pd.read_csv(dataset_file("tmdb_5000_movies.csv"))
    movies = movies.merge(credits, on="title")
    movies = movies[["movie_id", "title", "overview", "genres", "keywords", "cast", "crew"]]
    movies = movies.dropna().reset_index(drop=True).copy()

    print("Preparing movie descriptions...")
    movies["genres"] = movies["genres"].apply(parse_names)
    movies["keywords"] = movies["keywords"].apply(parse_names)
    movies["cast"] = movies["cast"].apply(lambda value: parse_names(value, limit=3))
    movies["crew"] = movies["crew"].apply(parse_director)
    movies["overview"] = movies["overview"].str.split()
    movies["tags"] = movies["overview"] + movies["genres"] + movies["keywords"] + movies["cast"] + movies["crew"].apply(lambda name: [name])
    model_data = movies[["movie_id", "title", "tags"]].copy()
    model_data["tags"] = model_data["tags"].apply(lambda words: " ".join(words).lower())

    print("Building movie similarity matrix...")
    vectors = CountVectorizer(max_features=5000, stop_words="english").fit_transform(model_data["tags"])
    similarity = cosine_similarity(vectors)

    with open(BASE_DIR / "movie_dict.pkl", "wb") as movie_file:
        pickle.dump(model_data.to_dict(), movie_file, protocol=pickle.HIGHEST_PROTOCOL)
    with open(BASE_DIR / "similarity.pkl", "wb") as similarity_file:
        pickle.dump(similarity, similarity_file, protocol=pickle.HIGHEST_PROTOCOL)

    print(f"Built recommendations for {len(model_data)} movies.")


if __name__ == "__main__":
    main()
