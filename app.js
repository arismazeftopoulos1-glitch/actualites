{
const DOMAINS = {
  politique: ["Politique", "#3056d3"], geopolitique: ["Géopolitique", "#7b3fbf"], economie: ["Économie", "#0d7a5f"],
  securite: ["Sécurité et défense", "#a3262a"], societe: ["Société", "#c46a12"], environnement: ["Environnement", "#4f8a1c"],
  tech: ["Sciences et tech", "#127c9c"], sante: ["Santé", "#c2366f"], culture: ["Culture et sport", "#6b5a3e"],
};
const SCALES = { france: "France", europe: "Europe", monde: "Monde" };
const SCALE_NAME = { france: "France", europe: "Europe", monde: "Monde" };
const BUBBLES = 36;

const $ = (s) => document.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const safeUrl = (u) => (typeof u === "string" && u.startsWith("https://") ? u : "");
const store = { get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } },
                set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} } };

const state = {
  scale: SCALES[store.get("scale", "france")] ? store.get("scale", "france") : "france",
  domains: new Set(store.get("domains", Object.keys(DOMAINS))),
  latest: null, index: null, day: null, period: "jour", cache: {},
};

const fmtDay = (iso, opt = { weekday: "long", day: "numeric", month: "long" }) =>
  new Date(iso + "T12:00:00").toLocaleDateString("fr-FR", opt);
const fmtTime = (iso) => new Date(iso).toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" });
const plural = (n, w) => `${n} ${w}${n > 1 ? "s" : ""}`;
const coverage = (s) => {
  const c = (s.countries || []).length;
  return plural(s.sources, "rédaction") + (c > 1 ? ` · ${c} pays` : "");
};

async function getJSON(path) {
  if (state.cache[path]) return state.cache[path];
  const r = await fetch(path + "?v=" + (state.index?.updated || Date.now()), { cache: "no-cache" });
  if (!r.ok) throw new Error(path + " " + r.status);
  return (state.cache[path] = await r.json());
}

function filtered(stories) {
  return stories.filter((s) => s.scale === state.scale && state.domains.has(s.domain));
}

/* ---------- filtres ---------- */
function renderFilters() {
  $("#scales").innerHTML = Object.entries(SCALES).map(([k, v]) =>
    `<button type="button" data-s="${k}" aria-pressed="${state.scale === k}">${v}</button>`).join("");
  $("#domains").innerHTML = Object.entries(DOMAINS).map(([k, [l, c]]) =>
    `<button type="button" class="chip" data-d="${k}" style="--c:${c}" aria-pressed="${state.domains.has(k)}"><i></i>${l}</button>`).join("");
}
$("#scales").addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (!b) return;
  state.scale = b.dataset.s; store.set("scale", state.scale); renderFilters(); refresh();
});
$("#domains").addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (!b) return;
  const d = b.dataset.d;
  // Premier clic quand tout est actif : n'afficher que ce domaine.
  if (state.domains.size === Object.keys(DOMAINS).length) state.domains = new Set([d]);
  else if (state.domains.has(d)) state.domains.delete(d); else state.domains.add(d);
  if (!state.domains.size) state.domains = new Set(Object.keys(DOMAINS));
  store.set("domains", [...state.domains]); renderFilters(); refresh();
});

