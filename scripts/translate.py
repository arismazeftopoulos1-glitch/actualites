"""Traduction automatique en français des articles des rédactions étrangères.

Service utilisé : le point d'accès public et gratuit de Google Traduction
(aucune clé, aucune inscription). Les textes sont envoyés par lots, et chaque
traduction est gardée dans data/translations.json : un même titre n'est
traduit qu'une fois, même s'il revient dans plusieurs éditions.

Si le service ne répond pas, le texte d'origine est conservé : la mise à jour
n'échoue jamais à cause de la traduction.
"""
import hashlib
import json
import os
import sys
import time
import urllib.parse
import urllib.request

URL = "https://translate.googleapis.com/translate_a/single?client=gtx&sl={sl}&tl=fr&dt=t"
UA = "Mozilla/5.0 (compatible; TableauActualites/1.0)"
BATCH_CHARS = 3000     # taille d'un lot envoyé en une requête
PAUSE = 1.5            # secondes entre deux lots
KEEP_DAYS = 4          # durée de conservation d'une traduction inutilisée


def _key(lang, text):
    return lang + ":" + hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


class SegmentMismatch(Exception):
    pass


def _request(texts, lang):
    """Traduit une liste de textes (sans retour à la ligne) en une requête."""
    data = urllib.parse.urlencode({"q": "\n".join(texts)}).encode()
    req = urllib.request.Request(URL.format(sl=lang), data=data,
                                 headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"})
    with urllib.request.urlopen(req, timeout=25) as r:
        payload = json.loads(r.read().decode("utf-8"))
    out = "".join(seg[0] for seg in (payload[0] or []) if seg and seg[0])
    parts = [p.strip() for p in out.split("\n")]
    if len(parts) != len(texts):
        raise SegmentMismatch(f"{len(parts)} segments reçus pour {len(texts)} envoyés")
    return parts


class Translator:
    def __init__(self, path):
        self.path = path
        try:
            with open(path, encoding="utf-8") as f:
                self.cache = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.cache = {}
        self.today = time.strftime("%Y-%m-%d")
        self.failures = 0

    def translate(self, texts, lang="en"):
        """Renvoie un dictionnaire {texte d'origine: texte en français}."""
        result, todo = {}, []
        for t in dict.fromkeys(t for t in texts if t and t.strip()):
            hit = self.cache.get(_key(lang, t))
            if hit:
                hit["d"] = self.today
                result[t] = hit["fr"]
            else:
                todo.append(t)
        batch, size = [], 0
        batches = []
        for t in todo:
            flat = " ".join(t.split())
            if batch and size + len(flat) > BATCH_CHARS:
                batches.append(batch)
                batch, size = [], 0
            batch.append((t, flat))
            size += len(flat) + 1
        if batch:
            batches.append(batch)
        for i, b in enumerate(batches):
            if self.failures >= 2:  # service indisponible : on n'insiste pas
                break
            if i:
                time.sleep(PAUSE)  # rythme modéré pour ne pas être bloqué
            fr = self._safe(b, lang)
            for (orig, _), tr in zip(b, fr):
                if tr:
                    result[orig] = tr
                    self.cache[_key(lang, orig)] = {"fr": tr, "d": self.today}
        print(f"  traduction : {len(result)} textes en français ({len(todo)} nouveaux, "
              f"{sum(len(b) for b in batches)} demandés)", file=sys.stderr)
        return result

    def _safe(self, batch, lang):
        texts = [flat for _, flat in batch]
        for attempt in range(3):
            try:
                return _request(texts, lang)
            except SegmentMismatch:
                # Découpage inattendu : on traduit les textes un par un.
                if len(texts) == 1:
                    break
                out = []
                for t in texts:
                    try:
                        out.append(_request([t], lang)[0])
                    except Exception:
                        out.append("")
                return out
            except Exception as e:
                print(f"  ! traduction : {e}", file=sys.stderr)
                # Trop de demandes (429) : le service demande d'attendre.
                time.sleep((20 if "429" in str(e) else 3) * (attempt + 1))
        self.failures += 1
        return [""] * len(texts)

    def save(self):
        cutoff = time.strftime("%Y-%m-%d", time.localtime(time.time() - KEEP_DAYS * 86400))
        self.cache = {k: v for k, v in self.cache.items() if v.get("d", "") >= cutoff}
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.cache, f, ensure_ascii=False, separators=(",", ":"))
