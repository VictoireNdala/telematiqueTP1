"""rendu_module3.py : fabrique livrables/Module3_G3_a_rendre.pdf.

Document de suivi du module 3 (ce que le groupe G3 doit rendre), mis en page
avec reportlab. Lancer depuis n'importe où :
    python rendu_module3.py
"""
import os

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.normpath(os.path.join(ICI, "..", "..", "Module3_G3_a_rendre.pdf"))

# ---------------------------------------------------------------- polices
POLICES = "C:/Windows/Fonts/"
for nom, fichier in [("Corps", "calibri.ttf"), ("Corps-G", "calibrib.ttf"),
                     ("Corps-I", "calibrii.ttf"), ("Titre", "georgiab.ttf"),
                     ("Titre-I", "georgiai.ttf"), ("Sym", "ARIALUNI.TTF")]:
    pdfmetrics.registerFont(TTFont(nom, POLICES + fichier))
pdfmetrics.registerFontFamily("Corps", normal="Corps", bold="Corps-G",
                              italic="Corps-I", boldItalic="Corps-G")

# ---------------------------------------------------------------- couleurs
ENCRE = colors.HexColor("#1d2433")
BLEU = colors.HexColor("#1f4e79")
GRIS = colors.HexColor("#5b6472")
FILET = colors.HexColor("#c9cfd8")
FOND = colors.HexColor("#f3f5f8")
VERT, ORANGE, ROUGE = (colors.HexColor(c) for c in ("#2e7d32", "#c77700", "#b3261e"))
ETATS = {"FAIT": VERT, "PARTIEL": ORANGE, "À FAIRE": ROUGE, "À VALIDER": ORANGE}

# ---------------------------------------------------------------- styles
def style(nom, **k):
    base = dict(fontName="Corps", fontSize=10.5, leading=14, textColor=ENCRE,
                alignment=TA_LEFT)
    base.update(k)
    return ParagraphStyle(nom, **base)


S_TITRE = style("titre", fontName="Titre", fontSize=24, leading=29, textColor=BLEU)
S_SOUS = style("sous", fontName="Titre-I", fontSize=13, leading=17, textColor=GRIS)
S_H1 = style("h1", fontName="Titre", fontSize=14.5, leading=19, textColor=BLEU,
             spaceBefore=12, spaceAfter=5)
S_H2 = style("h2", fontName="Corps-G", fontSize=11.5, leading=15, spaceBefore=7,
             spaceAfter=2)
S_P = style("p", spaceAfter=5)
S_PUCE = style("puce", leftIndent=13, bulletIndent=2, spaceAfter=2.5)
S_CEL = style("cel", fontSize=9.5, leading=12)
S_CEL_G = style("celg", fontName="Corps-G", fontSize=9.5, leading=12)
S_ENTETE = style("ent", fontName="Corps-G", fontSize=9.5, leading=12,
                 textColor=colors.white)
S_CODE = style("code", fontName="Courier", fontSize=8.6, leading=11)
S_NOTE = style("note", fontName="Corps-I", fontSize=9.5, leading=12.5, textColor=GRIS)


def P(texte, s=S_P):
    return Paragraph(texte, s)


def puces(items):
    return [Paragraph(t, S_PUCE, bulletText="•") for t in items]


def badge(etat):
    """Cellule colorée : FAIT / PARTIEL / À FAIRE."""
    t = Table([[Paragraph(etat, style("b", fontName="Corps-G", fontSize=8.5,
                                      leading=10, textColor=colors.white))]],
              colWidths=[19 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), ETATS[etat]),
                           ("TOPPADDING", (0, 0), (-1, -1), 2),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                           ("LEFTPADDING", (0, 0), (-1, -1), 4)]))
    return t