/* ---------- bulles ---------- */
const fields = new Map();
function drawField(el, stories) {
  fields.set(el, stories);
  const W = el.clientWidth, H = el.clientHeight;
  const list = stories.slice(0, BUBBLES);
  if (!list.length) { el.innerHTML = `<div class="empty">Aucun sujet pour ces filtres.<br>Élargissez l'échelle ou les domaines.</div>`; return; }
  const mainId = list[0].id;
  // La bulle principale est volontairement agrandie pour porter la photo.
  const root = d3.hierarchy({ children: list })
    .sum((d) => d.score ? Math.pow(Math.max(d.score, 4), 1.6) * (d.id === mainId ? 2.6 : 1) : 0)
    .sort((a, b) => b.value - a.value);
  const pad = Math.max(3, W / 260);
  d3.pack().size([W, H]).padding(pad)(root);
  const leaves = root.leaves();
  spread(leaves, W, H, pad);
  el.innerHTML = leaves.map((n, i) => {
    const s = n.data, r = n.r, [label, color] = DOMAINS[s.domain] || DOMAINS.societe;
    const pos = `left:${n.x - r}px;top:${n.y - r}px;width:${2 * r}px;height:${2 * r}px;--c:${color}`;
    if (s.id === mainId) {
      const img = safeUrl(s.image);
      const fs = Math.max(14, Math.min(26, r / 6.5));
      return `<button type="button" class="b main" data-i="${i}" style="${pos}" aria-label="${esc(s.title)}">
        <div class="fallback"></div>${img ? `<img src="${esc(img)}" alt="" loading="eager" referrerpolicy="no-referrer">` : ""}
        <span class="cap"><em class="tag">${esc(label)} · ${esc(SCALE_NAME[s.scale])}</em><strong style="font-size:${fs}px">${esc(s.title)}</strong></span></button>`;
    }
    const fs = Math.max(11, Math.min(17, r / 5.2));
    const lines = Math.max(2, Math.floor((r * 1.2) / (fs * 1.2)));
    const txt = r > 34 ? `<span style="font-size:${fs}px;-webkit-line-clamp:${lines}">${esc(s.title)}</span>` : "";
    return `<button type="button" class="b" data-i="${i}" style="${pos}" aria-label="${esc(s.title)}">${txt}</button>`;
  }).join("");
  el._leaves = leaves;
  el.querySelectorAll(".b.main img").forEach((im) => im.addEventListener("error", () => im.remove()));
}
// Le pack de d3 forme un disque : on l'étire pour remplir le rectangle,
// puis on écarte les bulles qui se chevauchent.
function spread(nodes, W, H, pad) {
  const area = nodes.reduce((a, n) => a + Math.PI * n.r * n.r, 0);
  const k = Math.min(1.7, Math.sqrt((0.5 * W * H) / area));
  const cx = W / 2, cy = H / 2, sx = Math.max(1, W / H);
  for (const n of nodes) { n.r *= k; n.x = cx + (n.x - cx) * k * sx; n.y = cy + (n.y - cy) * k; }
  for (let it = 0; it < 600; it++) {
    let moved = false;
    for (let i = 0; i < nodes.length; i++) for (let j = i + 1; j < nodes.length; j++) {
      const a = nodes[i], b = nodes[j];
      let dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy) || 0.01;
      const min = a.r + b.r + pad + (i === 0 ? 9 : 0);
      if (d < min) {
        const m = (min - d) / 2, wa = b.r / (a.r + b.r), wb = a.r / (a.r + b.r);
        dx /= d; dy /= d;
        a.x -= dx * m * 2 * wa; a.y -= dy * m * 2 * wa; b.x += dx * m * 2 * wb; b.y += dy * m * 2 * wb; moved = true;
      }
    }
    for (const n of nodes) {
      const g = n === nodes[0] ? 0.05 : 0.015;
      n.x += (cx - n.x) * g; n.y += (cy - n.y) * g * 1.5;
      n.x = Math.max(n.r, Math.min(W - n.r, n.x)); n.y = Math.max(n.r, Math.min(H - n.r, n.y));
    }
    if (!moved && it > 60) break;
  }
}
const ro = new ResizeObserver((entries) => { for (const e of entries) if (fields.has(e.target)) drawField(e.target, fields.get(e.target)); });
for (const el of [$("#field"), $("#hfield")]) {
  ro.observe(el);
  el.addEventListener("click", (e) => { const b = e.target.closest(".b"); if (b) openStory(el._leaves[+b.dataset.i].data); });
  el.addEventListener("mousemove", (e) => {
    const b = e.target.closest(".b:not(.main)"); const tip = $("#tip");
    if (!b) { tip.hidden = true; return; }
    const s = el._leaves[+b.dataset.i].data;
    tip.textContent = `${s.title} · ${coverage(s)}`;
    tip.hidden = false;
    tip.style.left = Math.min(e.clientX + 14, innerWidth - 300) + "px"; tip.style.top = e.clientY + 16 + "px";
  });
  el.addEventListener("mouseleave", () => { $("#tip").hidden = true; });
}

