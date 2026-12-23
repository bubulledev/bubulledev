import datetime
import json
import math
import sys
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ICI = Path(__file__).resolve().parent.parent
FICHIER = ICI / "langages.json"
UTILISATEUR = "bubulledev"
API = "https://api.github.com"
AFFICHES = 9
REGROUPES = {
    "Shell": "Shell", "PowerShell": "Shell", "Batchfile": "Shell",
    "SQL": "Shell", "PLpgSQL": "Shell", "TSQL": "Shell",
}
COULEURS = {
    "Java": "#b07219", "Rust": "#dea584", "JavaScript": "#f1e05a", "HTML": "#e34c26",
    "CSS": "#663399", "SCSS": "#c6538c", "GDScript": "#355570", "GLSL": "#5686a5",
    "Python": "#3572a5", "Lua": "#000080", "Shell": "#89e051", "C": "#555555",
    "C++": "#f34b7d", "C#": "#178600", "Kotlin": "#a97bff", "TypeScript": "#3178c6",
    "Autres": "#5a6478",
}


def demander(chemin):
    requete = urllib.request.Request(API + chemin, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profil-langages",
    })
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        return json.load(reponse)


def depots():
    trouves, page = [], 1
    while True:
        lot = demander(f"/users/{UTILISATEUR}/repos?per_page=100&page={page}")
        trouves += [d["full_name"] for d in lot if not d["fork"] and d["name"].lower() != UTILISATEUR.lower()]
        if len(lot) < 100:
            return trouves
        page += 1


def parts():
    cumul, comptes, poids_total = {}, 0, 0.0
    for nom in depots():
        octets = demander(f"/repos/{nom}/languages")
        total = sum(octets.values())
        if not total:
            continue
        comptes += 1
        poids = math.sqrt(total)
        poids_total += poids
        for langage, taille in octets.items():
            groupe = REGROUPES.get(langage, langage)
            cumul[groupe] = cumul.get(groupe, 0) + poids * taille / total
    if not comptes:
        sys.exit("aucun projet avec du code lisible")
    classes = sorted(((nom, 100 * somme / poids_total) for nom, somme in cumul.items()), key=lambda paire: -paire[1])
    gardes = classes[:AFFICHES]
    reste = sum(part for _, part in classes[AFFICHES:])
    if reste >= 0.05:
        gardes.append(("Autres", reste))
    arrondis = [[nom, round(part, 1)] for nom, part in gardes]
    arrondis[0][1] = round(arrondis[0][1] + 100 - sum(part for _, part in arrondis), 1)
    return comptes, [{"nom": nom, "part": part, "couleur": COULEURS.get(nom, "#8a8a8a")} for nom, part in arrondis]


def principal():
    ancien = json.loads(FICHIER.read_text()) if FICHIER.exists() else {}
    projets, langages = parts()
    if ancien.get("projets") == projets and ancien.get("langages") == langages:
        print(f"{projets} projets, rien de changé")
        return
    try:
        fuseau = ZoneInfo("Europe/Paris")
    except Exception:
        fuseau = datetime.timezone(datetime.timedelta(hours=1))
    jour = datetime.datetime.now(fuseau).date().isoformat()
    FICHIER.write_text(json.dumps({"date": jour, "projets": projets, "langages": langages}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{projets} projets, pourcentages mis à jour")


principal()
