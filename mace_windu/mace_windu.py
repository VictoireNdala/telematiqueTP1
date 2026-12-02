"""mace_windu.py — rendre une machine opérationnelle pour le modem acoustique G3.

À lancer sur la machine qui reçoit le dossier modem_G3 (Windows, macOS ou Linux).
Le programme vérifie tout, dans l'ordre, et répare ce qu'il peut :
  1. Python (version 3.9 ou plus)
  2. Le dossier modem_G3 : fichiers présents, pas d'erreur de syntaxe
  3. Les bibliothèques numpy, scipy, matplotlib, sounddevice (installation proposée)
  4. Le code sans son : CRC, trames, modulation puis démodulation FSK
  5. La carte son : haut-parleur, micro (muet ? autorisation ?), essai par l'air
  6. Un rapport écrit dans mace_windu/rapports/

Usage (depuis le dossier modem_G3) :
  python mace_windu/mace_windu.py               diagnostic complet, guidé
  python mace_windu/mace_windu.py --oui         installe sans demander, sans questions
  python mace_windu/mace_windu.py --sans-son    saute les essais audio
  python mace_windu/mace_windu.py tonalite g3 20   émet f0/f1 pendant 20 s (réglage)
  python mace_windu/mace_windu.py niveau g3 20     vu-mètre : ce que le micro entend
Option : --dossier CHEMIN si modem_G3 n'est pas le dossier parent de mace_windu.
Sous Windows, remplacer « python » par « py » si « python » ouvre le Microsoft Store.

Seule la bibliothèque standard est utilisée au démarrage : le programme
fonctionne donc même sur une machine où rien n'est encore installé.
"""

import contextlib
import datetime
import importlib
import io
import os
import pathlib
import platform
import subprocess
import sys
import tempfile
import wave

HERE = pathlib.Path(__file__).resolve().parent
# (nom à importer, nom pour pip)
LIBRARIES = [("numpy", "numpy"), ("scipy", "scipy"),
             ("matplotlib", "matplotlib"), ("sounddevice", "sounddevice")]
REQUIRED_FILES = ["crc.py", "source.py", "trame.py", "modem_fsk.py",
                  "emettre.py", "recevoir.py", "arq.py"]
MESSAGE = b"Bonjour du groupe G3 !"
FE = 48000                       # Hz, identique à modem_fsk.FE
REPORT = []                      # lignes du bilan : (étape, statut, détail)
OPTIONS = {"oui": False, "sans_son": False, "interactif": True}


# ════════════════════════════════════════════════════════════════════
# Outils d'affichage et de dialogue
# ════════════════════════════════════════════════════════════════════

def noter(step: str, status: str, detail: str = "") -> None:
    """Affiche le résultat d'une étape et l'ajoute au bilan.
    status : "OK", "ATTENTION" ou "ECHEC"."""
    marks = {"OK": "[ OK ]", "ATTENTION": "[ !! ]", "ECHEC": "[ XX ]"}
    print(f"  {marks[status]} {step}" + (f" : {detail}" if detail else ""))
    REPORT.append((step, status, detail))


def titre(text: str) -> None:
    """Titre de section."""
    print(f"\n=== {text} " + "=" * max(0, 60 - len(text)))


def demander(question: str, default: bool = True) -> bool:
    """Question oui/non. Sans terminal interactif (ou avec --oui) : la réponse par défaut."""
    if OPTIONS["oui"] or not OPTIONS["interactif"]:
        return default
    suffix = " [O/n] " if default else " [o/N] "
    try:
        answer = input(question + suffix).strip().lower()
    except EOFError:
        return default
    return default if not answer else answer.startswith(("o", "y"))


def attendre(text: str) -> None:
    """Pause avant une action que l'utilisateur doit préparer (sauf mode --oui)."""
    if OPTIONS["oui"] or not OPTIONS["interactif"]:
        return
    try:
        input(text + " (Entrée pour continuer) ")
    except EOFError:
        pass