/* ---------- classement ---------- */
function drawRanking(el, stories, limit = 40) {
  el._stories = stories.slice(0, limit);
  el.innerHTML = el._stories.map((s, i) => {
    const [label, color] = DOMAINS[s.domain] || DOMAINS.societe;
    return `<li data-i="${i}" style="--c:${color}" tabindex="0"><span class="n">${i + 1}</span>
      <span class="t">${esc(s.title)}</span>
      <span class="m"><b>${esc(label)}</b><span>${esc(SCALE_NAME[s.scale])}</span><span>${esc(coverage(s))}</span></span></li>`;
  }).join("") || `<li><span></span><span class="t">Aucun sujet pour ces filtres.</span></li>`;
}
for (const id of ["#ranking", "#hranking"]) {
  const el = $(id);
  el.addEventListener("click", (e) => { const li = e.target.closest("li[data-i]"); if (li) openStory(el._stories[+li.dataset.i]); });
  el.addEventListener("keydown", (e) => { if (e.key === "Enter") { const li = e.target.closest("li[data-i]"); if (li) openStory(el._stories[+li.dataset.i]); } });
}

/* ---------- panneau de détail ---------- */
let lastFocus = null;
function openStory(s) {
  const [label, color] = DOMAINS[s.domain] || DOMAINS.societe;
  const d = $("#drawer"); d.style.setProperty("--c", color);
  const img = safeUrl(s.image);
  $("#d-media").innerHTML = `<div class="fallback"></div>${img ? `<img src="${esc(img)}" alt="" referrerpolicy="no-referrer">` : ""}`;
  $("#d-media img")?.addEventListener("error", (e) => e.target.remove());
  const also = (s.also || []).filter((k) => DOMAINS[k]).map((k) => DOMAINS[k][0]);
  $("#d-meta").innerHTML = `<b>${esc(label)}</b>${also.length ? `<span>Aussi : ${esc(also.join(", "))}</span>` : ""}<span>${esc(SCALE_NAME[s.scale])}</span><span>Importance ${esc(s.score)}/100</span><span>Rang ${esc(s.rank)}</span>`;
  $("#d-title").textContent = s.title;
  $("#d-sum").textContent = s.summary || "";
  $("#d-count").textContent = coverage(s);
  $("#d-arts").innerHTML = (s.articles || []).map((a) => {
    const u = safeUrl(a.link) || (a.link?.startsWith("http://") ? a.link : "");
    return `<li><a href="${esc(u)}" target="_blank" rel="noopener">${esc(a.title)}</a>
      <small>${esc(a.source)} · ${esc(a.country || "")} · ${esc(a.family)}${a.translated ? " · titre traduit" : ""} · ${esc(new Date(a.date).toLocaleString("fr-FR", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }))}</small></li>`;
  }).join("");
  lastFocus = document.activeElement;
  d.hidden = false; $(".close").focus();
}
function closeStory() { $("#drawer").hidden = true; lastFocus?.focus?.(); }
$("#drawer").addEventListener("click", (e) => { if (e.target.closest("[data-close]")) closeStory(); });
addEventListener("keydown", (e) => { if (e.key === "Escape" && !$("#drawer").hidden) closeStory(); });

/* ---------- vues ---------- */
function refresh() {
  const view = currentView();
  if (view === "une" && state.latest) {
    const st = filtered(state.latest.stories);
    drawField($("#field"), st); drawRanking($("#ranking"), st);
  }
  if (view === "historique" && state.dayData) {
    const st = filtered(state.dayData.stories);
    drawField($("#hfield"), st); drawRanking($("#hranking"), st, 40);
  }
}

