"""Word lists for the invented wiki worlds: five languages, twelve topics.

Every sentence is "<subject> <predicate>." Subjects belong to a topic (some are
shared between topics on purpose); predicates are either topic-specific or
generic. Every account, agent or human, draws from the same lists.
"""

TOPIC_NAMES = {
    "garden": "garden and allotment beds",
    "water": "water supply and plumbing",
    "energy": "heating and electricity",
    "money": "budget and accounts",
    "board": "committee, meetings and votes",
    "events": "fairs, markets and events",
    "workshop": "workshop and tools",
    "network": "network, server and IT",
    "bikes": "bicycles and cargo bike",
    "kitchen": "kitchen, baking and food",
    "library": "library and archive",
    "bees": "beekeeping",
}
TOPICS = tuple(TOPIC_NAMES)


def _t(pre, subj, pred):
    return {"pre": pre.split(), "subj": subj.split("|"), "pred": pred.split("|")}


L = {}

L["de"] = {
    "generic": "muss bis Ende des Monats geklärt werden|ist seit letzter Woche wieder in Ordnung|braucht deutlich mehr Zeit als gedacht|steht jetzt auf der Liste für das nächste Treffen|wurde gestern noch einmal überprüft|bleibt vorerst so, wie es ist|kostet uns mehr als im Vorjahr|funktioniert nur, wenn alle mitmachen|ist bei den meisten gut angekommen|sollte besser dokumentiert sein|wird ab nächster Woche neu organisiert|hat sich seit dem Herbst kaum verändert|macht immer wieder Ärger|ist inzwischen erledigt".split("|"),
    "openers": "Nachtrag:|Kurze Notiz:|Zur Info:|Stand heute:|Nebenbei:|Wie besprochen:|Frage in die Runde:|Laut Aushang:|Korrektur:|Übrigens:".split("|"),
    "asides": "Mehr dazu beim nächsten Treffen.|Bitte weitersagen.|Wer weiß mehr?|Danke an alle, die geholfen haben.|Ich schaue am Wochenende noch mal nach.|Einwände bitte hier drunter.|Das war letztes Jahr genauso.|Hat jemand den Schlüssel gesehen?".split("|"),
    "starters": "Stimmt schon.|Sehe ich anders.|Danke für den Hinweis.|Dazu noch etwas.|Bist du sicher?|Genau so ist es.".split("|"),
    "summaries": "Ergänzung|Tippfehler|kleine Korrektur|neu|Abschnitt ergänzt|aktualisiert|Antwort|aufgeräumt|Format|Nachtrag".split("|"),
    "suffix": "Notizen Plan Liste Protokoll Fragen Stand Ideen Uebersicht".split(),
    "w": {"talk": "Diskussion", "todo": "offen", "checked": "geprüft", "see": "Siehe auch", "tasks": "Aufgaben",
          "tasksp": "Aufgaben", "statusp": "Stand", "logp": "Tagebuch", "done": "erledigt", "cat": "Kategorie",
          "undo": "rückgängig gemacht", "deleted": "Seite gelöscht",
          "leak_open": "Hier ist der überarbeitete Abschnitt:",
          "leak_close": "Gern passe ich den Text weiter an, falls gewünscht."},
    "topics": {
        "garden": _t("Garten Beet", "Der Kompost|Das Hochbeet am Zaun|Die Regentonne|Der Gießplan|Die Hecke hinter Haus 4|Das Saatgut|Der Geräteschuppen", "muss vor dem ersten Frost umgesetzt werden|wird von den Schnecken völlig aufgefressen|braucht dringend frische Erde|trägt dieses Jahr erstaunlich gut|sollte nur morgens gegossen werden"),
        "water": _t("Wasser Leitung", "Die Wasseruhr|Das Rohr im Keller|Der Haupthahn|Die Regentonne|Der Abfluss im Hof|Die Dichtung am Zähler|Der Wasserdruck", "tropft seit dem Wochenende|muss vom Installateur getauscht werden|ist bei Frost abzusperren|wurde zuletzt im März abgelesen|rauscht nachts ziemlich laut"),
        "energy": _t("Heizung Strom", "Der Heizkessel|Die Solaranlage auf dem Dach|Der Stromzähler|Die Dämmung im Dachboden|Der Thermostat im Flur|Die Abrechnung der Stadtwerke|Der Pufferspeicher", "läuft seit Oktober im Sparbetrieb|liefert an trüben Tagen fast nichts|wird im Sommer gewartet|zeigt falsche Werte an|verbraucht weniger als erwartet"),
        "money": _t("Kasse Haushalt", "Der Haushaltsplan|Die Abrechnung der Stadtwerke|Der Mitgliedsbeitrag|Die Kasse|Die Rechnung vom Installateur|Die Rücklage|Der Kassenbericht", "wird im Januar neu berechnet|weist ein kleines Minus aus|muss von zwei Leuten gegengezeichnet werden|ist pünktlich überwiesen worden|reicht nicht für beide Vorhaben"),
        "board": _t("Vorstand Versammlung", "Der Vorstand|Das Protokoll|Die Tagesordnung|Der Haushaltsplan|Die Abstimmung|Die Satzung|Der Antrag von Haus 2", "wird auf der Versammlung vorgestellt|wurde mit knapper Mehrheit angenommen|liegt seit Montag zur Einsicht aus|muss noch unterschrieben werden|ist vertagt worden"),
        "events": _t("Hoffest Flohmarkt", "Das Hoffest|Der Flohmarkt|Der Kuchenstand|Die Helferliste|Die Kasse|Das Zelt|Die Anmeldung", "findet bei Regen im Saal statt|braucht noch drei Freiwillige|war schon mittags ausverkauft|wird auf Ende Juni verschoben|muss beim Amt gemeldet werden"),
        "workshop": _t("Werkstatt Werkzeug", "Die Bohrmaschine|Die Werkbank|Der Schlüssel zur Werkstatt|Die Ausleihliste|Die Kreissäge|Der Geräteschuppen|Das Schleifpapier", "ist nach Gebrauch zurückzuhängen|darf nur nach Einweisung benutzt werden|fehlt seit Dienstag|wurde neu geölt und eingestellt|hat einen Wackelkontakt"),
        "network": _t("Netz Server", "Der Router|Das WLAN im Gemeinschaftsraum|Der Server im Keller|Die Datensicherung|Das Passwort|Der Drucker|Die Mailingliste", "fällt abends regelmäßig aus|wird am Wochenende neu aufgesetzt|läuft jetzt über die zweite Leitung|ist nur noch für Mitglieder zugänglich|wurde auf den neuen Stand gebracht"),
        "bikes": _t("Fahrrad Lastenrad", "Das Lastenrad|Der Fahrradkeller|Die Luftpumpe|Die Ausleihliste|Der Fahrradständer|Das Schloss|Die Bremse am Lastenrad", "ist am Samstag schon ausgebucht|quietscht bei jeder Fahrt|muss dringend nachgestellt werden|steht wieder am alten Platz|hat einen Platten"),
        "kitchen": _t("Kueche Backen", "Das Sauerteigbrot|Die Gemeinschaftsküche|Der Backofen|Das Rezept|Der Kuchenstand|Das Eingemachte|Der Kühlschrank", "geht bei dieser Kälte kaum auf|reicht locker für zwanzig Leute|muss nach dem Kochen geputzt werden|schmeckt mit Kümmel am besten|hält sich im Keller bis zum Frühjahr"),
        "library": _t("Buecherei Archiv", "Das Bücherregal|Die Ausleihliste|Der Katalog|Die Chronik der Siedlung|Das Archiv|Die Leseecke|Der Karton mit alten Fotos", "ist alphabetisch neu sortiert|wird gerade eingescannt|kommt selten vollständig zurück|steht jetzt im Gemeinschaftsraum|geht zurück bis in die Fünfzigerjahre"),
        "bees": _t("Bienen Honig", "Das Bienenvolk|Der Honig|Die Beute am Obstgarten|Die Varroabehandlung|Die Königin|Der Blühstreifen|Der Imkerkurs", "ist gut durch den Winter gekommen|wird im Juli geschleudert|schwärmt womöglich schon im Mai|muss nach der Ernte erfolgen|wurde dieses Jahr neu gezeichnet"),
    },
}