def commande_python() -> str:
    """Commande à taper pour lancer Python sur cette machine (pour les conseils)."""
    if platform.system() == "Windows":
        return "py"
    return "python3" if pathlib.Path(sys.executable).name.startswith("python3") else "python"


# ════════════════════════════════════════════════════════════════════
# 1 et 2 — Python et dossier modem_G3
# ════════════════════════════════════════════════════════════════════

def verifier_python() -> bool:
    """Python 3.9 au minimum (numpy 2 et random.randbytes l'exigent)."""
    titre("1. Python")
    version = ".".join(map(str, sys.version_info[:3]))
    print(f"  {sys.executable}")
    print(f"  système : {platform.system()} {platform.release()} ({platform.machine()})")
    if sys.version_info < (3, 9):
        noter("Python", "ECHEC", f"version {version}, il faut 3.9 ou plus "
              "(https://www.python.org/downloads/)")
        return False
    noter("Python", "OK", version)
    return True


def trouver_dossier(args: list) -> pathlib.Path:
    """Cherche modem_G3 : --dossier, puis le parent de mace_windu, puis le dossier courant."""
    candidates = []
    if "--dossier" in args and args.index("--dossier") + 1 < len(args):
        candidates.append(pathlib.Path(args[args.index("--dossier") + 1]))
    candidates += [HERE.parent, pathlib.Path.cwd()]
    for folder in candidates:
        if (folder / "modem_fsk.py").is_file():
            return folder.resolve()
    return None


def verifier_dossier(folder) -> bool:
    """Fichiers indispensables présents, et aucune erreur de syntaxe dans les .py."""
    titre("2. Dossier modem_G3")
    if folder is None:
        noter("Dossier modem_G3", "ECHEC", "introuvable : placez mace_windu dans "
              "modem_G3, ou lancez avec --dossier CHEMIN")
        return False
    print(f"  {folder}")
    missing = [name for name in REQUIRED_FILES if not (folder / name).is_file()]
    if missing:
        noter("Fichiers du projet", "ECHEC", "manquants : " + ", ".join(missing))
    else:
        noter("Fichiers du projet", "OK", f"{len(REQUIRED_FILES)} fichiers présents")
    broken = []
    for path in sorted(folder.glob("*.py")):
        try:
            # compile() relit le fichier sans l'exécuter : détecte une faute de frappe
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        except (SyntaxError, UnicodeDecodeError) as exc:
            broken.append(f"{path.name} ligne {getattr(exc, 'lineno', '?')}")
    if broken:
        noter("Syntaxe des .py", "ECHEC", "erreur dans " + ", ".join(broken))
    else:
        noter("Syntaxe des .py", "OK", "aucune erreur")
    return not missing and not broken


# ════════════════════════════════════════════════════════════════════
# 3 — Bibliothèques
# ════════════════════════════════════════════════════════════════════

def importer(name: str):
    """Tente d'importer un module ; renvoie (module, message d'erreur)."""
    try:
        return importlib.import_module(name), ""
    except ImportError as exc:
        return None, str(exc)
    except OSError as exc:
        # cas typique : sounddevice installé mais bibliothèque PortAudio absente
        return None, f"PortAudio introuvable ({exc})"


def aide_portaudio() -> str:
    """Conseil d'installation de PortAudio selon le système."""
    system = platform.system()
    if system == "Linux":
        return "sudo apt install libportaudio2   (ou : sudo dnf install portaudio)"
    if system == "Darwin":
        return "brew install portaudio, puis relancer"
    return "réinstaller sounddevice : py -m pip install --force-reinstall sounddevice"


def verifier_bibliotheques() -> list:
    """Affiche la version de chaque bibliothèque ; renvoie les noms pip manquants."""
    missing = []
    for module_name, pip_name in LIBRARIES:
        module, error = importer(module_name)
        if module is not None:
            noter(module_name, "OK", getattr(module, "__version__", "version inconnue"))
        elif error.startswith("PortAudio"):
            noter(module_name, "ECHEC", f"{error} -> {aide_portaudio()}")
        else:
            noter(module_name, "ECHEC", "absente")
            missing.append(pip_name)
    return missing


