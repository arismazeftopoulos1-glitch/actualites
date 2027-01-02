"""Vocabulaire de classement (sans accents, en minuscules).

Un mot précédé d'une espace ne correspond qu'à un début de mot.
"""

DOMAINS = {
    "politique": {"label": "Politique", "color": "#3056d3"},
    "geopolitique": {"label": "Géopolitique", "color": "#7b3fbf"},
    "economie": {"label": "Économie", "color": "#0d7a5f"},
    "securite": {"label": "Sécurité et défense", "color": "#a3262a"},
    "societe": {"label": "Société", "color": "#c46a12"},
    "environnement": {"label": "Environnement", "color": "#4f8a1c"},
    "tech": {"label": "Sciences et tech", "color": "#127c9c"},
    "sante": {"label": "Santé", "color": "#c2366f"},
    "culture": {"label": "Culture et sport", "color": "#6b5a3e"},
}

DOMAIN_KEYWORDS = {
    "politique": [" election", " parliament", " prime minister", " president", " lawmakers", " senate", " congress", " party ", " vote ", " government", " opposition", " referendum", " coalition", " gouvernement", " premier ministre", " ministre", " assemblee", " senat", " depute", " senateur",
                  " elysee", " macron", " matignon", " parti ", " elections", " election", " scrutin", " vote ",
                  " motion de censure", " budget de l'etat", " projet de loi", " proposition de loi", " reforme",
                  " municipales", " presidentielle", " legislatives", " rassemblement national", " lfi ",
                  " insoumis", " republicains", " renaissance", " socialiste", " ecologistes", " parlement",
                  " remaniement", " opposition", " coalition", " referendum", " constitution", " bardella", " le pen",
                  " melenchon", " candidat", " premier tour"],
    "geopolitique": [" war ", " ceasefire", " troops", " invasion", " diplomat", " summit", " peace talks", " hostages", " airstrike", " missile", " nato ", " sanctions", " putin", " beijing", " kremlin", " guerre", " diplomat", " sommet", " otan", " nato", " onu ", " nations unies", " cessez-le-feu",
                     " negociation", " sanctions", " ukraine", " russie", " poutine", " zelensky", " gaza", " israel",
                     " hamas", " iran", " chine", " taiwan", " trump", " maison blanche", " ambassad", " conflit",
                     " frappes", " offensive", " missile", " traite", " accord de paix", " g7", " g20", " moyen-orient"],
    "economie": [" economy", " economic", " inflation", " tariff", " trade ", " markets", " stocks", " central bank", " interest rate", " jobs", " growth", " recession", " oil prices", " budget", " economie", " economique", " croissance", " inflation", " chomage", " emploi", " entreprise",
                 " bourse", " cac 40", " banque", " bce ", " taux ", " dette", " deficit", " impot", " fiscal",
                 " salaire", " retraite", " pouvoir d'achat", " prix ", " carburant", " industrie", " usine",
                 " commerce", " exportation", " douane", " tarifs", " licenciement", " faillite", " pib",
                 " investissement", " marche ", " notation", " standard & poor", " s&p", " moody", " fitch", " agricult", " agriculteur", " greve"],
    "securite": [" police", " attack", " killed", " shooting", " military", " army", " court", " trial", " sentenced", " arrested", " terror", " security", " crime", " drug", " police", " gendarm", " armee", " militaire", " defense", " soldat", " terroris", " attentat",
                 " securite", " justice", " tribunal", " proces", " condamne", " enquete", " interpell", " garde a vue",
                 " meurtre", " homicide", " fusillade", " narcotrafic", " drogue", " cyberattaque", " renseignement",
                 " pompiers", " incendie criminel", " saisi", " trafic", " mis en examen", " jihad", " prison", " detenu", " violences", " agression", " drone"],
    "societe": [" migrants", " protest", " school", " workers", " strike ", " housing", " women", " rights", " societe", " education", " ecole", " enseignant", " eleves", " universite", " logement",
                " immigration", " migrants", " religion", " laicite", " famille", " jeunes", " femmes",
                " feminicide", " handicap", " pauvrete", " transport", " sncf", " accident", " manifestation",
                " syndicat", " droits", " migrants", " migration", " naufrage", " rassemblement", " hommage"],
    "environnement": [" climate", " earthquake", " flood", " storm", " wildfire", " hurricane", " typhoon", " heatwave", " emissions", " energy", " climat", " climatique", " environnement", " cop2", " cop3", " biodiversite", " pollution",
                      " rechauffement", " canicule", " secheresse", " inondation", " tempete", " ouragan",
                      " cyclone", " seisme", " meteo", " maree noire", " intemperies", " neige", " vigilance", " energie", " nucleaire", " renouvelable",
                      " eolien", " solaire", " emissions", " carbone", " pesticide", " glyphosate", " ocean", " foret"],
    "tech": [" artificial intelligence", " ai ", " technology", " tech ", " space", " rocket", " scientists", " study ", " chip", " intelligence artificielle", " ia ", " numerique", " technologie", " tech ", " google", " apple",
             " meta ", " openai", " microsoft", " smartphone", " internet", " reseaux sociaux", " cyber", " spatial",
             " espace ", " fusee", " satellite", " nasa", " esa ", " science", " chercheurs", " decouverte",
             " etude ", " donnees", " robot", " quantique", " semi-conducteur", " startup"],
    "sante": [" health", " hospital", " disease", " vaccine", " outbreak", " virus", " cancer", " doctors", " sante", " hopital", " medecin", " maladie", " virus", " epidemie", " vaccin", " grippe", " covid",
              " cancer", " medicament", " patients", " soins", " urgences", " infirm", " ars ", " oms ", " deces"],
    "culture": [" film", " music", " football", " soccer", " olympic", " world cup", " sport", " artist", " museum", " culture", " cinema", " film", " musique", " concert", " festival", " livre", " ecrivain",
                " exposition", " musee", " patrimoine", " theatre", " serie ", " artiste", " football", " ligue 1",
                " rugby", " tennis", " ski ", " coupe du monde de", " europa league", " ligue des champions", " but ", " jeux olympiques", " sport", " match", " champion", " coupe du monde",
                " tour de france", " psg", " xv de france", " bleus"],
}

