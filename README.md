# L'essentiel · tableau de bord d'actualités

Application web qui présente les actualités en bulles, classées par importance,
par domaine et par échelle (France, Europe, monde), avec un historique et des
résumés quotidiens et hebdomadaires.

## Fonctionnement

- `scripts/update.py` lit les flux RSS publics de rédactions aux lignes
  éditoriales variées (`scripts/sources.py`), regroupe les articles qui parlent
  du même sujet et les classe. Bibliothèque standard Python uniquement.
- Les titres et résumés des rédactions étrangères sont traduits en français
  (`scripts/translate.py`, service gratuit de Google Traduction, sans clé).
  Les traductions sont gardées quelques jours dans `data/translations.json`.
- Un second passage de regroupement fusionne les angles d'un même sujet,
  pour qu'il n'occupe qu'une bulle, dans un seul domaine.
- GitHub Actions (`.github/workflows/mise-a-jour.yml`) lance le script vers
  6 h et 18 h (heure de Paris) et enregistre les fichiers dans `data/`.
- GitHub Pages sert l'application (`index.html`, `app.js`, `style.css`).

## Neutralité

L'importance d'un sujet vient du nombre de rédactions différentes qui le
traitent, de sa présence à leur une et de sa fraîcheur. Aucune source ne pèse
plus qu'une autre. Le titre affiché est repris en priorité d'une source de
service public ou institutionnelle. Chaque sujet liste toutes les rédactions
qui l'ont couvert.

## Conservation

40 sujets par jour ; au-delà de 7 jours, les 15 plus importants seulement.

## Lancer une mise à jour à la main

Onglet **Actions** → « Mise à jour des actualités » → **Run workflow**.
