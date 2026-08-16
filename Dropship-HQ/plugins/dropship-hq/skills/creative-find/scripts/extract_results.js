/* ugc-finder — search-result scraper for TikTok / Instagram / YouTube.
 *
 * Run inside the user's Chrome via mcp__claude-in-chrome__javascript_tool
 * (or mcp__remote-devices__Control_Chrome__execute_javascript).
 *
 * Two-step usage, because some JS bridges do not await promises:
 *
 *   1. SCROLL first (repeat 3-6 times, ~1.2s apart):
 *        window.scrollBy(0, window.innerHeight * 2); 'scrolled ' + document.body.scrollHeight
 *
 *   2. Then paste this whole file. It returns a JSON string — no awaiting needed.
 *
 * If the bridge does await promises you can skip step 1 and call:
 *        UGC.autoScrollThenGrab(5)
 * which scrolls 5 times and resolves to the same JSON string.
 */
(function () {
  const T = (el, sel) => { const n = el.querySelector(sel); return n ? n.textContent.trim() : ""; };
  const abs = (u) => { try { return new URL(u, location.origin).href; } catch (e) { return u || ""; } };

  // "1.2M" / "45.3K" / "1,204" -> number
  function num(s) {
    if (!s) return null;
    const m = String(s).replace(/,/g, "").match(/([\d.]+)\s*([KMB])?/i);
    if (!m) return null;
    const mult = { k: 1e3, m: 1e6, b: 1e9 }[(m[2] || "").toLowerCase()] || 1;
    return Math.round(parseFloat(m[1]) * mult);
  }

  // "1:23" / "PT1M23S" -> seconds
  function secs(s) {
    if (!s) return null;
    let m = String(s).match(/^(?:(\d+):)?(\d{1,2}):(\d{2})$/);
    if (m) return (+(m[1] || 0)) * 3600 + (+m[2]) * 60 + (+m[3]);
    m = String(s).match(/PT(?:(\d+)M)?(?:(\d+)S)?/);
    if (m) return (+(m[1] || 0)) * 60 + (+(m[2] || 0));
    return null;
  }

  function tiktok() {
    const out = [];
    document.querySelectorAll('a[href*="/video/"]').forEach((a) => {
      const href = abs(a.href);
      if (!/tiktok\.com\/@[^/]+\/video\/\d+/.test(href)) return;
      // climb to the result container that holds caption + stats
      let box = a;
      for (let i = 0; i < 5 && box.parentElement; i++) {
        box = box.parentElement;
        if (box.querySelector('[data-e2e*="video-count"], [data-e2e*="user-title"]')) break;
      }
      const img = a.querySelector("img") || box.querySelector("img");
      out.push({
        url: href.split("?")[0],
        platform: "tiktok",
        creator: "@" + (href.match(/@([^/]+)/) || [, ""])[1],
        creator_url: "https://www.tiktok.com/@" + (href.match(/@([^/]+)/) || [, ""])[1],
        caption: (img && img.alt) || T(box, '[data-e2e="search-card-video-caption"]') ||
                 T(box, '[data-e2e="new-desc-span"]') || box.innerText.split("\n")[0] || "",
        thumbnail: img ? (img.src || img.getAttribute("data-src") || "") : "",
        views: num(T(box, '[data-e2e="video-views"], [data-e2e="search-card-like-container"]')),
        likes: null,
        duration_s: secs(T(box, ".video-duration, [class*=duration]")),
        posted: T(box, '[data-e2e="search-card-video-time"]') || "",
      });
    });
    return out;
  }

  function instagram() {
    const out = [];
    document.querySelectorAll('a[href*="/reel/"], a[href*="/p/"]').forEach((a) => {
      const href = abs(a.href).split("?")[0];
      if (!/instagram\.com\/(reel|p)\//.test(href)) return;
      const img = a.querySelector("img");
      const box = a.closest("article") || a.parentElement || a;
      const handle = (href.match(/instagram\.com\/([^/]+)\/(reel|p)\//) || [, ""])[1] ||
                     T(box, "header a") || "";
      out.push({
        url: href,
        platform: "instagram",
        creator: handle ? "@" + handle.replace(/^@/, "") : "",
        creator_url: handle ? "https://www.instagram.com/" + handle.replace(/^@/, "") + "/" : "",
        caption: (img && img.alt) || "",
        thumbnail: img ? (img.src || img.srcset || "").split(" ")[0] : "",
        views: num(a.innerText),
        likes: null,
        duration_s: null,
        posted: (box.querySelector("time") || {}).dateTime || "",
      });
    });
    return out;
  }

  function youtube() {
    const out = [];
    document.querySelectorAll(
      "ytd-video-renderer, ytd-reel-item-renderer, ytm-shorts-lockup-view-model, ytd-rich-item-renderer"
    ).forEach((box) => {
      const a = box.querySelector('a#video-title, a[href*="/watch?v="], a[href*="/shorts/"]');
      if (!a) return;
      const href = abs(a.getAttribute("href"));
      const id = (href.match(/(?:v=|shorts\/)([\w-]{11})/) || [, ""])[1];
      if (!id) return;
      const chan = box.querySelector("ytd-channel-name a, a.yt-formatted-string[href^='/@']");
      out.push({
        url: "https://www.youtube.com/watch?v=" + id,
        platform: "youtube",
        creator: chan ? chan.textContent.trim() : "",
        creator_url: chan ? abs(chan.getAttribute("href")) : "",
        caption: (a.getAttribute("title") || a.textContent || "").trim(),
        thumbnail: "https://i.ytimg.com/vi/" + id + "/hqdefault.jpg",
        views: num(T(box, "#metadata-line span, .inline-metadata-item")),
        likes: null,
        duration_s: secs(T(box, "ytd-thumbnail-overlay-time-status-renderer, .badge-shape-wiz__text")),
        posted: (box.innerText.match(/\d+\s+(second|minute|hour|day|week|month|year)s?\s+ago/) || [""])[0],
      });
    });
    return out;
  }

  function grab() {
    const h = location.hostname;
    const rows = h.includes("tiktok") ? tiktok()
               : h.includes("instagram") ? instagram()
               : h.includes("youtu") ? youtube()
               : [];
    const seen = new Set();
    const uniq = rows.filter((r) => r.url && !seen.has(r.url) && seen.add(r.url));
    return JSON.stringify({
      source: location.href,
      count: uniq.length,
      results: uniq,
    });
  }

  window.UGC = {
    grab: grab,
    autoScrollThenGrab: function (rounds) {
      rounds = rounds || 4;
      return new Promise((resolve) => {
        let i = 0;
        (function step() {
          if (i++ >= rounds) return setTimeout(() => resolve(grab()), 1200);
          window.scrollBy(0, window.innerHeight * 2);
          setTimeout(step, 1400);
        })();
      });
    },
  };

  return grab();
})();