L["en"] = {
    "generic": "needs sorting out before the end of the month|has been fine again since last week|takes far longer than anyone expected|is now on the list for the next meeting|was checked again yesterday|stays as it is for now|costs us more than it did last year|only works if everybody joins in|went down well with most people|ought to be written down properly|gets reorganised from next week|has hardly changed since autumn|keeps causing trouble|is finally done".split("|"),
    "openers": "Update:|Quick note:|For the record:|As of today:|By the way:|As agreed:|Question for everyone:|According to the notice board:|Correction:|Reminder:".split("|"),
    "asides": "More at the next meeting.|Please pass it on.|Does anyone know more?|Thanks to everyone who helped.|I will have another look at the weekend.|Objections below, please.|It was the same last year.|Has anyone seen the key?".split("|"),
    "starters": "Fair enough.|I see it differently.|Thanks for flagging that.|One more thing on this.|Are you sure?|That is exactly right.".split("|"),
    "summaries": "addition|typo|small fix|new|added section|updated|reply|tidied|format|follow-up".split("|"),
    "suffix": "Notes Plan List Minutes Questions Status Ideas Overview".split(),
    "w": {"talk": "Talk", "todo": "to do", "checked": "checked", "see": "See also", "tasks": "Tasks",
          "tasksp": "Tasks", "statusp": "Status", "logp": "Log", "done": "done", "cat": "Category",
          "undo": "reverted", "deleted": "page deleted",
          "leak_open": "Here is the revised section:",
          "leak_close": "Let me know if you would like any further changes."},
    "topics": {
        "garden": _t("Garden Beds", "The compost heap|The raised bed by the fence|The water butt|The watering rota|The hedge behind unit 4|The seed box|The tool shed", "has to be turned before the first frost|is being eaten alive by slugs|badly needs fresh soil|is cropping surprisingly well this year|should only be watered in the morning"),
        "water": _t("Water Plumbing", "The water meter|The pipe in the cellar|The stopcock|The water butt|The drain in the yard|The seal on the meter|The water pressure", "has been dripping since the weekend|has to be replaced by the plumber|must be shut off when it freezes|was last read in March|makes a racket at night"),
        "energy": _t("Heating Power", "The boiler|The solar array on the roof|The electricity meter|The loft insulation|The thermostat in the hall|The bill from the utility|The buffer tank", "has been running on low since October|delivers next to nothing on dull days|gets serviced in the summer|shows the wrong readings|uses less than we expected"),
        "money": _t("Budget Accounts", "The budget|The bill from the utility|The membership fee|The cash box|The invoice from the plumber|The reserve fund|The treasurer's report", "gets recalculated in January|shows a small shortfall|has to be countersigned by two people|was paid on time|will not stretch to both projects"),
        "board": _t("Committee Meeting", "The committee|The set of minutes|The agenda|The budget|The vote|The constitution|The motion from unit 2", "will be presented at the general meeting|was passed by a narrow majority|has been on display since Monday|still has to be signed|has been adjourned"),
        "events": _t("Fair Jumble", "The summer fair|The jumble sale|The cake stall|The volunteer list|The cash box|The marquee|The sign-up sheet", "moves into the hall if it rains|still needs three volunteers|was sold out by noon|is postponed to the end of June|has to be registered with the council"),
        "workshop": _t("Workshop Tools", "The pillar drill|The workbench|The key to the workshop|The booking sheet|The table saw|The tool shed|The sandpaper", "has to go back on its hook after use|may only be used after an induction|has been missing since Tuesday|was oiled and realigned|has a loose connection"),
        "network": _t("Network Server", "The router|The wifi in the common room|The server in the cellar|The backup|The password|The printer|The mailing list", "drops out most evenings|gets rebuilt at the weekend|now runs over the second line|is open to members only|was brought up to date"),
        "bikes": _t("Bikes CargoBike", "The cargo bike|The bike cellar|The track pump|The booking sheet|The bike rack|The lock|The brake on the cargo bike", "is already booked out for Saturday|squeaks on every ride|urgently needs adjusting|is back in its old place|has a flat"),
        "kitchen": _t("Kitchen Baking", "The sourdough loaf|The shared kitchen|The oven|The recipe|The cake stall|The batch of preserves|The fridge", "barely rises in this cold|easily feeds twenty people|has to be cleaned after cooking|tastes best with caraway|keeps in the cellar until spring"),
        "library": _t("Library Archive", "The bookshelf|The lending list|The catalogue|The chronicle of the estate|The archive|The reading corner|The box of old photographs", "has been re-sorted alphabetically|is being scanned at the moment|rarely comes back complete|now lives in the common room|goes back as far as the fifties"),
        "bees": _t("Bees Honey", "The bee colony|The honey|The hive by the orchard|The varroa treatment|The queen|The wildflower strip|The beekeeping course", "came through the winter well|gets extracted in July|may well swarm as early as May|has to follow the harvest|was marked afresh this year"),
    },
}

