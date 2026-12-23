import base64
import json
import re
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ICI = Path(__file__).resolve().parent.parent
SORTIE = ICI / "assets"
ICONES = ICI / "outils" / "icons"
FOND = "#070b1a"
FOND2 = "#03040b"
BORD = "#1b2550"
TEXTE = "#f2f5ff"
GRIS = "#8b97bd"
BLEU = "#4f7dff"
BLEU_CLAIR = "#8fb6ff"
VIOLET = "#9a6bff"
CYAN = "#6fe0ff"
SANS = "Sora, Inter, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

PHRASES = [
    "Développeur Minecraft",
    "Mods Fabric en Java 21",
    "Interfaces dessinées en jeu",
    "Rust, JNI et Godot",
]

LOGOS = [
    ("openjdk", "#f89820"), ("rust", "#dea584"), ("godotengine", "#8fb6ff"), ("opengl", "#6fe0ff"),
    ("html5", "#e34c26"), ("css", "#9a6bff"), ("javascript", "#f1e05a"), ("git", "#f05032"),
    ("github", "#f2f5ff"), ("intellijidea", "#c9a6ff"), ("gradle", "#5fe0a8"),
]

DOUCE = "0.22 1 0.36 1"


def nombre(valeur):
    return f"{valeur:.2f}".rstrip("0").rstrip(".")