EUROPE_KEYWORDS = [" eu ", " european", " brussels", " germany", " german", " britain", " british", " london", " spain", " spanish", " italy", " italian", " poland", " polish", " netherlands", " dutch", " greece", " sweden", " norway", " hungary", " ukrainian", " uk ", " union europeenne", " l'ue ", " ue ", " bruxelles", " commission europeenne", " parlement europeen",
                   " conseil europeen", " von der leyen", " zone euro", " bce ", " europe", " europeen",
                   " allemagne", " allemand", " berlin", " italie", " italien", " rome ", " espagne", " espagnol",
                   " madrid", " portugal", " belgique", " pays-bas", " neerlandais", " pologne", " polonais",
                   " autriche", " suisse", " grece", " roumanie", " hongrie", " orban", " suede", " finlande",
                   " danemark", " norvege", " irlande", " royaume-uni", " britannique", " londres", " starmer",
                   " ukraine", " ukrainien", " kiev", " kyiv", " zelensky", " moldavie", " serbie", " kosovo",
                   " balkans", " baltes", " lituanie", " lettonie", " estonie", " tchequie", " slovaquie",
                   " croatie", " bulgarie", " merz", " meloni", " sanchez", " albanie", " tirana", " macedoine",
                   " bosnie", " montenegro", " slovenie", " chypre", " malte", " luxembourg", " islande",
                   " canaries", " baleares", " sicile", " ecosse", " afd ", " vox ", " schengen", " frontex",
                   " eurodepute", " vingt-sept", " 27 etats"]

