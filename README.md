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

3. The two dataset CSV files are included in `data/`.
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

## Deploy on GitHub Pages

The GitHub Actions workflow builds a static recommendations file from the CSVs, then publishes the website. Add `TMDB_API_KEY` as a repository Actions secret to include movie posters. In the repository, open **Settings → Pages** and set the build source to **GitHub Actions**. After pushing to `main`, wait for the **Deploy GitHub Pages** workflow to finish. The site will appear at <https://sviatoslav28.github.io/FilmFinder/>.

GitHub Pages cannot run Flask or Python. The workflow prepares movie recommendations ahead of time, so visitors need no separate server. Poster images load from TMDB without an API key.

Generated `.pkl` model files stay out of Git; `similarity.pkl` is about 185 MB, above GitHub's 100 MiB limit for regular Git files. [GitHub file limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).

## GitHub notes

The dataset is included publicly in this repository. Kaggle lists its license as “Other (specified in description),” so check dataset terms before redistribution or commercial use. Keep `.env` private. Commit `.env.example` as the safe configuration template.

## TMDB attribution

This project uses movie poster images hosted by TMDB. It is not endorsed or certified by TMDB. Review TMDB's current [API terms and attribution requirements](https://developer.themoviedb.org/docs/faq) before publishing or deploying the site.