def tableau(entetes, lignes, largeurs, code_cols=()):
    """Tableau à en-tête bleu ; les colonnes `code_cols` sont en Courier."""
    donnees = [[Paragraph(e, S_ENTETE) for e in entetes]]
    for ligne in lignes:
        rang = []
        for j, c in enumerate(ligne):
            if isinstance(c, str):
                c = Paragraph(c.replace(chr(10), "<br/>"), S_CODE if j in code_cols else
                              (S_CEL_G if j == 0 else S_CEL))
            rang.append(c)
        donnees.append(rang)
    t = Table(donnees, colWidths=[w * mm for w in largeurs], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLEU),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, FOND]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, FILET),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def encadre(contenu, fond=FOND, bord=BLEU):
    """Bloc encadré avec un filet à gauche (pour les messages importants)."""
    t = Table([[contenu]], colWidths=[170 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fond),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, bord),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9),
                           ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t


# ---------------------------------------------------------------- en-tête / pied
MEMBRES = ["MUTOMBO MUSAKA DIKONZO ENOCK", "NDALA MWENZE VICTOIRE",
           "MASANGU DYANGU HARMONY", "KATSHAK A KAPEND REBECCA",
           "TSHISHIJ MWAMBA MARIELLE"]


def decor(canvas, doc):
    canvas.saveState()
    largeur, hauteur = A4
    canvas.setFillColor(BLEU)
    canvas.rect(0, hauteur - 9 * mm, largeur, 9 * mm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont("Corps-G", 8.5)
    canvas.drawString(20 * mm, hauteur - 6 * mm,
                      "TP Télématique — Modem acoustique — Groupe G3")
    canvas.drawRightString(largeur - 20 * mm, hauteur - 6 * mm,
                           "Module 3 : ce qu'il faut rendre")
    canvas.setFillColor(GRIS)
    canvas.setFont("Corps", 8.5)
    canvas.drawString(20 * mm, 10 * mm,
                      "Université Nouveaux Horizons — Licence 3 IA — 2 décembre 2026")
    canvas.drawRightString(largeur - 20 * mm, 10 * mm, f"page {doc.page}")
    canvas.restoreState()


# ---------------------------------------------------------------- contenu
def contenu():
    h = []
    # --- page de garde condensée
    h += [Spacer(1, 4 * mm), P("Module 3 — Ce que le groupe G3 doit rendre", S_TITRE),
          Spacer(1, 2 * mm),
          P("Fiabiliser (ARQ), accélérer, mesurer le canal, valider entre groupes",
            S_SOUS), Spacer(1, 5 * mm)]
    membres = Table([[P("<b>Membres du groupe G3</b>", S_CEL)]] +
                    [[P(f"{i}.  {m}", S_CEL)] for i, m in enumerate(MEMBRES, 1)],
                    colWidths=[85 * mm])
    membres.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.8, BLEU),
                                 ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))
    fiche = Table([
        [P("<b>Périmètre</b>", S_CEL), P("Module 3 uniquement (modules 1 et 2 déjà rendus)", S_CEL)],
        [P("<b>Canal</b>", S_CEL), P("<b>Par l'air</b> : haut-parleur → micro, entre deux PC", S_CEL)],
        [P("<b>Fréquences G3</b>", S_CEL), P("f0 = 2 900 Hz, f1 = 3 100 Hz, 300 bauds", S_CEL)],
        [P("<b>Adresse</b>", S_CEL), P("0x13 · N = 64 octets par trame", S_CEL)],
        [P("<b>Code</b>", S_CEL), P("dossier livrables/module3_G3", S_CEL)],
        [P("<b>État au</b>", S_CEL), P("2 décembre 2026", S_CEL)],
    ], colWidths=[27 * mm, 58 * mm])
    fiche.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, FILET),
                               ("TOPPADDING", (0, 0), (-1, -1), 2.5),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))
    bloc = Table([[membres, fiche]], colWidths=[85 * mm, 85 * mm])
    bloc.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    h += [bloc, Spacer(1, 6 * mm)]

    h.append(encadre(P(
        "<b>Canal principal : l'air</b> (haut-parleur → micro, mode g3, 2 900 / 3 100 Hz) "
        "pour l'ARQ, la caractérisation et le fichier libre. Le <b>câble</b> sert à la "
        "mise au point et, selon les consignes du module 3, à l'option 1 200 bauds, à "
        "l'échange entre groupes et au fichier mystère de la séance 4.", S_P)))

    # --- 1. Travail technique
    h.append(P("1. Le travail technique demandé", S_H1))
    h.append(P("Source : diapositives du module 3, « Fiabiliser, accélérer, valider » "
               "(diapositives 4 à 10).", S_NOTE))
    h.append(Spacer(1, 2 * mm))
    h.append(tableau(
        ["Objectif", "État", "Ce qui existe, ce qui reste"],
        [["Fiabiliser : ARQ stop-and-wait semi-duplex", badge("FAIT"),
          "arq.py applique les 5 règles de la diapositive 6 : émettre (porteuse, "
          "séquence alternée, trame I), acquitter (ACK de longueur 0 avec N(R)), "
          "réémettre (NAK, ACK erroné ou 3 s), abandonner après 5 essais, ignorer "
          "les doublons. Signatures de l'annexe E respectées. <b>J6 à démontrer, "
          "sur câble puis par l'air.</b>"],
         ["Accélérer (option, sur câble)", badge("À VALIDER"),
          "Mode bell202 : 1 200 bauds, f1 = 1 200 Hz, f0 = 2 200 Hz (l'inverse de nos "
          "paires). <b>Reste</b> : mesurer la bande occupée dans Audacity et le TEB, "
          "comparer à 300 bauds, vérifier la voie 300–3 400 Hz. La FSK à 4 fréquences "
          "est traitée en théorie : D = n · R = 2 × 300 = 600 bit/s."],
         ["Caractériser le canal", badge("PARTIEL"),
          "Outils prêts : canal.py (bruit blanc, bande à −3 / −10 dB, S/B, Shannon) "
          "et teb.py (TEB sur la séquence de test). <b>Reste</b> : bande, S/B "
          "(5 s de silence, puis 5 s de signal) et TEB à 0,25 m, 0,5 m et 1 m."],
         ["Valider", badge("À FAIRE"),
          "Fichier libre de 2 Ko au plus <b>par l'air avec ARQ</b> (durée, TTD), "
          "puis <b>échange avec un autre groupe</b> en 1 070 / 1 270 Hz, sur câble "
          "ou par fichier WAV. SHA-256 comparés à chaque fois."]],
        [40, 22, 108]))

    # --- 2. Corrections techniques
    h.append(P("2. Les corrections techniques faites le 2 décembre", S_H1))
    h.append(P("Les essais par l'air du 1er décembre ont échoué : l'émetteur "
               "n'entendait jamais d'ACK. L'analyse a trouvé trois causes ; deux "
               "sont corrigées dans le code, la troisième relève des réglages du PC."))
    h.append(P("2.1 Le récepteur répondait NAK au bruit de la pièce", S_H2))
    h += puces([
        "<b>Constat</b> : le démodulateur acceptait une « porteuse » de 2 bits. "
        "Du simple bruit de pièce passait pour une porteuse <b>40 fois sur 40</b>, "
        "et le récepteur répondait NAK <b>37 fois sur 40</b>, en parlant pendant "
        "que la vraie trame arrivait.",
        "<b>Correction 1</b> (modem_fsk.py) : option porteuse_courte=False. On exige "
        "une vraie porteuse de 0,1 s ; nos trames en ont 0,3 s.",
        "<b>Correction 2</b> (arq.py, ressemble_trame) : un NAK n'est envoyé que "
        "si le morceau reçu ressemble à une trame G3 : déstuffing possible, nombre "
        "entier d'octets, taille plausible, adresse 0x13.",
        "<b>Vérification</b> : 0 faux NAK sur 40 avec du bruit seul. Une vraie trame "
        "abîmée déclenche toujours un NAK (9 fois sur 10 ; la 10<super>e</super> est "
        "rattrapée par le délai de 3 s).",
    ])
    h.append(P("2.2 Accélérer : la rapidité devient un paramètre", S_H2))
    h += puces([
        "moduler() et demoduler() prennent la rapidité R (300 ou 1 200 bauds) : "
        "160 échantillons par bit à 300 bauds, 40 à 1 200 bauds.",
        "Nouveau mode <b>bell202</b> dans arq.py et recevoir.py. Le TTD et "
        "l'efficacité sont calculés avec le vrai débit brut du mode.",
    ])
    h.append(P("2.3 L'écho et le micro (réglages, pas de code)", S_H2))
    h += puces([
        "Un bit dure 3,3 ms à 300 bauds. L'écho de la pièce, qui revient quelques "
        "millisecondes plus tard, déborde sur les bits suivants : c'est "
        "l'interférence entre symboles, qui augmente avec la distance.",
        "Le micro sous Windows captait très faiblement, probablement à cause de "
        "l'annulation d'écho et de la suppression de bruit. Il faut les désactiver "
        "(Paramètres son → Propriétés du micro → Améliorations audio : désactivées).",
    ])

    # --- 3. Jalons
    h.append(P("3. Les jalons et la validation", S_H1))
    h.append(tableau(
        ["Jalon", "À démontrer devant l'enseignant", "État"],
        [["J6", "Retransmission ARQ <b>provoquée</b>, sur câble puis <b>par l'air</b> : "
                "pendant un envoi, couper le son de l'émetteur ou masquer le micro. "
                "L'émetteur réémet après 3 s, puis le fichier arrive intact "
                "(SHA-256 identiques).", badge("À FAIRE")],
         ["Fichier libre", "Un fichier de 2 Ko au plus (image, CSV, archive) "
                "<b>par l'air avec ARQ</b> ; mesurer la durée totale et le "
                "TTD = bits utiles / durée.", badge("À FAIRE")],
         ["J7", "Échange avec un autre groupe en 1 070 / 1 270 Hz (mode bell), "
                "<b>sur câble ou par fichier WAV</b>, dans les deux sens ; "
                "SHA-256 identiques.", badge("À FAIRE")]],
        [22, 124, 24]))
    h.append(Spacer(1, 2 * mm))
    h.append(P("Aucun transfert n'est validé sans comparaison des SHA-256 de l'émetteur "
               "et du récepteur. Chacun des cinq membres doit savoir expliquer l'ARQ, "
               "le NAK, le délai de 3 s et le choix de Bell 202.", S_NOTE))

    # --- 4. Dossier final
    h.append(P("4. Le dossier final, à remettre avant la séance 4", S_H1))
    h.append(tableau(
        ["Élément", "État", "À faire"],
        [["Le dossier modem_G3/ complet", badge("PARTIEL"),
          "Code, tests, mesures (CSV, WAV, captures). Intégrer dans modem_G3 les "
          "corrections du module 3 (arq.py, modem_fsk.py, recevoir.py) et y ranger "
          "les mesures du module 3."],
         ["Le journal de laboratoire", badge("PARTIEL"),
          "Trois séances, visées, avec les <b>trois fiches de prédiction</b> "
          "(A1, A2, A3). Compléter les noms et les rôles ; noter l'heure de chaque "
          "mesure. La fiche A3 est remplie par chacun, seul, <b>avant</b> les "
          "mesures."],
         ["Synthèse et analyse", badge("PARTIEL"),
          "Le tableau de synthèse (ci-dessous) et l'analyse d'une page : écart à "
          "Shannon, moyens de s'en rapprocher, TEB qui explose par l'air malgré un "
          "bon S/B. Le plan et les explications sont prêts ; les chiffres viennent "
          "des mesures."],
         ["La déclaration d'usage de l'IA", badge("PARTIEL"),
          "Annexe D : ce qui a été demandé, repris, vérifié. Avec l'erreur de l'IA "
          "détectée et corrigée (exemple ci-dessous)."],
         ["Le support de présentation", badge("À FAIRE"),
          "8 à 10 diapositives : architecture, choix techniques, courbes, théorie "
          "contre mesure, difficultés, usage de l'IA."]],
        [44, 22, 104]))
    h.append(Spacer(1, 3 * mm))
    h.append(encadre(P(
        "<b>Erreur de l'IA détectée et corrigée</b> (2 décembre). En corrigeant les "
        "faux NAK, l'IA a écrit dans decoder_octets une branche "
        "<font face='Courier'>else: trames.append(t)</font> qui ajoutait "
        "<font face='Courier'>None</font> à la liste des trames chaque fois qu'un "
        "morceau de bruit était ignoré. Le test « trame abîmée → NAK » a donné "
        "0 sur 10, ce qui a révélé l'erreur. Après correction : 9 sur 10, et les "
        "transferts de fichiers redonnent des SHA-256 identiques.", S_P),
        fond=colors.HexColor("#fff7e6"), bord=ORANGE))

    # tableau de synthèse vierge (diapositive 9)
    vide = ["", "", "", "", ""]
    h.append(KeepTogether([
        P("Tableau de synthèse à compléter (diapositive 9)", S_H2),
        tableau(["Canal", "Rapidité (bauds)", "S/B mesuré (dB)", "TEB",
                 "Débit utile (bit/s)", "Shannon (bit/s)"],
                [["Fichier WAV"] + vide, ["Câble jack"] + vide,
                 ["Air 0,5 m"] + vide, ["Air 1 m"] + vide],
                [30, 26, 28, 24, 31, 31]),
    ]))

    # --- 5. Mesures
    h.append(P("5. Les mesures à faire (et à noter avec l'heure)", S_H1))
    h.append(P("PC A = émetteur, PC B = récepteur. Commandes lancées depuis le dossier "
               "du code.", S_NOTE))
    h.append(Spacer(1, 2 * mm))
    h.append(tableau(
        ["Mesure", "Commandes", "À noter"],
        [["Bande passante (air)",
          "A : py canal.py jouer mesures/bruit_blanc.wav\n"
          "B : py recevoir.py --micro 8 g3 --sortie mesures/air_bruit_50cm.wav\n"
          "B : py canal.py bande mesures/air_bruit_50cm.wav",
          "bande à −3 et −10 dB, distance, volume"],
         ["Rapport S/B (air)",
          "B : 5 s de silence, puis 5 s de signal G3\n"
          "py canal.py sb mesures/air_silence.wav mesures/air_signal.wav",
          "S/B en dB, toute la bande et 2 600–3 400 Hz"],
         ["TEB à 0,25 / 0,5 / 1 m",
          "py teb.py creer g3\n"
          "A : py canal.py jouer mesures/sequence_test.wav\n"
          "B : py recevoir.py --micro 45 g3 --sortie mesures/air_50cm.wav\n"
          "B : py teb.py canal mesures/air_50cm.wav g3",
          "TEB pour chaque distance"],
         ["Shannon",
          "py canal.py shannon &lt;B mesurée&gt; &lt;S/B mesuré&gt;",
          "à comparer au débit utile"],
         ["J6 et fichier libre",
          "B : py arq.py recevoir g3\nA : py arq.py envoyer &lt;fichier ≤ 2 Ko&gt; g3",
          "émissions, réémissions, durée, TTD, SHA-256"],
         ["Option 1 200 bauds (câble)",
          "B : py arq.py recevoir bell202\nA : py arq.py envoyer tests/texte.txt bell202",
          "bande (Audacity), TEB, TTD contre 300 bauds"],
         ["J7 (câble ou WAV)",
          "py arq.py recevoir bell\npy arq.py envoyer &lt;fichier&gt; bell",
          "SHA-256 des deux côtés"]],
        [32, 96, 42], code_cols=(1,)))
    h.append(P("Conseils pour réussir par l'air", S_H2))
    h += puces([
        "Commencer à 25 cm, haut-parleur tourné vers le micro, puis passer à 0,5 m "
        "et 1 m en notant à partir d'où ça échoue.",
        "Pièce calme, porte fermée ; éviter les murs nus et les tables vides tout "
        "près (écho). Un tissu ou un livre derrière les PC aide.",
        "Désactiver les améliorations audio du micro sous Windows ; volume de "
        "l'émetteur à 70–80 %, sans saturer (niveau max affiché &lt; 0,99).",
        "Toujours lancer le récepteur en premier.",
    ])

    # --- 6. Séance 4 et barème
    h.append(KeepTogether([
        P("6. La séance 4 et l'évaluation", S_H1),
        tableau(["Temps", "Épreuve", "Contenu"],
                [["10 min", "Exposé", "Architecture, choix techniques, courbes de mesure, "
                  "théorie contre mesure, difficultés, usage de l'IA. "
                  "<b>Tous les membres prennent la parole.</b>"],
                 ["7 min", "Démonstration", "Fichier mystère (1 Ko au plus) transmis sur "
                  "câble, par l'air en bonus ; SHA-256 comparés."],
                 ["8 min", "Questions", "Une modification du modem en direct, et une "
                  "question individuelle tirée au sort, sans notes."]],
                [20, 30, 120]),
        Spacer(1, 2 * mm),
        P("Barème sur 100 : réalisation technique 25 · mesures et analyse 30 · journal "
          "et IA 15 · présentation 10 · note individuelle 20. Interdit : toute "
          "bibliothèque de modem toute faite et l'appel de minimodem depuis le "
          "programme (notre code n'en utilise aucun).", S_NOTE),
    ]))

    # --- 7. Liste de contrôle
    case = "<font name='Sym' size='13'>☐</font>"
    h.append(KeepTogether([
        P("7. Liste de contrôle avant de rendre", S_H1),
        tableau(["", "Élément", "Responsable", "Date"],
                [[case, "Cinq fiches A3 remplies individuellement", "", ""],
                 [case, "J6 réussi sur câble puis par l'air", "", ""],
                 [case, "Fichier libre (≤ 2 Ko) par l'air, TTD noté", "", ""],
                 [case, "Bande, S/B et TEB à 0,25 / 0,5 / 1 m enregistrés", "", ""],
                 [case, "Tableau de synthèse et analyse d'une page", "", ""],
                 [case, "Option 1 200 bauds sur câble (si le temps le permet)", "", ""],
                 [case, "J7 réussi avec un autre groupe", "", ""],
                 [case, "Journal des 3 séances visé, avec les 3 fiches", "", ""],
                 [case, "Déclaration d'IA avec l'erreur détectée", "", ""],
                 [case, "Présentation de 8 à 10 diapositives", "", ""],
                 [case, "Dossier modem_G3/ complet, relu et testé", "", ""]],
                [10, 100, 38, 22]),
    ]))
    # --- 9. Signatures : chaque membre atteste avoir relu le document
    signatures = tableau(["Membre du groupe G3", "Fiche A3 rendue", "Signature"],
                         [[m, "", ""] for m in MEMBRES], [80, 35, 55])
    signatures.setStyle(TableStyle([("TOPPADDING", (0, 1), (-1, -1), 11),
                                    ("BOTTOMPADDING", (0, 1), (-1, -1), 11)]))
    h.append(KeepTogether([
        P("8. Relu et approuvé par les membres du groupe", S_H1),
        P("Chaque membre signe après avoir relu ce document et vérifié qu'il sait "
          "expliquer la partie technique du module 3.", S_NOTE),
        Spacer(1, 2 * mm), signatures]))
    return h


def fabriquer():
    doc = SimpleDocTemplate(SORTIE, pagesize=A4, leftMargin=20 * mm,
                            rightMargin=20 * mm, topMargin=17 * mm,
                            bottomMargin=17 * mm,
                            title="Module 3 — Groupe G3 — À rendre",
                            author="Groupe G3 — UNH")
    doc.build(contenu(), onFirstPage=decor, onLaterPages=decor)
    print(f"PDF écrit : {SORTIE}")


if __name__ == "__main__":
    fabriquer()
