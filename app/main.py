"""FastAPI backend for the Hybrid Movie Recommendation System."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.recommender import MovieRecommender

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(
    title="CineMatch AI — Movie Recommendation System",
    description="Hybrid Movie Recommendation System powered by TF-IDF Content-Based Filtering and SVD Collaborative Filtering.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

recommender = MovieRecommender()


class ForYouRequest(BaseModel):
    liked_movie_ids: list[int] = Field(default_factory=list)
    genre: str = ""
    mode: Literal["hybrid", "content", "collaborative"] = "hybrid"
    top_n: int = Field(default=12, ge=1, le=30)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "movies_loaded": len(recommender.movies_df)}


@app.get("/api/stats")
def stats() -> dict:
    return recommender.get_stats()


@app.get("/api/genres")
def genres() -> dict:
    return {"genres": recommender.get_all_genres()}


@app.get("/api/movies")
def list_movies(
    q: str = Query(default="", description="Search query across title, director, cast, keywords"),
    genre: str = Query(default="", description="Filter by genre"),
    sort_by: Literal["popularity", "rating", "year", "title"] = "popularity",
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict:
    items, total = recommender.search_movies(
        query=q,
        genre=genre,
        sort_by=sort_by,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@app.get("/api/movies/{movie_id}")
def get_movie(movie_id: int) -> dict:
    movie = recommender.get_movie(movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail=f"Movie {movie_id} not found")
    return movie


@app.get("/api/recommend/similar/{movie_id}")
def recommend_similar(
    movie_id: int,
    mode: Literal["hybrid", "content", "collaborative"] = "hybrid",
    top_n: int = Query(default=10, ge=1, le=30),
) -> dict:
    movie = recommender.get_movie(movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail=f"Movie {movie_id} not found")
    recs = recommender.recommend_similar(movie_id=movie_id, mode=mode, top_n=top_n)
    return {"source": movie, "mode": mode, "recommendations": recs}


@app.post("/api/recommend/for-you")
def recommend_for_you(payload: ForYouRequest) -> dict:
    recs = recommender.recommend_for_user(
        liked_movie_ids=payload.liked_movie_ids,
        genre=payload.genre,
        mode=payload.mode,
        top_n=payload.top_n,
    )
    return {
        "liked_count": len(payload.liked_movie_ids),
        "mode": payload.mode,
        "recommendations": recs,
    }


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")
