"""Contenu de l'édition « Signal Lent » — dossier du projet modem_G3."""
import json, sys
from ed_lib import *  # noqa: F401,F403
from ed_lib import story, STATE

CR = json.loads((PHOTOS / "credits.json").read_text(encoding="utf-8"))
for k, v in CR.items():
    who = (v.get("creator") or "auteur non renseigné").upper()
    STATE["photo_credits"][k] = f"PHOTO · {who[:34]} · {v['license'].upper()}"

TXT_W = W - M_IN - M_OUT


def opener(**kw):
    set_accent(kw["accent"])
    full(Opener(**kw))


# ════════════════════════════════════════════════════════════════════
def front():
    story.append(NextPageTemplate("full"))
    story.append(Cover())
    story.append(NextPageTemplate("content"))
    STATE["acc"] = ACCENTS["terre"]
    story.append(PageBreak())
    # mode d'emploi
    story.append(Paragraph("AVANT DE COMMENCER", st("kicker")))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Comment lire<br/>ce livre", st("h1")))
    story.append(Rule(42 * mm, 2, acc(), 3)); story.append(Spacer(1, 8))
    lead("Ce dossier raconte un logiciel : celui qui fait passer un fichier d'un ordinateur à un autre "
         "à travers l'air d'une pièce, sans câble réseau, sans Wi-Fi, avec un haut-parleur et un micro. "
         "Il se feuillette autant qu'il se lit. Quatre sortes de pages s'y succèdent.")
    rows = [
        ("01", "Les ouvertures", "Une photographie pleine page, un titre et trois lignes. Elles annoncent un "
         "chapitre ou un fichier par une image qui n'en parle pas directement : un cheval pour émettre, une "
         "chouette pour écouter, un pigeon pour revenir. On respire avant d'étudier."),
        ("02", "Les planches d'étude", "Le cœur du livre : explications, tableaux, figures calculées avec le "
         "vrai code du projet, et extraits de code copiés automatiquement depuis les fichiers, numéros de "
         "ligne compris."),
        ("03", "Les monuments", "Un seul nombre, immense, sur une page entière : 0x29B1, 568, 3,33 ms, "
         "300. Ce sont les chiffres à connaître par cœur avant l'oral."),
        ("04", "Les spécimens", "Au début de chaque fichier, une fiche signalétique : taille, rôle, "
         "dépendances, commande. La carte d'identité du code avant sa dissection."),
    ]
    data = [[Paragraph(f'<font name="Shoulders" size="30" color="{hexacc()}">{n}</font>', st("cell")),
             Paragraph(f'<font name="Work-B" size="10.5">{t}</font><br/>{d}', st("note"))] for n, t, d in rows]
    t = Table(data, colWidths=[22 * mm, TXT_W - 22 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.35, HAIR),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 9),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 10)]))
    story.append(t)
    story.append(Spacer(1, 14))
    quote("Ce qui circule sans être vu mérite d'être regardé.", "Signal Lent — philosophie de cette édition")
    P("Les couleurs servent de repères : <b>terre</b> pour le module 1 (les données), <b>forêt</b> pour le "
      "module 2 (le son), <b>ocre</b> pour le module 3 (le canal et la fiabilité). Toutes les mesures citées "
      "ont été obtenues le 1er décembre 2026 en exécutant le code du dossier modem_G3.", "small")
    # sommaire
    story.append(PageBreak())
    story.append(Paragraph("TABLE DES MATIÈRES", st("kicker"))); story.append(Spacer(1, 4))
    story.append(Paragraph("Sommaire", st("h1"))); story.append(Rule(42 * mm, 2, acc(), 3)); story.append(Spacer(1, 10))
    entries = [("01", "Entendre l'invisible", "Le projet en bref", "ch1"),
               ("02", "La Carte", "Tous les fichiers, toutes les dépendances", "ch2"),
               ("03", "Architecture", "Couches, contrats, ordres de bits", "ch3"),
               ("04", "Préparer les données", "Module 1 : source.py, crc.py, trame.py, mesures.py", "ch4"),
               ("05", "Le Son", "Module 2 : modem_fsk.py, emettre.py, recevoir.py, teb.py", "ch5"),
               ("06", "Le Canal", "Module 3 : canal.py, arq.py", "ch6"),
               ("07", "L'Écho", "Les essais réels, par l'air et par câble", "ch7"),
               ("08", "La Forge", "L'outil mace_windu", "ch8"),
               ("09", "Au bord", "Limites connues et pistes", "ch9"),
               ("10", "Commandes", "Le guide de terrain", "ch10"),
               ("11", "La Voix", "Préparer l'oral", "ch11"),
               ("12", "Lexique", "Glossaire et crédits", "ch12")]
    data = []
    for n, t, d, k in entries:
        pg = STATE["pages"].get(k, "")
        data.append([Paragraph(f'<font name="Shoulders" size="22" color="{hexacc()}">{n}</font>', st("cell")),
                     Paragraph(f'<font name="DMSerif" size="17">{t}</font><br/><font name="Work" size="8.2" color="#6E6B63">{d}</font>', st("cell")),
                     Paragraph(f'<para alignment="right"><font name="Mono" size="9">{pg:>3}</font></para>' if pg else "", st("cell"))])
    t = Table(data, colWidths=[20 * mm, TXT_W - 36 * mm, 16 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LINEBELOW", (0, 0), (-1, -1), 0.35, HAIR),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 5.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6.5)]))
    story.append(t)


# ════════════════════════════════════════════════════════════════════
def ch1():
    opener(photo="ch1", kicker="Chapitre 01 — Le projet", title="Entendre", font="Italiana", size=96,
           title2="l'invisible", font2="Pinyon", size2=78, accent="terre",
           subtitle="Un fichier, deux ordinateurs, et rien entre eux que de l'air.",
           desc="Le haut-parleur joue les octets, le micro les écoute. À l'arrivée, le fichier doit être "
                "identique bit pour bit, et l'empreinte SHA-256 le prouve.",
           spec="QUATRE SÉANCES · TROIS MODULES · UN SEUL CANAL : LA CARTE SON",
           runhead="Le projet", toc=(0, "01 — Entendre l'invisible", "ch1"))
    chapter_head(1, "Le projet en bref",
                 "Transmettre un fichier d'un PC à un autre sans aucun réseau, avec la seule carte son. "
                 "Il faut résoudre, dans l'ordre, les problèmes d'une vraie liaison : réduire, découper et "
                 "protéger, transformer en son, retrouver les bits, puis fiabiliser. Chaque séance ajoute "
                 "une couche sans réécrire la précédente.")
    H2("1.1", "Quatre séances, trois modules")
    table([["Séance", "Module", "Contenu", "Fichiers"],
           ["1", "Module 1", "Codage source, trames, CRC. Boucle locale, sans son.", "source.py · crc.py · trame.py · mesures.py"],
           ["2", "Module 2", "Modulation FSK, transmission par le son, Bell 103, TEB.", "modem_fsk.py · emettre.py · recevoir.py · bruiter.py · teb.py · spectre.py"],
           ["3", "Module 3", "Mesure du canal, fiabilisation ARQ, échange entre groupes.", "canal.py · arq.py"],
           ["4", "—", "Exposé, démonstration avec un fichier mystère, questions individuelles.", "tout le dossier"]],
          [14, 20, 64, 64])
    H2("1.2", "La carte d'identité du groupe G3")
    P("Tous les groupes émettent dans la même salle : chacun reçoit sa propre paire de fréquences. "
      "C'est du <b>multiplexage fréquentiel (FDMA)</b>. Le champ adresse des trames permet en plus "
      "d'ignorer les trames d'un autre groupe.")
    table([["Paramètre", "Valeur", "Dans le code"],
           ["Adresse du groupe", "0x13", "trame.ADRESSE"],
           ["Bit « 0 » (f0)", "2 900 Hz par l'air · 1 070 Hz en Bell 103", "modem_fsk.AIR_G3 / BELL103"],
           ["Bit « 1 » (f1)", "3 100 Hz par l'air · 1 270 Hz en Bell 103", "modem_fsk.AIR_G3 / BELL103"],
           ["Données par trame (N)", "64 octets", "trame.N"],
           ["Rapidité (R)", "300 bauds = 300 bit/s", "modem_fsk.R"],
           ["Échantillonnage (fe)", "48 000 Hz, soit 160 échantillons par bit", "modem_fsk.FE · SPB"],
           ["Trame pleine", "64 + 7 = 71 octets = 568 bits avant stuffing", "construire_trame"]],
          [42, 70, 50], code_cols=(2,))
    note("Règles du jeu", "Interdit dans le code : toute bibliothèque de modem toute faite (amodem, ggwave, "
         "pyaudible…) et l'appel à minimodem depuis le programme — sanction : zéro à la partie concernée. "
         "Le CRC, le bit stuffing, la modulation et la démodulation sont donc écrits à la main. L'IA est "
         "autorisée si elle est déclarée (annexe D), et chaque ligne doit pouvoir être expliquée à l'oral.")
    H2("1.3", "Les sept jalons")
    P("L'enseignant valide le projet par étapes. Chaque jalon est noté A (réussi et bien expliqué), B (réussi, "
      "explication partielle) ou C (non réussi ou non expliqué) : l'explication pèse autant que le résultat.")
    table([["Jalon", "Ce qu'il faut démontrer", "Où dans ce livre", "État au 01/12"],
           ["J1", "CRC(« 123456789 ») = 0x29B1, et l'expliquer", "crc.py, ch. 04", "obtenu"],
           ["J2", "Boucle locale sur un fichier imposé, SHA-256 identiques", "trame.py, ch. 04", "obtenu"],
           ["J3", "Spectre FSK conforme, bande occupée", "modem_fsk.py, ch. 05", "obtenu"],
           ["J4", "Compatibilité Bell 103 (référence et minimodem)", "ch. 05 et 07", "à tester"],
           ["J5", "Message transmis par l'air", "ch. 07", "à courte distance"],
           ["J6", "Retransmission ARQ provoquée", "arq.py, ch. 06", "en simulation"],
           ["J7", "Transfert entre groupes, SHA-256", "ch. 06 et 07", "à tester"]], [14, 74, 40, 34])
    full(Monument("300", "BIT/S", "Rapidité de modulation · Bell 103",
                  "Trois cents bits par seconde : la vitesse d'une conversation de machines du siècle dernier, "
                  "assez lente pour traverser une pièce.",
                  [("Durée d'un bit", "1 / 300 s = 3,33 ms"), ("Échantillons", "48 000 / 300 = 160 par bit"),
                   ("Un octet en 8N1", "10 bits = 33 ms"), ("texte.txt, 410 o", "environ 14 s de son")], "terre"))


# ════════════════════════════════════════════════════════════════════
def ch2():
    opener(photo="ch2", kicker="Chapitre 02 — La carte", title="La Carte", font="Fraktur", size=150,
           accent="terre", scrim=True,
           subtitle="Avant d'explorer une ville, on déplie son plan.",
           desc="Treize fichiers Python, six dossiers, cinq bibliothèques. Ce chapitre montre tout, d'un "
                "seul regard, puis fonction par fonction.",
           spec="13 FICHIERS .PY · 6 DOSSIERS · 3 PARCOURS · 1 RÈGLE : LES DÉPENDANCES DESCENDENT",
           runhead="La carte", toc=(0, "02 — La Carte", "ch2"))
    chapter_head(2, "La carte du projet",
                 "La référence du livre : tous les fichiers et dossiers de modem_G3, ce que fait chacun, qui "
                 "utilise qui, et quelles données sont produites.")
    H2("2.1", "Lire la carte")
    bullets(["<b>Trois zones colorées, trois modules</b> : terre pour préparer les données, forêt pour le son, "
             "ocre pour le canal et la fiabilité.",
             f"<b>Une flèche va du fichier qui utilise vers le fichier utilisé</b> (un import Python). "
             f"Exemple : {C('trame.py → crc.py')}, car trame.py appelle {C('crc16()')} pour protéger chaque trame.",
             f"<b>Deux cœurs</b> : {C('trame.py')} pour tout le numérique, {C('modem_fsk.py')} pour tout le "
             "traitement du signal. Presque tout le reste les utilise.",
             "<b>En haut</b>, les bibliothèques externes ; <b>en bas</b>, les dossiers de données et l'outil mace_windu."])
    quote("Le module 3 utilise le module 2, qui utilise le module 1. Jamais l'inverse.",
          "La règle qui permet d'ajouter une séance sans casser la précédente")
    story.extend([NextPageTemplate("paysage"), PageBreak(), MapPage(), NextPageTemplate("content"), PageBreak()])
    H2("2.2", "L'arborescence")
    tree = [("crc.py", "module 1", "CRC-16/CCITT, jalon J1"), ("source.py", "module 1", "entropie, compression zlib"),
            ("trame.py", "module 1", "8N1, 8E2, stuffing, TLM-HDLC, fichier ↔ bits"),
            ("mesures.py", "module 1", "rendements et erreurs injectées"),
            ("modem_fsk.py", "module 2", "modulation et démodulation FSK"),
            ("emettre.py", "module 2", "message ou fichier → haut-parleur ou WAV"),
            ("recevoir.py", "module 2", "WAV ou micro → message"), ("bruiter.py", "module 2", "bruit à S/B choisi"),
            ("teb.py", "module 2", "taux d'erreur binaire et courbe"), ("spectre.py", "module 2", "spectre, bande occupée"),
            ("canal.py", "module 3", "bande passante, S/B, Shannon"), ("arq.py", "module 3", "transfert fiable stop-and-wait"),
            ("tests/", "données", "texte.txt 410 o · image.png 4 479 o · aleatoire.bin 4 096 o"),
            ("mesures/", "données", "WAV, spectres, teb.csv… environ 33 Mo"),
            ("recu/ · recu_arq/", "données", "fichiers reçus (boucle locale, ARQ)"),
            ("journal/", "document", "journal de laboratoire (annexe B)"),
            ("mace_windu/", "outil", "installe et diagnostique une machine"),
            ("sauvegarde_avant_correction/", "archive", "anciennes versions : preuves pour l'annexe D")]
    table([["Élément", "Nature", "Rôle"]] + [list(r) for r in tree], [55, 22, 85], code_cols=(0,))
    H2("2.3", "Chaque fichier, chaque fonction")
    blocks = [
        ("crc.py · 16 lignes", [("crc16(data)", "CRC-16/CCITT bit à bit (0x1021, init 0xFFFF). Bloc principal : vérifie 0x29B1.")]),
        ("source.py · 34 lignes", [("entropie(data)", "H = − Σ p·log2(p) sur les 256 valeurs, en bits/octet."),
                                   ("compresser(data)", "zlib niveau 9 ; (1, compressé) si plus court, sinon (0, original)."),
                                   ("decompresser(m, data)", "Décompresse seulement si m vaut 1.")]),
        ("trame.py · 199 lignes", [("octets_vers_bits · bits_vers_octets", "Octets ↔ bits, poids faible d'abord."),
                                   ("coder_8n1 · decoder_8n1", "Start 0, 8 bits, stop 1 : 10 bits par octet."),
                                   ("coder_8e2 · decoder_8e2", "+ parité paire + 2 stops : 12 bits ; le décodeur vérifie la parité."),
                                   ("bourrer · debourrer", "Bit stuffing : un 0 après cinq 1 ; retiré à la réception."),
                                   ("construire_trame", "Adresse, contrôle, longueur, données, CRC, stuffing, fanions → bits."),
                                   ("analyser_corps", "Bits entre deux fanions → (contrôle, données) ou None."),
                                   ("extraire_trames", "Trouve tous les fanions et analyse chaque morceau."),
                                   ("nom_court", "Nom de fichier ramené à 18 octets, extension conservée."),
                                   ("fichier_vers_bits", "Émetteur de la boucle locale : lit, compresse, en-tête TLM1, trames."),
                                   ("bits_vers_fichier", "Récepteur : contrôle séquence et tailles, décompresse, écrit recu/."),
                                   ("sha256", "Empreinte SHA-256 d'un fichier (jalon J2).")]),
        ("mesures.py · 39 lignes", [("script", "Rendements théoriques et mesurés ; 1 000 trames par valeur de p.")]),
        ("modem_fsk.py · 139 lignes", [("moduler(bits, f0, f1)", "Bits → signal à phase continue, porteuse 0,3 s avant, 0,1 s après."),
                                       ("energie(x, f, fe, taille)", "Énergie à f sur une fenêtre glissante d'un bit."),
                                       ("demoduler(x, fe, f0, f1)", "Porteuse, bits de start, décision, octets 8N1."),
                                       ("lire_wav · ecrire_wav", "Lecture et écriture de fichiers WAV.")]),
        ("emettre.py · 111 lignes", [("lire_arguments · valeur_option", "Ligne de commande ; messages d'erreur clairs."),
                                     ("jouer · ecrire_wav · main", "8N1, modulation, silence de 0,5 s, haut-parleur ou WAV.")]),
        ("recevoir.py · 81 lignes", [("enregistrer", "Micro → WAV dans mesures/, alerte si écrêtage."),
                                     ("main", "Démodule un WAV ou une écoute et affiche le message.")]),
        ("bruiter.py · 56 lignes", [("main", "Bruit gaussien de +6 à −12 dB, graine 42.")]),
        ("teb.py · 172 lignes", [("creer", "10 000 bits de test → .bin et .wav."),
                                 ("erreurs", "Bits faux après réalignement (difflib)."),
                                 ("mesurer · canal", "Courbe TEB(S/B), ou TEB d'un enregistrement réel.")]),
        ("spectre.py · 67 lignes", [("script", "Welch, deux pics, bande à −20 dB.")]),
        ("canal.py · 136 lignes", [("bande · sb · shannon", "Bande à −3 / −10 dB, S/B mesuré, capacité de Shannon.")]),
        ("arq.py · 357 lignes", [("trame_vers_octets · decoder_octets", "Trame → octets avec préambule 0x55 0x55, et retour."),
                                 ("CanalSon · CanalSimule", "Vraie carte son, ou simulation avec pertes et bruit."),
                                 ("envoyer_fichier · recevoir_fichier", "Le protocole stop-and-wait, des deux côtés.")]),
        ("mace_windu.py · 621 lignes", [("diagnostic", "Python, dossier, bibliothèques, code, carte son, bilan."),
                                        ("tonalite · niveau", "Réglage à deux PC : tonalité et vu-mètre.")]),
    ]
    for title, rows in blocks:
        head = Paragraph(f'<font name="Mono-B" size="8.4" color="{hexacc()}">{title}</font>', st("cell"))
        data = [[head, ""]] + [[Paragraph(escape(a), st("cellcode")), Paragraph(greek(b), st("cell"))] for a, b in rows]
        t = Table(data, colWidths=[58 * mm, TXT_W - 58 * mm])
        t.setStyle(TableStyle([("SPAN", (0, 0), (-1, 0)), ("LINEBELOW", (0, 0), (-1, 0), 0.9, acc()),
                               ("LINEBELOW", (0, 1), (-1, -1), 0.3, HAIR), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 3.8)]))
        story.append(KeepTogether([t, Spacer(1, 9)]))
    H2("2.4", "Qui appelle quoi : trois parcours")
    P("Le même code sert dans trois situations. Suivre l'ordre des appels répond à presque toutes les "
      "questions « que se passe-t-il quand… ».")
    H3("Parcours A — la boucle locale, sans son (jalon J2)")
    table([["", "Appel", "Ce qui se passe"],
           ["1", "python trame.py tests/texte.txt", "lance le bloc principal"],
           ["2", "fichier_vers_bits → source.compresser", "zlib, gardé seulement s'il réduit la taille"],
           ["3", "struct.pack('>4sBII') + nom_court", "la trame d'en-tête « TLM1 »"],
           ["4", "construire_trame → crc16, bourrer", "une trame par bloc de 64 octets"],
           ["5", "bits_vers_fichier → extraire_trames → analyser_corps", "fanions, déstuffing, CRC, adresse, longueur"],
           ["6", "decompresser puis sha256", "fichier dans recu/, empreintes : OK ou ÉCHEC"]], [8, 82, 72], code_cols=(1,))
    H3("Parcours B — un message par le son")
    table([["", "Appel", "Ce qui se passe"],
           ["1", 'emettre.py "Bonjour" g3', "le texte devient des octets UTF-8"],
           ["2", "trame.coder_8n1", "10 bits par octet"],
           ["3", "modem_fsk.moduler → sounddevice.play", "signal FSK, 0,5 s de silence autour"],
           ["4", "recevoir.py --micro 10 g3 → enregistrer", "le micro enregistre, le WAV est gardé"],
           ["5", "modem_fsk.demoduler → energie", "porteuse, starts, décision bit par bit"]], [8, 82, 72], code_cols=(1,))
    note("Attention", "Ce parcours n'utilise pas les trames TLM-HDLC : emettre.py envoie les octets du message "
         "directement en 8N1. Pas de CRC : un octet abîmé est affiché tel quel.")
    H3("Parcours C — un fichier fiable par l'ARQ")
    table([["", "Appel", "Ce qui se passe"],
           ["1", "arq.py envoyer tests/texte.txt g3", "envoyer_fichier avec un CanalSon"],
           ["2", "preparer_blocs → compresser", "en-tête TLM1 et blocs de 64 octets"],
           ["3", "trame_vers_octets → construire_trame", "trame I + préambule 0x55 0x55"],
           ["4", "CanalSon.emettre → coder_8n1 → moduler", "la trame part en 8N1 puis en FSK"],
           ["5", "CanalSon.ecouter → decoder_signal", "demoduler puis analyser_corps"],
           ["6", "recevoir_fichier", "acceptée → ACK ; CRC faux → NAK ; doublon → ACK sans réécriture"],
           ["7", "réponse lue par l'émetteur", "ACK → trame suivante ; NAK ou 3 s de silence → réémission"],
           ["8", "assembler + sha256", "fichier dans recu_arq/"]], [8, 82, 72], code_cols=(1,))


# ════════════════════════════════════════════════════════════════════
def ch3():
    opener(photo="ch3", kicker="Chapitre 03 — Architecture", title="ARCHITECTURE", font="Shoulders", size=128,
           accent="encre", pos="top",
           subtitle="Chaque étage ne connaît que celui d'en dessous.",
           desc="Une pile de couches, comme un immeuble : la source, le tramage, la liaison, la modulation, "
                "le canal. Entre deux étages, un seul contrat — une liste de 0 et de 1.",
           spec="SOURCE → TRAMAGE → LIAISON → MODULATION → CANAL → ET RETOUR",
           runhead="Architecture", toc=(0, "03 — Architecture", "ch3"))
    chapter_head(3, "Architecture",
                 "L'architecture suit la logique d'une pile de protocoles : chaque couche ne connaît que celle "
                 "juste en dessous et transmet un format simple à la suivante.")
    fig("chaine", 162, "La chaîne complète. En haut l'émission, en bas la réception. Le cadre pointillé "
        "contient tout ce qui est numérique (module 1).")
    H2("3.1", "Les couches et leurs contrats")
    table([["Couche", "Fichiers", "Reçoit", "Produit"],
           ["Codage source", "source.py", "les octets du fichier", "des octets plus courts (ou identiques)"],
           ["Tramage", "trame.py · crc.py", "des octets", "une liste de bits : fanions, CRC, stuffing"],
           ["Liaison fiable", "arq.py", "des blocs de 64 o", "des trames I acquittées une à une"],
           ["Modulation", "modem_fsk.py", "une liste de bits", "un signal à 48 000 échantillons/s"],
           ["Canal", "air · câble · WAV", "un signal", "le même, affaibli, bruité, avec écho"],
           ["Démodulation", "modem_fsk.py", "un signal", "des octets (8N1)"]], [30, 32, 40, 60])
    quote("Une liste Python de 0 et de 1.", "Le contrat entre les modules 1 et 2 — rien de plus")
    H2("3.2", "Trois façons de mettre les bits sur le canal")
    table([["Programme", "Format sur le canal", "Protection"],
           ["trame.py", "trames TLM-HDLC en bits : fanion, corps stuffé, fanion", "CRC-16 par trame"],
           ["emettre.py / recevoir.py", "octets du message en 8N1, modulés en FSK", "aucune"],
           ["arq.py", "trame HDLC → octets (préambule 0x55 0x55) → 8N1 → FSK : la trame voyage à l'intérieur du 8N1",
            "CRC + ACK + réémissions"]], [36, 90, 36])
    P("Dans arq.py, le 8N1 sert de transport parce que le démodulateur se resynchronise sur chaque bit "
      "de start : il retrouve le rythme au début de chaque octet au lieu de le tenir pendant toute la "
      "trame. Le prix : 10 bits pour 8.")
    H2("3.3", "Deux ordres de bits qui coexistent")
    note("Le piège cité par l'énoncé", "À l'émission, chaque octet part bit de poids faible d'abord (LSB first) : "
         "octets_vers_bits fait (o &gt;&gt; i) &amp; 1 pour i de 0 à 7. Dans le calcul du CRC, chaque octet est "
         "traité bit de poids fort d'abord : on regarde le bit 15 du registre. Deux conventions, pas une erreur. "
         "Et les deux octets du CRC sont placés poids fort d'abord, to_bytes(2, \"big\").")


# ════════════════════════════════════════════════════════════════════
def ch4():
    opener(photo="ch4", kicker="Chapitre 04 — Module 1", title="Préparer", font="Young", size=104,
           title2="les données", font2="DMSerif-I", size2=64, accent="terre", scrim=True,
           subtitle="Avant le son, il y a l'ordre.",
           desc="Compresser, découper, protéger, délimiter. Tout ce qui se passe avant que le premier bit "
                "ne devienne une onde. Quatre fichiers, un seul jalon : 0x29B1.",
           spec="SOURCE.PY · CRC.PY · TRAME.PY · MESURES.PY — JALONS J1 ET J2",
           runhead="Module 1", toc=(0, "04 — Préparer les données", "ch4"))
    # ── source.py
    opener(photo="source", kicker="Fichier — source.py", title="Entropie", font="Italiana", size=110,
           accent="terre", subtitle="Ce qui reste quand on a tout retiré.",
           desc="Un compresseur ne retire que la redondance. Le désert, lui, n'en a presque plus : chaque "
                "grain ressemble à l'autre, et pourtant aucun ne peut être omis.",
           spec="SOURCE.PY · 34 LIGNES · NUMPY · ZLIB · H = − Σ p·log2(p)".replace("Σ", "S"),
           runhead="Module 1 · source.py")
    fiche("source.py", [("Rôle", "Codage source : mesurer l'information, réduire la taille."),
                        ("Taille", "34 lignes · 3 fonctions"), ("Importe", "numpy, zlib"),
                        ("Utilisé par", "trame.py, arq.py"),
                        ("Commande", "python source.py tests/texte.txt tests/image.png tests/aleatoire.bin")])
    H2("4.1", "L'entropie, ou la quantité d'information")
    P("L'entropie mesure la quantité moyenne d'information par octet. Si p<sub>i</sub> est la fréquence "
      "de la valeur i (de 0 à 255) dans le fichier, alors <b>H = − Σ p<sub>i</sub> · log<sub>2</sub>(p<sub>i</sub>)</b>, "
      "entre 0 bit/octet (une seule valeur) et 8 (les 256 valeurs également probables).")
    code("source.py", "entropie")
    P("On compte chaque valeur (np.bincount sur 256 cases), on transforme les comptes en probabilités en "
      "ignorant les valeurs absentes — log2(0) n'existe pas, et p·log2(p) tend vers 0 — puis on applique la formule.")
    code("source.py", "compresser")
    P("La compression est <b>conditionnelle</b> : la version zlib n'est gardée que si elle est plus courte. "
      "Le drapeau renvoyé (1 ou 0) est écrit dans l'en-tête, pour que le récepteur sache s'il doit décompresser.")
    table([["Indicateur", "Formule", "Lecture"],
           ["Quotient Qc", "taille avant / taille après", "&gt; 1 : le fichier a rétréci"],
           ["Taux ζc", "1 / Qc", "fraction de la taille d'origine qui reste"],
           ["Gain Gc", "(1 − ζc) × 100 %", "négatif si zlib a grossi le fichier"]], [36, 56, 70])
    H3("Mesuré le 1er décembre")
    table([["Fichier", "Taille", "H (bits/octet)", "Après zlib", "Qc", "Gc"],
           ["texte.txt", "410 o", "4,349", "258 o", "1,589", "+37,1 %"],
           ["image.png", "4 479 o", "7,927", "4 443 o", "1,008", "+0,8 %"],
           ["aleatoire.bin", "4 096 o", "7,947", "4 107 o", "0,997", "−0,3 % · envoyé brut"]], [32, 22, 28, 26, 20, 34])
    quote("À huit bits par octet, il n'y a plus rien à retirer.", "Pourquoi l'aléatoire et le PNG ne se compressent pas")
    P("Des octets tirés au hasard n'ont aucune description plus courte qu'eux-mêmes ; zlib y ajoute même "
      "ses propres octets d'en-tête. Un PNG est déjà compressé par DEFLATE, l'algorithme de zlib. Le texte, "
      "lui, répète lettres et mots : 4,3 bits/octet, il reste de la marge.")
    # ── crc.py
    opener(photo="crc", kicker="Fichier — crc.py", title="Le Gardien", font="Pirata", size=118,
           accent="terre", pos="top", ink=False,
           subtitle="Seize bits montent la garde à la porte de chaque trame.",
           desc="Le CRC ne répare rien. Il reconnaît. Une trame abîmée en chemin ne passera pas la porte : "
                "le récepteur recalcule, compare, et refuse.",
           spec="CRC.PY · 16 LIGNES · POLYNÔME 0x1021 · INIT 0xFFFF · JALON J1",
           runhead="Module 1 · crc.py")
    fiche("crc.py", [("Rôle", "Contrôle de redondance cyclique CRC-16/CCITT, calculé bit à bit."),
                     ("Taille", "16 lignes · 1 fonction"), ("Importe", "rien"), ("Utilisé par", "trame.py"),
                     ("Commande", "python crc.py → CRC = 0x29B1")])
    H2("4.2", "Une division qui laisse un reste")
    P("Le CRC est un résumé de 16 bits calculé sur la trame. L'émetteur l'ajoute à la fin ; le récepteur le "
      "recalcule : s'il diffère, la trame a été abîmée. Mathématiquement, c'est le <b>reste de la division</b> "
      "du message par le polynôme générateur <b>x<super>16</super> + x<super>12</super> + x<super>5</super> + 1</b> "
      "(0x1021), en arithmétique modulo 2 où additionner et soustraire reviennent à un XOR.")
    code("crc.py", "crc16")
    fig("crc_flow", 112, "L'algorithme bit à bit : huit tours par octet. Quand le bit qui sort du registre "
        "vaut 1, on « soustrait » le polynôme.")
    table([["Question d'oral", "Réponse"],
           ["Pourquoi init = 0xFFFF ?", "Avec 0, un message de zéros donnerait un CRC nul, et des zéros ajoutés ou perdus en tête passeraient inaperçus."],
           ["Pourquoi 0x29B1 ?", "Valeur de contrôle de CRC-16/CCITT-FALSE. Les autres variantes donnent 0x906E (X-25, le vrai HDLC) ou 0x2189 (KERMIT)."],
           ["Que détecte-t-il ?", "Toutes les erreurs simples et doubles, tous les paquets de 16 bits ou moins ; au-delà, il en laisse passer 1 sur 65 536."],
           ["Pourquoi poids fort d'abord ?", "Le CRC de la trame entière, CRC compris, vaut alors 0. Le code compare directement crc16(corps) au CRC reçu : même effet."],
           ["Pourquoi bit à bit ?", "La boucle est la définition mathématique ; une table de 256 valeurs est une optimisation opaque."]],
          [46, 116])
    full(Monument("0x29B1", None, "Jalon J1 · crc16(b\"123456789\")",
                  "La signature de neuf chiffres. Si votre CRC ne donne pas exactement ce nombre, rien d'autre "
                  "ne comptera.", [("Polynôme", "0x1021 = x16 + x12 + x5 + 1"), ("Valeur initiale", "0xFFFF"),
                                   ("Réflexion", "aucune · XOR final 0x0000"), ("Variante", "CRC-16/CCITT-FALSE")],
                  "terre"))
    # ── trame.py
    opener(photo="trame", kicker="Fichier — trame.py", title="Le Train", font="Rye", size=92,
           title2="des trames", font2="Rye", size2=50, accent="terre", band=True,
           subtitle="Une locomotive, des wagons, et un drapeau à chaque bout.",
           desc="Le fichier est découpé en wagons de 64 octets. Chacun porte une adresse, un numéro, sa "
                "longueur et son contrôle — puis s'encadre de deux fanions 01111110.",
           spec="TRAME.PY · 199 LIGNES · 15 FONCTIONS · LE CŒUR DU MODULE 1",
           runhead="Module 1 · trame.py")
    fiche("trame.py", [("Rôle", "Tout le numérique : 8N1, 8E2, bit stuffing, trames TLM-HDLC, fichier ↔ bits."),
                       ("Taille", "199 lignes · 15 fonctions"), ("Importe", "crc, source, hashlib, struct"),
                       ("Utilisé par", "mesures.py, modem_fsk.py, emettre.py, teb.py, arq.py, mace_windu.py"),
                       ("Commande", "python trame.py tests/texte.txt → boucle locale, SHA-256 (jalon J2)")])
    H2("4.3", "L'asynchrone : start, données, stop")
    fig("asynchrone", 162, "La lettre « A » (0x41) en 8N1 puis en 8E2, telle que produite par coder_8n1 et "
        "coder_8e2. La ligne au repos est à 1 ; le bit de start crée la transition que le récepteur repère.")
    code("trame.py", "coder_8e2")
    P("Le bit de parité paire vaut sum(d) % 2 : il rend pair le nombre total de 1. Il détecte toute erreur sur "
      "un nombre impair de bits, mais aucune sur deux bits — tout le contraste avec le CRC-16. Les rendements "
      "sont fixes : 8/10 = 80 % en 8N1, 8/12 = 66,7 % en 8E2.")
    H2("4.4", "Le bit stuffing : la transparence")
    P("Une trame est délimitée par le fanion <b>01111110</b> (0x7E). Mais les données peuvent contenir cette "
      "suite par hasard. La parade : après cinq 1 consécutifs, l'émetteur insère toujours un 0. Six 1 de suite "
      "n'existent alors plus que dans un fanion.")
    fig("stuffing", 118, "Le vecteur de test de l'énoncé, passé dans bourrer().")
    code("trame.py", "bourrer")
    code("trame.py", "debourrer")
    H2("4.5", "La trame TLM-HDLC")
    fig("structure_trame", 162, "Format de la trame, de la trame d'en-tête et de l'octet de contrôle.")
    code("trame.py", "construire_trame")
    P("Le corps (adresse, contrôle, longueur, données) reçoit son CRC, passe en bits LSB d'abord, subit le "
      "stuffing, et s'encadre de deux fanions. Une trame pleine fait 71 octets, d'où le rendement "
      "N/(N + 7) = 64/71 = 90,14 %.")
    code("trame.py", "analyser_corps")
    P("Le récepteur fait le chemin inverse : déstuffing, nombre entier d'octets et au moins 40 bits, CRC, "
      "puis <b>adresse</b> — on rejette les trames d'un autre groupe — et cohérence de la longueur.")
    code("trame.py", "extraire_trames")
    full(Monument("568", "BITS", "Une trame pleine du groupe G3",
                  "Soixante-quatre octets utiles, sept octets de service : deux fanions, une adresse, un contrôle, "
                  "une longueur, deux octets de CRC.",
                  [("Formule", "8 × (N + 7) = 8 × 71"), ("Rendement", "64 / 71 = 90,14 %"),
                   ("Avec stuffing", "≈ 577 bits pour des données aléatoires"), ("Durée à 300 bit/s", "≈ 1,9 s")],
                  "terre"))
    H2("4.6", "Du fichier aux bits, et retour")
    code("trame.py", "fichier_vers_bits")
    P("La première trame est toujours l'<b>en-tête</b> : magie « TLM1 », drapeau de compression, taille "
      "d'origine, taille transmise, nom du fichier. Le bit 0 du contrôle alterne 0, 1, 0, 1… et la dernière "
      "trame porte le bit 6 (DERNIERE = 0x40).")
    code("trame.py", "bits_vers_fichier")
    H2("4.7", "mesures.py — rendements et erreurs")
    fig("rendements", 140, "Rendements théoriques et mesurés, par comptage réel des bits produits par trame.py.")
    P("Pour les erreurs, 1 000 trames reçoivent chacune des bits inversés avec la probabilité p. La théorie "
      "donne la probabilité qu'une trame de n bits porte au moins une erreur : <b>1 − (1 − p)<super>n</super></b>, "
      "avec n ≈ 577.")
    table([["p", "Rejetées / 1 000", "Théorie", "Non détectées"],
           ["10<super>−4</super>", "63", "≈ 56", "0"], ["10<super>−3</super>", "429", "≈ 438", "0"],
           ["10<super>−2</super>", "998", "≈ 997", "0"]], [30, 44, 44, 44])
    note("À savoir", "mesures.py tire ses erreurs sans graine fixe : chaque exécution donne des chiffres un peu "
         "différents. Zéro erreur non détectée ne prouve pas que le CRC est parfait : l'échantillon est trop "
         "petit pour en voir une sur 65 536.")


# ════════════════════════════════════════════════════════════════════
def ch5():
    opener(photo="ch5", kicker="Chapitre 05 — Module 2", title="LE SON", font="Boldonse", size=92,
           accent="foret", pos="bottom",
           subtitle="Les bits deviennent une onde.",
           desc="Deux notes à peine distinctes, 2 900 et 3 100 hertz, alternées trois cents fois par "
                "seconde. Le reste du chapitre apprend à les produire, puis à les reconnaître.",
           spec="MODEM_FSK.PY · EMETTRE.PY · RECEVOIR.PY · BRUITER.PY · TEB.PY · SPECTRE.PY",
           runhead="Module 2", toc=(0, "05 — Le Son", "ch5"))
    opener(photo="fsk", kicker="Fichier — modem_fsk.py", title="Deux", font="Gloock", size=150,
           title2="fréquences", font2="Gloock", size2=86, accent="foret", pos="top",
           subtitle="Une vague pour le zéro, une vague pour le un.",
           desc="La modulation par déplacement de fréquence : chaque bit est une sinusoïde de 3,33 ms. "
                "Jamais de rupture entre deux vagues — la phase continue.",
           spec="MODEM_FSK.PY · 139 LIGNES · FE 48 kHz · R 300 BAUDS · 160 ÉCHANTILLONS PAR BIT",
           runhead="Module 2 · modem_fsk.py")
    fiche("modem_fsk.py", [("Rôle", "Tout le traitement du signal : moduler, mesurer l'énergie, démoduler."),
                           ("Taille", "139 lignes · 5 fonctions"), ("Importe", "numpy, scipy, trame"),
                           ("Utilisé par", "emettre, recevoir, teb, spectre, canal, arq, mace_windu"),
                           ("Commande", "python modem_fsk.py → WAV de test dans mesures/")])
    H2("5.1", "Moduler : une fréquence par bit")
    fig("fsk_signal", 162, "Vrai signal produit par moduler() pour les bits 1 0 0 1 1 0.")
    code("modem_fsk.py", "moduler")
    P("Trois idées : np.repeat fabrique la fréquence voulue pour chaque échantillon ; 0,3 s de « 1 » au début "
      "forme la <b>porteuse</b> qui annonce le message ; et la phase est <b>cumulée</b> (np.cumsum) : à chaque "
      "changement de bit, la sinusoïde repart d'où elle était. Un saut de phase créerait un clic et élargirait le spectre.")
    full(Monument("3,33", "MS", "La durée d'un bit",
                  "Le temps d'un battement d'aile d'abeille. C'est tout ce dont le récepteur dispose pour "
                  "décider : zéro ou un.", [("Formule", "1 / 300 s"), ("Échantillons", "160 à 48 kHz"),
                                             ("Écart des tons", "200 Hz, moins que 300 bauds"),
                                             ("Conséquence", "tons non orthogonaux : sensibles à l'écho")], "foret"))
    H2("5.2", "Mesurer l'énergie à une fréquence")
    code("modem_fsk.py", "energie")
    P("Pour savoir si une fréquence f est présente, on multiplie le signal par e<super>−j2πft</super> et on additionne "
      "sur la durée d'un bit : une <b>corrélation</b>, c'est-à-dire un seul point de la transformée de Fourier. "
      "La <b>somme cumulée</b> calcule cette somme pour toutes les positions de la fenêtre d'un coup : "
      "cumul[n + taille] − cumul[n].")
    H2("5.3", "Démoduler, pas à pas")
    fig("demod_steps", 162, "Les cinq étapes de demoduler().")
    fig("demod", 162, "Énergies calculées par energie() sur un signal bruité, et bits décidés : « G3 » est retrouvé.")
    a = next(n for n in ast.walk(ast.parse((PROJ / "modem_fsk.py").read_text(encoding="utf-8")))
             if isinstance(n, ast.FunctionDef) and n.name == "demoduler").lineno
    code("modem_fsk.py", first=a, last=a + 8, title="demoduler · énergies et seuil")
    code("modem_fsk.py", first=a + 15, last=a + 24, title="demoduler · détection de la porteuse")
    code("modem_fsk.py", first=a + 36, last=a + 58, title="demoduler · start, décision, octet")
    bullets(["<b>Seuil</b> : 25 % du 95<super>e</super> centile de la puissance — relatif au signal reçu. "
             "Indépendant du volume… mais capable de « trouver » un message dans du bruit pur.",
             "<b>Porteuse</b> : 0,1 s pendant laquelle f1 domine 90 % du temps avec assez de puissance ; sinon "
             "on réessaie sur 2 bits (minimodem n'émet qu'une porteuse courte).",
             "<b>Start</b> : comme un UART, le premier échantillon où f0 l'emporte.",
             "<b>Décision</b> : dix lectures espacées d'un bit ; d &gt; 0 donne 1.",
             "<b>Resynchronisation</b> : le start suivant est attendu 10 bits plus loin, à ± ¼ de bit."])
    H2("5.4", "Le spectre et la bande occupée")
    fig("spectre", 162, "Spectre d'un message G3 calculé à partir du signal de moduler().")
    P("Règle de Carson : <b>B ≈ |f1 − f0| + 2R = 200 + 600 = 800 Hz</b>. Avec des tons purs, spectre.py ne mesure "
      "que 208 Hz : c'est la vitesse des changements de bit qui élargit le spectre.")
    # ── emettre.py
    opener(photo="emettre", kicker="Fichier — emettre.py", title="Émettre", font="Vibes", size=150,
           accent="foret", pos="top", split=True,
           subtitle="Lâcher le message dans la prairie.",
           desc="Le message part au galop, à trois cents bits par seconde, sur deux notes. Une fois lancé, "
                "plus rien ne le retient : il faudra quelqu'un pour l'écouter.",
           spec="EMETTRE.PY · 111 LIGNES · MESSAGE OU FICHIER → HAUT-PARLEUR OU WAV",
           runhead="Module 2 · emettre.py")
    fiche("emettre.py", [("Rôle", "Transformer un message ou un fichier en son, joué ou enregistré en WAV."),
                         ("Taille", "111 lignes · 5 fonctions"), ("Importe", "modem_fsk, trame, numpy, sounddevice"),
                         ("Commande", 'python emettre.py "Bonjour du groupe G3 !" g3')])
    table([["Commande", "Effet"],
           ['emettre.py "Bonjour du groupe G3 !" g3', "joue le message à 2 900 / 3 100 Hz"],
           ['emettre.py "Bonjour" bell --wav mesures/test.wav', "écrit le signal Bell 103 dans un WAV"],
           ["emettre.py --fichier tests/texte.txt g3", "émet un fichier (8N1, sans trames)"]], [92, 70], code_cols=(0,))
    code("emettre.py", "lire_arguments")
    note("Réparé le 1er décembre", "Une frappe accidentelle — un « q » suivi de centaines d'espaces — bloquait "
         "tout le fichier. Il est réparé, gère les erreurs de saisie, et lit la fréquence d'échantillonnage dans "
         "modem_fsk.py. L'ancienne version est gardée dans sauvegarde_avant_correction/.")
    # ── recevoir.py
    opener(photo="recevoir", kicker="Fichier — recevoir.py", title="Écouter", font="Abril", size=118,
           accent="foret", scrim=True,
           subtitle="Celui qui voit dans le noir entend aussi.",
           desc="Le micro guette. Il garde tout ce qu'il entend dans un fichier WAV, puis cherche, sous le "
                "bruit de la pièce, la porteuse qui annonce un message.",
           spec="RECEVOIR.PY · 81 LIGNES · WAV OU MICRO → MESSAGE · NIVEAU IDÉAL 0,2 À 0,6",
           runhead="Module 2 · recevoir.py")
    fiche("recevoir.py", [("Rôle", "Décoder un WAV, ou une écoute au micro gardée dans mesures/."),
                          ("Taille", "81 lignes · 2 fonctions"), ("Importe", "modem_fsk, numpy, sounddevice"),
                          ("Commande", "python recevoir.py --micro 10 g3")])
    code("recevoir.py", "enregistrer")
    P("Le niveau maximal affiché est le premier diagnostic : sous 0,05 le son arrive trop faible, à 0,99 il "
      "sature ; entre 0,1 et 0,8, le réglage est bon. L'enregistrement est toujours conservé, pour être "
      "analysé ensuite (spectre.py, teb.py canal).")
    # ── teb.py
    opener(photo="teb", kicker="Fichier — teb.py · bruiter.py", title="LE BRUIT", font="Anton", size=150,
           accent="foret", pos="top",
           subtitle="Combien de bits survivent à l'orage ?",
           desc="On noie une séquence connue dans un bruit de plus en plus fort, puis on compte les bits "
                "qui reviennent faux. Le taux d'erreur binaire dit la vérité du démodulateur.",
           spec="TEB.PY · 172 LIGNES · BRUITER.PY · 56 LIGNES · S/B DE +6 À −12 dB",
           runhead="Module 2 · teb.py")
    P("Le <b>TEB</b> est le nombre de bits faux divisé par le nombre de bits envoyés. On part de 10 000 bits "
      "connus (teb.py creer), on ajoute un bruit de puissance choisie (bruiter.py), puis on compare "
      "(teb.py mesurer). <b>S/B (dB) = 10 · log<sub>10</sub>(P<sub>signal</sub> / P<sub>bruit</sub>)</b>.")
    code("teb.py", "erreurs")
    P("Le <b>réalignement</b> est essentiel : un seul octet perdu décalerait tout le reste, et une comparaison "
      "naïve trouverait la moitié des bits faux. difflib aligne les deux suites ; un octet perdu compte 8 bits faux.")
    fig("teb", 150, "TEB mesuré le 1er décembre avec le code actuel, et courbe théorique.")
    P("Pourquoi ça marche encore à S/B négatif ? Le bruit couvre 0 à 24 kHz, le démodulateur n'écoute que "
      "300 Hz environ : il ne voit qu'un quatre-vingtième du bruit, un gain de 19 dB.")
    note("À refaire", "Le mesures/teb.csv du 26 novembre (9, 369 et 3 000 erreurs à −6, −9 et −12 dB) vient d'une "
         "version antérieure du démodulateur ; le code actuel donne 69, 462 et 3 092. Remesurer avant le rapport.")


# ════════════════════════════════════════════════════════════════════
def ch6():
    opener(photo="ch6", kicker="Chapitre 06 — Module 3", title="Le Canal", font="Erica", size=104,
           accent="ocre", subtitle="Entre deux machines, une vallée de brume.",
           desc="L'air abîme, perd, déforme. Ce chapitre mesure le chemin, puis invente la patience : "
                "envoyer, attendre, recommencer.",
           spec="CANAL.PY · ARQ.PY — BANDE, S/B, SHANNON, STOP-AND-WAIT",
           runhead="Module 3", toc=(0, "06 — Le Canal", "ch6"))
    opener(photo="canal", kicker="Fichier — canal.py", title="MÉANDRES", font="Bebas", size=150,
           accent="ocre", scrim=True, subtitle="Mesurer le lit avant d'y lancer le bateau.",
           desc="Un bruit blanc traverse le canal ; ce qui en ressort dessine la bande passante. Puis "
                "Shannon fixe la limite que rien ne pourra franchir.",
           spec="CANAL.PY · 136 LIGNES · C = B · log2(1 + S/B)", runhead="Module 3 · canal.py")
    table([["Commande", "Mesure", "Principe"],
           ["canal.py bruit · jouer", "—", "5 s de bruit blanc : toutes les fréquences à la même puissance"],
           ["canal.py bande f.wav", "bande à −3 et −10 dB", "ce que haut-parleur, air et micro laissent passer"],
           ["canal.py sb silence.wav signal.wav", "S/B en dB", "P(enregistrement) − P(silence), toute la bande et 2 600–3 400 Hz"],
           ["canal.py shannon 3000 20", "capacité C", "B = 3 000 Hz, 20 dB → 19 975 bit/s"]], [52, 34, 76], code_cols=(0,))
    quote("Nos 300 bit/s sont très loin des 19 975 permis par Shannon.", "La FSK binaire choisit la robustesse, pas l'efficacité")
    # ── arq.py
    opener(photo="arq", kicker="Fichier — arq.py", title="Aller,", font="Pinyon", size=110,
           title2="revenir.", font2="Pinyon", size2=110, accent="ocre",
           subtitle="Le messager ne repart qu'avec une réponse.",
           desc="Une trame, puis le silence ; une réponse, puis la suivante. Si rien ne revient en trois "
                "secondes, on renvoie. Après cinq essais, on abandonne.",
           spec="ARQ.PY · 357 LIGNES · STOP-AND-WAIT · 3 s · 5 ESSAIS · ACK / NAK",
           runhead="Module 3 · arq.py")
    fiche("arq.py", [("Rôle", "Transfert fiable d'un fichier : acquittements et réémissions."),
                     ("Taille", "357 lignes · 2 classes · 12 fonctions"), ("Importe", "modem_fsk, source, trame"),
                     ("Commandes", "arq.py recevoir g3 · arq.py envoyer tests/texte.txt g3 · arq.py simuler …")])
    P("L'ARQ rend fiable un canal qui perd et abîme. L'émetteur envoie <b>une</b> trame, se tait, et attend la "
      "réponse avant de continuer : un seul parle à la fois.")
    fig("arq", 132, "Le protocole avec une trame perdue, une trame abîmée et un acquittement perdu.")
    table([["Règle", "Dans le code"],
           ["Émettre : porteuse + préambule + trame I de numéro N(S)", "trame_vers_octets · N(S) = i % 2"],
           ["Acquitter : CRC correct → trame S, N(R) = trame attendue", "SUPERVISION | vr (0x80 | N(R))"],
           ["Réémettre : NAK, ACK erroné ou 3 s de silence", "DELAI = 3.0 · attente = délai + 1 s"],
           ["Abandonner après 5 tentatives", "ESSAIS = 5 → « ABANDON »"],
           ["Doublon : acquitté mais pas réécrit", "N(S) ≠ V(R)"],
           ["Basculement : 0,3 s avant de répondre", "BASCULEMENT = 0.3"]], [88, 74])
    code("arq.py", "envoyer_fichier")
    P("Un numéro de séquence sur <b>un seul bit</b> suffit : une seule trame est en attente, il faut seulement "
      "distinguer la nouvelle de la répétée. CanalSon joue et écoute vraiment ; CanalSimule module et démodule "
      "vraiment, mais transmet par une file en mémoire, avec pertes et bruit à la demande.")
    table([["Conditions (texte.txt, 6 trames)", "Émissions", "Réémissions", "TTD", "Résultat"],
           ["aucune perte, sans bruit", "6", "0", "180,9 bit/s", "SHA-256 identiques"],
           ["20 % de pertes, S/B 0 dB", "10", "4", "74,2 bit/s", "SHA-256 identiques"],
           ["30 % de pertes, S/B −6 dB", "—", "—", "—", "abandon, règle 4"]], [50, 22, 24, 28, 38])


# ════════════════════════════════════════════════════════════════════
def ch7():
    opener(photo="ch7", kicker="Chapitre 07 — Les essais", title="L'Écho", font="Gloock", size=150,
           accent="foret", subtitle="La forêt répète tout, un peu trop tard.",
           desc="Le 1er décembre, deux ordinateurs ont tenté de se parler à travers une pièce. De près, le "
                "message passe. Plus loin, les murs répondent avant lui.",
           spec="ESSAIS DU 01/12/2026 · WINDOWS ↔ MAC · PAR L'AIR · MODE G3",
           runhead="Les essais", toc=(0, "07 — L'Écho", "ch7"))
    chapter_head(7, "Les essais réels", "Ce qui s'est passé quand le code a quitté la simulation.")
    table([["Heure", "Essai", "Résultat", "Explication"],
           ["12:07", "PC seul, émettre et écouter", "niveau 0,02", "annulation d'écho de Windows"],
           ["12:23", "ARQ Windows → Mac", "14 NAK · abandon", "le PC n'entend pas le Mac ; le Mac décode du bruit"],
           ["12:34", "message Windows → Mac", "niveau 0,89 · illisible", "son reçu, brouillé par l'écho"],
           ["ensuite", "PC rapprochés", "message reçu", "le son direct domine"],
           ["ensuite", "distance augmentée", "de plus en plus abîmé", "l'écho prend le dessus"]], [16, 44, 40, 62])
    fig("echo", 150, "Simulation avec le vrai démodulateur : au-delà d'environ 10 ms d'écho, le message est perdu.")
    P("Un bit dure 3,3 ms. Le son rebondit sur les murs, la table, l'écran : ces échos arrivent quelques "
      "millisecondes plus tard et recouvrent le bit suivant. Et comme les deux tons ne sont séparés que de "
      "200 Hz, le démodulateur les distingue mal dès que le signal se déforme.")
    bullets(["<b>Par l'air</b> : 10 à 30 cm, crête de 0,2 à 0,6 (mace_windu tonalite / niveau).",
             "<b>Par câble jack</b>, en mode bell : plus d'écho. Séparateur casque/micro ou carte son USB.",
             "<b>Par fichier WAV</b> : autorisé par l'énoncé pour Bell 103 et l'échange entre groupes.",
             "<b>Pas de câble USB direct</b> : il transporte des données, pas du son."])


def ch8():
    opener(photo="ch8", kicker="Chapitre 08 — Outil", title="La Forge", font="Rye", size=110,
           accent="prune", subtitle="On ne part pas en voyage sans ferrer le cheval.",
           desc="mace_windu prépare une machine inconnue : il vérifie, répare, installe, mesure, et rend "
                "un verdict. Il démarre même là où rien n'est installé.",
           spec="MACE_WINDU.PY · 621 LIGNES · BIBLIOTHÈQUE STANDARD AU DÉMARRAGE",
           runhead="mace_windu", toc=(0, "08 — La Forge", "ch8"))
    chapter_head(8, "L'outil mace_windu", "Six étapes pour rendre une machine prête aux essais.")
    fig("mace", 162, "Le diagnostic, dans l'ordre.")
    table([["Commande", "Usage"],
           ["python mace_windu/mace_windu.py", "diagnostic complet et guidé"],
           ["… --oui", "installe sans demander"], ["… --sans-son", "saute les essais audio"],
           ["… tonalite g3 30", "PC qui émet : f0 et f1 en alternance"],
           ["… niveau g3 30", "PC qui reçoit : vu-mètre, viser « BON réglage »"]], [72, 90], code_cols=(0,))
    P("Essayé le 1er décembre : sur le PC Windows (machine prête), sur un Python entièrement vide (les quatre "
      "bibliothèques installées seules en 2 min 20) et sur une copie volontairement cassée (fichier manquant "
      "et faute de frappe signalés).")


def ch9():
    opener(photo="ch9", kicker="Chapitre 09 — Limites", title="Au bord", font="InstrSerif-I", size=140,
           accent="rouge", pos="top", ink=True,
           subtitle="Connaître le vide, c'est déjà marcher droit.",
           desc="Un code qui marche n'est pas un code parfait. Nommer ses limites, et savoir les "
                "expliquer, fait partie de ce que l'enseignant évalue.",
           spec="ANNEXE E · DÉMODULATEUR · ÉCHO · MESURES · MÉNAGE",
           runhead="Limites", toc=(0, "09 — Au bord", "ch9"))
    chapter_head(9, "Limites et pistes", "Ce qu'il faut savoir avant qu'on vous le demande.")
    H2("9.1", "Écarts avec le squelette de l'annexe E")
    table([["Imposé par l'annexe E", "Dans le code du groupe"],
           ["crc16_ccitt(donnees, init=0xFFFF)", "crc16(data), init fixe"],
           ["lire_octets(chemin)", "absent (open direct)"],
           ["compresser(donnees) -> bytes", "renvoie (méthode, octets)"],
           ["construire_entete(...)", "intégré à fichier_vers_bits"],
           ["octet_vers_bits_8N1 / _8E2", "coder_8n1 / coder_8e2 sur des octets"],
           ["bits_8N1_vers_octets + recherche du start", "decoder_8n1 par blocs, sans recherche"],
           ["bit_stuffing / bit_destuffing", "bourrer / debourrer"],
           ["construire_trame(adr, ctrl, donnees) -> bytes", "construire_trame(controle, donnees) → bits"],
           ["extraire_trames -> list[dict]", "liste de (contrôle, données)"],
           ["moduler(bits, f0, f1, R, fe=48000)", "moduler(bits, f0, f1, porteuse, queue)"],
           ["envoyer_fichier / recevoir_fichier", "conformes"]], [86, 76], code_cols=(0, 1))
    H2("9.2", "Autres points")
    table([["Point", "Conséquence", "Piste"],
           ["Le démodulateur trouve un message dans du bruit", "NAK intempestifs en ARQ", "seuil absolu, exiger le préambule"],
           ["Sensibilité à l'écho", "portée de quelques dizaines de cm", "câble, ou égalisation"],
           ["mesures.py porte le nom du module de l'enseignant", "conflit avec le squelette", "renommer en tableaux.py"],
           ["mesures.py sans graine", "chiffres non reproductibles", "random.seed(…)"],
           ["bruiter.py coupe le chemin sur « / »", "sous Windows, fichiers mal rangés", "os.path.dirname"],
           ["teb.csv du 26/11 obsolète", "courbe fausse", "remesurer"],
           ["Ménage", ".DS_Store, 33 Mo de WAV", "trier avant le rendu"]], [58, 52, 52])


def ch10():
    opener(photo="ch10", kicker="Chapitre 10 — Commandes", title="COMMANDES", font="Tektur", size=108,
           accent="nuit", pos="top",
           subtitle="Chaque curseur a son rôle. Il suffit de savoir lequel.",
           desc="Toutes les commandes du projet, rangées par intention. À lancer depuis le dossier "
                "modem_G3 ; sous Windows, py remplace python.",
           spec="MODEM_G3 · PY OU PYTHON · DEPUIS LE DOSSIER DU PROJET",
           runhead="Commandes", toc=(0, "10 — Commandes", "ch10"))
    chapter_head(10, "Le guide de terrain", "Une commande par intention.")
    table([["But", "Commande"],
           ["Préparer une machine", "python mace_windu/mace_windu.py"],
           ["Jalon J1", "python crc.py"],
           ["Jalon J2", "python trame.py tests/texte.txt tests/image.png tests/aleatoire.bin"],
           ["Entropie, compression", "python source.py tests/texte.txt tests/image.png tests/aleatoire.bin"],
           ["Rendements, erreurs", "python mesures.py"],
           ["WAV de test, spectre", "python modem_fsk.py · python spectre.py mesures/spectre_G3.wav"],
           ["Courbe du TEB", "python teb.py creer · python bruiter.py mesures/sequence_test.wav · python teb.py mesurer"],
           ["Message par l'air", "reçoit : python recevoir.py --micro 10 g3 · émet : python emettre.py \"Bonjour\" g3"],
           ["Message par câble", "reçoit : python recevoir.py --micro 10 bell · émet : python emettre.py \"Bonjour\" bell"],
           ["Fichier fiable", "reçoit : python arq.py recevoir g3 · émet : python arq.py envoyer tests/texte.txt g3"],
           ["ARQ simulé", "python arq.py simuler tests/texte.txt --perte 0.2 --sb 0 --graine 1"],
           ["Canal", "python canal.py bruit · bande · sb · shannon 3000 20"]], [40, 122], code_cols=(1,))


def ch11():
    opener(photo="ch11", kicker="Chapitre 11 — L'oral", title="La Voix", font="Gloock", size=150,
           accent="encre", subtitle="Le jour où c'est vous que l'on écoute.",
           desc="L'enseignant interroge n'importe qui, sur n'importe quelle partie. L'explication compte "
                "autant que le résultat. Quatorze questions, quatorze réponses courtes.",
           spec="BARÈME A · B · C — RÉUSSI ET BIEN EXPLIQUÉ, OU RIEN",
           runhead="L'oral", toc=(0, "11 — La Voix", "ch11"))
    chapter_head(11, "Préparer l'oral", "Les questions les plus probables, et ce qu'il faut répondre.")
    qa = [("Pourquoi la ligne au repos est-elle à 1 ?", "Pour que le bit de start crée toujours une transition 1 → 0, et qu'une ligne coupée (tout à 0) se distingue du repos."),
          ("À quoi sert le bit stuffing ?", "À garantir que 01111110 n'apparaît jamais dans les données : après cinq 1, un 0."),
          ("Pourquoi 0x7E comme fanion ?", "01111110 se lit pareil LSB ou MSB d'abord : aucune ambiguïté d'ordre."),
          ("Le polynôme et la valeur initiale du CRC ?", "x16 + x12 + x5 + 1 = 0x1021 ; reste d'une division modulo 2 ; init 0xFFFF contre les zéros en tête."),
          ("Pourquoi 90,14 % ?", "64 octets utiles sur 71 émis : 2 fanions, adresse, contrôle, longueur, 2 octets de CRC."),
          ("Et avec stuffing ?", "Chaque suite de cinq 1 ajoute un bit ; environ 1 sur 62 pour des données aléatoires."),
          ("Pourquoi l'aléatoire ne se compresse pas ?", "Entropie ≈ 8 bits/octet : aucune redondance ; zlib ajoute même son en-tête."),
          ("Qu'est-ce que la phase continue ?", "La phase est accumulée d'un bit à l'autre : pas de saut, pas de clic, spectre étroit."),
          ("Comment décider 0 ou 1 ?", "Énergie à f0 et à f1 sur la durée d'un bit ; la plus grande l'emporte."),
          ("Pourquoi ça marche à −3 dB ?", "Le démodulateur n'écoute que 300 Hz sur 24 000 : gain d'environ 19 dB."),
          ("Et si un ACK est perdu ?", "Réémission après 3 s ; le récepteur reconnaît le doublon, l'acquitte sans l'écrire."),
          ("Pourquoi une séquence sur 1 bit ?", "Une seule trame en attente : distinguer « nouvelle » de « répétée » suffit."),
          ("Pourquoi l'air échoue à distance ?", "L'écho de plus de 10 ms recouvre des bits de 3,3 ms ; le câble le supprime."),
          ("Détecter ou délimiter ?", "Le CRC détecte les erreurs de contenu ; les fanions délimitent. Un fanion abîmé fait disparaître la trame.")]
    for i, (q, r) in enumerate(qa, 1):
        t = Table([[Paragraph(f'<font name="Shoulders" size="17" color="{hexacc()}">{i:02d}</font>', st("cell")),
                    Paragraph(f'<font name="Work-B" size="9.4">{escape(q)}</font><br/>{greek(escape(r))}', st("note"))]],
                  colWidths=[14 * mm, TXT_W - 14 * mm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.35, HAIR),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 6),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
        story.append(KeepTogether(t))


def ch12():
    opener(photo="ch12", kicker="Chapitre 12 — Lexique", title="Lexique", font="Abril", size=140,
           accent="terre", scrim=True, subtitle="Chaque mot a sa casse, chaque casse sa place.",
           desc="Dix-huit termes, et les crédits de tout ce qui compose ce livre : photographies, polices, "
                "outils.", spec="GLOSSAIRE · CRÉDITS · COLOPHON",
           runhead="Lexique", toc=(0, "12 — Lexique", "ch12"))
    chapter_head(12, "Glossaire", "Les mots du métier.")
    gl = [("8N1 / 8E2", "8 bits de données, sans parité ou avec parité paire, 1 ou 2 bits de stop."),
          ("ACK / NAK", "Accusé de réception positif / négatif."), ("ARQ", "Automatic Repeat reQuest : acquittements et réémissions."),
          ("Bell 103", "Norme de modem à 300 bit/s ; 1 070 / 1 270 Hz."), ("Bit stuffing", "Un 0 inséré après cinq 1."),
          ("CRC", "Reste d'une division polynomiale ajouté à la trame."), ("Entropie", "Information moyenne par symbole, en bits/octet."),
          ("FDMA", "Une bande de fréquences par groupe."), ("Fanion", "01111110 (0x7E), début et fin de trame."),
          ("FSK", "Frequency Shift Keying : un bit, une fréquence."), ("LSB / MSB", "Bit de poids faible / fort."),
          ("Porteuse", "0,3 s de f1 avant le message."), ("S/B", "Rapport signal sur bruit, en décibels."),
          ("SHA-256", "Empreinte : même valeur si et seulement si les fichiers sont identiques."),
          ("Stop-and-wait", "Une trame, puis on attend la réponse."), ("TEB", "Bits faux / bits envoyés."),
          ("TTD", "Bits utiles / durée totale."), ("Welch", "Spectre moyen sur des morceaux fenêtrés.")]
    table([["Terme", "Définition"]] + [[f"<b>{a}</b>", b] for a, b in gl], [36, 126])
    new_page()
    story.append(Paragraph("CRÉDITS", st("kicker"))); story.append(Spacer(1, 4))
    story.append(Paragraph("Colophon", st("h1"))); story.append(Rule(42 * mm, 2, acc(), 3)); story.append(Spacer(1, 8))
    P("<b>Photographies</b> — toutes sous licence CC0 ou domaine public, trouvées via Openverse, étalonnées "
      "pour cette édition (recadrage, tonalité, grain).", "small")
    rows = [["Page", "Auteur", "Licence", "Source"]]
    names = {"couverture": "Couverture", "ch1": "Ch. 01", "ch2": "Ch. 02", "ch3": "Ch. 03", "ch4": "Ch. 04",
             "source": "source.py", "crc": "crc.py", "trame": "trame.py", "ch5": "Ch. 05", "fsk": "modem_fsk.py",
             "emettre": "emettre.py", "recevoir": "recevoir.py", "teb": "teb.py", "ch6": "Ch. 06", "canal": "canal.py",
             "arq": "arq.py", "ch7": "Ch. 07", "ch8": "Ch. 08", "ch9": "Ch. 09", "ch10": "Ch. 10", "ch11": "Ch. 11",
             "ch12": "Ch. 12"}
    for k, label in names.items():
        v = CR[k]
        src = (v.get("landing") or "")[:64]
        rows.append([label, (v.get("creator") or "non renseigné")[:30], v["license"].upper(), src])
    table(rows, [24, 40, 16, 82], code_cols=(3,))
    P("<b>Polices</b> — toutes sous licence SIL Open Font License : IBM Plex Serif, Work Sans, JetBrains Mono, "
      "DM Serif Display, Gloock, Big Shoulders, Boldonse, Italiana, Pinyon Script, Great Vibes, Rye, "
      "UnifrakturMaguntia, Pirata One, Anton, Bebas Neue, Abril Fatface, Young Serif, Tektur, Instrument "
      "Serif, Erica One. Symboles grecs en Segoe UI.", "small")
    P("<b>Fabrication</b> — mise en page reportlab, figures matplotlib calculées avec le code de modem_G3, "
      "photographies traitées avec Pillow et numpy. Direction artistique : « Signal Lent ». "
      "Rédaction et mise en page assistées par Claude (Anthropic), à déclarer dans l'annexe D.", "small")


def build(out):
    front(); ch1(); ch2(); ch3(); ch4(); ch5(); ch6(); ch7(); ch8(); ch9(); ch10(); ch11(); ch12()
    full(BackCover())
    doc = make_doc(out)
    doc.build(story)


if __name__ == "__main__":
    import ed_lib
    tmp = HERE / "_passe1.pdf"
    build(tmp)                                  # passe 1 : numéros de page
    pages = dict(STATE["pages"])
    story.clear(); STATE["fig"] = 0; STATE["pages"] = pages
    build(sys.argv[1] if len(sys.argv) > 1 else HERE / "edition.pdf")
    print("pages chapitres :", pages)
