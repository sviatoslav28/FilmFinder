# FilmFinder

FilmFinder recommends five movies similar to a title you choose. It uses a content based model built from movie summaries, genres, keywords, cast, and directors.

## Features

- Search a catalog of movies by title.
- Get five similar movie recommendations.
- Load posters from TMDB when an API key is configured.
- Fall back to local poster art when TMDB is unavailable.

## Setup

1. Install Python 3.10 or newer.
2. Create a virtual environment and install dependencies:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   py -m pip install -r requirements.txt
   ```

3. Download `tmdb_5000_movies.csv` and `tmdb_5000_credits.csv` from the [TMDB 5000 Movie Dataset on Kaggle](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata). Put both files in the `data` folder.
4. Build the local recommendation files:

   ```powershell
   py build_model.py
   ```

5. Copy `.env.example` to `.env` and add your `TMDB_API_KEY`. The key only loads posters; movie recommendations work without it.
6. Start the site:

   ```powershell
   py app.py
   ```

7. Open <http://127.0.0.1:5000>.

## GitHub notes

The downloaded CSV files and generated `.pkl` model files are excluded from Git. The similarity matrix is about 185 MB, above GitHub's 100 MiB limit for regular Git files. Run `py build_model.py` after downloading the CSVs to recreate it locally. [GitHub file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

Keep `.env` private. Commit `.env.example` as the safe configuration template.

## TMDB attribution

This project uses the TMDB API for movie posters. It is not endorsed or certified by TMDB. Review TMDB's current [API terms and attribution requirements](https://developer.themoviedb.org/docs/faq) before publishing or deploying the site.
