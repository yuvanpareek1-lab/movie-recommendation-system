# CineMatch AI — Hybrid Movie Recommendation System

An end-to-end **Movie Recommendation System** built with **Python**, **FastAPI**, and **scikit-learn**, combining **TF-IDF Content-Based Filtering**, **TruncatedSVD Collaborative Filtering**, and **Bayesian Weighted Rating** into an interactive dark-cinema web application.

---

## Features

- **Hybrid Recommendation Engine** (`app/recommender.py`)
  - **Content-Based Filtering**: Weighted metadata soup (`genres ×3`, `director ×3`, `cast ×2`, `keywords ×2`, `overview ×1`) vectorized with `TfidfVectorizer` (unigrams + bigrams) and ranked via cosine similarity.
  - **Collaborative Filtering**: Mean-centered user-item rating matrix factorized via `TruncatedSVD` (12 latent taste factors) to compute item-item similarity in latent space.
  - **Hybrid Blending**: Combines Content Similarity (`55%`), Collaborative Similarity (`35%`), and IMDB-style Bayesian Weighted Rating (`10%`), with live switching between **Hybrid**, **Content-Based**, and **Collaborative** modes.
  - **Explainable Recommendations**: Generates human-readable match reasons (shared director, overlapping genres, and similar/co-liked titles) and a `match_score` percentage.
- **FastAPI REST Backend** (`app/main.py`)
  - Search & filter across titles, directors, cast, keywords, and genres.
  - `GET /api/recommend/similar/{movie_id}` for item-to-item recommendations.
  - `POST /api/recommend/for-you` for multi-movie personalized recommendations with cold-start fallback.
- **Interactive Web UI** (`app/static/`)
  - Real-time search, genre pills, sorting (popularity, rating, release year, title).
  - **Explore Catalog** and **For You** personalized tabs with `localStorage`-persisted liked movies.
  - Movie detail modal showing full metadata, match breakdown (`Content %` vs `Collab %`), and clickable similar-movie exploration.

---

## Project Structure

```text
movie-recommendation-system/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI backend & static file server
│   ├── recommender.py          # TF-IDF + TruncatedSVD Hybrid Engine
│   └── static/
│       ├── index.html          # CineMatch AI web interface
│       ├── styles.css          # Responsive dark-cinema styling
│       └── app.js              # Interactive frontend logic
├── data/
│   ├── movies.csv              # 96 curated films with rich metadata
│   └── ratings.csv             # 3,300+ simulated user-movie ratings across 80 users
├── scripts/
│   └── generate_dataset.py     # Reproducible dataset generator
├── tests/
│   └── test_recommender.py     # Pytest unit & API integration tests
├── requirements.txt
└── README.md
```

---

## Quick Start

1. **Create a virtual environment & install dependencies**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   # source .venv/bin/activate

   pip install -r requirements.txt
   ```

2. **(Optional) Regenerate the dataset**
   ```bash
   python scripts/generate_dataset.py
   ```

3. **Run the web application**
   ```bash
   uvicorn app.main:app --reload
   ```
   Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

4. **Run the test suite**
   ```bash
   pytest -v
   ```
