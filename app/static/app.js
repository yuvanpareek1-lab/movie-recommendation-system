const state = {
  tab: "explore", // "explore" | "foryou"
  mode: "hybrid", // "hybrid" | "content" | "collaborative"
  query: "",
  genre: "",
  sortBy: "popularity",
  likedIds: JSON.parse(localStorage.getItem("cinematch_liked_ids") || "[]"),
  moviesCache: new Map(),
};

const el = {
  statsPills: document.getElementById("statsPills"),
  tabBtns: document.querySelectorAll(".tab-btn"),
  likedCountBadge: document.getElementById("likedCountBadge"),
  modeSelect: document.getElementById("modeSelect"),
  searchInput: document.getElementById("searchInput"),
  sortSelect: document.getElementById("sortSelect"),
  genreStrip: document.getElementById("genreStrip"),
  likedBanner: document.getElementById("likedBanner"),
  likedBannerSubtitle: document.getElementById("likedBannerSubtitle"),
  likedChips: document.getElementById("likedChips"),
  clearLikesBtn: document.getElementById("clearLikesBtn"),
  resultsCount: document.getElementById("resultsCount"),
  movieGrid: document.getElementById("movieGrid"),
  movieModal: document.getElementById("movieModal"),
  modalBody: document.getElementById("modalBody"),
  modalClose: document.getElementById("modalClose"),
};

