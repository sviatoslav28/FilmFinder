import json
import pickle
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


def main():
    with open(BASE_DIR / "movie_dict.pkl", "rb") as movie_file:
        movies = pickle.load(movie_file)
    with open(BASE_DIR / "similarity.pkl", "rb") as similarity_file:
        similarity = pickle.load(similarity_file)

    titles = list(movies["title"].values())
    catalog = []
    for index, title in enumerate(titles):
        nearest = sorted(enumerate(similarity[index]), key=lambda item: item[1], reverse=True)
        recommendations = [
            {"title": titles[other_index]}
            for other_index, _score in nearest
            if other_index != index
        ][:5]
        catalog.append({"title": title, "recommendations": recommendations})

    output = BASE_DIR / "static" / "recommendations.json"
    output.write_text(json.dumps(catalog, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Exported recommendations for {len(catalog)} movies to {output}.")


if __name__ == "__main__":
    main()