MONDE_KEYWORDS = [" indonesia", " papua", " philippine", " vietnam", " thailand", " pakistan", " afghan", " nigeria", " kenya", " sudan", " ethiopia", " colombia", " argentin", " chile", " peru", " cuba", " havana", " haiti", " australia", " taiwan", " gaza", " hamas", " hezbollah", " tehran", " beirut", " damascus", " baghdad", " cairo", " delhi", " tokyo", " seoul", " white house", " trump", " washington", " pentagon", " china", " chinese", " united states", " us ", " america", " russia", " russian", " israeli", " iranian", " india", " indian", " japan", " japanese", " africa", " syria", " lebanon", " turkey", " mexico", " brazil", " canada", " korea", " saudi", " egypt", " venezuela", " etats-unis", " americain", " washington", " trump", " maison blanche", " chine", " chinois",
                  " pekin", " xi jinping", " japon", " coree", " inde ", " indien", " russie", " russe", " moscou",
                  " poutine", " kremlin", " israel", " gaza", " palestin", " liban", " syrie", " iran", " irak",
                  " turquie", " arabie", " qatar", " egypte", " afrique", " mali", " niger", " burkina",
                  " senegal", " algerie", " maroc", " tunisie", " soudan", " congo", " nigeria", " bresil",
                  " argentine", " mexique", " canada", " venezuela", " australie", " onu ", " nations unies",
                  " otan", " g20", " pakistan", " afghanistan", " taiwan", " new york", " californie", " netanyahou",
                  " netanyahu", " cisjordanie", " jerusalem", " tel-aviv", " teheran", " hezbollah", " houthis",
                  " yemen", " ethiopie", " kenya", " cameroun", " cote d'ivoire", " haiti", " cuba", " colombie",
                  " chili", " perou", " costa rica", " philippines", " vietnam", " thailande", " indonesie",
                  " birmanie", " bangladesh", " sri lanka", " nouvelle-zelande", " libye", " tchad", " somalie",
                  " madagascar", " rwanda", " afrique du sud", " cartel"]

FRANCE_KEYWORDS = [" sarkozy", " retailleau", " attal", " lecornu", " zemmour", " ciotti", " glucksmann", " rassemblement national", " french", " france", " francais", " paris", " assemblee nationale", " senat ", " elysee",
                   " matignon", " macron", " ministre de l'interieur", " prefet", " prefecture", " rn ",
                   " bardella", " le pen", " melenchon", " hollande", " lfi ", " insoumis", " presidentielle 2027",
                   " departement", " region ", " commune", " maire ", " lyon", " marseille", " toulouse", " lille",
                   " bordeaux", " nantes", " strasbourg", " rennes", " nice ", " montpellier", " bretagne",
                   " normandie", " corse", " outre-mer", " guadeloupe", " martinique", " reunion",
                   " nouvelle-caledonie", " mayotte", " guyane", " sncf", " gendarmerie", " smic", " cac 40"]

STOPWORDS = set("""
avec dans pour plus mais sont elle elles leur leurs nous vous ils sous entre apres avant depuis contre
comme cette celui celle ceux tout tous toute toutes etre avoir fait faire font sera seront etait encore
deja aussi alors donc quand quoi selon chez vers lors ainsi tres moins bien peut doit veut dont autre
autres meme memes notre votre sans pres face jour jours fois annee annees semaine heure heures
direct video videos info infos premier premiere deux trois quatre cinq nouveau nouvelle nouveaux
selon pourquoi comment quel quelle quels quelles ceci cela voici voila from with that this have will
lundi mardi mercredi jeudi vendredi samedi dimanche janvier fevrier mars avril juin juillet aout
septembre octobre novembre decembre
said says after over about into more their they were been what when amid would could than just year years
week first after people live news update latest report reports video watch photo photos analysis opinion
les des une est par sur pas qui que son ses aux sans car ont ete mis lui moi ans fin vie mal bon top via
cet ces tel ici non oui peu mai dit lors pres the and for are was has its but not new how why who out off
can may all one two get got his her him she you our now day big top law war set see own any yet
""".split())

