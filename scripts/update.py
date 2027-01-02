#!/usr/bin/env python3
"""Collecte, regroupe et classe les actualités, puis écrit les fichiers JSON
lus par l'application (dossier data/).

Principe de neutralité :
  * l'importance d'un sujet = combien de PAYS et de rédactions le traitent,
    s'il est mis à la une, et sa fraîcheur. Aucune source ne pèse plus qu'une
    autre dans ce calcul ;
  * le titre affiché est repris en priorité d'une source de service public
    ou institutionnelle ;
  * les résumés sont construits uniquement à partir des titres et chapôs,
    sans commentaire ajouté.

Les articles des rédactions étrangères sont traduits en français (titre et
chapô) avant le regroupement : l'application est entièrement en français et
un même sujet est reconnu quelle que soit la langue de la source.

Aucune dépendance externe : bibliothèque standard Python uniquement.
"""
import datetime as dt
import email.utils
import hashlib
import html
import json
import math
import os
import re
import sys
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(__file__))
from sources import SOURCES, COUNTRIES  # noqa: E402
from translate import Translator  # noqa: E402
from lexicon import DOMAINS, DOMAIN_KEYWORDS, EUROPE_KEYWORDS, MONDE_KEYWORDS, FRANCE_KEYWORDS, STOPWORDS, ALIASES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
PARIS = ZoneInfo("Europe/Paris")
UA = "Mozilla/5.0 (compatible; TableauActualites/1.0; lecteur RSS personnel)"
MAX_AGE_H = 36            # articles plus anciens ignorés pour l'édition
EDITION_SIZE = 90         # sujets conservés dans l'édition courante
DAY_KEEP = 40             # sujets conservés par jour (les plus importants)
DAY_KEEP_OLD = 15         # au-delà de 7 jours, on ne garde que les 15 premiers
WEEK_KEEP = 20            # sujets retenus dans le bilan de la semaine
NS = {
    "media": "http://search.yahoo.com/mrss/",
    "content": "http://purl.org/rss/1.0/modules/content/",
    "dc": "http://purl.org/dc/elements/1.1/",
    "atom": "http://www.w3.org/2005/Atom",
}


# ---------------------------------------------------------------- utilitaires
def fetch(url, timeout=20, limit=3_000_000):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(limit)


def clean(text, n=None):
    if not text:
        return ""
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"\s+", " ", text).strip()
    if n and len(text) > n:
        cut = text[:n].rsplit(" ", 1)[0]
        text = cut.rstrip(",;:") + "…"
    return text


