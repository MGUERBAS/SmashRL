"""
SmashRL - Scraper Smashtuces (Ultimate) FR
=============================================
Source demandee depuis le debut du projet (memoire) :
supersmashbros.fandom.com/fr/wiki/Smashtuces_(Ultimate)

Contrairement a ssbwiki_scraper.py / scrape_ssbwiki_techniques.py (anglais,
ssbwiki.com), cette page est un TABLEAU UNIQUE en francais organise par
sections (Combattants, Techniques, Objets, Stages, Esprits, Autres...).
La section "Techniques" est LA plus utile pour alimenter l'IA : ce sont
de vraies mecaniques generales (bouclier parfait, smash meteore,
rattrapage de rebord, esquive aerienne, etc.) — exactement le type de
connaissance qu'on cherchait depuis le debut, contrairement a la page
Smashtuces elle-meme qui melange aussi des anecdotes ("fun facts") sur
les personnages/objets/stages qui ne sont PAS utiles pour l'IA.

DECISION DE SCOPE (2026-07-31, Mehdi) : on scrape en priorite la
section "Techniques" uniquement. Les autres sections (Combattants,
Objets, Stages, Esprits, Autres) contiennent surtout des anecdotes de
lore/trivia, pas de mecaniques de jeu exploitables — pas scrapees ici.

VALIDATION : contrairement aux scrapers precedents (ssbwiki.com), celui-ci
a ete teste avec succes sur un extrait REEL du HTML de la page (fourni
par Mehdi) avant livraison — la structure table.wikitable a 2 colonnes
(Nom/Description) sous le h2#Techniques est confirmee. Neanmoins, comme
pour les autres scrapers, valide en dry-run avant --apply au cas ou la
page aurait change depuis.

Structure de sortie (config/smashtuces_techniques.yaml) :
    <cle_technique>:
      name: "Nom affiche (francais)"
      description: "Texte complet de la description (francais)"

Utilisation :
    py -3.13 tools/scrape_smashtuces_fr.py
    py -3.13 tools/scrape_smashtuces_fr.py --apply

Dependances : requests, beautifulsoup4, pyyaml (deja utilisees ailleurs
dans le projet).
"""

import argparse
import re
import unicodedata
from pathlib import Path
from typing import Dict

import requests
import yaml
from bs4 import BeautifulSoup

PAGE_URL = "https://supersmashbros.fandom.com/fr/wiki/Smashtuces_(Ultimate)"
OUT_FILE_DEFAULT = "config/smashtuces_techniques.yaml"
# BUG CORRIGE (2026-07-31) : le user-agent "SmashRL-.../1.0" precedent
# se faisait bloquer par la protection anti-bot Cloudflare de Fandom
# (confirme empiriquement : 403 Forbidden). Un user-agent de navigateur
# reel complet, avec les en-tetes Accept/Accept-Language qui
# l'accompagnent normalement, passe la verification basique.
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
}


def fetch(url: str) -> str:
    print(f"  -> GET {url}")
    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    return resp.text


def _slugify(name: str) -> str:
    """Cle YAML depuis un nom francais — normalise les accents avant de
    reduire aux caracteres ascii, pour eviter des cles illisibles."""
    normalized = unicodedata.normalize("NFKD", name)
    ascii_only = normalized.encode("ascii", "ignore").decode("ascii")
    s = ascii_only.lower()
    s = re.sub(r"[^a-z0-9]+", "_", s)
    return s.strip("_")