def luminance(couleur):
    canaux = [int(couleur[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lineaires = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in canaux]
    return 0.2126 * lineaires[0] + 0.7152 * lineaires[1] + 0.0722 * lineaires[2]


def lisible(couleur):
    if luminance(couleur) >= 0.08:
        return couleur
    canaux = [int(couleur[i:i + 2], 16) for i in (1, 3, 5)]
    if max(canaux) - min(canaux) < 24:
        return TEXTE
    return "#" + "".join(f"{round(c + (255 - c) * 0.45):02x}" for c in canaux)


def temps_de_frappe(longueur, debut, creneau, frappe, effacement, chasse):
    moments = [(debut + i * frappe / longueur, i * chasse) for i in range(1, longueur + 1)]
    fin = debut + creneau - 0.25
    moments += [(fin - effacement + i * effacement / longueur, (longueur - i) * chasse) for i in range(1, longueur + 1)]
    return moments


def animation_discrete(attribut, moments, cycle, depart):
    points = [(0.0, depart)] + [(t / cycle, v) for t, v in moments]
    temps = ";".join(f"{t:.4f}" for t, _ in points)
    valeurs = ";".join(nombre(v) for _, v in points)
    return f'<animate attributeName="{attribut}" dur="{nombre(cycle)}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{temps}" values="{valeurs}"/>'


def skin():
    fichier, type_image = None, ""
    for nom, type_candidat in (("skin.webp", "image/webp"), ("skin.png", "image/png")):
        candidat = SORTIE / nom
        if candidat.exists():
            fichier, type_image = candidat, type_candidat
            break
    if fichier is None:
        return ""
    donnees = base64.b64encode(fichier.read_bytes()).decode("ascii")
    return (
        '<g class="flotte">'
        '<rect x="716" y="58" width="128" height="226" rx="24" fill="url(#verre2)" stroke="#243060"/>'
        '<rect x="716.5" y="58.5" width="127" height="108" rx="23.5" fill="#ffffff" opacity="0.05"/>'
        f'<image href="data:{type_image};base64,{donnees}" x="730" y="63" width="100" height="217" preserveAspectRatio="xMidYMid meet"/>'
        '</g>'
    )


def entete():
    largeur, hauteur = 900, 300
    taille, chasse = 22, 13.2
    x0, ligne = 64, 242
    creneau, frappe, effacement = 4.2, 1.4, 0.5
    cycle = creneau * len(PHRASES)
    decoupes, textes, curseur = [], [], []
    for numero, phrase in enumerate(PHRASES):
        moments = temps_de_frappe(len(phrase), numero * creneau, creneau, frappe, effacement, chasse)
        curseur += [(t, x0 + v) for t, v in moments]
        decoupes.append(
            f'<clipPath id="frappe{numero}"><rect x="{x0 + 26}" y="{ligne - taille}" height="{taille * 1.5}" width="0">'
            + animation_discrete("width", moments, cycle, 0)
            + "</rect></clipPath>"
        )
        textes.append(
            f'<text x="{x0 + 26}" y="{ligne}" font-family="{MONO}" font-size="{taille}" fill="{TEXTE}" '
            f'textLength="{nombre(len(phrase) * chasse)}" lengthAdjust="spacingAndGlyphs" clip-path="url(#frappe{numero})">{escape(phrase)}</text>'
        )
    curseur.sort()
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{largeur}" height="{hauteur}" viewBox="0 0 {largeur} {hauteur}" role="img" aria-label="Bubulle2206 : {escape(", ".join(PHRASES))}">
<title>Bubulle2206</title>
<style>
.monte {{ animation: monte 0.9s cubic-bezier(0.22, 1, 0.36, 1) both; }}
.apres {{ animation-delay: 0.25s; }}
.curseur {{ animation: clignote 1.05s steps(1) infinite; }}
.flotte {{ animation: flotte 6s ease-in-out infinite; }}
@keyframes monte {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes clignote {{ 50% {{ opacity: 0; }} }}
@keyframes flotte {{ 50% {{ transform: translateY(-6px); }} }}
@media (prefers-reduced-motion: reduce) {{ .monte, .curseur, .flotte {{ animation: none; }} }}
</style>
<defs>
<linearGradient id="fond" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="{FOND}"/><stop offset="1" stop-color="{FOND2}"/></linearGradient>
<radialGradient id="lueur1" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{BLEU}" stop-opacity="0.55"/><stop offset="1" stop-color="{BLEU}" stop-opacity="0"/></radialGradient>
<radialGradient id="lueur2" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0.5"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<radialGradient id="lueur3" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{CYAN}" stop-opacity="0.28"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<linearGradient id="titre" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="{TEXTE}"/><stop offset="0.6" stop-color="{BLEU_CLAIR}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<linearGradient id="verre" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.1"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<linearGradient id="verre2" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#8fb6ff" stop-opacity="0.28"/><stop offset="1" stop-color="#9a6bff" stop-opacity="0.12"/></linearGradient>
<pattern id="points" width="26" height="26" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#26325e"/></pattern>
<linearGradient id="fondu" x1="0" x2="1" y1="0" y2="0"><stop offset="0.45" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>
<mask id="masque"><rect width="{largeur}" height="{hauteur}" fill="url(#fondu)"/></mask>
<clipPath id="carte"><rect width="{largeur}" height="{hauteur}" rx="24"/></clipPath>
{"".join(decoupes)}
</defs>
<g clip-path="url(#carte)">
<rect width="{largeur}" height="{hauteur}" fill="url(#fond)"/>
<rect width="{largeur}" height="{hauteur}" fill="url(#points)" mask="url(#masque)"/>
<circle cx="120" cy="40" r="300" fill="url(#lueur1)"/>
<circle cx="790" cy="270" r="280" fill="url(#lueur2)"/>
<circle cx="690" cy="10" r="170" fill="url(#lueur3)"/>
<rect width="{largeur}" height="{hauteur}" fill="url(#verre)"/>
</g>
<rect x="0.5" y="0.5" width="{largeur - 1}" height="{hauteur - 1}" rx="23.5" fill="none" stroke="{BORD}"/>
<rect x="1.5" y="1.5" width="{largeur - 3}" height="70" rx="22.5" fill="#ffffff" opacity="0.025"/>
<circle cx="{largeur - 150}" cy="44" r="5" fill="{CYAN}"/>
<text x="{largeur - 44}" y="49" text-anchor="end" font-family="{MONO}" font-size="14" fill="{GRIS}">github.com/bubulledev</text>
{skin()}
<g class="monte">
<text x="60" y="176" font-family="{SANS}" font-size="86" font-weight="800" letter-spacing="-3" fill="url(#titre)" textLength="486" lengthAdjust="spacingAndGlyphs">Bubulle2206</text>
</g>
<g class="monte apres">
<text x="{x0}" y="{ligne}" font-family="{MONO}" font-size="{taille}" font-weight="700" fill="{BLEU}">&gt;</text>
{"".join(textes)}
<rect class="curseur" x="{x0 + 26}" y="{ligne - 18}" width="11" height="23" rx="2" fill="{BLEU_CLAIR}">{animation_discrete("x", [(t, x + 26) for t, x in curseur], cycle, x0 + 26)}</rect>
</g>
</svg>
'''


def langages():
    donnees = json.loads((ICI / "langages.json").read_text(encoding="utf-8"))
    liste = [(langage["nom"], langage["part"], langage["couleur"]) for langage in donnees["langages"]]
    jour = "/".join(reversed(donnees["date"].split("-")))
    largeur, marge = 900, 40
    plein = largeur - 2 * marge
    haut, pas, piste_x = 104, 32, 210
    piste = largeur - marge - 70 - piste_x
    hauteur = haut + pas * len(liste) + 44
    plus_grand = max(part for _, part, _ in liste)
    total = sum(part for _, part, _ in liste)
    segments, lignes, x = [], [], marge
    for rang, (nom, part, couleur) in enumerate(liste):
        couleur = lisible(couleur)
        large = plein * part / total
        segments.append(
            f'<rect x="{nombre(x)}" y="44" height="14" width="0" fill="{couleur}">'
            f'<animate attributeName="width" from="0" to="{nombre(large)}" begin="{nombre(0.1 + rang * 0.09)}s" dur="0.45s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="{DOUCE}"/></rect>'
        )
        x += large
        y = haut + rang * pas
        barre = piste * part / plus_grand
        debut = 0.5 + rang * 0.08
        lignes.append(
            f'<circle cx="{marge + 6}" cy="{y - 5}" r="5" fill="{couleur}"/>'
            f'<text x="{marge + 22}" y="{y}" font-family="{SANS}" font-size="15" fill="{TEXTE}">{escape(nom)}</text>'
            f'<rect x="{piste_x}" y="{y - 9}" width="{piste}" height="8" rx="4" fill="#121a36"/>'
            f'<rect x="{piste_x}" y="{y - 9}" width="0" height="8" rx="4" fill="{couleur}">'
            f'<animate attributeName="width" from="0" to="{nombre(barre)}" begin="{nombre(debut)}s" dur="1.1s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="{DOUCE}"/></rect>'
            f'<text x="{largeur - marge}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="14" fill="{GRIS}" opacity="0">{nombre(part).replace(".", ",")} %'
            f'<animate attributeName="opacity" from="0" to="1" begin="{nombre(debut + 0.6)}s" dur="0.4s" fill="freeze"/></text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{largeur}" height="{hauteur}" viewBox="0 0 {largeur} {hauteur}" role="img" aria-label="Langages : {escape(", ".join(f"{n} {nombre(p)} %" for n, p, _ in liste))}">
<title>Langages</title>
<defs>
<linearGradient id="fond" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="{FOND}"/><stop offset="1" stop-color="{FOND2}"/></linearGradient>
<linearGradient id="verre" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.07"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<radialGradient id="lueur" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{BLEU}" stop-opacity="0.32"/><stop offset="1" stop-color="{BLEU}" stop-opacity="0"/></radialGradient>
<clipPath id="bande"><rect x="{marge}" y="44" width="{plein}" height="14" rx="7"/></clipPath>
<clipPath id="carte"><rect width="{largeur}" height="{hauteur}" rx="24"/></clipPath>
</defs>
<g clip-path="url(#carte)">
<rect width="{largeur}" height="{hauteur}" fill="url(#fond)"/>
<circle cx="120" cy="0" r="260" fill="url(#lueur)"/>
<rect width="{largeur}" height="{hauteur}" fill="url(#verre)"/>
</g>
<rect x="0.5" y="0.5" width="{largeur - 1}" height="{hauteur - 1}" rx="23.5" fill="none" stroke="{BORD}"/>
<rect x="{marge}" y="44" width="{plein}" height="14" rx="7" fill="#121a36"/>
<g clip-path="url(#bande)">{"".join(segments)}</g>
{"".join(lignes)}
<text x="{largeur - marge}" y="{hauteur - 22}" text-anchor="end" font-family="{MONO}" font-size="12" fill="#5b6890">{donnees["projets"]} projets | mis à jour le {jour}</text>
</svg>
'''


def icone(slug):
    fichier = ICONES / f"{slug}.svg"
    if not fichier.exists():
        ICONES.mkdir(parents=True, exist_ok=True)
        requete = urllib.request.Request(f"https://cdn.simpleicons.org/{slug}/ffffff", headers={"User-Agent": "profil-stack"})
        with urllib.request.urlopen(requete, timeout=30) as reponse:
            fichier.write_bytes(reponse.read())
    return fichier.read_text(encoding="utf-8")


def logos():
    tuile, ecart, haut = 64, 16, 20
    pas = tuile + ecart
    longueur = pas * len(LOGOS)
    largeur, hauteur = 900, tuile + 2 * haut
    tuiles = []
    for rang, (slug, couleur) in enumerate(LOGOS):
        source = icone(slug)
        titre = re.search(r"<title>(.*?)</title>", source).group(1)
        trace = re.search(r'<path d="([^"]+)"', source).group(1)
        x = rang * pas
        tuiles.append(
            f'<g transform="translate({x} {haut})"><title>{titre}</title>'
            f'<rect width="{tuile}" height="{tuile}" rx="18" fill="#0b1024" stroke="{BORD}"/>'
            f'<rect x="0.5" y="0.5" width="{tuile - 1}" height="{tuile / 2}" rx="17.5" fill="#ffffff" opacity="0.04"/>'
            f'<path transform="translate(16 16) scale(1.3333)" fill="{lisible(couleur)}" d="{trace}"/></g>'
        )
    rangee = "".join(tuiles)
    noms = ", ".join(slug for slug, _ in LOGOS)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{largeur}" height="{hauteur}" viewBox="0 0 {largeur} {hauteur}" role="img" aria-label="Technologies : {escape(noms)}">
<title>Ma stack</title>
<style>
.defile {{ animation: defile {len(LOGOS) * 2}s linear infinite; }}
@keyframes defile {{ to {{ transform: translateX(-{longueur}px); }} }}
@media (prefers-reduced-motion: reduce) {{ .defile {{ animation: none; }} }}
</style>
<defs>
<linearGradient id="bords" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#000"/><stop offset="0.08" stop-color="#fff"/><stop offset="0.92" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="fondu"><rect width="{largeur}" height="{hauteur}" fill="url(#bords)"/></mask>
<g id="tuiles">{rangee}</g>
</defs>
<g mask="url(#fondu)"><g class="defile"><use href="#tuiles"/><use href="#tuiles" x="{longueur}"/></g></g>
</svg>
'''


def principal():
    SORTIE.mkdir(exist_ok=True)
    if sys.argv[1:] == ["langages"]:
        (SORTIE / "langages.svg").write_text(langages(), encoding="utf-8")
    elif sys.argv[1:] == ["tout"]:
        (SORTIE / "entete.svg").write_text(entete(), encoding="utf-8")
        (SORTIE / "langages.svg").write_text(langages(), encoding="utf-8")
        (SORTIE / "stack.svg").write_text(logos(), encoding="utf-8")
    else:
        sys.exit("usage : python3 outils/fabriquer.py langages | tout")


principal()