# Équivalences pour regrouper des titres français et anglais sur un même sujet.
ALIASES = {
    "russia": "russie", "russian": "russie", "russe": "russie", "moscow": "moscou",
    "putin": "poutine", "kyiv": "kiev", "ukrainian": "ukraine", "ukrainien": "ukraine", "ukrainienne": "ukraine",
    "zelenskyy": "zelensky", "zelenski": "zelensky",
    "israeli": "israel", "israelien": "israel", "israelienne": "israel", "netanyahou": "netanyahu", "nethanyahou": "netanyahu",
    "palestinian": "palestin", "palestinien": "palestin", "palestinienne": "palestin", "palestine": "palestin",
    "china": "chine", "chinese": "chine", "chinois": "chine", "chinoise": "chine", "beijing": "pekin",
    "american": "etats", "americain": "etats", "americaine": "etats", "states": "etats", "unis": "etats",
    "germany": "allemagne", "german": "allemagne", "allemand": "allemagne", "allemande": "allemagne",
    "britain": "royaume", "british": "royaume", "britannique": "royaume", "kingdom": "royaume",
    "french": "france", "francais": "france", "francaise": "france",
    "spain": "espagne", "spanish": "espagne", "espagnol": "espagne", "espagnole": "espagne",
    "italy": "italie", "italian": "italie", "italien": "italie", "italienne": "italie",
    "japan": "japon", "japanese": "japon", "japonais": "japon", "japonaise": "japon",
    "india": "inde", "indian": "inde", "indien": "inde", "indienne": "inde",
    "iranian": "iran", "iranien": "iran", "iranienne": "iran",
    "syria": "syrie", "syrian": "syrie", "syrien": "syrie", "syrienne": "syrie",
    "lebanon": "liban", "lebanese": "liban", "libanais": "liban", "libanaise": "liban",
    "turkey": "turquie", "turkish": "turquie", "turc": "turquie", "turque": "turquie", "turkiye": "turquie",
    "venezuelan": "venezuela", "venezuelien": "venezuela", "venezuelienne": "venezuela",
    "mexico": "mexique", "mexican": "mexique", "mexicain": "mexique", "brazil": "bresil", "brazilian": "bresil",
    "korea": "coree", "korean": "coree", "coreen": "coree", "europe": "europe", "european": "europe", "europeen": "europe", "europeenne": "europe",
    "election": "election", "elections": "election", "presidential": "presiden", "president": "presiden", "presidente": "presiden",
    "presidentielle": "presiden", "minister": "ministre", "ministers": "ministre", "government": "gouvernem",
    "ceasefire": "cessez", "strike": "frappe", "strikes": "frappe", "airstrike": "frappe", "attack": "attaque",
    "attacks": "attaque", "killed": "morts", "dead": "morts", "deaths": "morts", "mort": "morts", "tues": "morts",
    "earthquake": "seisme", "nuclear": "nucleaire", "protest": "manifest", "protests": "manifest", "protesters": "manifest",
    "manifestation": "manifest", "manifestations": "manifest", "manifestants": "manifest", "summit": "sommet",
    "talks": "negociation", "negotiations": "negociation", "negociations": "negociation", "tariffs": "tarif",
    "tariff": "tarif", "droits": "droits", "court": "tribunal", "trial": "proces", "explosion": "explosion",
    "hostages": "otages", "otage": "otages", "drones": "drone", "missiles": "missile", "ambassador": "ambassad",
    "ambassadeur": "ambassad", "ambassade": "ambassad", "embassy": "ambassad", "pope": "pape", "storm": "tempete",
    "flood": "inondation", "floods": "inondation", "inondations": "inondation", "wildfire": "incendie", "fire": "incendie",
}