def fold(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def tokens(text):
    out = set()
    for w in re.findall(r"[a-z0-9]+", fold(text)):
        # Mots courts ignorés, sauf sigles chiffrés (« G20 », « G7 »).
        if (len(w) < 4 and not (re.search(r"\d", w) and re.search(r"[a-z]", w))) \
                or w in STOPWORDS or w.isdigit() and len(w) != 4:
            continue
        w = ALIASES.get(w, w)
        if len(w) > 5 and w.endswith(("s", "x")):
            w = w[:-1]
        w = ALIASES.get(w, w)
        out.add(w[:9])  # racine grossière : « présidentielle » ≈ « présidentiel »
    return out


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = email.utils.parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


def find_image(item):
    for tag in ("media:content", "media:thumbnail"):
        best, best_w = None, -1
        for el in item.findall(tag, NS):
            url = el.get("url")
            if not url:
                continue
            if el.get("medium") not in (None, "image") and not re.search(r"\.(jpe?g|png|webp)", url, re.I):
                continue
            w = int(el.get("width") or 0)
            if w > best_w:
                best, best_w = url, w
        if best:
            return best
    for el in item.findall("media:group/media:content", NS):
        if el.get("url"):
            return el.get("url")
    enc = item.find("enclosure")
    if enc is not None and (enc.get("type", "").startswith("image") or re.search(r"\.(jpe?g|png|webp)", enc.get("url", ""), re.I)):
        return enc.get("url")
    raw = (item.findtext("content:encoded", "", NS) or "") + (item.findtext("description") or "")
    m = re.search(r"<img[^>]+src=[\"']([^\"']+)", raw)
    return m.group(1) if m else ""


def og_image(url):
    try:
        page = fetch(url, timeout=12, limit=400_000).decode("utf-8", "ignore")
    except Exception:
        return ""
    for pat in (r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)',
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image["\']',
                r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)'):
        m = re.search(pat, page, re.I)
        if m:
            return html.unescape(m.group(1))
    return ""


# ---------------------------------------------------------------- collecte
def read_feed(src):
    try:
        root = ET.fromstring(fetch(src["url"]))
    except Exception as e:  # flux indisponible : on continue sans lui
        print(f"  ! {src['name']} {src['url']} : {e}", file=sys.stderr)
        return []
    items = root.findall(".//item") or root.findall(".//atom:entry", NS)
    out = []
    for it in items[:60]:
        title = clean(it.findtext("title") or it.findtext("atom:title", "", NS))
        link = (it.findtext("link") or "").strip()
        if not link:
            el = it.find("atom:link", NS)
            link = el.get("href", "") if el is not None else ""
        if not title or not link.startswith("http"):
            continue
        date = parse_date(it.findtext("pubDate") or it.findtext("dc:date", "", NS) or it.findtext("atom:updated", "", NS))
        cats = [clean(c.text) for c in it.findall("category") if c.text]
        out.append({
            "title": title,
            "link": link,
            "summary": clean(it.findtext("description") or it.findtext("atom:summary", "", NS), 320),
            "date": date,
            "image": find_image(it),
            "cats": cats,
            "source": src["name"],
            "family": src["family"],
            "country": src["country"],
            "lang": src["lang"],
            "une": src["une"],
            "hint": src["hint"],
            "scale": src["scale"],
            "neutral": src["neutral"],
        })
    print(f"  {len(out):3d} articles  {src['name']}  {src['url']}", file=sys.stderr)
    return out


def collect():
    with ThreadPoolExecutor(12) as ex:
        lists = list(ex.map(read_feed, SOURCES))
    now = dt.datetime.now(dt.timezone.utc)
    seen, arts = {}, []
    for lst in lists:
        for a in lst:
            if a["date"] is None:
                a["date"] = now
            if (now - a["date"]).total_seconds() > MAX_AGE_H * 3600 or a["date"] > now + dt.timedelta(hours=2):
                continue
            key = re.sub(r"[?#].*", "", a["link"])
            if key in seen:  # même article dans plusieurs flux de la même source
                prev = seen[key]
                prev["une"] = prev["une"] or a["une"]
                prev["hint"] = prev["hint"] or a["hint"]
                prev["scale"] = prev["scale"] or a["scale"]
                prev["image"] = prev["image"] or a["image"]
                continue
            seen[key] = a
            arts.append(a)
    translate_articles(arts)
    for a in arts:
        # Mots du titre en français, plus ceux du titre d'origine : les noms
        # propres et les sigles se retrouvent ainsi dans toutes les langues.
        a["ttok"] = tokens(a["title"]) | tokens(a.get("title_orig", ""))
        a["tok"] = a["ttok"] | tokens(a["summary"])
    return arts


TRANSLATOR = None


def translator():
    global TRANSLATOR
    if TRANSLATOR is None:
        TRANSLATOR = Translator(os.path.join(DATA, "translations.json"))
    return TRANSLATOR


def translate_articles(arts):
    """Traduit en français le titre des articles étrangers (avant le
    regroupement). Les chapôs ne sont traduits que pour les sujets retenus,
    voir translate_summaries : cela limite le volume envoyé au service."""
    foreign = [a for a in arts if a["lang"] != "fr"]
    for lang in sorted({a["lang"] for a in foreign}):
        group = [a for a in foreign if a["lang"] == lang]
        fr = translator().translate([a["title"] for a in group], lang)
        for a in group:
            if a["title"] in fr:
                a["title_orig"] = a["title"]
                a["title"] = fr[a["title"]]
                a["translated"] = True


def translate_summaries(stories):
    """Traduit le chapô des sujets retenus quand il vient d'une source étrangère."""
    todo = [s for s in stories if s.get("_sum_lang", "fr") != "fr"]
    for lang in sorted({s["_sum_lang"] for s in todo}):
        group = [s for s in todo if s["_sum_lang"] == lang]
        fr = translator().translate([s["summary"] for s in group], lang)
        for s in group:
            s["summary"] = fr.get(s["summary"], s["summary"])


# ---------------------------------------------------------------- regroupement
IDF = {}


def compute_idf(arts):
    """Un mot rare (« Eisenkot ») pèse plus qu'un mot fréquent (« 2027 »)."""
    df = {}
    for a in arts:
        for t in a["tok"]:
            df[t] = df.get(t, 0) + 1
    n = max(len(arts), 1)
    IDF.clear()
    IDF.update({t: math.log(n / c) for t, c in df.items()})


def weight(toks):
    return sum(IDF.get(t, 4.0) for t in toks)


def similar(a, b):
    """Deux articles parlent-ils du même sujet ?"""
    wt = weight(a["ttok"] & b["ttok"])
    if wt >= 10.5:
        return True
    return wt >= 5 and weight(a["tok"] & b["tok"]) >= 18


def cluster(arts):
    compute_idf(arts)
    arts.sort(key=lambda a: a["date"], reverse=True)
    groups = []
    for a in arts:
        best = None
        for g in groups:
            if not similar(a, g[0]):  # le premier article du groupe sert de référence
                continue
            hits = 1 + sum(1 for b in g[1:6] if similar(a, b))
            if best is None or hits > best[0]:
                best = (hits, g)
        if best:
            best[1].append(a)
        else:
            groups.append([a])
    return merge_groups(groups)


def profile(g):
    """Empreinte d'un groupe : poids de chaque mot selon sa rareté et la part
    des articles du groupe qui l'emploient (titre plein poids, chapô moindre)."""
    p = {}
    for a in g:
        for t in a["tok"]:
            p[t] = p.get(t, 0) + (1.0 if t in a["ttok"] else 0.4)
    return {t: c / len(g) * IDF.get(t, 4.0) for t, c in p.items()}


def cosine(p, q):
    if len(p) > len(q):
        p, q = q, p
    dot = sum(v * q.get(t, 0) for t, v in p.items())
    if not dot:
        return 0.0
    return dot / math.sqrt(sum(v * v for v in p.values()) * sum(v * v for v in q.values()))


def merge_groups(groups, threshold=0.27):
    """Second passage : un grand sujet (une explosion, une démission...) est
    souvent couvert sous des angles différents et se retrouvait éclaté en
    plusieurs bulles, parfois dans des domaines différents. On fusionne les
    groupes dont l'empreinte lexicale est proche."""
    groups = sorted(groups, key=len, reverse=True)
    profs = [profile(g) for g in groups]
    alive = [True] * len(groups)
    changed = True
    while changed:
        changed = False
        for i in range(len(groups) - 1, -1, -1):  # des plus petits aux plus grands
            if not alive[i]:
                continue
            best, target = threshold, None
            for j in range(len(groups)):
                if j == i or not alive[j] or len(groups[j]) < len(groups[i]):
                    continue
                c = cosine(profs[i], profs[j])
                if c >= best:
                    best, target = c, j
            if target is not None:
                groups[target].extend(groups[i])
                profs[target] = profile(groups[target])
                alive[i] = False
                changed = True
    return [g for g, ok in zip(groups, alive) if ok]


# ---------------------------------------------------------------- classement
def _hits(words, title, body):
    """Mots trouvés dans les titres (poids 3) et dans les chapôs (poids 1)."""
    return sum(3 * title.count(w) + body.count(w) for w in words)


def classify_domain(title, body, hints, cats):
    t, b = " " + fold(title) + " ", " " + fold(body) + " "
    scores = {d: float(_hits(words, t, b)) for d, words in DOMAIN_KEYWORDS.items()}
    for h in set(hints):  # chaque rubrique de flux compte une seule fois
        if h:
            scores[h] += 2
    for c in set(cats):
        fc = " " + fold(c) + " "
        for d, words in DOMAIN_KEYWORDS.items():
            if any(w in fc for w in words):
                scores[d] += 1
    ranked = sorted(scores, key=scores.get, reverse=True)
    best = ranked[0]
    if scores[best] <= 0:
        return "societe", []
    # Autres domaines nettement présents (affichés à titre indicatif).
    also = [d for d in ranked[1:3] if scores[d] >= max(3, 0.6 * scores[best])]
    return best, also


def classify_scale(title, body, scales, only_fr=False, no_fr=False):
    t, b = " " + fold(title) + " ", " " + fold(body) + " "
    votes = {"france": _hits(FRANCE_KEYWORDS, t, b) * 1.0,
             "europe": _hits(EUROPE_KEYWORDS, t, b) * 1.1,
             "monde": _hits(MONDE_KEYWORDS, t, b) * 1.0}
    for sc in set(scales):
        if sc:
            votes[sc] += 2
    # Sujet couvert uniquement par la presse française et qui parle de la
    # France dans ses titres : c'est une actualité nationale.
    if only_fr and _hits(FRANCE_KEYWORDS, t, "") > 0:
        votes["france"] += 6
    if max(votes.values()) == 0:
        # Sans indice géographique : national si la presse francophone en parle,
        # sinon c'est une actualité étrangère.
        return "monde" if no_fr else "france"
    return max(votes, key=votes.get)


def build_story(g, now):
    sources = {}
    for a in g:
        sources.setdefault(a["source"], a)
    n_src = len(sources)
    # Diversité internationale : chaque pays compte, et plusieurs rédactions
    # d'un même pays n'ajoutent qu'un bonus décroissant (1, 2, 4 rédactions
    # du même pays valent 1 ; 2 ; 3). Ainsi la presse française, nombreuse
    # dans les sources, ne gonfle pas artificiellement ses propres sujets.
    per_country = {}
    for a in sources.values():
        per_country[a["country"]] = per_country.get(a["country"], 0) + 1
    breadth = sum(1 + math.log2(k) for k in per_country.values())
    une = len({a["country"] for a in g if a["une"]})
    newest = max(a["date"] for a in g)
    age_h = (now - newest).total_seconds() / 3600
    fresh = max(0.0, 1 - age_h / MAX_AGE_H)
    raw = 10 * breadth + 4 * len(per_country) + 3 * une + 0.5 * min(len(g), 12) + 6 * fresh

    # Titre : en français si possible, d'une source neutre, la plus ancienne.
    ordered = sorted(g, key=lambda a: (a["lang"] != "fr", not a["neutral"], a["date"]))
    lead = ordered[0]
    sum_art = next((a for a in ordered if len(a["summary"]) > 60), lead)
    image = lead["image"] or next((a["image"] for a in ordered if a["image"]), "")
    titles = " | ".join(a["title"] for a in g)
    bodies = " | ".join(a["summary"] for a in g)
    domain, also = classify_domain(titles, bodies, [a["hint"] for a in g], [c for a in g for c in a["cats"]])
    scale = classify_scale(titles, bodies, [a["scale"] for a in g], only_fr=set(per_country) == {"FR"},
                           no_fr=not any(c in per_country for c in ("FR", "BE", "CH", "CA")))
    sid = hashlib.sha1(fold(lead["title"]).encode()).hexdigest()[:10]
    return {
        "id": sid,
        "title": lead["title"],
        "summary": sum_art["summary"],
        "image": image,
        "domain": domain,
        "also": also,
        "scale": scale,
        "raw": round(raw, 2),
        "sources": n_src,
        "countries": sorted(per_country),
        "une": une,
        "first": min(a["date"] for a in g).isoformat(timespec="minutes"),
        "last": newest.isoformat(timespec="minutes"),
        "articles": [
            {"source": a["source"], "family": a["family"], "country": COUNTRIES.get(a["country"], a["country"]),
             "title": a["title"], "link": a["link"], **({"translated": True} if a.get("translated") else {}),
             "date": a["date"].isoformat(timespec="minutes")}
            for a in sorted(sources.values(), key=lambda a: a["date"])
        ],
        "_tok": sorted(set().union(*(a["ttok"] for a in g))),
        "_lead": lead,
        "_sum_lang": sum_art["lang"],
    }


def score(stories):
    top = max((s["raw"] for s in stories), default=1) or 1
    for s in stories:
        s["score"] = round(100 * s["raw"] / top)
    stories.sort(key=lambda s: (-s["raw"], s["last"]))
    for i, s in enumerate(stories, 1):
        s["rank"] = i


def fill_images(stories, n=25):
    """Pour les sujets les plus importants sans image dans le flux, on lit
    l'image de partage (og:image) de l'article."""
    todo = [s for s in stories[:n] if not s["image"]]

    def work(s):
        for art in s["articles"]:
            img = og_image(art["link"])
            if img.startswith("http"):
                s["image"] = img
                return
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(work, todo))
    for s in stories:
        if s["image"].startswith("//"):
            s["image"] = "https:" + s["image"]
        if not s["image"].startswith("https://"):
            s["image"] = s["image"].replace("http://", "https://", 1) if s["image"].startswith("http://") else ""