def assurer_pip() -> bool:
    """Vérifie que pip existe ; sinon tente de l'installer avec ensurepip."""
    check = subprocess.run([sys.executable, "-m", "pip", "--version"],
                           capture_output=True, text=True)
    if check.returncode == 0:
        return True
    print("  pip absent : tentative avec ensurepip...")
    fix = subprocess.run([sys.executable, "-m", "ensurepip", "--upgrade"])
    return fix.returncode == 0


def pip_installer(packages: list) -> bool:
    """pip install ; en cas de refus de droits, réessaie avec --user."""
    base = [sys.executable, "-m", "pip", "install", *packages]
    print("  " + " ".join(base[2:]))
    result = subprocess.run(base, capture_output=True, text=True)
    if result.returncode == 0:
        return True
    errors = result.stderr + result.stdout
    if "externally-managed-environment" in errors:
        # Python du système (Debian, Ubuntu, Homebrew) : pip y est bloqué volontairement
        venv = pathlib.Path.home() / "venv_modem"
        print("  Python du système protégé : utilisez un environnement virtuel :\n"
              f"    python3 -m venv {venv}\n"
              f"    {venv / 'bin' / 'python'} mace_windu/mace_windu.py")
        return False
    print("  échec, nouvel essai avec --user...")
    retry = subprocess.run(base + ["--user"], capture_output=True, text=True)
    if retry.returncode != 0:
        print("  " + (retry.stderr or retry.stdout).strip().splitlines()[-1])
    return retry.returncode == 0


def installer_bibliotheques() -> None:
    """Étape 3 complète : constat, installation proposée, nouveau constat."""
    titre("3. Bibliothèques")
    missing = verifier_bibliotheques()
    if not missing:
        return
    if not demander(f"Installer {', '.join(missing)} maintenant ?"):
        print(f"  à faire plus tard : {commande_python()} -m pip install {' '.join(missing)}")
        return
    if not assurer_pip() or not pip_installer(missing):
        noter("Installation", "ECHEC", "voir les messages ci-dessus")
        return
    importlib.invalidate_caches()      # pour voir les paquets tout juste installés
    REPORT[:] = [r for r in REPORT if r[0] not in dict(LIBRARIES)]
    print("  nouvelle vérification :")
    if verifier_bibliotheques():
        print("  relancez le programme : certains paquets ne sont visibles qu'au redémarrage")


# ════════════════════════════════════════════════════════════════════
# 4 — Le code, sans son
# ════════════════════════════════════════════════════════════════════

def demoduler_silencieux(signal, f0, f1) -> bytes:
    """Appelle modem_fsk.demoduler en masquant ses avertissements de bits de stop."""
    import modem_fsk
    with contextlib.redirect_stdout(io.StringIO()):
        return modem_fsk.demoduler(signal, FE, f0, f1)


def tester_code(folder) -> bool:
    """CRC (jalon J1), boucle locale des trames (J2), FSK en mémoire, sans son."""
    titre("4. Le code, sans son")
    ok = True
    try:
        import crc, trame, modem_fsk
        value = crc.crc16(b"123456789")
        noter("CRC-16 de 123456789", "OK" if value == 0x29B1 else "ECHEC", f"0x{value:04X}")
        with tempfile.TemporaryDirectory() as tmp:
            source_file = folder / "tests" / "texte.txt"
            received = trame.bits_vers_fichier(trame.fichier_vers_bits(str(source_file)), tmp)
            same = trame.sha256(str(source_file)) == trame.sha256(received)
        noter("Boucle locale texte.txt", "OK" if same else "ECHEC",
              "SHA-256 identiques" if same else "SHA-256 différents")
        for mode, (f0, f1) in (("g3", modem_fsk.AIR_G3), ("bell", modem_fsk.BELL103)):
            signal = modem_fsk.moduler(trame.coder_8n1(MESSAGE), f0, f1)
            back = demoduler_silencieux(signal, f0, f1)
            noter(f"FSK {mode} en mémoire", "OK" if back == MESSAGE else "ECHEC",
                  f"{f0}/{f1} Hz, reçu {back[:24]!r}")
            ok = ok and back == MESSAGE
    except Exception as exc:
        noter("Code du projet", "ECHEC", f"{type(exc).__name__} : {exc}")
        return False
    return ok