function saveLikes() {
  localStorage.setItem("cinematch_liked_ids", JSON.stringify(state.likedIds));
  el.likedCountBadge.textContent = String(state.likedIds.length);
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function fetchJson(url, options) {
  const res = await fetch(url, options);
  if (!res.ok) throw new Error(`Request failed: ${res.status}`);
  return res.json();
}

async function loadStatsAndGenres() {
  const [stats, genresData] = await Promise.all([
    fetchJson("/api/stats"),
    fetchJson("/api/genres"),
  ]);

  el.statsPills.innerHTML = `
    <span class="stat-pill"><strong>${stats.total_movies}</strong> Movies</span>
    <span class="stat-pill"><strong>${stats.total_ratings.toLocaleString()}</strong> User Ratings</span>
    <span class="stat-pill"><strong>${stats.tfidf_vocab_size.toLocaleString()}</strong> TF-IDF Terms</span>
    <span class="stat-pill"><strong>${stats.svd_components}</strong> SVD Factors</span>
  `;

  const pills = ['<button class="genre-pill active" data-genre="">All Genres</button>'];
  for (const g of genresData.genres) {
    pills.push(`<button class="genre-pill" data-genre="${escapeHtml(g)}">${escapeHtml(g)}</button>`);
  }
  el.genreStrip.innerHTML = pills.join("");
}

function toggleLike(movieId, event) {
  if (event) event.stopPropagation();
  const idx = state.likedIds.indexOf(movieId);
  if (idx >= 0) {
    state.likedIds.splice(idx, 1);
  } else {
    state.likedIds.push(movieId);
  }
  saveLikes();
  renderCurrentView();
}

function renderMovieCard(movie, isRec = false) {
  state.moviesCache.set(movie.movie_id, movie);
  const isLiked = state.likedIds.includes(movie.movie_id);
  const genresHtml = movie.genres
    .slice(0, 3)
    .map((g) => `<span class="tag">${escapeHtml(g)}</span>`)
    .join("");

  const reasonHtml = isRec && movie.reason
    ? `<div class="card-reason">${escapeHtml(movie.reason)}</div>`
    : "";

  const footerRight = isRec && movie.match_score !== undefined
    ? `<span class="match-pill">${movie.match_score}% Match</span>`
    : `<span class="similar-link">Find Similar →</span>`;

  return `
    <article class="movie-card" data-movie-id="${movie.movie_id}">
      <div>
        <div class="card-top">
          <div>
            <h3 class="card-title">${escapeHtml(movie.title)}</h3>
            <div class="card-meta">${movie.year} · ${escapeHtml(movie.director)} · ${movie.runtime}m</div>
          </div>
          <button
            class="like-btn ${isLiked ? "liked" : ""}"
            data-like-id="${movie.movie_id}"
            title="${isLiked ? "Remove from Liked" : "Like movie"}"
            aria-label="Like ${escapeHtml(movie.title)}"
          >
            ${isLiked ? "♥" : "♡"}
          </button>
        </div>

        <div class="card-genres" style="margin-top: 10px;">
          ${genresHtml}
        </div>

        <p class="card-overview" style="margin-top: 10px;">
          ${escapeHtml(movie.overview)}
        </p>
      </div>

      <div>
        ${reasonHtml}
        <div class="card-footer" style="margin-top: 10px;">
          <span class="rating-pill">★ ${movie.vote_average.toFixed(1)}</span>
          ${footerRight}
        </div>
      </div>
    </article>
  `;
}

async function renderLikedChips() {
  if (state.likedIds.length === 0) {
    el.likedChips.innerHTML = "";
    el.clearLikesBtn.classList.add("hidden");
    el.likedBannerSubtitle.textContent =
      "No liked movies yet — showing top-rated picks. Click ♡ on any movie to personalize!";
    return;
  }

  el.clearLikesBtn.classList.remove("hidden");
  el.likedBannerSubtitle.textContent = `Blending TF-IDF & SVD signals from ${state.likedIds.length} liked movie(s) using ${state.mode.toUpperCase()} mode:`;

  const chips = [];
  for (const id of state.likedIds) {
    let m = state.moviesCache.get(id);
    if (!m) {
      try {
        m = await fetchJson(`/api/movies/${id}`);
        state.moviesCache.set(id, m);
      } catch {
        continue;
      }
    }
    chips.push(`
      <span class="liked-chip">
        ${escapeHtml(m.title)}
        <button data-remove-like="${m.movie_id}" title="Remove">✕</button>
      </span>
    `);
  }
  el.likedChips.innerHTML = chips.join("");
}

async function renderCurrentView() {
  if (state.tab === "explore") {
    el.likedBanner.classList.add("hidden");
    const params = new URLSearchParams({
      q: state.query,
      genre: state.genre,
      sort_by: state.sortBy,
      limit: "100",
    });
    const data = await fetchJson(`/api/movies?${params.toString()}`);
    el.resultsCount.textContent = `Showing ${data.items.length} of ${data.total} movies`;
    el.movieGrid.innerHTML = data.items.length
      ? data.items.map((m) => renderMovieCard(m, false)).join("")
      : `<p style="color: var(--text-muted);">No movies match your filters.</p>`;
  } else {
    el.likedBanner.classList.remove("hidden");
    await renderLikedChips();
    const data = await fetchJson("/api/recommend/for-you", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        liked_movie_ids: state.likedIds,
        genre: state.genre,
        mode: state.mode,
        top_n: 16,
      }),
    });
    el.resultsCount.textContent = `Top ${data.recommendations.length} personalized recommendations (${state.mode} mode)`;
    el.movieGrid.innerHTML = data.recommendations.length
      ? data.recommendations.map((m) => renderMovieCard(m, true)).join("")
      : `<p style="color: var(--text-muted);">No recommendations found for that genre filter.</p>`;
  }
}