# ---------------------------------------------------------------- résumés
SCALE_LABEL = {"france": "En France", "europe": "En Europe", "monde": "Dans le monde"}


def q(t):
    return "« " + t.rstrip(". ") + " »"


def day_summary(day, stories, label):
    if not stories:
        return {"date": day, "label": label, "headline": "", "paragraphs": []}
    top = stories[0]
    paras = [f"Sujet le plus couvert : {q(top['title'])}, traité par {top['sources']} rédaction{'s' if top['sources'] > 1 else ''} de {len(top.get('countries', [])) or 1} pays. {top['summary']}".strip()]
    for sc in ("france", "europe", "monde"):
        items = [s for s in stories[1:] if s["scale"] == sc][:3]
        if not items:
            continue
        txt = f"{SCALE_LABEL[sc]}, {q(items[0]['title'])}"
        if len(items) > 1:
            txt += ", puis " + " et ".join(q(s["title"]) for s in items[1:])
        paras.append(txt + ".")
    doms = {}
    for s in stories[:DAY_KEEP]:
        doms[s["domain"]] = doms.get(s["domain"], 0) + 1
    mix = ", ".join(f"{DOMAINS[d]['label'].lower()} ({n})" for d, n in sorted(doms.items(), key=lambda x: -x[1])[:4])
    paras.append(f"Répartition des principaux sujets : {mix}.")
    return {"date": day, "label": label, "headline": top["title"], "paragraphs": paras}


