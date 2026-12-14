"""Automated tests for the Hybrid Movie Recommendation System."""

from fastapi.testclient import TestClient

from app.main import app, recommender

client = TestClient(app)


def test_dataset_loaded() -> None:
    stats = recommender.get_stats()
    assert stats["total_movies"] >= 90
    assert stats["total_ratings"] > 1000
    assert stats["tfidf_vocab_size"] > 100
    assert stats["svd_components"] >= 2


def test_content_based_similar_nolan_scifi() -> None:
    # Movie 1 is Inception (Christopher Nolan, Sci-Fi|Action|Thriller)
    recs = recommender.recommend_similar(movie_id=1, mode="content", top_n=5)
    assert len(recs) == 5
    titles = [r["title"] for r in recs]
    assert "Inception" not in titles
    # Interstellar / The Prestige / Memento / Shutter Island should rank highly
    assert any(t in titles for t in ["Interstellar", "The Prestige", "Memento", "Shutter Island"])


def test_collaborative_filtering_returns_valid_scores() -> None:
    # Movie 51 is Spirited Away
    recs = recommender.recommend_similar(movie_id=51, mode="collaborative", top_n=5)
    assert len(recs) == 5
    for r in recs:
        assert 0.0 <= r["collab_score"] <= 1.0
        assert 35 <= r["match_score"] <= 99


def test_hybrid_for_user_excludes_liked_and_filters_genre() -> None:
    liked = [1, 2]  # Inception, Interstellar
    recs = recommender.recommend_for_user(liked_movie_ids=liked, genre="Sci-Fi", mode="hybrid", top_n=8)
    assert len(recs) > 0
    for r in recs:
        assert r["movie_id"] not in liked
        assert "Sci-Fi" in r["genres"]


def test_cold_start_for_user_fallback() -> None:
    recs = recommender.recommend_for_user(liked_movie_ids=[], mode="hybrid", top_n=5)
    assert len(recs) == 5
    assert all("reason" in r for r in recs)


def test_api_endpoints() -> None:
    assert client.get("/").status_code == 200
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    search = client.get("/api/movies?q=Dune")
    assert search.status_code == 200
    assert any("Dune" in m["title"] for m in search.json()["items"])

    similar = client.get("/api/recommend/similar/1?mode=hybrid&top_n=6")
    assert similar.status_code == 200
    assert len(similar.json()["recommendations"]) == 6

    missing = client.get("/api/recommend/similar/999999")
    assert missing.status_code == 404

    for_you = client.post(
        "/api/recommend/for-you",
        json={"liked_movie_ids": [1, 13], "mode": "hybrid", "top_n": 5},
    )
    assert for_you.status_code == 200
    assert len(for_you.json()["recommendations"]) == 5
