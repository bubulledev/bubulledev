import sys
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
SORTIE = ICI / "assets" / "projets"
SITE = "https://portfolio-bubulle2206-idkst6.freebuff.site"
FICHIERS = {
    "thumb-paradox.webp": "paradox.webp",
    "thumb-arka.webp": "arka.webp",
    "thumb-rust.png": "rustlib.png",
}


def principal():
    SORTIE.mkdir(parents=True, exist_ok=True)
    for source, cible in FICHIERS.items():
        requete = urllib.request.Request(f"{SITE}/{source}", headers={"User-Agent": "profil-images"})
        try:
            with urllib.request.urlopen(requete, timeout=30) as reponse:
                contenu = reponse.read()
        except Exception as erreur:
            sys.exit(f"téléchargement impossible : {source} ({erreur})")
        if not contenu:
            sys.exit(f"fichier vide : {source}")
        (SORTIE / cible).write_bytes(contenu)
        print(f"{cible} : {len(contenu)} octets")


principal()
