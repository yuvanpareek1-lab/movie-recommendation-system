"""Hybrid Movie Recommendation Engine (TF-IDF Content-Based + SVD Collaborative Filtering)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DEFAULT_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@dataclass(frozen=True)
class ModelWeights:
    content: float = 0.55
    collaborative: float = 0.35
    quality: float = 0.10


def _clean_token(text: str) -> str:
    """Normalize multi-word names into single tokens so TF-IDF treats them atomically."""
    return text.strip().lower().replace(" ", "_")


def _build_metadata_soup(row: pd.Series) -> str:
    genres = " ".join(_clean_token(g) for g in str(row["genres"]).split("|") if g)
    director = _clean_token(str(row["director"]))
    cast = " ".join(_clean_token(c) for c in str(row["cast"]).split("|")[:4] if c)
    keywords = " ".join(_clean_token(k) for k in str(row["keywords"]).split("|") if k)
    overview = str(row["overview"]).lower()
    # Weight genres, director, cast, and keywords higher than raw overview text
    return f"{genres} {genres} {genres} {director} {director} {director} {cast} {cast} {keywords} {keywords} {overview}"


class MovieRecommender:
    """Hybrid recommender combining TF-IDF metadata similarity and SVD collaborative filtering."""

    def __init__(
        self,
        movies_path: Path | str | None = None,
        ratings_path: Path | str | None = None,
        weights: ModelWeights = ModelWeights(),
    ) -> None:
        data_dir = DEFAULT_DATA_DIR
        self.movies_path = Path(movies_path) if movies_path else data_dir / "movies.csv"
        self.ratings_path = Path(ratings_path) if ratings_path else data_dir / "ratings.csv"
        self.weights = weights

        self.movies_df = pd.read_csv(self.movies_path)
        self.ratings_df = pd.read_csv(self.ratings_path)

        self.movies_df["movie_id"] = self.movies_df["movie_id"].astype(int)
        self.movies_df = self.movies_df.sort_values("movie_id").reset_index(drop=True)

        self._id_to_idx: dict[int, int] = {
            int(mid): idx for idx, mid in enumerate(self.movies_df["movie_id"])
        }
        self._idx_to_id: dict[int, int] = {idx: mid for mid, idx in self._id_to_idx.items()}

        self._compute_quality_scores()
        self._fit_content_model()
        self._fit_collaborative_model()

    def _compute_quality_scores(self) -> None:
        """Compute IMDB-style Bayesian weighted rating normalized to [0, 1]."""
        c_mean = float(self.movies_df["vote_average"].mean())
        m_min = float(self.movies_df["vote_count"].quantile(0.25))
        v = self.movies_df["vote_count"].astype(float)
        r = self.movies_df["vote_average"].astype(float)
        bayesian = (v / (v + m_min)) * r + (m_min / (v + m_min)) * c_mean
        self.movies_df["bayesian_score"] = bayesian
        min_b, max_b = float(bayesian.min()), float(bayesian.max())
        denom = max(max_b - min_b, 1e-6)
        self._quality_norm = ((bayesian - min_b) / denom).to_numpy(dtype=np.float64)

    def _fit_content_model(self) -> None:
        soups = self.movies_df.apply(_build_metadata_soup, axis=1)
        self._tfidf = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1)
        tfidf_matrix = self._tfidf.fit_transform(soups)
        self._content_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
        np.fill_diagonal(self._content_sim, 0.0)

    def _fit_collaborative_model(self) -> None:
        n_movies = len(self.movies_df)
        pivot = self.ratings_df.pivot_table(
            index="user_id",
            columns="movie_id",
            values="rating",
        ).reindex(columns=self.movies_df["movie_id"], fill_value=np.nan)

        user_means = pivot.mean(axis=1)
        centered = pivot.sub(user_means, axis=0).fillna(0.0)

        n_components = min(12, max(2, min(centered.shape) - 1))
        self._svd = TruncatedSVD(n_components=n_components, random_state=42)
        # Fit on item-user matrix to obtain item latent embeddings (n_movies x n_components)
        item_factors = self._svd.fit_transform(centered.to_numpy(dtype=np.float64).T)
        sim = cosine_similarity(item_factors, item_factors)
        # Map cosine similarity from [-1, 1] -> [0, 1] for clean blending
        self._collab_sim = np.clip((sim + 1.0) / 2.0, 0.0, 1.0)
        np.fill_diagonal(self._collab_sim, 0.0)
        self._n_users = int(pivot.shape[0])
        self._n_ratings = int(len(self.ratings_df))
        self._svd_explained_variance = float(self._svd.explained_variance_ratio_.sum())
        assert self._collab_sim.shape == (n_movies, n_movies)

    def _movie_record(self, idx: int) -> dict:
        row = self.movies_df.iloc[idx]
        return {
            "movie_id": int(row["movie_id"]),
            "title": str(row["title"]),
            "year": int(row["year"]),
            "genres": str(row["genres"]).split("|"),
            "director": str(row["director"]),
            "cast": str(row["cast"]).split("|"),
            "keywords": str(row["keywords"]).split("|"),
            "overview": str(row["overview"]),
            "runtime": int(row["runtime"]),
            "vote_average": round(float(row["vote_average"]), 1),
            "vote_count": int(row["vote_count"]),
            "tagline": str(row["tagline"]),
        }

    def get_all_genres(self) -> list[str]:
        genres: set[str] = set()
        for g_str in self.movies_df["genres"]:
            genres.update(g.strip() for g in str(g_str).split("|") if g.strip())
        return sorted(genres)

    def get_movie(self, movie_id: int) -> dict | None:
        idx = self._id_to_idx.get(int(movie_id))
        if idx is None:
            return None
        return self._movie_record(idx)

    def search_movies(
        self,
        query: str = "",
        genre: str = "",
        sort_by: str = "popularity",
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        df = self.movies_df
        if query.strip():
            q = query.strip().lower()
            mask = (
                df["title"].str.lower().str.contains(q, regex=False)
                | df["director"].str.lower().str.contains(q, regex=False)
                | df["cast"].str.lower().str.contains(q, regex=False)
                | df["keywords"].str.lower().str.contains(q, regex=False)
                | df["genres"].str.lower().str.contains(q, regex=False)
            )
            df = df[mask]

        if genre.strip():
            g_target = genre.strip().lower()
            df = df[df["genres"].str.lower().apply(lambda s: g_target in s.split("|"))]

        if sort_by == "rating":
            df = df.sort_values(["vote_average", "vote_count"], ascending=[False, False])
        elif sort_by == "year":
            df = df.sort_values(["year", "vote_average"], ascending=[False, False])
        elif sort_by == "title":
            df = df.sort_values("title", ascending=True)
        else:
            df = df.sort_values(["vote_count", "vote_average"], ascending=[False, False])

        total = int(len(df))
        sliced = df.iloc[offset : offset + limit]
        results = [self._movie_record(self._id_to_idx[int(mid)]) for mid in sliced["movie_id"]]
        return results, total

    def _explain_similarity(self, source_indices: list[int], target_idx: int, mode: str) -> str:
        target = self.movies_df.iloc[target_idx]
        target_genres = set(str(target["genres"]).split("|"))
        target_director = str(target["director"])

        shared_genres: set[str] = set()
        same_director_titles: list[str] = []
        best_source_title = ""
        best_score = -1.0

        for s_idx in source_indices:
            src = self.movies_df.iloc[s_idx]
            src_genres = set(str(src["genres"]).split("|"))
            shared_genres |= (target_genres & src_genres)
            if str(src["director"]) == target_director:
                same_director_titles.append(str(src["title"]))
            s_val = float(self._content_sim[s_idx, target_idx] + self._collab_sim[s_idx, target_idx])
            if s_val > best_score:
                best_score = s_val
                best_source_title = str(src["title"])

        reasons: list[str] = []
        if same_director_titles:
            reasons.append(f"Same director ({target_director})")
        if shared_genres:
            reasons.append("Shared genres: " + ", ".join(sorted(shared_genres)[:3]))
        if mode == "collaborative":
            reasons.append(f"Loved by viewers who liked {best_source_title}")
        elif best_source_title and not same_director_titles:
            reasons.append(f"Similar vibe to {best_source_title}")
        return " · ".join(reasons) if reasons else "Recommended match"

    def _blend_scores(self, content_vec: np.ndarray, collab_vec: np.ndarray, mode: str) -> np.ndarray:
        if mode == "content":
            return content_vec
        if mode == "collaborative":
            return collab_vec
        return (
            self.weights.content * content_vec
            + self.weights.collaborative * collab_vec
            + self.weights.quality * self._quality_norm
        )

    def recommend_similar(
        self,
        movie_id: int,
        mode: str = "hybrid",
        top_n: int = 10,
    ) -> list[dict]:
        idx = self._id_to_idx.get(int(movie_id))
        if idx is None:
            raise KeyError(f"Unknown movie_id: {movie_id}")

        content_vec = self._content_sim[idx]
        collab_vec = self._collab_sim[idx]
        scores = self._blend_scores(content_vec, collab_vec, mode)

        ranked = np.argsort(scores)[::-1]
        recommendations: list[dict] = []
        max_score = max(float(scores[ranked[0]]) if len(ranked) else 1.0, 1e-6)

        for cand_idx in ranked:
            if cand_idx == idx:
                continue
            record = self._movie_record(int(cand_idx))
            raw_score = float(scores[cand_idx])
            match_pct = int(round(min(99.0, max(35.0, (raw_score / max_score) * 96.0))))
            record["match_score"] = match_pct
            record["content_score"] = round(float(content_vec[cand_idx]), 4)
            record["collab_score"] = round(float(collab_vec[cand_idx]), 4)
            record["reason"] = self._explain_similarity([idx], int(cand_idx), mode)
            recommendations.append(record)
            if len(recommendations) >= top_n:
                break

        return recommendations

    def recommend_for_user(
        self,
        liked_movie_ids: Iterable[int],
        genre: str = "",
        mode: str = "hybrid",
        top_n: int = 12,
    ) -> list[dict]:
        liked_indices = [
            self._id_to_idx[int(mid)]
            for mid in liked_movie_ids
            if int(mid) in self._id_to_idx
        ]
        if not liked_indices:
            # Cold-start fallback: top Bayesian-rated movies
            results, _ = self.search_movies(genre=genre, sort_by="rating", limit=top_n)
            for r in results:
                r["match_score"] = int(round(r["vote_average"] * 10))
                r["content_score"] = 0.0
                r["collab_score"] = 0.0
                r["reason"] = "Top-rated audience favorite"
            return results

        content_vec = self._content_sim[liked_indices].mean(axis=0)
        collab_vec = self._collab_sim[liked_indices].mean(axis=0)
        scores = self._blend_scores(content_vec, collab_vec, mode)

        liked_set = set(liked_indices)
        g_target = genre.strip().lower()
        ranked = np.argsort(scores)[::-1]

        max_score = 1e-6
        for cand_idx in ranked:
            if int(cand_idx) not in liked_set:
                max_score = max(float(scores[cand_idx]), 1e-6)
                break

        recommendations: list[dict] = []
        for cand_idx in ranked:
            cand_i = int(cand_idx)
            if cand_i in liked_set:
                continue
            if g_target:
                cand_genres = str(self.movies_df.iloc[cand_i]["genres"]).lower().split("|")
                if g_target not in cand_genres:
                    continue

            record = self._movie_record(cand_i)
            raw_score = float(scores[cand_i])
            match_pct = int(round(min(99.0, max(40.0, (raw_score / max_score) * 97.0))))
            record["match_score"] = match_pct
            record["content_score"] = round(float(content_vec[cand_i]), 4)
            record["collab_score"] = round(float(collab_vec[cand_i]), 4)
            record["reason"] = self._explain_similarity(liked_indices, cand_i, mode)
            recommendations.append(record)
            if len(recommendations) >= top_n:
                break

        return recommendations

    def get_stats(self) -> dict:
        return {
            "total_movies": int(len(self.movies_df)),
            "total_users": self._n_users,
            "total_ratings": self._n_ratings,
            "total_genres": len(self.get_all_genres()),
            "tfidf_vocab_size": int(len(self._tfidf.vocabulary_)),
            "svd_components": int(self._svd.n_components),
            "svd_explained_variance": round(self._svd_explained_variance, 4),
            "weights": {
                "content": self.weights.content,
                "collaborative": self.weights.collaborative,
                "quality": self.weights.quality,
            },
        }