# ════════════════════════════════════════════════════════════════════
# 5 — Carte son
# ════════════════════════════════════════════════════════════════════

def aide_micro() -> str:
    """Où autoriser et régler le micro selon le système."""
    system = platform.system()
    if system == "Darwin":
        return ("Réglages Système > Confidentialité et sécurité > Microphone : autoriser "
                "Terminal / VS Code ; Réglages > Son > Entrée : bon micro, volume haut, "
                "« Isolement de la voix » désactivé")
    if system == "Windows":
        return ("Paramètres > Confidentialité > Microphone : autoriser les applications de "
                "bureau ; Paramètres > Son > Entrée : bon micro, volume 80-100 %, "
                "Améliorations désactivées")
    return "pavucontrol ou alsamixer : micro non muet, bon périphérique d'entrée"


def niveaux(samples) -> tuple:
    """(crête, efficace) d'un enregistrement."""
    import numpy as np
    return float(np.max(np.abs(samples))), float(np.sqrt(np.mean(samples ** 2)))


def sauver_wav(name: str, samples) -> pathlib.Path:
    """Garde un enregistrement dans mace_windu/enregistrements/ pour l'analyser."""
    import numpy as np
    folder = HERE / "enregistrements"
    folder.mkdir(exist_ok=True)
    path = folder / name
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FE)
        w.writeframes((np.clip(samples, -1, 1) * 32767).astype(np.int16).tobytes())
    return path


def verifier_peripheriques(sd) -> bool:
    """Une entrée et une sortie audio par défaut doivent exister."""
    try:
        input_dev = sd.query_devices(kind="input")
        output_dev = sd.query_devices(kind="output")
    except Exception as exc:
        noter("Périphériques audio", "ECHEC", f"aucun micro ou haut-parleur ({exc})")
        return False
    noter("Sortie par défaut", "OK", output_dev["name"])
    noter("Entrée par défaut", "OK", input_dev["name"])
    print("  (une carte son USB ou un casque change ces choix : vérifiez qu'ils sont les bons)")
    return True


def tester_haut_parleur(sd) -> None:
    """Joue 1 s de tonalité à 1 kHz et demande si elle a été entendue."""
    import numpy as np
    t = np.arange(FE) / FE
    tone = (0.3 * np.sin(2 * np.pi * 1000 * t)).astype(np.float32)
    attendre("Test du haut-parleur : une tonalité de 1 s va être jouée.")
    try:
        sd.play(tone, FE)
        sd.wait()
    except Exception as exc:
        noter("Haut-parleur", "ECHEC", str(exc))
        return
    if OPTIONS["oui"] or not OPTIONS["interactif"]:
        noter("Haut-parleur", "ATTENTION", "tonalité jouée, écoute non confirmée (--oui)")
    elif demander("Avez-vous entendu la tonalité ?"):
        noter("Haut-parleur", "OK", "tonalité entendue")
    else:
        noter("Haut-parleur", "ECHEC", "volume coupé ou mauvaise sortie par défaut")


def enregistrer(sd, seconds: float):
    """Enregistre `seconds` secondes au micro par défaut ; renvoie un tableau mono."""
    data = sd.rec(int(seconds * FE), samplerate=FE, channels=1, dtype="float32")
    sd.wait()
    return data[:, 0].astype(float)