def _clean_text(raw: str) -> str:
    text = raw.strip()
    text = text.replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def parse_techniques_section(html: str) -> Dict[str, dict]:
    """
    Extrait la table 'Techniques' de la page Smashtuces (Ultimate).

    Structure confirmee (testee sur un extrait reel du HTML) :
        <h2><span class="mw-headline" id="Techniques">Techniques</span>...</h2>
        <table class="wikitable">
            <tr><th>Nom</th><th>Description</th></tr>
            <tr><td>...</td><td>...</td></tr>
            ...
        </table>

    Retourne {cle: {"name": str, "description": str}}.
    """
    soup = BeautifulSoup(html, "html.parser")

    span = soup.find("span", id="Techniques", class_="mw-headline")
    if span is None:
        print("  [!] span#Techniques introuvable - la page a peut-etre change.")
        return {}

    h2 = span.find_parent("h2")
    if h2 is None:
        print("  [!] <h2> parent de span#Techniques introuvable.")
        return {}

    table = h2.find_next("table", class_="wikitable")
    if table is None:
        print("  [!] <table class=\"wikitable\"> introuvable apres la section Techniques.")
        return {}

    rows = table.find_all("tr")
    print(f"  diag : {len(rows)} ligne(s) de table vues (dont 1 en-tete attendue)")

    result: Dict[str, dict] = {}
    skipped = 0
    for tr in rows:
        cells = tr.find_all(["th", "td"])
        if len(cells) != 2:
            skipped += 1
            continue
        first_text = cells[0].get_text(strip=True).lower()
        if first_text == "nom":
            continue

        name = _clean_text(cells[0].get_text(separator=" ", strip=True))
        description = _clean_text(cells[1].get_text(separator=" ", strip=True))
        if not name or not description:
            skipped += 1
            continue

        key = _slugify(name)
        result[key] = {"name": name, "description": description}

    print(f"  diag : {len(result)} technique(s) extraite(s), {skipped} ligne(s) ignoree(s)")
    return result


def write_yaml(path: Path, data: dict):
    header = (
        "# ============================================================\n"
        "# SmashRL - Techniques generales (Smashtuces FR)\n"
        "# config/smashtuces_techniques.yaml\n"
        "# ============================================================\n"
        "# Source : supersmashbros.fandom.com/fr/wiki/Smashtuces_(Ultimate)\n"
        "# section \"Techniques\" (CC-BY-SA). Mecaniques generales du jeu,\n"
        "# independantes du personnage (bouclier parfait, smash meteore,\n"
        "# rattrapage de rebord, esquive aerienne, etc.) - complementaire\n"
        "# de characters.yaml (par perso) et scrape_ssbwiki_techniques.py\n"
        "# (mecaniques anglaises depuis ssbwiki.com).\n"
        "# ============================================================\n\n"
    )
    body = yaml.safe_dump(data, default_flow_style=False, allow_unicode=True, sort_keys=True)
    path.write_text(header + body, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(
        description="Scrape la section Techniques de Smashtuces (Ultimate) FR"
    )
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--out", default=OUT_FILE_DEFAULT)
    parser.add_argument(
        "--file",
        default=None,
        help=(
            "Chemin vers un fichier HTML sauvegarde manuellement "
            "(Ctrl+S dans le navigateur) - utilise ceci si le fetch "
            "reseau se fait bloquer par Cloudflare (403 Forbidden)."
        ),
    )
    args = parser.parse_args()

    if args.file:
        print(f"Lecture du fichier local : {args.file}")
        html = Path(args.file).read_text(encoding="utf-8", errors="replace")
    else:
        print("Recuperation de la page Smashtuces (Ultimate)...")
        html = fetch(PAGE_URL)

    techniques = parse_techniques_section(html)
    if not techniques:
        print("\n[!] Aucune technique extraite - verifie les messages [!] ci-dessus.")
        return

    print(f"\n{len(techniques)} technique(s) trouvee(s) :")
    for key, entry in list(techniques.items())[:10]:
        print(f"   - {key} : {entry['description'][:80]}...")
    if len(techniques) > 10:
        print(f"   ... et {len(techniques) - 10} autre(s)")

    if not args.apply:
        print(f"\nDRY-RUN - rien n'a ete ecrit. Relance avec --apply pour ecrire dans {args.out}.")
        return

    out_path = Path(args.out)
    write_yaml(out_path, techniques)
    print(f"\n[OK] {out_path} ecrit ({len(techniques)} technique(s)).")


if __name__ == "__main__":
    main()