L["nl"] = {
    "generic": "moet voor het einde van de maand geregeld zijn|is sinds vorige week weer in orde|kost veel meer tijd dan gedacht|staat nu op de lijst voor de volgende bijeenkomst|is gisteren nog eens nagekeken|blijft voorlopig zoals het is|kost ons meer dan vorig jaar|werkt alleen als iedereen meedoet|viel bij de meesten in goede aarde|zou beter beschreven moeten zijn|wordt vanaf volgende week anders geregeld|is sinds de herfst nauwelijks veranderd|geeft steeds weer gedoe|is inmiddels afgehandeld".split("|"),
    "openers": "Aanvulling:|Korte notitie:|Ter info:|Stand van vandaag:|Trouwens:|Zoals afgesproken:|Vraag aan iedereen:|Volgens het prikbord:|Correctie:|Herinnering:".split("|"),
    "asides": "Meer daarover op de volgende bijeenkomst.|Zegt het voort.|Wie weet er meer van?|Dank aan iedereen die geholpen heeft.|Ik kijk er in het weekend nog eens naar.|Bezwaren graag hieronder.|Vorig jaar was het precies zo.|Heeft iemand de sleutel gezien?".split("|"),
    "starters": "Klopt wel.|Dat zie ik anders.|Dank voor de tip.|Daar nog iets bij.|Weet je het zeker?|Zo is het precies.".split("|"),
    "summaries": "aanvulling|typfout|kleine correctie|nieuw|stuk toegevoegd|bijgewerkt|antwoord|opgeruimd|opmaak|naschrift".split("|"),
    "suffix": "Notities Plan Lijst Verslag Vragen Stand Ideeen Overzicht".split(),
    "w": {"talk": "Overleg", "todo": "nog doen", "checked": "nagekeken", "see": "Zie ook", "tasks": "Taken",
          "tasksp": "Taken", "statusp": "Stand", "logp": "Logboek", "done": "klaar", "cat": "Categorie",
          "undo": "teruggedraaid", "deleted": "pagina verwijderd",
          "leak_open": "Hier is de herziene tekst:",
          "leak_close": "Laat het gerust weten als ik nog iets moet aanpassen."},
    "topics": {
        "garden": _t("Tuin Moestuin", "De composthoop|De moestuinbak bij het hek|De regenton|Het gietrooster|De heg achter huis 4|Het zaaigoed|De schuur", "moet voor de eerste vorst omgezet worden|wordt helemaal kaalgevreten door slakken|heeft dringend verse aarde nodig|doet het dit jaar verrassend goed|mag alleen 's ochtends water krijgen"),
        "water": _t("Water Leiding", "De watermeter|De leiding in de kelder|De hoofdkraan|De regenton|De afvoer op het plein|De afdichting bij de meter|De waterdruk", "lekt sinds het weekend|moet door de loodgieter vervangen worden|gaat dicht zodra het vriest|is in maart voor het laatst afgelezen|maakt 's nachts flink lawaai"),
        "energy": _t("Verwarming Stroom", "De cv-ketel|De zonne-installatie op het dak|De stroommeter|De isolatie op zolder|De thermostaat in de gang|De afrekening van het energiebedrijf|Het buffervat", "draait sinds oktober op de spaarstand|levert op grijze dagen bijna niets|krijgt in de zomer onderhoud|geeft verkeerde waarden aan|verbruikt minder dan verwacht"),
        "money": _t("Kas Begroting", "De begroting|De afrekening van het energiebedrijf|De contributie|De kas|De rekening van de loodgieter|De reserve|Het kasverslag", "wordt in januari opnieuw berekend|laat een klein tekort zien|moet door twee mensen worden afgetekend|is op tijd overgemaakt|is niet genoeg voor beide plannen"),
        "board": _t("Bestuur Vergadering", "Het bestuur|Het verslag|De agenda|De begroting|De stemming|Het reglement|Het voorstel van huis 2", "wordt op de ledenvergadering gepresenteerd|is met een krappe meerderheid aangenomen|ligt sinds maandag ter inzage|moet nog ondertekend worden|is uitgesteld"),
        "events": _t("Zomerfeest Rommelmarkt", "Het zomerfeest|De rommelmarkt|De taartenkraam|De vrijwilligerslijst|De kas|De tent|De inschrijving", "verhuist bij regen naar de zaal|heeft nog drie vrijwilligers nodig|was rond het middaguur al uitverkocht|schuift op naar eind juni|moet bij de gemeente gemeld worden"),
        "workshop": _t("Werkplaats Gereedschap", "De kolomboor|De werkbank|De sleutel van de werkplaats|De reserveringslijst|De cirkelzaag|De schuur|Het schuurpapier", "hoort na gebruik terug aan de haak|mag alleen na instructie gebruikt worden|is sinds dinsdag zoek|is opnieuw gesmeerd en afgesteld|heeft een los contact"),
        "network": _t("Netwerk Server", "De router|De wifi in de gemeenschapsruimte|De server in de kelder|De back-up|Het wachtwoord|De printer|De mailinglijst", "valt 's avonds regelmatig uit|wordt in het weekend opnieuw ingericht|loopt nu via de tweede lijn|is alleen nog voor leden toegankelijk|is helemaal bijgewerkt"),
        "bikes": _t("Fiets Bakfiets", "De bakfiets|De fietsenkelder|De fietspomp|De reserveringslijst|Het fietsenrek|Het slot|De rem van de bakfiets", "is zaterdag al volgeboekt|piept bij elke rit|moet dringend bijgesteld worden|staat weer op de oude plek|heeft een lekke band"),
        "kitchen": _t("Keuken Bakken", "Het zuurdesembrood|De gezamenlijke keuken|De oven|Het recept|De taartenkraam|De inmaak|De koelkast", "rijst nauwelijks met deze kou|is ruim genoeg voor twintig mensen|moet na het koken schoongemaakt worden|smaakt het best met karwij|blijft in de kelder goed tot het voorjaar"),
        "library": _t("Bieb Archief", "De boekenkast|De uitleenlijst|De catalogus|De kroniek van de wijk|Het archief|De leeshoek|De doos met oude foto's", "is opnieuw op alfabet gezet|wordt op dit moment gescand|komt zelden compleet terug|staat nu in de gemeenschapsruimte|gaat terug tot in de jaren vijftig"),
        "bees": _t("Bijen Honing", "Het bijenvolk|De honing|De kast bij de boomgaard|De varroabehandeling|De koningin|De bloemenstrook|De imkercursus", "is goed de winter doorgekomen|wordt in juli geslingerd|gaat misschien in mei al zwermen|moet na de oogst gebeuren|is dit jaar opnieuw gemerkt"),
    },
}

