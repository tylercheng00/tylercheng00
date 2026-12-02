(() => {
  const NEWS_LOCAL = "data/biotech-news.json";
  const NOTES_LOCAL = "data/biotech-notes.json";
  const NEWS_REMOTES = [
    "https://raw.githubusercontent.com/tylercheng00/tylercheng00/main/nanotech/data/biotech-news.json",
    "https://cdn.jsdelivr.net/gh/tylercheng00/tylercheng00@main/nanotech/data/biotech-news.json",
  ];
  const NOTES_REMOTES = [
    "https://raw.githubusercontent.com/tylercheng00/tylercheng00/main/nanotech/data/biotech-notes.json",
    "https://cdn.jsdelivr.net/gh/tylercheng00/tylercheng00@main/nanotech/data/biotech-notes.json",
  ];
  const NEWS_CACHE = "nanotech-biotech-news-v4";
  const NOTES_CACHE = "nanotech-biotech-notes-v4";
  const LANGS = ["zh-Hant", "zh-Hans", "en"];
  /** Keep each page short enough to read without a long scroll. */
  const NEWS_PAGE_SIZE = 6;
  const NOTES_PAGE_SIZE = 5;

  const newsList = document.getElementById("news-feed");
  const newsMeta = document.getElementById("news-updated");
  const newsPager = document.getElementById("news-pager");
  const notesList = document.getElementById("commentary-feed");
  const notesMeta = document.getElementById("notes-updated");
  const notesPager = document.getElementById("commentary-pager");

  let newsFeed = null;
  let notesFeed = null;
  let newsPage = 1;
  let notesPage = 1;

  function currentLang() {
    const lang = document.documentElement.lang;
    return LANGS.includes(lang) ? lang : "zh-Hant";
  }

  function pick(map, lang) {
    if (!map || typeof map !== "object") return "";
    return map[lang] || map.en || map["zh-Hant"] || map["zh-Hans"] || "";
  }

  function escapeHtml(s) {
    return String(s || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  /** Allow only http(s) or relative paths — blocks javascript:/data:/etc. */
  function safeHref(raw) {
    const value = String(raw || "").trim();
    if (!value || value === "#") return "#";
    // Protocol-relative //evil.example is treated as http(s) via URL parse below.
    if (/^https?:\/\//i.test(value)) {
      try {
        const u = new URL(value);
        if (u.protocol === "http:" || u.protocol === "https:") {
          return escapeHtml(u.href);
        }
      } catch {
        return "#";
      }
      return "#";
    }
    // Relative path only (no scheme). Reject "javascript:..." and "data:...".
    if (/^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(value)) return "#";
    if (value.startsWith("//")) return "#";
    if (value.startsWith("/") || value.startsWith("./") || value.startsWith("../") || !value.includes(":")) {
      return escapeHtml(value);
    }
    return "#";
  }

  function formatStamp(iso, lang) {
    if (!iso) return "";
    try {
      const d = new Date(iso);
      if (Number.isNaN(d.getTime())) return iso.slice(0, 10);
      const locale = lang === "en" ? "en-GB" : lang === "zh-Hans" ? "zh-CN" : "zh-HK";
      return new Intl.DateTimeFormat(locale, {
        year: "numeric",
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        timeZone: "Asia/Hong_Kong",
        timeZoneName: "short",
      }).format(d);
    } catch {
      return iso.slice(0, 10);
    }
  }

  function formatPub(iso, lang) {
    if (!iso) return "";
    try {
      const d = new Date(iso);
      if (Number.isNaN(d.getTime())) return String(iso).slice(0, 10);
      const locale = lang === "en" ? "en-GB" : lang === "zh-Hans" ? "zh-CN" : "zh-HK";
      return new Intl.DateTimeFormat(locale, {
        year: "numeric",
        month: "short",
        day: "numeric",
        timeZone: "Asia/Hong_Kong",
      }).format(d);
    } catch {
      return String(iso).slice(0, 10);
    }
  }

  function readCache(key) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  function writeCache(key, feed) {
    try {
      localStorage.setItem(key, JSON.stringify(feed));
    } catch {
      /* ignore quota */
    }
  }

  async function fetchJson(url) {
    const res = await fetch(url, { cache: "no-store" });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
  }

  function itemTime(item) {
    const raw = item && (item.publishedAt || item.day);
    const t = Date.parse(raw || 0);
    return Number.isNaN(t) ? 0 : t;
  }

  function newsScore(feed) {
    const items = Array.isArray(feed && feed.items) ? feed.items : [];
    const now = Date.now();
    let recent = 0;
    let newest = 0;
    for (const item of items) {
      const t = itemTime(item);
      if (t > newest) newest = t;
      if (t && now - t < 5 * 86400000) recent += 1;
    }
    return {
      recent,
      newest,
      updated: Date.parse((feed && feed.updatedAt) || 0) || 0,
    };
  }

  function betterNews(a, b) {
    if (!a) return b;
    if (!b) return a;
    const fa = newsScore(a);
    const fb = newsScore(b);
    if (fa.recent !== fb.recent) return fa.recent > fb.recent ? a : b;
    if (fa.newest !== fb.newest) return fa.newest > fb.newest ? a : b;
    return fa.updated >= fb.updated ? a : b;
  }

  function betterNotes(a, b) {
    if (!a) return b;
    if (!b) return a;
    const da = String(a.day || "");
    const db = String(b.day || "");
    if (da !== db) return da > db ? a : b;
    const ta = Date.parse(a.updatedAt || 0) || 0;
    const tb = Date.parse(b.updatedAt || 0) || 0;
    return ta >= tb ? a : b;
  }

  function pageCount(total, size) {
    return Math.max(1, Math.ceil(total / size));
  }

  function clampPage(page, totalPages) {
    const n = Number(page) || 1;
    return Math.min(Math.max(1, n), totalPages);
  }

  function slicePage(items, page, size) {
    const start = (page - 1) * size;
    return items.slice(start, start + size);
  }

  function renderPager(el, page, totalPages, onPick) {
    if (!el) return;
    if (totalPages <= 1) {
      el.innerHTML = "";
      el.hidden = true;
      return;
    }
    el.hidden = false;
    const buttons = [];
    for (let i = 1; i <= totalPages; i += 1) {
      const current = i === page;
      buttons.push(
        `<button type="button" class="insights-page-btn${current ? " is-current" : ""}" data-page="${i}" aria-label="Page ${i}"${current ? ' aria-current="page"' : ""}>${i}</button>`
      );
    }
    el.innerHTML = `
      <p class="insights-pager-status" aria-live="polite">
        <span class="zh-hant">第 ${page} / ${totalPages} 頁</span>
        <span class="zh-hans">第 ${page} / ${totalPages} 页</span>
        <span class="en">Page ${page} of ${totalPages}</span>
      </p>
      <div class="insights-pager-pages" role="group">
        ${buttons.join("")}
      </div>
    `;
    el.querySelectorAll("[data-page]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const next = Number(btn.getAttribute("data-page"));
        if (!Number.isFinite(next) || next === page) return;
        onPick(next);
      });
    });
  }

  function scrollToSection(id) {
    const target = document.getElementById(id);
    if (!target) return;
    try {
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch {
      target.scrollIntoView(true);
    }
  }

  function renderNews(feed, opts) {
    if (!newsList || !feed) return;
    // Keep module feed in sync on every paint (including cache) so pager
    // clicks work before gather() finishes and assigns the live winner.
    newsFeed = feed;
    const lang = currentLang();
    const items = Array.isArray(feed.items) ? feed.items : [];
    const totalPages = pageCount(items.length, NEWS_PAGE_SIZE);
    newsPage = clampPage(newsPage, totalPages);
    if (newsMeta) {
      const stamp = formatStamp(feed.updatedAt, lang);
      newsMeta.innerHTML = `
        <span class="zh-hant">新聞資料更新：${escapeHtml(stamp)}（香港時間，約每 6 小時。只保留約 12 日內的消息。）</span>
        <span class="zh-hans">新闻资料更新：${escapeHtml(stamp)}（香港时间，约每 6 小时。只保留约 12 日内的消息。）</span>
        <span class="en">News feed updated: ${escapeHtml(stamp)} (Hong Kong time, about every 6 hours. Items older than about 12 days are dropped.)</span>
      `;
      newsMeta.hidden = !feed.updatedAt;
    }
    if (!items.length) {
      newsList.innerHTML = `
        <li class="insight-item">
          <p class="zh-hant">暫時未能載入新聞。請稍後再試。</p>
          <p class="zh-hans">暂时未能载入新闻。请稍后再试。</p>
          <p class="en">News could not be loaded. Please try again later.</p>
        </li>`;
      renderPager(newsPager, 1, 1, () => {});
      return;
    }
    const pageItems = slicePage(items, newsPage, NEWS_PAGE_SIZE);
    newsList.innerHTML = pageItems
      .map((item) => {
        const title = escapeHtml(pick(item.title, lang));
        const summary = escapeHtml(pick(item.summary, lang));
        const linkLabel = escapeHtml(pick(item.linkLabel, lang) || item.source || "Source");
        const note = escapeHtml(pick(item.langNote, lang));
        const when = formatPub(item.publishedAt, lang);
        const meta = escapeHtml([when, item.source].filter(Boolean).join(" · "));
        const url = safeHref(item.url);
        const same = title && summary && title === summary;
        return `
          <li class="insight-item is-visible">
            <div class="insight-meta">${meta}</div>
            <h3>${title}</h3>
            ${same ? "" : `<p>${summary}</p>`}
            ${note ? `<p class="insight-lang-note">${note}</p>` : ""}
            <a class="ext-link" href="${url}" target="_blank" rel="noopener noreferrer">${linkLabel}</a>
          </li>`;
      })
      .join("");
    renderPager(newsPager, newsPage, totalPages, (next) => {
      newsPage = next;
      renderNews(newsFeed, { scroll: true });
    });
    if (opts && opts.scroll) scrollToSection("news");
  }

  function notesByDay(feed) {
    const daysMap = feed && feed.days && typeof feed.days === "object" ? feed.days : null;
    if (daysMap) {
      const keys = Object.keys(daysMap).sort().reverse();
      const groups = [];
      for (const day of keys) {
        const list = Array.isArray(daysMap[day]) ? daysMap[day] : [];
        if (!list.length) continue;
        groups.push({
          day,
          articles: list.map((item) => ({ ...item, day: item.day || day })),
        });
      }
      if (groups.length) return groups;
    }
    const articles = Array.isArray(feed && feed.articles) ? feed.articles : [];
    if (!articles.length) return [];
    const grouped = new Map();
    for (const item of articles) {
      const day = String(item.day || feed.day || "").trim();
      const key = day || "_";
      if (!grouped.has(key)) grouped.set(key, []);
      grouped.get(key).push(item);
    }
    return Array.from(grouped.entries())
      .sort((a, b) => String(b[0]).localeCompare(String(a[0])))
      .map(([day, list]) => ({ day: day === "_" ? "" : day, articles: list }));
  }

  function renderNoteCard(item) {
    const wireWhen = formatPub(item.publishedAt, currentLang());
    const noteDay = String(item.day || "").trim();
    const dayLabel = noteDay ? formatPub(noteDay, currentLang()) : "";
    const source = escapeHtml(item.source || "");
    const url = safeHref(item.url);
    // Hong Kong note day is the posting day; wire publishedAt is the source date.
    const metaPrimary = dayLabel
      ? `<span class="zh-hant">短評日 ${escapeHtml(dayLabel)}</span><span class="zh-hans">短評日 ${escapeHtml(dayLabel)}</span><span class="en">Note day ${escapeHtml(dayLabel)}</span>`
      : "";
    const metaWire = wireWhen
      ? `<span class="zh-hant">原文 ${escapeHtml(wireWhen)}</span><span class="zh-hans">原文 ${escapeHtml(wireWhen)}</span><span class="en">Wire ${escapeHtml(wireWhen)}</span>`
      : "";
    const metaBits = [metaPrimary, metaWire, source].filter(Boolean).join(" · ");
    return `
      <article class="insight-item insight-commentary is-visible">
        <div class="insight-meta">${metaBits}</div>
        <h3 class="zh-hant">${escapeHtml(pick(item.title, "zh-Hant"))}</h3>
        <h3 class="zh-hans">${escapeHtml(pick(item.title, "zh-Hans"))}</h3>
        <h3 class="en">${escapeHtml(pick(item.title, "en"))}</h3>
        <p class="zh-hant">${escapeHtml(pick(item.body, "zh-Hant"))}</p>
        <p class="zh-hans">${escapeHtml(pick(item.body, "zh-Hans"))}</p>
        <p class="en">${escapeHtml(pick(item.body, "en"))}</p>
        <a class="ext-link" href="${url}" target="_blank" rel="noopener noreferrer"><span class="zh-hant">看原文</span><span class="zh-hans">看原文</span><span class="en">Source</span></a>
      </article>`;
  }

  function renderNotes(feed, opts) {
    if (!notesList || !feed) return;
    // Same as news: cache paint must wire notesFeed before gather settles.
    notesFeed = feed;
    const groups = notesByDay(feed);
    const articles = groups.flatMap((g) => g.articles);
    const totalPages = pageCount(articles.length, NOTES_PAGE_SIZE);
    notesPage = clampPage(notesPage, totalPages);
    if (notesMeta) {
      const day = feed.day || "";
      const n = articles.length;
      const hist = feed.historyDays || groups.length || 1;
      notesMeta.innerHTML = `
        <span class="zh-hant">${escapeHtml(day)}（香港日期）· 每日五則；顯示近 ${escapeHtml(String(hist))} 日共 ${escapeHtml(String(n))} 則。卡片上的「短評日」才是當日編排；「原文」是新聞稿日期。</span>
        <span class="zh-hans">${escapeHtml(day)}（香港日期）· 每日五则；显示近 ${escapeHtml(String(hist))} 日共 ${escapeHtml(String(n))} 则。卡片上的「短評日」才是当日编排；「原文」是新闻稿日期。</span>
        <span class="en">${escapeHtml(day)} (Hong Kong date) · five notes/day; showing ${escapeHtml(String(n))} across the last ${escapeHtml(String(hist))} days. “Note day” is the posting day; “Wire” is the source date.</span>
      `;
      notesMeta.hidden = !day;
    }
    if (!articles.length) {
      notesList.innerHTML = `
        <article class="insight-item">
          <p class="zh-hant">今日的五則短評尚未寫好。</p>
          <p class="zh-hans">今日的五则短评尚未写好。</p>
          <p class="en">Today's five notes are not ready yet.</p>
        </article>`;
      renderPager(notesPager, 1, 1, () => {});
      return;
    }
    const pageItems = slicePage(articles, notesPage, NOTES_PAGE_SIZE);
    // Keep day headings inside each page so pagination and HKT labels both show.
    const pageGroups = [];
    for (const item of pageItems) {
      const day = String(item.day || feed.day || "").trim();
      const last = pageGroups[pageGroups.length - 1];
      if (!last || last.day !== day) pageGroups.push({ day, articles: [item] });
      else last.articles.push(item);
    }
    notesList.innerHTML = pageGroups
      .map((group) => {
        const day = group.day || "";
        const label = day ? formatPub(day, currentLang()) : "";
        const heading = day
          ? `<header class="insight-day-heading">
              <h3 class="zh-hant">${escapeHtml(label)} · 當日五則</h3>
              <h3 class="zh-hans">${escapeHtml(label)} · 当日五则</h3>
              <h3 class="en">${escapeHtml(label)} · five notes</h3>
            </header>`
          : "";
        return heading + group.articles.map(renderNoteCard).join("");
      })
      .join("");
    renderPager(notesPager, notesPage, totalPages, (next) => {
      notesPage = next;
      renderNotes(notesFeed, { scroll: true });
    });
    if (opts && opts.scroll) scrollToSection("commentary");
  }

  async function gather(localUrl, remotes) {
    const jobs = [fetchJson(localUrl)].concat(
      remotes.map((url) => fetchJson(`${url}${url.includes("?") ? "&" : "?"}t=${Date.now()}`))
    );
    const results = await Promise.allSettled(jobs);
    const ok = [];
    results.forEach((result, index) => {
      if (result.status === "fulfilled" && result.value) {
        result.value._from = index === 0 ? "local" : "remote";
        ok.push(result.value);
      }
    });
    return ok;
  }

  async function loadNews() {
    if (!newsList) return;
    const cached = readCache(NEWS_CACHE);
    if (cached && cached.items) renderNews(cached);
    const found = await gather(NEWS_LOCAL, NEWS_REMOTES);
    let best = cached && cached.items ? cached : null;
    for (const feed of found) {
      if (!feed.items) continue;
      best = betterNews(best, feed);
    }
    if (!best) {
      newsList.innerHTML = `
        <li class="insight-item">
          <p class="zh-hant">無法取得新聞資料。</p>
          <p class="zh-hans">无法取得新闻资料。</p>
          <p class="en">Unable to load the news feed.</p>
        </li>`;
      renderPager(newsPager, 1, 1, () => {});
      return;
    }
    newsFeed = best;
    writeCache(NEWS_CACHE, best);
    renderNews(best);
  }

  function hasNotes(feed) {
    if (!feed) return false;
    if (Array.isArray(feed.articles) && feed.articles.length) return true;
    if (feed.days && typeof feed.days === "object") {
      return Object.values(feed.days).some((list) => Array.isArray(list) && list.length);
    }
    return false;
  }

  async function loadNotes() {
    if (!notesList) return;
    const cached = readCache(NOTES_CACHE);
    if (hasNotes(cached)) renderNotes(cached);
    const found = await gather(NOTES_LOCAL, NOTES_REMOTES);
    let best = hasNotes(cached) ? cached : null;
    for (const feed of found) {
      if (!hasNotes(feed)) continue;
      best = betterNotes(best, feed);
    }
    if (!best) return;
    notesFeed = best;
    writeCache(NOTES_CACHE, best);
    renderNotes(best);
  }

  document.querySelectorAll(".lang-toggle button").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (newsFeed) renderNews(newsFeed);
      if (notesFeed) renderNotes(notesFeed);
    });
  });

  loadNews();
  loadNotes();
})();