def week_summary(wk, days_data):
    pool = {}
    for d in days_data:
        for s in d["stories"]:
            cur = pool.get(s["id"])
            if not cur or s["raw"] > cur["raw"]:
                pool[s["id"]] = dict(s, day=d["date"])
    stories = sorted(pool.values(), key=lambda s: -s["raw"])[:WEEK_KEEP]
    paras = []
    if stories:
        paras.append(f"Sujet majeur de la semaine : {q(stories[0]['title'])} ({stories[0]['sources']} rédactions). {stories[0]['summary']}".strip())
        for sc in ("france", "europe", "monde"):
            items = [s for s in stories[1:] if s["scale"] == sc][:4]
            if items:
                paras.append(f"{SCALE_LABEL[sc]} : " + " ; ".join(q(s["title"]) for s in items) + ".")
    timeline = [{"date": d["date"], "title": d["stories"][0]["title"]} for d in sorted(days_data, key=lambda d: d["date"]) if d["stories"]]
    return {"week": wk, "from": min(d["date"] for d in days_data), "to": max(d["date"] for d in days_data),
            "paragraphs": paras, "timeline": timeline, "stories": stories}


# ---------------------------------------------------------------- persistance
def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))


def public(s):
    return {k: v for k, v in s.items() if not k.startswith("_")}