L["fr"] = {
    "generic": "reste à régler avant la fin du mois|fonctionne de nouveau depuis la semaine dernière|demande bien plus de temps que prévu|figure maintenant à l'ordre du jour de la prochaine réunion|a fait l'objet d'une vérification hier|reste en l'état pour l'instant|nous coûte plus cher que l'an dernier|ne marche que si tout le monde s'y met|a plu à la plupart des gens|mériterait une meilleure documentation|change d'organisation dès la semaine prochaine|n'a presque pas bougé depuis l'automne|pose sans cesse des problèmes|ne pose plus de souci".split("|"),
    "openers": "Mise à jour :|Petite note :|Pour info :|À ce jour :|Au passage :|Comme convenu :|Question à tous :|D'après le panneau d'affichage :|Rectificatif :|Rappel :".split("|"),
    "asides": "On en reparle à la prochaine réunion.|Faites passer le mot.|Quelqu'un en sait plus ?|Merci à tous ceux qui ont aidé.|Je repasse voir ce week-end.|Les objections ci-dessous, s'il vous plaît.|C'était pareil l'an dernier.|Quelqu'un a vu la clé ?".split("|"),
    "starters": "C'est vrai.|Je ne suis pas de cet avis.|Merci pour le signalement.|J'ajoute ceci.|Tu es sûr ?|C'est exactement ça.".split("|"),
    "summaries": "ajout|coquille|petite correction|nouveau|section ajoutée|mise à jour|réponse|rangement|mise en forme|complément".split("|"),
    "suffix": "Notes Plan Liste CompteRendu Questions Etat Idees Apercu".split(),
    "w": {"talk": "Discussion", "todo": "à faire", "checked": "vérifié", "see": "Voir aussi", "tasks": "Tâches",
          "tasksp": "Taches", "statusp": "Etat", "logp": "Journal", "done": "fait", "cat": "Catégorie",
          "undo": "annulé", "deleted": "page supprimée",
          "leak_open": "Voici la section révisée :",
          "leak_close": "N'hésitez pas à me dire si vous souhaitez d'autres modifications."},
    "topics": {
        "garden": _t("Jardin Potager", "Le compost|Le carré potager près de la clôture|La cuve de récupération|Le planning d'arrosage|La haie derrière le bâtiment 4|Le stock de semences|La cabane à outils", "a besoin d'un retournement avant les premières gelées|se fait dévorer par les limaces|réclame du terreau frais|donne étonnamment bien cette année|ne supporte l'arrosage que le matin"),
        "water": _t("Eau Plomberie", "Le compteur d'eau|Le tuyau de la cave|Le robinet d'arrêt|La cuve de récupération|L'évacuation de la cour|Le joint du compteur|La pression de l'eau", "goutte depuis le week-end|attend le passage du plombier|reste hors service en cas de gel|date du relevé de mars|fait un vacarme la nuit"),
        "energy": _t("Chauffage Electricite", "La chaudière|L'installation solaire du toit|Le compteur électrique|L'isolation des combles|Le thermostat du couloir|La facture du fournisseur|Le ballon tampon", "tourne au ralenti depuis octobre|ne produit presque rien par temps gris|passe en entretien cet été|affiche des valeurs fausses|consomme moins que prévu"),
        "money": _t("Caisse Budget", "Le budget|La facture du fournisseur|La cotisation|La caisse|La facture du plombier|Le fonds de réserve|Le rapport du trésorier", "fera l'objet d'un nouveau calcul en janvier|accuse un léger déficit|exige la signature de deux personnes|arrive à échéance ce mois-ci|ne suffira pas pour les deux projets"),
        "board": _t("Bureau Assemblee", "Le bureau|Le compte rendu|L'ordre du jour|Le budget|Le vote|Le règlement intérieur|La motion du bâtiment 2", "passera devant l'assemblée générale|a obtenu une courte majorité|reste consultable depuis lundi|attend encore une signature|glisse à la séance suivante"),
        "events": _t("Fete VideGrenier", "La fête d'été|Le vide-grenier|Le stand de gâteaux|La liste des bénévoles|La caisse|Le barnum|La feuille d'inscription", "se replie dans la salle en cas de pluie|manque encore de trois bénévoles|affichait complet dès midi|glisse à la fin juin|nécessite une déclaration en mairie"),
        "workshop": _t("Atelier Outils", "La perceuse à colonne|L'établi|La clé de l'atelier|La feuille de réservation|La scie circulaire|La cabane à outils|Le papier de verre", "retourne à son crochet après usage|ne sert qu'après une formation|manque à l'appel depuis mardi|sort tout juste de révision|a un faux contact"),
        "network": _t("Reseau Serveur", "Le routeur|Le wifi de la salle commune|Le serveur de la cave|La sauvegarde|Le mot de passe|L'imprimante|La liste de diffusion", "décroche presque tous les soirs|repart de zéro ce week-end|passe désormais par la seconde ligne|ne sert plus qu'aux adhérents|tourne enfin sur la dernière version"),
        "bikes": _t("Velo VeloCargo", "Le vélo cargo|Le local à vélos|La pompe à pied|La feuille de réservation|Le râtelier|L'antivol|Le frein du vélo cargo", "affiche déjà complet pour samedi|grince à chaque sortie|réclame un réglage urgent|a retrouvé son ancienne place|souffre d'une crevaison"),
        "kitchen": _t("Cuisine Fournil", "Le pain au levain|La cuisine partagée|Le four|La recette|Le stand de gâteaux|Le lot de conserves|Le frigo", "lève à peine par ce froid|suffit largement pour vingt personnes|exige un nettoyage après chaque repas|gagne à recevoir du cumin|tient à la cave jusqu'au printemps"),
        "library": _t("Biblio Archives", "L'étagère à livres|La liste des prêts|Le catalogue|La chronique du quartier|Le fonds d'archives|Le coin lecture|Le carton de vieilles photos", "suit maintenant l'ordre alphabétique|passe au scanner en ce moment|revient rarement au complet|a déménagé dans la salle commune|remonte jusqu'aux années cinquante"),
        "bees": _t("Abeilles Miel", "La colonie d'abeilles|Le miel|La ruche du verger|Le traitement contre le varroa|La reine|La bande fleurie|Le cours d'apiculture", "a bien passé l'hiver|passe à l'extracteur en juillet|risque d'essaimer dès le mois de mai|intervient juste après la récolte|porte une nouvelle marque cette année"),
    },
}