def tester_micro(sd) -> float:
    """Bruit de fond (2 s) puis voix (3 s) : détecte micro muet, refusé ou mal choisi.
    Renvoie la crête du bruit de fond (0 si l'essai a échoué)."""
    attendre("Test du micro : restez silencieux 2 s.")
    try:
        silence = enregistrer(sd, 2)
    except Exception as exc:
        noter("Micro", "ECHEC", f"enregistrement impossible ({exc}) -> {aide_micro()}")
        return 0.0
    peak, rms = niveaux(silence)
    if peak < 1e-4:
        noter("Micro (silence)", "ECHEC", f"signal nul : micro muet ou non autorisé -> {aide_micro()}")
        return 0.0
    noter("Micro (silence)", "OK", f"bruit de fond : crête {peak:.3f}, efficace {rms:.4f}")
    if OPTIONS["oui"] or not OPTIONS["interactif"]:
        return peak
    attendre("Maintenant, parlez ou tapez dans les mains pendant 3 s, juste après Entrée.")
    voice_peak, _ = niveaux(enregistrer(sd, 3))
    if voice_peak > 3 * peak and voice_peak > 0.02:
        noter("Micro (voix)", "OK", f"crête {voice_peak:.3f} (le micro réagit)")
    else:
        noter("Micro (voix)", "ECHEC", f"crête {voice_peak:.3f} : le micro n'entend presque "
              f"rien -> {aide_micro()}")
    return peak


def tester_air_local(sd) -> None:
    """Émet le message FSK g3 par le haut-parleur ET l'enregistre en même temps
    par le micro de la même machine : premier essai réel de propagation par l'air."""
    import numpy as np
    import modem_fsk, trame
    f0, f1 = modem_fsk.AIR_G3
    signal = modem_fsk.moduler(trame.coder_8n1(MESSAGE), f0, f1)
    margin = np.zeros(int(0.5 * FE))
    out = np.concatenate([margin, signal, margin]).astype(np.float32)
    attendre("Essai par l'air sur cette machine : le message g3 va être joué et "
             "enregistré en même temps.")
    try:
        recorded = sd.playrec(out, samplerate=FE, channels=1, dtype="float32")
        sd.wait()
    except Exception as exc:
        noter("Essai par l'air (même machine)", "ECHEC", str(exc))
        return
    recorded = recorded[:, 0].astype(float)
    path = sauver_wav("air_meme_machine.wav", recorded)
    peak, _ = niveaux(recorded)
    try:
        back = demoduler_silencieux(recorded, f0, f1)
    except ValueError:
        back = b""
    analyser_air(back, peak, bande_utile(recorded, f0, f1), path)


def bande_utile(samples, f0: float, f1: float) -> float:
    """Part de la puissance reçue située autour de f0 et f1 (0 à 1)."""
    import numpy as np
    spectrum = np.abs(np.fft.rfft(samples)) ** 2
    freqs = np.fft.rfftfreq(len(samples), 1 / FE)
    band = (freqs > min(f0, f1) - 150) & (freqs < max(f0, f1) + 150)
    total = spectrum[freqs > 50].sum()
    return float(spectrum[band].sum() / total) if total > 0 else 0.0


def analyser_air(back: bytes, peak: float, share: float, path) -> None:
    """Verdict de l'essai par l'air, avec la cause la plus probable en cas d'échec."""
    detail = f"crête {peak:.2f}, part du signal FSK {share:.0%}, WAV : {path.name}"
    if back == MESSAGE:
        noter("Essai par l'air (même machine)", "OK", f"message reçu intact ; {detail}")
    elif peak >= 0.99:
        noter("Essai par l'air (même machine)", "ATTENTION",
              f"signal saturé : baissez le volume ; {detail}")
    elif share < 0.2:
        noter("Essai par l'air (même machine)", "ATTENTION",
              "le micro n'entend presque pas le haut-parleur (volume trop bas, ou "
              f"annulation d'écho du système) ; {detail}")
    else:
        noter("Essai par l'air (même machine)", "ATTENTION",
              "son reçu mais message abîmé (écho de la pièce, distance) ; "
              f"{detail}")
    if back != MESSAGE:
        print("    Normal sur beaucoup de machines : faites le vrai test avec deux PC "
              "(voir le bilan).")


