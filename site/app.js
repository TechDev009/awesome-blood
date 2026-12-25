(() => {
  "use strict";

  const PAGE_SIZE = 60;

  const state = {
    meta: null,
    repos: [],
    scope: "curated",
    category: "All",
    quick: "all",
    query: "",
    sort: "stars",
    view: "grid",
    limit: PAGE_SIZE,
    buildersLimit: 12,
    persona: "creator",
    activeRepo: null,
    filtered: [],
  };

  const els = {
    statRepos: document.getElementById("stat-repos"),
    statCurated: document.getElementById("stat-curated"),
    statLoc: document.getElementById("stat-loc"),
    statCoreStars: document.getElementById("stat-core-stars"),
    statTotalStars: document.getElementById("stat-total-stars"),
    statOwners: document.getElementById("stat-owners"),
    statUpdated: document.getElementById("stat-updated"),
    heroRelease: document.getElementById("hero-release"),
    scopeAllCount: document.getElementById("scope-all-count"),
    spotlightGrid: document.getElementById("spotlight-grid"),
    chartCreation: document.getElementById("chart-creation"),
    chartStars: document.getElementById("chart-stars"),
    chartReposDelta: document.getElementById("chart-repos-delta"),
    chartStarsDelta: document.getElementById("chart-stars-delta"),
    breakdownCats: document.getElementById("breakdown-categories"),
    breakdownPurity: document.getElementById("breakdown-purity"),
    breakdownPurePct: document.getElementById("breakdown-pure-pct"),
    buildersGrid: document.getElementById("builders-grid"),
    buildersMoreWrap: document.getElementById("builders-more-wrap"),
    buildersMoreBtn: document.getElementById("builders-more-btn"),
    surpriseBtn: document.getElementById("surprise-btn"),
    searchInput: document.getElementById("search-input"),
    searchClear: document.getElementById("search-clear"),
    sortSelect: document.getElementById("sort-select"),
    categoryPills: document.getElementById("category-pills"),
    resultsCount: document.getElementById("results-count"),
    resetFilters: document.getElementById("reset-filters"),
    emptyReset: document.getElementById("empty-reset"),
    emptyState: document.getElementById("empty-state"),
    repoGrid: document.getElementById("repo-grid"),
    repoTableWrap: document.getElementById("repo-table-wrap"),
    repoTableBody: document.getElementById("repo-table-body"),
    loadMoreWrap: document.getElementById("load-more-wrap"),
    loadMoreBtn: document.getElementById("load-more-btn"),
    dialog: document.getElementById("repo-dialog"),
    dialogOwner: document.getElementById("dialog-owner"),
    dialogTitle: document.getElementById("dialog-title"),
    dialogDesc: document.getElementById("dialog-desc"),
    dialogBadges: document.getElementById("dialog-badges"),
    dialogMetrics: document.getElementById("dialog-metrics"),
    dialogCmdLabel: document.getElementById("dialog-cmd-label"),
    dialogCmd: document.getElementById("dialog-cmd"),
    dialogCopyCmd: document.getElementById("dialog-copy-cmd"),
    dialogGhLink: document.getElementById("dialog-gh-link"),
    dialogHomeLink: document.getElementById("dialog-home-link"),
    shareCanvas: document.getElementById("share-canvas"),
    shareText: document.getElementById("share-text"),
    shareXBtn: document.getElementById("share-x-btn"),
    shareCopyImg: document.getElementById("share-copy-img"),
    shareDlImg: document.getElementById("share-dl-img"),
    shareCopyLink: document.getElementById("share-copy-link"),
    themeToggle: document.getElementById("theme-toggle"),
    toast: document.getElementById("toast"),
  };

  // --- Utilities ---
  const fmtNum = (n) => new Intl.NumberFormat("en-US").format(n || 0);
  const fmtCompact = (n) => {
    if (!n) return "0";
    if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
    if (n >= 1_000) return `${(n / 1_000).toFixed(1)}k`;
    return String(n);
  };
  const fmtDate = (iso) => {
    if (!iso) return "—";
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return "—";
    return d.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  };
  const esc = (s) => {
    const div = document.createElement("div");
    div.textContent = s == null ? "" : String(s);
    return div.innerHTML;
  };

  let toastTimer = null;
  function showToast(msg) {
    els.toast.textContent = msg;
    els.toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      els.toast.hidden = true;
    }, 1900);
  }

  async function copyText(text, label = "Copied to clipboard") {
    try {
      await navigator.clipboard.writeText(text);
      showToast(label);
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.append(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast(label);
    }
  }

  // --- Theme toggle (two-state per Modern Web Guidance) ---
  const themeMeta = document.querySelector('meta[name="color-scheme"]');
  const sysDarkMQ = window.matchMedia("(prefers-color-scheme: dark)");

  function getRenderedScheme() {
    const c = themeMeta.content;
    if (c === "light" || c === "dark") return c;
    return sysDarkMQ.matches ? "dark" : "light";
  }

  els.themeToggle.addEventListener("click", () => {
    const target = getRenderedScheme() === "dark" ? "light" : "dark";
    const sys = sysDarkMQ.matches ? "dark" : "light";
    try {
      if (target === sys) {
        localStorage.removeItem("color-scheme");
        themeMeta.content = "light dark";
      } else {
        localStorage.setItem("color-scheme", target);
        themeMeta.content = target;
      }
    } catch {
      themeMeta.content = target === sys ? "light dark" : target;
    }
  });

  window.addEventListener("storage", (e) => {
    if (e.key === "color-scheme") {
      themeMeta.content = e.newValue === "light" || e.newValue === "dark" ? e.newValue : "light dark";
    }
  });

  // Safari fallback for <dialog closedby="any">
  if (!("closedBy" in HTMLDialogElement.prototype)) {
    const outside = (e, dialog) => {
      const r = dialog.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    let pressedOutside = false;
    els.dialog.addEventListener("pointerdown", (e) => {
      pressedOutside = outside(e, els.dialog);
    });
    els.dialog.addEventListener("pointerup", (e) => {
      if (pressedOutside && outside(e, els.dialog)) els.dialog.close();
    });
  }

  // --- Charts (crisp pure SVG) ---
  function renderBarChart(container, series) {
    if (!series || !series.length) {
      container.innerHTML = "";
      return;
    }
    const width = 540;
    const height = 165;
    const padL = 8;
    const padR = 8;
    const padT = 18;
    const padB = 26;
    const innerW = width - padL - padR;
    const innerH = height - padT - padB;
    const maxV = Math.max(...series.map((d) => d.created ?? d.count ?? d.value ?? 0), 1);
    const barGap = 4;
    const barW = Math.max(4, innerW / series.length - barGap);

    const bars = series
      .map((d, i) => {
        const val = d.created ?? d.count ?? d.value ?? 0;
        const h = Math.max(2, (val / maxV) * innerH);
        const x = padL + i * (innerW / series.length) + barGap / 2;
        const y = padT + innerH - h;
        const label = (d.date || "").slice(5);
        const showLabel = i === 0 || i === series.length - 1 || i === Math.floor(series.length / 2);
        return `
          <g>
            <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${h.toFixed(1)}" rx="3" fill="var(--crimson)" fill-opacity="${0.42 + (i / series.length) * 0.58}">
              <title>${esc(d.date)}: ${fmtNum(val)} repos${d.partial ? " (partial)" : ""}</title>
            </rect>
            ${showLabel ? `<text x="${(x + barW / 2).toFixed(1)}" y="${height - 8}" text-anchor="middle" font-size="10" fill="var(--muted)" font-family="var(--font-mono)">${esc(label)}</text>` : ""}
          </g>`;
      })
      .join("");

    const peak = Math.max(...series.map((d) => d.created ?? d.count ?? 0));
    els.chartReposDelta.textContent = `Peak: ${fmtNum(peak)}/day`;

    container.innerHTML = `<svg viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" aria-hidden="true">
      <line x1="${padL}" y1="${padT + innerH}" x2="${width - padR}" y2="${padT + innerH}" stroke="var(--line-strong)" stroke-width="1"/>
      ${bars}
    </svg>`;
  }

  function renderAreaChart(container, series) {
    if (!series || !series.length) {
      container.innerHTML = "";
      return;
    }
    const width = 540;
    const height = 165;
    const padL = 8;
    const padR = 8;
    const padT = 18;
    const padB = 26;
    const innerW = width - padL - padR;
    const innerH = height - padT - padB;
    const vals = series.map((d) => d.stars ?? d.count ?? d.value ?? 0);
    const minV = Math.min(...vals);
    const maxV = Math.max(...vals, minV + 1);

    const pts = series.map((d, i) => {
      const val = d.stars ?? d.count ?? d.value ?? 0;
      const x = padL + (i / Math.max(series.length - 1, 1)) * innerW;
      const y = padT + innerH - ((val - minV) / (maxV - minV)) * innerH;
      return [x, y, val, d.at || d.date || ""];
    });

    const lineD = pts.map(([x, y], i) => `${i === 0 ? "M" : "L"}${x.toFixed(1)} ${y.toFixed(1)}`).join(" ");
    const areaD = `${lineD} L${pts[pts.length - 1][0].toFixed(1)} ${padT + innerH} L${pts[0][0].toFixed(1)} ${padT + innerH} Z`;
    const last = pts[pts.length - 1];
    const firstVal = pts[0][2];
    const firstDate = (pts[0][3] || "").slice(5, 10);
    const lastDate = (last[3] || "").slice(5, 10);
    els.chartStarsDelta.textContent = `${fmtCompact(last[2])} ★ (+${fmtCompact(Math.max(0, last[2] - firstVal))})`;

    container.innerHTML = `<svg viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" aria-hidden="true">
      <defs>
        <linearGradient id="star-fill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="var(--crimson)" stop-opacity="0.34"/>
          <stop offset="100%" stop-color="var(--crimson)" stop-opacity="0.0"/>
        </linearGradient>
      </defs>
      <line x1="${padL}" y1="${padT + innerH}" x2="${width - padR}" y2="${padT + innerH}" stroke="var(--line-strong)" stroke-width="1"/>
      <path d="${areaD}" fill="url(#star-fill)"/>
      <path d="${lineD}" fill="none" stroke="var(--crimson)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="${last[0].toFixed(1)}" cy="${last[1].toFixed(1)}" r="4" fill="var(--crimson)"/>
      <text x="${padL}" y="${height - 8}" font-size="10" fill="var(--muted)" font-family="var(--font-mono)">${esc(firstDate)}</text>
      <text x="${width - padR}" y="${height - 8}" text-anchor="end" font-size="10" fill="var(--muted)" font-family="var(--font-mono)">${esc(lastDate)}</text>
    </svg>`;
  }

  // --- Card & Table rendering ---
  function starSvg() {
    return `<svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>`;
  }

  function createCard(r) {
    const art = document.createElement("article");
    art.className = `repo-card${r.featured ? " is-featured" : ""}`;
    art.dataset.id = r.id;

    const pct = Math.round((r.bloodShare || 0) * 100);
    const officialTag = r.official ? `<span class="badge badge-official">official</span>` : "";
    const catTag = `<span class="badge">${esc(r.category)}</span>`;
    const extraTags = (r.tags || [])
      .filter((t) => t !== "official")
      .slice(0, 2)
      .map((t) => `<span class="badge">#${esc(t)}</span>`)
      .join("");
    const locLabel = r.codeLines > 0 ? `${fmtCompact(r.codeLines)} LOC` : "—";

    art.innerHTML = `
      <div class="card-head">
        <div class="card-title-wrap">
          <span class="card-owner">${esc(r.owner)}/</span>
          <h3 class="card-title">
            <button type="button" class="card-open" data-open="${esc(r.id)}">${esc(r.name)}</button>
          </h3>
        </div>
        <span class="card-stars" aria-label="${fmtNum(r.stars)} stars">${starSvg()}${fmtCompact(r.stars)}</span>
      </div>
      <p class="card-desc">${esc(r.description)}</p>
      <div class="card-tags">${officialTag}${catTag}${extraTags}</div>
      <div class="card-foot">
        <span class="blood-meter" title="${pct}% Blood source (${locLabel})">
          <span class="meter-track" aria-hidden="true"><span class="meter-fill" style="width:${pct}%"></span></span>
          <span>${pct > 0 ? `${pct}% · ` : ""}${locLabel}</span>
        </span>
        <a class="card-ext" href="${esc(r.url)}" target="_blank" rel="noopener" aria-label="Open ${esc(r.name)} on GitHub">GitHub ↗</a>
      </div>
    `;
    return art;
  }

  function createRow(r) {
    const tr = document.createElement("tr");
    const pct = Math.round((r.bloodShare || 0) * 100);
    tr.innerHTML = `
      <td>
        <button type="button" class="tbl-title" data-open="${esc(r.id)}">${esc(r.name)}</button>
        <span class="tbl-desc">${esc(r.owner)} · ${esc(r.description)}</span>
      </td>
      <td><span class="badge${r.official ? " badge-official" : ""}">${esc(r.category)}</span></td>
      <td class="num">${fmtNum(r.stars)}</td>
      <td class="num">${r.codeLines > 0 ? fmtCompact(r.codeLines) : "—"}</td>
      <td class="num">${pct > 0 ? `${pct}%` : "—"}</td>
      <td class="num">${fmtDate(r.pushedAt)}</td>
    `;
    return tr;
  }

  // --- Filtering & Sorting ---
  function scopePool() {
    if (state.scope === "official") return state.repos.filter((r) => r.official);
    if (state.scope === "curated") return state.repos.filter((r) => r.curated);
    return state.repos;
  }

  function renderCategoryPills() {
    const pool = scopePool();
    const counts = new Map();
    for (const r of pool) {
      counts.set(r.category, (counts.get(r.category) || 0) + 1);
    }
    const ordered = ["All", ...(state.meta.categories || []).map((c) => c.name).filter((n) => counts.has(n))];
    els.categoryPills.innerHTML = ordered
      .map((cat) => {
        const count = cat === "All" ? pool.length : counts.get(cat) || 0;
        const active = state.category === cat;
        return `<button type="button" class="pill${active ? " active" : ""}" data-cat="${esc(cat)}" aria-pressed="${active}">
          <span>${esc(cat)}</span><span class="pill-n">${fmtNum(count)}</span>
        </button>`;
      })
      .join("");
  }

  function applyFilters(resetLimit = false) {
    if (resetLimit) state.limit = PAGE_SIZE;
    const pool = scopePool();
    const q = state.query.trim().toLowerCase();

    let list = pool.filter((r) => {
      if (state.category !== "All" && r.category !== state.category) return false;
      if (state.quick === "pure" && (r.bloodShare || 0) < 0.85) return false;
      if (state.quick === "mit" && (r.license || "").toUpperCase() !== "MIT") return false;
      if (state.quick === "fresh") {
        const ref = state.meta && state.meta.generatedAt ? Date.parse(state.meta.generatedAt) : Date.now();
        const pushed = r.pushedAt ? Date.parse(r.pushedAt) : 0;
        if (!pushed || ref - pushed > 36 * 60 * 60 * 1000) return false;
      }
      if (!q) return true;
      const hay = `${r.id} ${r.name} ${r.owner} ${r.description} ${r.category} ${(r.tags || []).join(" ")}`.toLowerCase();
      return hay.includes(q);
    });

    list = [...list].sort((a, b) => {
      switch (state.sort) {
        case "loc":
          return b.codeLines - a.codeLines || b.stars - a.stars;
        case "pushed":
          return (b.pushedAt || "").localeCompare(a.pushedAt || "");
        case "newest":
          return (b.createdAt || "").localeCompare(a.createdAt || "");
        case "name":
          return a.name.localeCompare(b.name);
        case "stars":
        default:
          return b.stars - a.stars || b.codeLines - a.codeLines || a.name.localeCompare(b.name);
      }
    });

    state.filtered = list;
    renderResults();
  }

  function renderResults() {
    const total = state.filtered.length;
    const shown = state.filtered.slice(0, state.limit);

    const hasFilters = state.category !== "All" || state.quick !== "all" || state.query.trim() !== "" || state.scope !== "curated";
    els.resetFilters.hidden = !hasFilters;
    els.searchClear.hidden = state.query === "";

    const sortLabels = {
      stars: "Most Stars",
      loc: "Most Blood LOC",
      pushed: "Recently Updated",
      newest: "Newest",
      name: "Name A–Z",
    };
    const scopeLabel = state.scope === "all" ? "all" : state.scope;
    els.resultsCount.textContent = `Showing ${fmtNum(shown.length)} of ${fmtNum(total)} ${scopeLabel} repositories · sorted by ${sortLabels[state.sort] || state.sort}`;

    els.emptyState.hidden = total > 0;
    els.repoGrid.hidden = state.view !== "grid" || total === 0;
    els.repoTableWrap.hidden = state.view !== "table" || total === 0;
    els.loadMoreWrap.hidden = total <= state.limit;

    if (total > state.limit) {
      els.loadMoreBtn.textContent = `Load more (${fmtNum(total - state.limit)} remaining)`;
    }

    if (state.view === "grid") {
      // Reuse existing DOM nodes on reorder using moveBefore (with append fallback)
      const existing = new Map();
      for (const el of els.repoGrid.children) {
        if (el.dataset && el.dataset.id) existing.set(el.dataset.id, el);
      }
      const sameSet =
        existing.size === shown.length && shown.every((r) => existing.has(r.id));
      if (sameSet) {
        const move = Object.hasOwn(Element.prototype, "moveBefore")
          ? (node) => els.repoGrid.moveBefore(node, null)
          : (node) => els.repoGrid.append(node);
        const ordered = shown.map((r) => existing.get(r.id));
        const run = () => {
          for (const node of ordered) move(node);
        };
        if (shown.length <= 120 && els.repoGrid.startViewTransition) {
          els.repoGrid.startViewTransition(run);
        } else {
          run();
        }
      } else {
        const frag = document.createDocumentFragment();
        for (const r of shown) frag.append(existing.get(r.id) || createCard(r));
        els.repoGrid.innerHTML = "";
        els.repoGrid.append(frag);
      }
    } else {
      const frag = document.createDocumentFragment();
      for (const r of shown) frag.append(createRow(r));
      els.repoTableBody.innerHTML = "";
      els.repoTableBody.append(frag);
    }
  }

  function renderSpotlight() {
    const picks = state.repos
      .filter((r) => r.featured && r.id !== "anomalyco/blood")
      .slice(0, 8);
    // Always lead with anomalyco/blood
    const core = state.repos.find((r) => r.id === "anomalyco/blood");
    const list = core ? [core, ...picks.slice(0, 7)] : picks;
    const frag = document.createDocumentFragment();
    for (const r of list) frag.append(createCard(r));
    els.spotlightGrid.innerHTML = "";
    els.spotlightGrid.append(frag);
  }

  // --- Breakdown Cross-Filter Charts & Top Builders ---
  function renderBreakdownCharts() {
    const cats = [...(state.meta.categories || [])]
      .sort((a, b) => b.count - a.count)
      .slice(0, 10);
    const maxCat = Math.max(...cats.map((c) => c.count), 1);
    els.breakdownCats.innerHTML = cats
      .map((c) => {
        const pct = Math.max(4, Math.round((c.count / maxCat) * 100));
        const active = state.category === c.name && state.scope === "all";
        return `<button type="button" class="bar-row${active ? " active" : ""}" data-jump-cat="${esc(c.name)}">
          <span class="bar-name">${esc(c.name)}</span>
          <span class="bar-track" aria-hidden="true"><span class="bar-fill" style="width:${pct}%"></span></span>
          <span class="bar-val">${fmtNum(c.count)}</span>
        </button>`;
      })
      .join("");

    let pure = 0;
    let mostly = 0;
    let hybrid = 0;
    let unmeasured = 0;
    for (const r of state.repos) {
      const s = r.bloodShare || 0;
      if (s >= 0.85) pure++;
      else if (s >= 0.5) mostly++;
      else if (s > 0) hybrid++;
      else unmeasured++;
    }
    const measured = pure + mostly + hybrid || 1;
    els.breakdownPurePct.textContent = `${Math.round((pure / measured) * 100)}% Pure Blood`;
    const buckets = [
      { label: "Pure Blood (85%+)", count: pure },
      { label: "Mostly Blood (50–84%)", count: mostly },
      { label: "Hybrid (<50%)", count: hybrid },
      { label: "Docs / Tooling / Other", count: unmeasured },
    ];
    const maxB = Math.max(...buckets.map((b) => b.count), 1);
    els.breakdownPurity.innerHTML = buckets
      .map((b) => {
        const pct = Math.max(4, Math.round((b.count / maxB) * 100));
        return `<div class="bar-row is-static">
          <span class="bar-name">${esc(b.label)}</span>
          <span class="bar-track" aria-hidden="true"><span class="bar-fill" style="width:${pct}%"></span></span>
          <span class="bar-val">${fmtNum(b.count)}</span>
        </div>`;
      })
      .join("");
  }

  function renderBuilders() {
    const map = new Map();
    for (const r of state.repos) {
      if (!r.owner) continue;
      const key = r.owner.toLowerCase();
      if (!map.has(key)) {
        map.set(key, { owner: r.owner, stars: 0, loc: 0, repos: [] });
      }
      const entry = map.get(key);
      entry.stars += r.stars || 0;
      entry.loc += r.codeLines || 0;
      entry.repos.push(r);
    }
    const sorted = [...map.values()]
      .filter((b) => b.stars > 0)
      .sort((a, b) => b.stars - a.stars || b.repos.length - a.repos.length);
    const shown = sorted.slice(0, state.buildersLimit);

    els.buildersGrid.innerHTML = shown
      .map((b, i) => {
        const topRepos = [...b.repos].sort((x, y) => y.stars - x.stars).slice(0, 3);
        return `<article class="builder-card">
          <div class="builder-head">
            <span class="builder-rank">#${i + 1}</span>
            <a class="builder-name" href="https://github.com/${esc(b.owner)}" target="_blank" rel="noopener">${esc(b.owner)}</a>
            <span class="builder-stats">★ ${fmtCompact(b.stars)} · ${b.repos.length} repo${b.repos.length > 1 ? "s" : ""}</span>
          </div>
          <div class="builder-repos">
            ${topRepos.map((r) => `<button type="button" class="builder-repo-btn" data-open="${esc(r.id)}">${esc(r.name)}</button>`).join("")}
          </div>
        </article>`;
      })
      .join("");

    els.buildersMoreWrap.hidden = sorted.length <= state.buildersLimit;
    if (sorted.length > state.buildersLimit) {
      els.buildersMoreBtn.textContent = `Show more builders (${fmtNum(Math.min(24, sorted.length - state.buildersLimit))} more)`;
    }
  }

  // --- Branded Share Card Canvas Generator (1200x630 OG PNG) ---
  function wrapCanvasText(ctx, text, x, y, maxWidth, lineHeight, maxLines) {
    const words = (text || "").split(/\s+/);
    let line = "";
    let lines = 0;
    for (let i = 0; i < words.length; i++) {
      const test = line ? `${line} ${words[i]}` : words[i];
      if (ctx.measureText(test).width > maxWidth && line) {
        lines++;
        if (lines === maxLines) {
          ctx.fillText(`${line.slice(0, -1)}…`, x, y);
          return y;
        }
        ctx.fillText(line, x, y);
        line = words[i];
        y += lineHeight;
      } else {
        line = test;
      }
    }
    if (line) ctx.fillText(line, x, y);
    return y;
  }

  function drawShareCard(r) {
    const canvas = els.shareCanvas;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const W = 1200;
    const H = 630;

    // Obsidian base + crimson radial glow
    ctx.fillStyle = "#08080b";
    ctx.fillRect(0, 0, W, H);
    const glow = ctx.createRadialGradient(W * 0.85, H * 0.12, 20, W * 0.85, H * 0.12, 560);
    glow.addColorStop(0, "rgba(255, 63, 84, 0.32)");
    glow.addColorStop(1, "rgba(255, 63, 84, 0)");
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, W, H);

    // Subtle hairline grid
    ctx.strokeStyle = "rgba(255,255,255,0.035)";
    ctx.lineWidth = 1;
    for (let gx = 0; gx < W; gx += 80) {
      ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke();
    }
    for (let gy = 0; gy < H; gy += 80) {
      ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke();
    }

    // Outer frame border
    ctx.strokeStyle = "rgba(255, 63, 84, 0.42)";
    ctx.lineWidth = 2;
    ctx.strokeRect(24, 24, W - 48, H - 48);

    // Header badge
    ctx.fillStyle = "#ff4d61";
    ctx.beginPath();
    ctx.arc(82, 86, 12, 0, Math.PI * 2);
    ctx.fill();
    ctx.font = "700 24px ui-monospace, Menlo, monospace";
    ctx.fillStyle = "#f2f0ee";
    ctx.fillText("AWESOME BLOOD", 110, 95);
    ctx.font = "600 20px ui-monospace, Menlo, monospace";
    ctx.fillStyle = "#ff4d61";
    const stamp = r.official ? "OFFICIAL ANOMALY" : r.featured ? "FEATURED BUILD" : "LISTED PROJECT";
    const sw = ctx.measureText(stamp).width;
    ctx.fillText(stamp, W - 76 - sw, 95);

    // Owner + Repo name
    ctx.font = "500 28px ui-monospace, Menlo, monospace";
    ctx.fillStyle = "#a8a2b0";
    ctx.fillText(`${r.owner} / ${r.category}`, 76, 198);

    ctx.font = "800 72px system-ui, -apple-system, sans-serif";
    ctx.fillStyle = "#ffffff";
    const titleText = r.name.length > 22 ? `${r.name.slice(0, 21)}…` : r.name;
    ctx.fillText(titleText, 76, 280);

    // Description
    ctx.font = "400 30px system-ui, -apple-system, sans-serif";
    ctx.fillStyle = "#d3ced8";
    wrapCanvasText(ctx, r.description, 76, 344, W - 152, 42, 2);

    // Metric pills row
    const pct = Math.round((r.bloodShare || 0) * 100);
    const stats = [
      ["STARS", r.stars > 0 ? `★ ${fmtNum(r.stars)}` : "—"],
      ["BLOOD SHARE", pct > 0 ? `${pct}%` : "—"],
      ["BLOOD LOC", r.codeLines > 0 ? fmtCompact(r.codeLines) : "—"],
    ];
    let sx = 76;
    for (const [lbl, val] of stats) {
      ctx.fillStyle = "rgba(255,255,255,0.06)";
      ctx.fillRect(sx, 444, 240, 88);
      ctx.strokeStyle = "rgba(255,255,255,0.12)";
      ctx.strokeRect(sx, 444, 240, 88);
      ctx.font = "600 16px ui-monospace, Menlo, monospace";
      ctx.fillStyle = "#a8a2b0";
      ctx.fillText(lbl, sx + 22, 474);
      ctx.font = "700 32px ui-monospace, Menlo, monospace";
      ctx.fillStyle = lbl === "BLOOD SHARE" ? "#ff4d61" : "#ffffff";
      ctx.fillText(val, sx + 22, 514);
      sx += 262;
    }

    // Footer URL
    ctx.font = "600 22px ui-monospace, Menlo, monospace";
    ctx.fillStyle = "#ff4d61";
    ctx.fillText("techdev009.github.io/awesome-blood", 76, 578);
    ctx.fillStyle = "#9c98a3";
    const rightTxt = "Community Directory · Blood Language";
    ctx.fillText(rightTxt, W - 76 - ctx.measureText(rightTxt).width, 578);
  }

  function shareUrlFor(r) {
    return `https://techdev009.github.io/awesome-blood/#repo=${encodeURIComponent(r.id)}`;
  }

  function updateShareCopy() {
    const r = state.activeRepo;
    if (!r) return;
    const shareUrl = shareUrlFor(r);
    const pct = Math.round((r.bloodShare || 0) * 100);
    const metricBit = pct > 0 ? ` (${pct}% Blood${r.codeLines > 0 ? `, ${fmtCompact(r.codeLines)} LOC` : ""})` : "";
    const text =
      state.persona === "creator"
        ? `My project ${r.name}${metricBit} is listed on Awesome Blood!\n\n${r.description}\n\n${shareUrl}`
        : `Check out ${r.owner}/${r.name}${metricBit} on Awesome Blood — ${r.description}\n\n${shareUrl}`;
    els.shareText.value = text;
    els.shareXBtn.href = `https://twitter.com/intent/tweet?text=${encodeURIComponent(text)}`;
  }

  // --- Dialog ---
  function openDialog(id, updateHash = true) {
    const r = state.repos.find((x) => x.id === id);
    if (!r) return;
    state.activeRepo = r;

    els.dialogOwner.textContent = `${r.owner} / ${r.category}`;
    els.dialogTitle.textContent = r.name;
    els.dialogDesc.textContent = r.description;

    const badges = [];
    if (r.official) badges.push(`<span class="badge badge-official">official</span>`);
    if (r.featured) badges.push(`<span class="badge badge-official">featured</span>`);
    if (r.license) badges.push(`<span class="badge">${esc(r.license)}</span>`);
    for (const t of r.tags || []) {
      if (t !== "official") badges.push(`<span class="badge">#${esc(t)}</span>`);
    }
    els.dialogBadges.innerHTML = badges.join("");

    const pct = Math.round((r.bloodShare || 0) * 100);
    els.dialogMetrics.innerHTML = `
      <div><dt>Stars</dt><dd>${fmtNum(r.stars)}</dd></div>
      <div><dt>Forks</dt><dd>${fmtNum(r.forks)}</dd></div>
      <div><dt>Blood LOC</dt><dd>${r.codeLines > 0 ? fmtNum(r.codeLines) : "—"}</dd></div>
      <div><dt>Blood Share</dt><dd>${pct > 0 ? `${pct}%` : "—"}</dd></div>
      <div><dt>Created</dt><dd>${fmtDate(r.createdAt)}</dd></div>
      <div><dt>Updated</dt><dd>${fmtDate(r.pushedAt)}</dd></div>
    `;

    const cmd = r.installCmd || r.cloneCmd;
    els.dialogCmdLabel.textContent = r.installCmd ? "Quick install" : "Clone repository";
    els.dialogCmd.textContent = cmd;
    els.dialogCopyCmd.onclick = () => copyText(cmd, "Command copied!");

    els.dialogGhLink.href = r.githubUrl || r.url;
    if (r.homepage && r.homepage !== r.githubUrl) {
      els.dialogHomeLink.href = r.homepage;
      els.dialogHomeLink.hidden = false;
    } else if (r.url !== r.githubUrl) {
      els.dialogHomeLink.href = r.url;
      els.dialogHomeLink.hidden = false;
    } else {
      els.dialogHomeLink.removeAttribute("href");
      els.dialogHomeLink.hidden = true;
    }

    drawShareCard(r);
    updateShareCopy();

    if (updateHash && window.location.hash !== `#repo=${encodeURIComponent(r.id)}`) {
      history.replaceState(null, "", `#repo=${encodeURIComponent(r.id)}`);
    }

    if (!els.dialog.open) els.dialog.showModal();
  }

  // --- Events ---
  document.addEventListener("click", (e) => {
    const openBtn = e.target.closest("[data-open]");
    if (openBtn) {
      openDialog(openBtn.dataset.open);
      return;
    }
    const copyBtn = e.target.closest("[data-copy]");
    if (copyBtn) {
      copyText(copyBtn.dataset.copy, "Install command copied!");
      return;
    }
    const scopeBtn = e.target.closest("[data-scope]");
    if (scopeBtn) {
      state.scope = scopeBtn.dataset.scope;
      state.category = "All";
      document.querySelectorAll("[data-scope]").forEach((b) => {
        const active = b === scopeBtn;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      renderCategoryPills();
      applyFilters(true);
      return;
    }
    const catBtn = e.target.closest("[data-cat]");
    if (catBtn) {
      state.category = catBtn.dataset.cat;
      document.querySelectorAll("[data-cat]").forEach((b) => {
        const active = b === catBtn;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      applyFilters(true);
      return;
    }
    const viewBtn = e.target.closest("[data-view]");
    if (viewBtn) {
      state.view = viewBtn.dataset.view;
      document.querySelectorAll("[data-view]").forEach((b) => {
        const active = b === viewBtn;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      renderResults();
      return;
    }
    const quickBtn = e.target.closest("[data-quick]");
    if (quickBtn) {
      state.quick = quickBtn.dataset.quick;
      document.querySelectorAll("[data-quick]").forEach((b) => {
        const active = b === quickBtn;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      applyFilters(true);
      return;
    }
    const jumpBtn = e.target.closest("[data-jump-cat]");
    if (jumpBtn) {
      state.scope = "all";
      state.category = jumpBtn.dataset.jumpCat;
      state.quick = "all";
      document.querySelectorAll("[data-scope]").forEach((b) => {
        const active = b.dataset.scope === "all";
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      document.querySelectorAll("[data-quick]").forEach((b) => {
        const active = b.dataset.quick === "all";
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      renderBreakdownCharts();
      renderCategoryPills();
      applyFilters(true);
      document.getElementById("directory").scrollIntoView({ behavior: "smooth" });
      return;
    }
    const personaBtn = e.target.closest("[data-persona]");
    if (personaBtn) {
      state.persona = personaBtn.dataset.persona;
      document.querySelectorAll("[data-persona]").forEach((b) => {
        const active = b === personaBtn;
        b.classList.toggle("active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      updateShareCopy();
    }
  });

  els.dialog.addEventListener("close", () => {
    if (window.location.hash.startsWith("#repo=")) {
      history.replaceState(null, "", window.location.pathname + window.location.search);
    }
  });

  els.shareText.addEventListener("input", () => {
    els.shareXBtn.href = `https://twitter.com/intent/tweet?text=${encodeURIComponent(els.shareText.value)}`;
  });

  els.shareCopyLink.addEventListener("click", () => {
    if (state.activeRepo) copyText(shareUrlFor(state.activeRepo), "Share link copied!");
  });

  els.shareDlImg.addEventListener("click", () => {
    if (!state.activeRepo || !els.shareCanvas) return;
    const a = document.createElement("a");
    a.download = `${state.activeRepo.name.toLowerCase().replace(/[^a-z0-9]+/g, "-")}-awesome-blood.png`;
    a.href = els.shareCanvas.toDataURL("image/png");
    a.click();
    showToast("Saved PNG share card!");
  });

  els.shareCopyImg.addEventListener("click", async () => {
    if (!els.shareCanvas) return;
    try {
      const blob = await new Promise((resolve) => els.shareCanvas.toBlob(resolve, "image/png"));
      if (blob && navigator.clipboard && window.ClipboardItem) {
        await navigator.clipboard.write([new ClipboardItem({ "image/png": blob })]);
        showToast("Share card image copied!");
      } else {
        els.shareDlImg.click();
      }
    } catch {
      els.shareDlImg.click();
    }
  });

  els.buildersMoreBtn.addEventListener("click", () => {
    state.buildersLimit += 24;
    renderBuilders();
  });

  els.surpriseBtn.addEventListener("click", () => {
    const pool = state.repos.filter((r) => r.curated);
    if (!pool.length) return;
    const pick = pool[Math.floor(Math.random() * pool.length)];
    openDialog(pick.id);
  });

  let searchTimer = null;
  els.searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      state.query = els.searchInput.value;
      applyFilters(true);
    }, 90);
  });

  els.searchClear.addEventListener("click", () => {
    els.searchInput.value = "";
    state.query = "";
    els.searchInput.focus();
    applyFilters(true);
  });

  els.sortSelect.addEventListener("change", () => {
    state.sort = els.sortSelect.value;
    applyFilters(false);
  });

  els.loadMoreBtn.addEventListener("click", () => {
    state.limit += PAGE_SIZE;
    renderResults();
  });

  function resetAll() {
    state.scope = "curated";
    state.category = "All";
    state.quick = "all";
    state.query = "";
    state.sort = "stars";
    els.searchInput.value = "";
    els.sortSelect.value = "stars";
    document.querySelectorAll("[data-scope]").forEach((b) => {
      const active = b.dataset.scope === "curated";
      b.classList.toggle("active", active);
      b.setAttribute("aria-pressed", String(active));
    });
    document.querySelectorAll("[data-quick]").forEach((b) => {
      const active = b.dataset.quick === "all";
      b.classList.toggle("active", active);
      b.setAttribute("aria-pressed", String(active));
    });
    renderBreakdownCharts();
    renderCategoryPills();
    applyFilters(true);
  }

  els.resetFilters.addEventListener("click", resetAll);
  els.emptyReset.addEventListener("click", resetAll);

  // Keyboard shortcut: / focuses search
  document.addEventListener("keydown", (e) => {
    if (e.key === "/" && !els.dialog.open && document.activeElement.tagName !== "INPUT" && document.activeElement.tagName !== "TEXTAREA") {
      e.preventDefault();
      els.searchInput.focus();
    }
  });

  // --- Bootstrap ---
  async function init() {
    try {
      const res = await fetch("data.json");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const payload = await res.json();
      state.meta = payload.meta;
      state.repos = payload.repos || [];

      const m = state.meta;
      els.statRepos.textContent = fmtNum(m.totalRepos);
      els.statCurated.textContent = `${fmtNum(m.curatedRepos)} curated picks`;
      els.statLoc.textContent = fmtCompact(m.totalCodeLines);
      els.statCoreStars.textContent = fmtNum(m.coreStars);
      els.statTotalStars.textContent = `${fmtCompact(m.totalStars)} across index`;
      els.statOwners.textContent = fmtNum(m.totalOwners);
      els.statUpdated.textContent = `as of ${m.snapshotDate}`;
      els.heroRelease.textContent = m.latestRelease || "v0.0.22";
      els.scopeAllCount.textContent = fmtNum(m.totalRepos);

      renderSpotlight();
      renderBarChart(els.chartCreation, m.repoCreation);
      renderAreaChart(els.chartStars, m.starHistory);
      renderBreakdownCharts();
      renderBuilders();
      renderCategoryPills();
      applyFilters(true);

      // Handle deep-link share URL: #repo=owner/name
      if (window.location.hash.startsWith("#repo=")) {
        const id = decodeURIComponent(window.location.hash.slice(6));
        if (state.repos.some((r) => r.id === id)) {
          openDialog(id, false);
        }
      }
    } catch (err) {
      els.resultsCount.textContent = `Could not load repository data (${err.message}).`;
      console.error(err);
    }
  }

  init();
})();
