import io
import sys
import urllib.request
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
ASSETS = ICI / "assets"
SITE = "https://portfolio-bubulle2206-idkst6.freebuff.site"
FICHIERS = {
    "thumb-paradox.webp": "projets/paradox.webp",
    "thumb-arka.webp": "projets/arka.webp",
    "thumb-rust.png": "projets/rustlib.png",
}


def telecharger(source):
    requete = urllib.request.Request(f"{SITE}/{source}", headers={"User-Agent": "profil-images"})
    try:
        with urllib.request.urlopen(requete, timeout=30) as reponse:
            contenu = reponse.read()
    except Exception as erreur:
        sys.exit(f"téléchargement impossible : {source} ({erreur})")
    if not contenu:
        sys.exit(f"fichier vide : {source}")
    return contenu


def ranger(cible, contenu):
    chemin = ASSETS / cible
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_bytes(contenu)
    print(f"{cible} : {len(contenu)} octets")


def principal():
    for source, cible in FICHIERS.items():
        ranger(cible, telecharger(source))
    skin = telecharger("skin.png")
    try:
        from PIL import Image
    except ImportError:
        ranger("skin.png", skin)
        return
    image = Image.open(io.BytesIO(skin)).convert("RGBA")
    image.thumbnail((220, 480))
    tampon = io.BytesIO()
    image.save(tampon, "WEBP", quality=82, method=6)
    ranger("skin.webp", tampon.getvalue())


principal()