def tester_son() -> None:
    """Étape 5 : périphériques, haut-parleur, micro, essai par l'air."""
    titre("5. Carte son")
    if OPTIONS["sans_son"]:
        noter("Carte son", "ATTENTION", "essais audio sautés (--sans-son)")
        return
    sd, error = importer("sounddevice")
    if sd is None:
        noter("Carte son", "ECHEC", f"sounddevice indisponible : {error}")
        return
    if not verifier_peripheriques(sd):
        return
    tester_haut_parleur(sd)
    if tester_micro(sd) > 0:
        tester_air_local(sd)


# ════════════════════════════════════════════════════════════════════
# Outils de réglage pour le test à deux PC : tonalite et niveau
# ════════════════════════════════════════════════════════════════════

def frequences(args: list) -> tuple:
    """(f0, f1) selon le mode lu dans les arguments (g3 par défaut)."""
    return (1070, 1270) if "bell" in args else (2900, 3100)


def duree(args: list, default: float) -> float:
    """Premier argument numérique, sinon la durée par défaut."""
    for arg in args:
        try:
            return float(arg)
        except ValueError:
            continue
    return default


def commande_tonalite(args: list) -> None:
    """Émet f0 et f1 en alternance (0,5 s chacune) : sert à placer les PC et
    régler le volume pendant que l'autre PC lance « niveau »."""
    import numpy as np
    import sounddevice as sd
    f0, f1 = frequences(args)
    seconds = duree(args, 20)
    t = np.arange(int(seconds * FE))
    # fréquence instantanée alternée, phase cumulée : pas de clic au changement
    freq = np.where((t // (FE // 2)) % 2 == 0, f0, f1)
    signal = 0.5 * np.sin(2 * np.pi * np.cumsum(freq) / FE)
    print(f"Émission de {f0} / {f1} Hz en alternance pendant {seconds:.0f} s "
          "(Ctrl+C pour arrêter)...")
    try:
        sd.play(signal.astype(np.float32), FE)
        sd.wait()
    except KeyboardInterrupt:
        sd.stop()
    print("Fin de la tonalité.")


def ligne_niveau(block, f0: float, f1: float) -> str:
    """Une ligne de vu-mètre : crête, barre, part du signal FSK, verdict."""
    peak, _ = niveaux(block)
    share = bande_utile(block, f0, f1)
    bar = "#" * int(min(peak, 1) * 30)
    if peak >= 0.95:
        verdict = "SATURÉ : baissez le volume"
    elif peak < 0.05:
        verdict = "trop faible : rapprochez ou montez le volume"
    elif share < 0.5:
        verdict = "on entend surtout du bruit"
    else:
        verdict = "BON réglage"
    return f"  crête {peak:4.2f} |{bar:<30s}| signal FSK {share:4.0%}  {verdict}"


def commande_niveau(args: list) -> None:
    """Vu-mètre en direct : ce que le micro reçoit, 4 fois par seconde."""
    import numpy as np
    import sounddevice as sd
    f0, f1 = frequences(args)
    seconds = duree(args, 20)
    block = FE // 4
    print(f"Écoute de {f0} / {f1} Hz pendant {seconds:.0f} s. Visez une crête entre "
          "0,2 et 0,6 et « BON réglage ». (Ctrl+C pour arrêter)")
    try:
        with sd.InputStream(samplerate=FE, channels=1, dtype="float32") as stream:
            for _ in range(int(seconds * 4)):
                data, _ = stream.read(block)
                print("\r" + ligne_niveau(data[:, 0].astype(float), f0, f1), end="", flush=True)
    except KeyboardInterrupt:
        pass
    except Exception as exc:
        print(f"\nMicro inaccessible : {exc}\n{aide_micro()}")
    print()


# ════════════════════════════════════════════════════════════════════
# 6 — Bilan
# ════════════════════════════════════════════════════════════════════

def conseils() -> str:
    """Commandes du test à deux PC, adaptées à cette machine."""
    py = commande_python()
    return (f"Test à deux PC (terminaux ouverts dans modem_G3) :\n"
            f"  Réglage   PC qui émet  : {py} mace_windu/mace_windu.py tonalite g3 30\n"
            f"            PC qui reçoit: {py} mace_windu/mace_windu.py niveau g3 30\n"
            f"  Message   PC qui reçoit: {py} recevoir.py --micro 10 g3\n"
            f"            PC qui émet  : {py} emettre.py \"Bonjour du groupe G3 !\" g3\n"
            f"  Fichier   PC qui reçoit: {py} arq.py recevoir g3\n"
            f"            PC qui émet  : {py} arq.py envoyer tests/texte.txt g3\n"
            f"Par l'air : 10 à 30 cm, crête 0,2 à 0,6. Au-delà, l'écho de la pièce\n"
            f"abîme les bits : utilisez alors un câble jack et le mode bell.")


def bilan() -> int:
    """Affiche le bilan, l'écrit dans mace_windu/rapports/ ; code 1 si un échec."""
    titre("6. Bilan")
    failures = [r for r in REPORT if r[1] == "ECHEC"]
    warnings = [r for r in REPORT if r[1] == "ATTENTION"]
    for step, status, detail in failures + warnings:
        print(f"  {status:9s} {step} : {detail}")
    verdict = ("MACHINE PRÊTE" if not failures else
               f"MACHINE PAS PRÊTE : {len(failures)} problème(s) à régler")
    print(f"\n  {verdict}" + (f" ({len(warnings)} point(s) à surveiller)" if warnings else ""))
    print("\n" + conseils())
    folder = HERE / "rapports"
    folder.mkdir(exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    path = folder / f"rapport_{stamp}.txt"
    lines = [f"mace_windu — {stamp} — {platform.system()} {platform.release()}",
             f"Python : {sys.executable}", ""]
    lines += [f"{status:9s} {step} : {detail}" for step, status, detail in REPORT]
    lines += ["", verdict, "", conseils()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nRapport écrit : {path}")
    return 1 if failures else 0


# ════════════════════════════════════════════════════════════════════
# Point d'entrée
# ════════════════════════════════════════════════════════════════════

def preparer_console() -> None:
    """Accents lisibles dans les consoles Windows (cp1252)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(args: list) -> int:
    """Diagnostic complet, ou commandes de réglage tonalite / niveau."""
    preparer_console()
    OPTIONS["oui"] = "--oui" in args
    OPTIONS["sans_son"] = "--sans-son" in args
    OPTIONS["interactif"] = sys.stdin is not None and sys.stdin.isatty()
    folder = trouver_dossier(args)
    if folder is not None:
        sys.path.insert(0, str(folder))     # pour importer modem_fsk, trame, crc...
        os.chdir(folder)                    # les scripts du projet attendent ce dossier
    if args and args[0] in ("tonalite", "niveau"):
        command = commande_tonalite if args[0] == "tonalite" else commande_niveau
        command(args[1:])
        return 0
    print("mace_windu — préparation de la machine pour le modem acoustique G3")
    if verifier_python() and verifier_dossier(folder):
        installer_bibliotheques()
        # le code sans son n'a besoin que de numpy et scipy ; sounddevice est
        # vérifié à part, dans l'étape 5
        if importer("numpy")[0] is not None and importer("scipy")[0] is not None:
            tester_code(folder)
            tester_son()
        else:
            noter("Essais du code", "ECHEC", "impossibles sans numpy et scipy")
    return bilan()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