def merge_day(old, new):
    """Fusionne l'édition du matin et celle du soir d'une même journée."""
    by = {s["id"]: s for s in old}
    for s in new:
        match = by.get(s["id"])
        if not match:
            st = set(s.get("_tok", []))
            for o in old:
                ot = set(o.get("tok", []))
                if len(st & ot) >= 3:
                    match = o
                    break
        if match and match["raw"] >= s["raw"]:
            match["sources"] = max(match["sources"], s["sources"])
            continue
        if match:
            by.pop(match["id"], None)
        by[s["id"]] = dict(public(s), tok=s["_tok"])
    out = sorted(by.values(), key=lambda s: -s["raw"])[:DAY_KEEP]
    for i, s in enumerate(out, 1):
        s["rank"] = i
    return out


FOREIGN_SOURCES = {src["name"]: src["lang"] for src in SOURCES if src["lang"] != "fr"}


def _replace_all(obj, mapping):
    """Remplace partout (y compris dans les paragraphes de résumé) les textes
    d'origine par leur traduction."""
    if isinstance(obj, str):
        if obj in mapping:
            return mapping[obj]
        for orig, fr in mapping.items():
            if len(orig) > 25 and orig in obj:
                obj = obj.replace(orig, fr)
        return obj
    if isinstance(obj, list):
        return [_replace_all(x, mapping) for x in obj]
    if isinstance(obj, dict):
        return {k: (v if k in ("link", "id", "image", "source") else _replace_all(v, mapping)) for k, v in obj.items()}
    return obj


