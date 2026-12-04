"""Sources d'information utilisées par le tableau de bord.

Choix éditorial : uniquement des rédactions de référence, avec des lignes
éditoriales variées, et pour l'étranger les grands médias de chaque grand
pays (agences, médias publics, quotidiens de référence).

L'importance d'un sujet tient compte de la diversité des PAYS qui le
couvrent (voir update.py) : huit journaux français sur un même sujet ne
pèsent pas plus que des rédactions de cinq pays différents.

Champs :
  name     nom affiché
  country  pays de la rédaction (code court)
  lang     langue du flux (fr / en)
  family   famille éditoriale (transparence)
  url      flux RSS
  une      True si c'est un flux « à la une »
  hint     domaine probable du flux (None = général)
  scale    échelle probable du flux (None = à déduire du contenu)
  neutral  True pour les sources dont on préfère reprendre le titre
"""

COUNTRIES = {
    "FR": "France", "BE": "Belgique", "CH": "Suisse", "CA": "Canada", "UK": "Royaume-Uni",
    "US": "États-Unis", "DE": "Allemagne", "IT": "Italie", "ES": "Espagne", "EU": "Europe",
    "QA": "Qatar", "JP": "Japon", "HK": "Chine (Hong Kong)", "IN": "Inde", "IL": "Israël",
    "AU": "Australie", "ONU": "Nations unies",
}


def S(name, country, lang, family, url, une=False, hint=None, scale=None, neutral=False):
    return {"name": name, "country": country, "lang": lang, "family": family, "url": url,
            "une": une, "hint": hint, "scale": scale, "neutral": neutral}