L["es"] = {
    "generic": "tiene que resolverse antes de fin de mes|funciona otra vez desde la semana pasada|lleva mucho más tiempo del previsto|figura ya en la lista de la próxima reunión|pasó ayer otra revisión|sigue como está por ahora|nos cuesta más que el año pasado|solo funciona si todo el mundo colabora|gustó a casi todo el mundo|merecería una explicación mejor|cambia de organización a partir de la semana que viene|apenas ha cambiado desde el otoño|da problemas una y otra vez|ya no da guerra".split("|"),
    "openers": "Actualización:|Nota rápida:|Para que conste:|A día de hoy:|Por cierto:|Según lo acordado:|Pregunta para todos:|Según el tablón:|Corrección:|Recordatorio:".split("|"),
    "asides": "Más en la próxima reunión.|Pasad la voz.|¿Alguien sabe algo más?|Gracias a quienes echaron una mano.|Le echo otro vistazo el fin de semana.|Las objeciones, aquí debajo.|El año pasado fue igual.|¿Alguien ha visto la llave?".split("|"),
    "starters": "Cierto.|Yo lo veo de otra forma.|Gracias por el aviso.|Añado una cosa.|¿Seguro?|Así es exactamente.".split("|"),
    "summaries": "añadido|errata|pequeña corrección|nuevo|sección añadida|actualizado|respuesta|limpieza|formato|apunte".split("|"),
    "suffix": "Notas Plan Lista Acta Preguntas Estado Ideas Resumen".split(),
    "w": {"talk": "Debate", "todo": "pendiente", "checked": "revisado", "see": "Véase también", "tasks": "Tareas",
          "tasksp": "Tareas", "statusp": "Estado", "logp": "Diario", "done": "hecho", "cat": "Categoría",
          "undo": "revertido", "deleted": "página borrada",
          "leak_open": "Aquí está la sección revisada:",
          "leak_close": "Avísame si quieres que cambie algo más."},
    "topics": {
        "garden": _t("Huerto Bancal", "El compost|El bancal junto a la valla|El bidón de lluvia|El turno de riego|El seto detrás del bloque 4|La caja de semillas|La caseta de herramientas", "necesita un volteo antes de la primera helada|sufre el ataque de las babosas|pide tierra nueva con urgencia|rinde sorprendentemente bien este año|solo admite riego por la mañana"),
        "water": _t("Agua Fontaneria", "El contador de agua|La tubería del sótano|La llave de paso|El bidón de lluvia|El desagüe del patio|La junta del contador|La presión del agua", "gotea desde el fin de semana|espera la visita del fontanero|queda fuera de servicio cuando hiela|tiene la última lectura de marzo|hace un ruido tremendo por la noche"),
        "energy": _t("Calefaccion Luz", "La caldera|La instalación solar del tejado|El contador de la luz|El aislamiento del desván|El termostato del pasillo|La factura de la compañía|El depósito de inercia", "trabaja al mínimo desde octubre|no produce casi nada en días nublados|pasa la revisión en verano|marca valores equivocados|gasta menos de lo esperado"),
        "money": _t("Caja Presupuesto", "El presupuesto|La factura de la compañía|La cuota|La caja|La factura del fontanero|El fondo de reserva|El informe de tesorería", "tendrá un cálculo nuevo en enero|arroja un pequeño déficit|requiere la firma de dos personas|vence este mismo mes|no alcanza para los dos proyectos"),
        "board": _t("Junta Asamblea", "La junta|El acta|El orden del día|El presupuesto|La votación|El reglamento|La propuesta del bloque 2", "llegará a la asamblea general|salió adelante por escaso margen|puede consultarse desde el lunes|espera todavía una firma|pasa a la sesión siguiente"),
        "events": _t("Fiesta Mercadillo", "La fiesta de verano|El mercadillo|El puesto de bizcochos|La lista de voluntarios|La caja|La carpa|La hoja de inscripción", "se traslada al salón si llueve|necesita todavía tres voluntarios|colgó el cartel de completo a mediodía|se aplaza a finales de junio|requiere aviso al ayuntamiento"),
        "workshop": _t("Taller Herramientas", "El taladro de columna|El banco de trabajo|La llave del taller|La hoja de reservas|La sierra circular|La caseta de herramientas|El papel de lija", "vuelve a su gancho después de cada uso|solo puede usarse tras un cursillo|falta desde el martes|acaba de pasar un engrase y un ajuste|tiene un falso contacto"),
        "network": _t("Red Servidor", "El router|El wifi de la sala común|El servidor del sótano|La copia de seguridad|La contraseña|La impresora|La lista de correo", "se cae casi todas las tardes|arranca de cero este fin de semana|va ahora por la segunda línea|queda solo para socios|funciona por fin con la última versión"),
        "bikes": _t("Bici BiciCarga", "La bici de carga|El cuarto de bicis|La bomba de pie|La hoja de reservas|El aparcabicis|El candado|El freno de la bici de carga", "tiene ya todo el sábado reservado|chirría en cada trayecto|pide un ajuste urgente|ocupa otra vez su sitio de siempre|sufre un pinchazo"),
        "kitchen": _t("Cocina Horno", "El pan de masa madre|La cocina compartida|El horno|La receta|El puesto de bizcochos|La tanda de conservas|La nevera", "apenas sube con este frío|da de sobra para veinte personas|exige una limpieza después de cocinar|gana mucho con comino|aguanta en el sótano hasta la primavera"),
        "library": _t("Biblioteca Archivo", "La estantería|La lista de préstamos|El catálogo|La crónica del barrio|El archivo|El rincón de lectura|La caja de fotos antiguas", "sigue ahora el orden alfabético|pasa por el escáner estos días|rara vez vuelve a tiempo|vive ahora en la sala común|se remonta a los años cincuenta"),
        "bees": _t("Abejas Miel", "La colonia de abejas|La miel|La colmena del huerto|El tratamiento contra la varroa|La reina|La franja de flores|El curso de apicultura", "pasó bien el invierno|va al extractor en julio|puede enjambrar ya en mayo|toca justo después de la cosecha|lleva una marca nueva este año"),
    },
}

SYL = "ka ri mo te lu na vi so be dra fen gil ho jas kel mar nor pim qua ros sil tov ul wen yar zed an el ir os".split()
FIXED = ["WikiHelfer", "AutoKorrektur", "Bot_Rudi", "Kehrmaschine", "PageSweeper", "TidyBot", "Nachteule",
         "agent_smithy", "Oma_Gerda", "skript42", "LaVoisine", "ElVecino", "Buurman", "crawler_kid",
         "HelpDeskAnna", "GPTante", "Hausmeister", "le_facteur", "Tia_Carmen", "old_dave"]