def translate_history():
    """Traduit les sujets en anglais déjà enregistrés dans l'historique (jours
    et semaines antérieurs à la traduction automatique). Sans effet une fois
    l'historique entièrement en français."""
    for folder in ("days", "weeks"):
        path = os.path.join(DATA, folder)
        if not os.path.isdir(path):
            continue
        for name in sorted(os.listdir(path)):
            fp = os.path.join(path, name)
            data = load(fp, None)
            if not data:
                continue
            texts = set()
            for st in data.get("stories", []):
                foreign = [a for a in st.get("articles", [])
                           if a.get("source") in FOREIGN_SOURCES and not a.get("translated")]
                texts.update(a["title"] for a in foreign)
                if any(st.get("title") == a["title"] for a in foreign) and st.get("summary"):
                    texts.add(st["summary"])
            if not texts:
                continue
            fr = translator().translate(sorted(texts), "en")
            mapping = {o: t for o, t in fr.items() if t and t != o}
            if not mapping:
                continue
            for st in data.get("stories", []):
                for a in st.get("articles", []):
                    if a.get("title") in mapping:
                        a["translated"] = True
            save(fp, _replace_all(data, mapping))


def main():
    now = dt.datetime.now(dt.timezone.utc)
    local = now.astimezone(PARIS)
    edition = "matin" if local.hour < 13 else "soir"
    day = local.date().isoformat()
    print(f"Édition du {day} ({edition})", file=sys.stderr)

    arts = collect()
    if len(arts) < 20:
        print("Trop peu d'articles récupérés, on conserve les données existantes.", file=sys.stderr)
        sys.exit(1)
    stories = [build_story(g, now) for g in cluster(arts)]
    score(stories)
    stories = stories[:EDITION_SIZE]
    translate_summaries(stories)
    translate_history()
    translator().save()
    fill_images(stories)

    counts = {}
    for a in arts:
        c = counts.setdefault(a["source"], {"name": a["source"], "family": a["family"],
                                            "country": COUNTRIES.get(a["country"], a["country"]), "count": 0})
        c["count"] += 1
    feeds_ok = sorted(counts.values(), key=lambda c: c["name"])
    latest = {
        "generated": now.isoformat(timespec="minutes"),
        "edition": edition,
        "date": day,
        "articles": len(arts),
        "sources": feeds_ok,
        "stories": [public(s) for s in stories],
    }
    save(os.path.join(DATA, "latest.json"), latest)

    # Journée : on garde les sujets les plus importants des deux éditions.
    dpath = os.path.join(DATA, "days", f"{day}.json")
    dold = load(dpath, {"date": day, "stories": []})
    dstories = merge_day(dold["stories"], stories)
    label = local.strftime("%d/%m/%Y")
    save(dpath, {"date": day, "editions": sorted(set(dold.get("editions", [])) | {edition}),
                 "summary": day_summary(day, dstories, label), "stories": dstories})

    # Historique : au-delà de 7 jours, on ne garde que les plus importants.
    index = load(os.path.join(DATA, "index.json"), {"days": [], "weeks": []})
    days = sorted(set(index["days"]) | {day}, reverse=True)
    for d in days:
        if (local.date() - dt.date.fromisoformat(d)).days > 7:
            p = os.path.join(DATA, "days", f"{d}.json")
            dd = load(p, None)
            if dd and len(dd["stories"]) > DAY_KEEP_OLD:
                dd["stories"] = dd["stories"][:DAY_KEEP_OLD]
                save(p, dd)

    # Semaine ISO en cours.
    iso = local.date().isocalendar()
    wk = f"{iso[0]}-S{iso[1]:02d}"
    wdays = [load(os.path.join(DATA, "days", f"{d}.json"), None) for d in days
             if dt.date.fromisoformat(d).isocalendar()[:2] == iso[:2]]
    wdays = [d for d in wdays if d]
    save(os.path.join(DATA, "weeks", f"{wk}.json"), week_summary(wk, wdays))
    weeks = sorted(set(index["weeks"]) | {wk}, reverse=True)

    save(os.path.join(DATA, "index.json"), {"days": days, "weeks": weeks, "updated": latest["generated"]})
    print(f"{len(arts)} articles, {len(stories)} sujets, {len(feeds_ok)} sources.", file=sys.stderr)


if __name__ == "__main__":
    main()