SOURCES = [
    # ---------------- France : service public ----------------
    S("franceinfo", "FR", "fr", "Service public", "https://www.francetvinfo.fr/titres.rss", une=True, neutral=True),
    S("franceinfo", "FR", "fr", "Service public", "https://www.francetvinfo.fr/politique.rss", hint="politique", scale="france", neutral=True),
    S("franceinfo", "FR", "fr", "Service public", "https://www.francetvinfo.fr/economie.rss", hint="economie", neutral=True),
    S("franceinfo", "FR", "fr", "Service public", "https://www.francetvinfo.fr/monde.rss", scale="monde", neutral=True),
    S("franceinfo", "FR", "fr", "Service public", "https://www.francetvinfo.fr/sciences.rss", hint="tech", neutral=True),
    S("franceinfo", "FR", "fr", "Service public", "https://www.francetvinfo.fr/sante.rss", hint="sante", neutral=True),
    S("France 24", "FR", "fr", "Service public", "https://www.france24.com/fr/rss", une=True, neutral=True),
    S("France 24", "FR", "fr", "Service public", "https://www.france24.com/fr/europe/rss", scale="europe", neutral=True),
    S("France 24", "FR", "fr", "Service public", "https://www.france24.com/fr/france/rss", scale="france", neutral=True),
    S("RFI", "FR", "fr", "Service public", "https://www.rfi.fr/fr/rss", une=True, scale="monde", neutral=True),
    S("RFI", "FR", "fr", "Service public", "https://www.rfi.fr/fr/europe/rss", scale="europe", neutral=True),
    # ---------------- France : presse, lignes variées ----------------
    S("Le Monde", "FR", "fr", "Quotidien (centre gauche)", "https://www.lemonde.fr/rss/une.xml", une=True),
    S("Le Monde", "FR", "fr", "Quotidien (centre gauche)", "https://www.lemonde.fr/international/rss_full.xml", scale="monde"),
    S("Le Monde", "FR", "fr", "Quotidien (centre gauche)", "https://www.lemonde.fr/planete/rss_full.xml", hint="environnement"),
    S("Le Monde", "FR", "fr", "Quotidien (centre gauche)", "https://www.lemonde.fr/pixels/rss_full.xml", hint="tech"),
    S("Le Figaro", "FR", "fr", "Quotidien (droite)", "https://www.lefigaro.fr/rss/figaro_actualites.xml", une=True),
    S("Le Figaro", "FR", "fr", "Quotidien (droite)", "https://www.lefigaro.fr/rss/figaro_politique.xml", hint="politique", scale="france"),
    S("Le Figaro", "FR", "fr", "Quotidien (droite)", "https://www.lefigaro.fr/rss/figaro_international.xml", scale="monde"),
    S("Le Figaro", "FR", "fr", "Quotidien (droite)", "https://www.lefigaro.fr/rss/figaro_economie.xml", hint="economie"),
    S("Libération", "FR", "fr", "Quotidien (gauche)", "https://www.liberation.fr/arc/outboundfeeds/rss-all/?outputType=xml", une=True),
    S("La Croix", "FR", "fr", "Quotidien (centre)", "https://www.la-croix.com/feeds/rss/site.xml", une=True),
    S("Ouest-France", "FR", "fr", "Quotidien régional (centre)", "https://www.ouest-france.fr/rss/une", une=True),
    S("Zone Militaire (Opex360)", "FR", "fr", "Spécialisé défense", "https://www.opex360.com/feed/", hint="securite"),
    # ---------------- Europe francophone ----------------
    S("Euronews", "EU", "fr", "Média européen", "https://fr.euronews.com/rss", une=True, scale="europe", neutral=True),
    S("RTBF", "BE", "fr", "Service public belge", "https://rss.rtbf.be/article/rss/highlight_rtbf_info.xml", une=True, neutral=True),
    S("Le Soir", "BE", "fr", "Quotidien belge de référence", "https://www.lesoir.be/rss2/2/cible_principale"),
    S("RTS", "CH", "fr", "Service public suisse", "https://www.rts.ch/info/?format=rss/news", une=True, neutral=True),
    S("Le Temps", "CH", "fr", "Quotidien suisse de référence", "https://www.letemps.ch/articles.rss"),
    S("Radio-Canada", "CA", "fr", "Service public canadien", "https://ici.radio-canada.ca/rss/96", scale="monde", neutral=True),
    S("Le Devoir", "CA", "fr", "Quotidien québécois de référence", "https://www.ledevoir.com/rss/section/international.xml?id=76", scale="monde"),
    S("DW (français)", "DE", "fr", "Service public allemand", "https://rss.dw.com/rdf/rss-fr-all", une=True, neutral=True),
    S("ONU Info", "ONU", "fr", "Institution internationale", "https://news.un.org/feed/subscribe/fr/news/all/rss.xml", scale="monde", neutral=True),
    # ---------------- Grands médias étrangers (anglais) ----------------
    S("BBC News", "UK", "en", "Service public britannique", "https://feeds.bbci.co.uk/news/world/rss.xml", une=True, scale="monde", neutral=True),
    S("The Guardian", "UK", "en", "Quotidien britannique (centre gauche)", "https://www.theguardian.com/world/rss", scale="monde"),
    S("The Telegraph", "UK", "en", "Quotidien britannique (centre droit)", "https://www.telegraph.co.uk/news/rss.xml"),
    S("The New York Times", "US", "en", "Quotidien américain (centre gauche)", "https://rss.nytimes.com/services/xml/rss/nyt/World.xml", une=True, scale="monde"),
    S("The Wall Street Journal", "US", "en", "Quotidien américain (centre droit)", "https://feeds.a.dj.com/rss/RSSWorldNews.xml", scale="monde"),
    S("NPR", "US", "en", "Radio publique américaine", "https://feeds.npr.org/1004/rss.xml", scale="monde", neutral=True),
    S("Der Spiegel", "DE", "en", "Hebdomadaire allemand de référence", "https://www.spiegel.de/international/index.rss"),
    S("ANSA", "IT", "en", "Agence de presse italienne", "https://www.ansa.it/english/news/english_nr_rss.xml", neutral=True),
    S("El País", "ES", "en", "Quotidien espagnol de référence", "https://feeds.elpais.com/mrss-s/pages/ep/site/english.elpais.com/portada"),
    S("Politico Europe", "EU", "en", "Média européen (politique)", "https://www.politico.eu/feed/", hint="politique", scale="europe"),
    S("Al Jazeera", "QA", "en", "Chaîne internationale (Qatar)", "https://www.aljazeera.com/xml/rss/all.xml", une=True, scale="monde"),
    S("The Japan Times", "JP", "en", "Quotidien japonais de référence", "https://www.japantimes.co.jp/feed/"),
    S("South China Morning Post", "HK", "en", "Quotidien de Hong Kong", "https://www.scmp.com/rss/91/feed", scale="monde"),
    S("The Hindu", "IN", "en", "Quotidien indien de référence", "https://www.thehindu.com/news/international/feeder/default.rss", scale="monde"),
    S("The Times of Israel", "IL", "en", "Quotidien israélien", "https://www.timesofisrael.com/feed/"),
    S("ABC News (Australie)", "AU", "en", "Service public australien", "https://www.abc.net.au/news/feed/51120/rss.xml", neutral=True),
]