async function openMovieModal(movieId) {
  el.movieModal.classList.remove("hidden");
  el.modalBody.innerHTML = `<p style="color: var(--text-muted);">Computing ${state.mode} recommendations...</p>`;

  const data = await fetchJson(`/api/recommend/similar/${movieId}?mode=${state.mode}&top_n=9`);
  const m = data.source;

  const recItemsHtml = data.recommendations
    .map(
      (rec) => `
      <div class="rec-item" data-modal-movie="${rec.movie_id}">
        <div class="rec-item-head">
          <div class="rec-item-title">${escapeHtml(rec.title)} (${rec.year})</div>
          <span class="match-pill">${rec.match_score}%</span>
        </div>
        <div class="rec-item-meta">★ ${rec.vote_average.toFixed(1)} · ${escapeHtml(rec.genres.slice(0, 2).join(", "))}</div>
        <div class="rec-item-reason">${escapeHtml(rec.reason)}</div>
        <div class="rec-scores">Content: ${(rec.content_score * 100).toFixed(0)}% · Collab: ${(rec.collab_score * 100).toFixed(0)}%</div>
      </div>
    `
    )
    .join("");

  el.modalBody.innerHTML = `
    <div class="modal-header">
      <h2>${escapeHtml(m.title)} <span style="color: var(--text-muted); font-weight: 400;">(${m.year})</span></h2>
      ${m.tagline ? `<div class="modal-tagline">"${escapeHtml(m.tagline)}"</div>` : ""}
    </div>
    <div class="modal-details">
      <div class="card-genres" style="margin-top: 10px;">
        ${m.genres.map((g) => `<span class="tag">${escapeHtml(g)}</span>`).join("")}
        <span class="tag">★ ${m.vote_average.toFixed(1)} (${m.vote_count.toLocaleString()} votes)</span>
        <span class="tag">${m.runtime} min</span>
      </div>
      <p>${escapeHtml(m.overview)}</p>
      <p><strong>Director:</strong> ${escapeHtml(m.director)} &nbsp;|&nbsp; <strong>Cast:</strong> ${escapeHtml(m.cast.join(", "))}</p>
    </div>

    <div class="rec-section-title">
      <span>Similar Movies (${escapeHtml(state.mode.toUpperCase())} Engine)</span>
    </div>
    <div class="rec-list">
      ${recItemsHtml}
    </div>
  `;
}

// Event Listeners
el.tabBtns.forEach((btn) => {
  btn.addEventListener("click", () => {
    el.tabBtns.forEach((b) => {
      b.classList.remove("active");
      b.setAttribute("aria-selected", "false");
    });
    btn.classList.add("active");
    btn.setAttribute("aria-selected", "true");
    state.tab = btn.dataset.tab;
    renderCurrentView();
  });
});

el.modeSelect.addEventListener("change", (e) => {
  state.mode = e.target.value;
  if (state.tab === "foryou") renderCurrentView();
});

let searchTimer;
el.searchInput.addEventListener("input", (e) => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => {
    state.query = e.target.value;
    if (state.tab !== "explore") {
      state.tab = "explore";
      el.tabBtns[0].click();
      return;
    }
    renderCurrentView();
  }, 180);
});

el.sortSelect.addEventListener("change", (e) => {
  state.sortBy = e.target.value;
  renderCurrentView();
});

el.genreStrip.addEventListener("click", (e) => {
  const pill = e.target.closest(".genre-pill");
  if (!pill) return;
  document.querySelectorAll(".genre-pill").forEach((p) => p.classList.remove("active"));
  pill.classList.add("active");
  state.genre = pill.dataset.genre;
  renderCurrentView();
});

el.movieGrid.addEventListener("click", (e) => {
  const likeBtn = e.target.closest("[data-like-id]");
  if (likeBtn) {
    toggleLike(Number(likeBtn.dataset.likeId), e);
    return;
  }
  const card = e.target.closest("[data-movie-id]");
  if (card) {
    openMovieModal(Number(card.dataset.movieId));
  }
});

el.likedChips.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-remove-like]");
  if (btn) toggleLike(Number(btn.dataset.removeLike));
});

el.clearLikesBtn.addEventListener("click", () => {
  state.likedIds = [];
  saveLikes();
  renderCurrentView();
});

el.modalBody.addEventListener("click", (e) => {
  const recItem = e.target.closest("[data-modal-movie]");
  if (recItem) openMovieModal(Number(recItem.dataset.modalMovie));
});

el.modalClose.addEventListener("click", () => el.movieModal.classList.add("hidden"));
el.movieModal.addEventListener("click", (e) => {
  if (e.target === el.movieModal) el.movieModal.classList.add("hidden");
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") el.movieModal.classList.add("hidden");
});

// Init
saveLikes();
loadStatsAndGenres().then(renderCurrentView);