function currentView() {
  const h = location.hash.slice(1);
  return ["une", "historique", "resumes", "methode"].includes(h) ? h : "une";
}
function route() {
  const v = currentView();
  document.querySelectorAll(".tabs a").forEach((a) => { if (a.dataset.view === v) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
  document.querySelectorAll(".view").forEach((s) => (s.hidden = s.id !== "view-" + v));
  $("#filters").hidden = !(v === "une" || v === "historique");
  if (v === "historique") loadHistory();
  if (v === "resumes") loadReading();
  refresh();
}
addEventListener("hashchange", route);

/* ---------- historique ---------- */
async function loadHistory() {
  const days = state.index?.days || [];
  if (!days.length) { $("#days").innerHTML = "<p>Pas encore d'archives.</p>"; return; }
  if (!state.day) state.day = days[0];
  $("#days").innerHTML = days.map((d) => `<button type="button" data-day="${esc(d)}" aria-pressed="${d === state.day}">
    ${esc(fmtDay(d, { day: "numeric", month: "short" }))}<small>${esc(fmtDay(d, { weekday: "long" }))}</small></button>`).join("");
  await showDay(state.day);
}
$("#days").addEventListener("click", (e) => {
  const b = e.target.closest("button[data-day]"); if (!b) return;
  state.day = b.dataset.day;
  $("#days").querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", x === b));
  showDay(state.day);
});
async function showDay(d) {
  try { state.dayData = await getJSON(`data/days/${d}.json`); }
  catch { $("#hsummary").innerHTML = "<p>Journée introuvable.</p>"; return; }
  $("#hsummary").innerHTML = summaryHTML(state.dayData.summary, d);
  refresh();
}
function summaryHTML(sum, d) {
  if (!sum) return "";
  return `<h2>${esc(fmtDay(d))}</h2><p class="when">Résumé de la journée</p>${(sum.paragraphs || []).map((p) => `<p>${esc(p)}</p>`).join("")}`;
}

/* ---------- résumés ---------- */
$("#period").addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (!b) return;
  state.period = b.dataset.p;
  $("#period").querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", x === b));
  loadReading();
});
async function loadReading() {
  const el = $("#reading");
  el.innerHTML = "<p class='note'>Chargement…</p>";
  if (state.period === "jour") {
    const days = (state.index?.days || []).slice(0, 14);
    const data = await Promise.all(days.map((d) => getJSON(`data/days/${d}.json`).catch(() => null)));
    el.innerHTML = data.filter(Boolean).map((d) => `<article>${summaryHTML(d.summary, d.date)}
      <ol>${d.stories.slice(0, 5).map((s, i) => `<li data-day="${esc(d.date)}" data-i="${i}">${esc(s.title)} <span>· ${esc(coverage(s))}</span></li>`).join("")}</ol></article>`).join("")
      || "<p>Pas encore de résumé.</p>";
  } else {
    const weeks = (state.index?.weeks || []).slice(0, 8);
    const data = await Promise.all(weeks.map((w) => getJSON(`data/weeks/${w}.json`).catch(() => null)));
    el.innerHTML = data.filter(Boolean).map((w) => `<article>
      <h2>Semaine ${esc(w.week.split("-S")[1])}</h2>
      <p class="when">Du ${esc(fmtDay(w.from, { day: "numeric", month: "long" }))} au ${esc(fmtDay(w.to, { day: "numeric", month: "long", year: "numeric" }))}</p>
      ${w.paragraphs.map((p) => `<p>${esc(p)}</p>`).join("")}
      <p class="when">Le sujet principal de chaque jour</p>
      <ol>${w.timeline.map((t) => `<li><span>${esc(fmtDay(t.date, { weekday: "short", day: "numeric" }))} :</span> ${esc(t.title)}</li>`).join("")}</ol>
    </article>`).join("") || "<p>Pas encore de bilan hebdomadaire.</p>";
  }
}

/* ---------- démarrage ---------- */
async function start() {
  renderFilters();
  try {
    [state.index, state.latest] = await Promise.all([getJSON("data/index.json"), getJSON("data/latest.json")]);
  } catch (e) {
    $("#edition").textContent = "Les premières données arrivent à la prochaine mise à jour.";
    route(); return;
  }
  const L = state.latest;
  $("#edition").textContent = `Édition du ${L.edition} · ${fmtDay(L.date)} · mise à jour à ${fmtTime(L.generated)} · ${L.articles} articles de ${plural(L.sources.length, "rédaction")}`;
  $("#sourcelist").innerHTML = L.sources.map((s) => `<div>${esc(s.name)}<small>${esc(s.country || "")} · ${esc(s.family)}</small></div>`).join("");
  route();
}
start();
}
