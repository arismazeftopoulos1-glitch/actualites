"""Sources d'information utilisées par le tableau de bord.

Choix éditorial : équilibrer les lignes éditoriales et donner la priorité aux
médias de service public et aux sources institutionnelles. Le poids d'une
source n'influence PAS l'importance d'un sujet : l'importance vient du nombre
de rédactions différentes qui le traitent (voir update.py).

Champs :
  name    nom affiché
  family  famille éditoriale (pour l'équilibre et la transparence)
  url     flux RSS
  une     True si c'est un flux « à la une » (le sujet est mis en avant)
  hint    domaine probable du flux (aide au classement, None = général)
  scale   échelle probable du flux (None = à déduire du contenu)
  neutral True pour les sources dont on préfère reprendre le titre
          (service public, agences, institutions)
"""

SOURCES = [
    # --- Service public (titres privilégiés pour leur neutralité) ---
    {"name": "franceinfo", "family": "Service public", "url": "https://www.francetvinfo.fr/titres.rss", "une": True, "hint": None, "scale": None, "neutral": True},
    {"name": "franceinfo", "family": "Service public", "url": "https://www.francetvinfo.fr/politique.rss", "une": False, "hint": "politique", "scale": "france", "neutral": True},
    {"name": "franceinfo", "family": "Service public", "url": "https://www.francetvinfo.fr/economie.rss", "une": False, "hint": "economie", "scale": None, "neutral": True},
    {"name": "franceinfo", "family": "Service public", "url": "https://www.francetvinfo.fr/monde.rss", "une": False, "hint": None, "scale": "monde", "neutral": True},
    {"name": "franceinfo", "family": "Service public", "url": "https://www.francetvinfo.fr/sciences.rss", "une": False, "hint": "tech", "scale": None, "neutral": True},
    {"name": "franceinfo", "family": "Service public", "url": "https://www.francetvinfo.fr/sante.rss", "une": False, "hint": "sante", "scale": None, "neutral": True},
    {"name": "France 24", "family": "Service public", "url": "https://www.france24.com/fr/rss", "une": True, "hint": None, "scale": None, "neutral": True},
    {"name": "France 24", "family": "Service public", "url": "https://www.france24.com/fr/europe/rss", "une": False, "hint": None, "scale": "europe", "neutral": True},
    {"name": "France 24", "family": "Service public", "url": "https://www.france24.com/fr/france/rss", "une": False, "hint": None, "scale": "france", "neutral": True},
    {"name": "France 24", "family": "Service public", "url": "https://www.france24.com/fr/%C3%A9co-tech/rss", "une": False, "hint": "economie", "scale": None, "neutral": True},
    {"name": "RFI", "family": "Service public", "url": "https://www.rfi.fr/fr/rss", "une": True, "hint": None, "scale": "monde", "neutral": True},
    {"name": "RFI", "family": "Service public", "url": "https://www.rfi.fr/fr/europe/rss", "une": False, "hint": None, "scale": "europe", "neutral": True},
    {"name": "Euronews", "family": "Européen", "url": "https://fr.euronews.com/rss?format=mrss&level=theme&name=news", "une": True, "hint": None, "scale": "europe", "neutral": True},
    {"name": "Euronews", "family": "Européen", "url": "https://fr.euronews.com/rss", "une": False, "hint": None, "scale": "europe", "neutral": True},
    # --- Presse nationale, lignes éditoriales variées ---
    {"name": "Le Monde", "family": "Presse nationale (centre gauche)", "url": "https://www.lemonde.fr/rss/une.xml", "une": True, "hint": None, "scale": None, "neutral": False},
    {"name": "Le Monde", "family": "Presse nationale (centre gauche)", "url": "https://www.lemonde.fr/international/rss_full.xml", "une": False, "hint": None, "scale": "monde", "neutral": False},
    {"name": "Le Monde", "family": "Presse nationale (centre gauche)", "url": "https://www.lemonde.fr/europe/rss_full.xml", "une": False, "hint": None, "scale": "europe", "neutral": False},
    {"name": "Le Monde", "family": "Presse nationale (centre gauche)", "url": "https://www.lemonde.fr/planete/rss_full.xml", "une": False, "hint": "environnement", "scale": None, "neutral": False},
    {"name": "Le Monde", "family": "Presse nationale (centre gauche)", "url": "https://www.lemonde.fr/pixels/rss_full.xml", "une": False, "hint": "tech", "scale": None, "neutral": False},
    {"name": "Le Figaro", "family": "Presse nationale (droite)", "url": "https://www.lefigaro.fr/rss/figaro_actualites.xml", "une": True, "hint": None, "scale": None, "neutral": False},
    {"name": "Le Figaro", "family": "Presse nationale (droite)", "url": "https://www.lefigaro.fr/rss/figaro_politique.xml", "une": False, "hint": "politique", "scale": "france", "neutral": False},
    {"name": "Le Figaro", "family": "Presse nationale (droite)", "url": "https://www.lefigaro.fr/rss/figaro_international.xml", "une": False, "hint": None, "scale": "monde", "neutral": False},
    {"name": "Le Figaro", "family": "Presse nationale (droite)", "url": "https://www.lefigaro.fr/rss/figaro_economie.xml", "une": False, "hint": "economie", "scale": None, "neutral": False},
    {"name": "Libération", "family": "Presse nationale (gauche)", "url": "https://www.liberation.fr/arc/outboundfeeds/rss-all/?outputType=xml", "une": True, "hint": None, "scale": None, "neutral": False},
    {"name": "Les Échos", "family": "Presse économique (libérale)", "url": "https://syndication.lesechos.fr/rss/rss_une.xml", "une": True, "hint": "economie", "scale": None, "neutral": False},
    {"name": "La Croix", "family": "Presse nationale (centre, chrétienne)", "url": "https://www.la-croix.com/feeds/rss/site.xml", "une": True, "hint": None, "scale": None, "neutral": False},
    {"name": "Ouest-France", "family": "Presse régionale (centre)", "url": "https://www.ouest-france.fr/rss/une", "une": True, "hint": None, "scale": None, "neutral": False},
    {"name": "20 Minutes", "family": "Presse gratuite (généraliste)", "url": "https://www.20minutes.fr/feeds/rss-une.xml", "une": True, "hint": None, "scale": None, "neutral": False},
    # --- Spécialisées ---
    {"name": "Zone Militaire (Opex360)", "family": "Spécialisé défense", "url": "https://www.opex360.com/feed/", "une": False, "hint": "securite", "scale": None, "neutral": False},
    {"name": "Numerama", "family": "Spécialisé tech", "url": "https://www.numerama.com/feed/", "une": False, "hint": "tech", "scale": None, "neutral": False},
    # --- Institutions ---
    {"name": "Vie publique", "family": "Institutionnel", "url": "https://www.vie-publique.fr/rss", "une": False, "hint": "politique", "scale": "france", "neutral": True},
]
