"""
SmashRL - Scraper techniques SmashWiki
==========================================
Complète ssbwiki_scraper.py (notes stratégiques PAR PERSO) avec les
mécaniques de TECHNIQUES générales — wavedash, DI/SDI, perfect pivot,
ledge trapping, shield drop, etc. Source : Category:Techniques_(SSBU)
sur ssbwiki.com (115 pages confirmées, licence CC-BY-SA 4.0).

STOCKAGE SÉPARÉ de characters.yaml (décision de conception, 2026-07-31) :
une technique comme "wavedash" n'appartient à AUCUN personnage en
particulier — la ranger dans characters.yaml forcerait un choix arbitraire
d'où la mettre, ou une duplication sur 90 profils. Écrit à la place dans
config/techniques.yaml, structure :

    <technique_key>:
      name: "Wavedash"
      description: "..." (2-3 premières phrases de la page)
      character_specific: []   # vide = universel, sinon liste de clés
                                # characters.yaml si la technique est
                                # propre à un perso (ex: le waveshine
                                # historique de Fox/Falco en Melee — à
                                # confirmer si un équivalent existe en
                                # Ultimate, pas garanti par ce scraper)

Détection character_specific : lecture des LIENS DE CATÉGORIE en bas de
page (div.mw-normal-catlinks côté MediaWiki, convention standard) — si
un des liens correspond à un nom de personnage connu (résolu contre
characters.yaml comme le fait ssbwiki_scraper.py), la technique est
taguée. Sinon elle reste universelle.

⚠️ MÊME AVERTISSEMENT que ssbwiki_scraper.py : sélecteurs basés sur les
conventions MediaWiki standard, PAS validés sur du HTML réel inspecté
(contrainte d'outil). Valide en dry-run avec --technique avant --all.

Utilisation :
    py -3.13 tools/scrape_ssbwiki_techniques.py --technique wavedash
    py -3.13 tools/scrape_ssbwiki_techniques.py --technique wavedash --apply
    py -3.13 tools/scrape_ssbwiki_techniques.py --all --apply

Dépendances : requests, beautifulsoup4, pyyaml (déjà utilisées ailleurs
dans le projet).
"""

import argparse
import re
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from urllib.parse import urlparse, unquote

import requests
import yaml
from bs4 import BeautifulSoup

TECHNIQUES_CATEGORY_URL = "https://www.ssbwiki.com/Category:Techniques_(SSBU)"
CHARACTERS_FILE_DEFAULT = "config/characters.yaml"
TECHNIQUES_FILE_DEFAULT = "config/techniques.yaml"
USER_AGENT = "SmashRL-CharacterKnowledgeScraper/1.0 (usage personnel, projet non commercial, CC-BY-SA respectée)"


def fetch(url: str) -> str:
    print(f"  → GET {url}")
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
    resp.raise_for_status()
    return resp.text


# ------------------------------------------------------------------ #
#  1. Liste des techniques — même pattern que scrape_roster() dans     #
#     ssbwiki_scraper.py (div#mw-pages, confirmé fonctionnel : 89/98   #
#     pages correctement listées lors du scraping du roster perso).    #
# ------------------------------------------------------------------ #

def scrape_technique_list(html: str) -> Dict[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    result: Dict[str, str] = {}

    pages_div = soup.find("div", id="mw-pages")
    if pages_div is None:
        print("  ⚠️  <div id=\"mw-pages\"> introuvable — repli sur un scan complet des liens.")
        pages_div = soup

    for a in pages_div.find_all("a", href=True):
        href = a["href"]
        parsed = urlparse(href)
        if parsed.netloc and "ssbwiki.com" not in parsed.netloc:
            continue
        path = unquote(parsed.path).lstrip("/")
        if not path or path.startswith(("Category:", "Special:", "File:", "Template:")):
            continue
        display_name = a.get_text(strip=True)
        if not display_name:
            continue
        result[display_name] = path

    print(f"  {len(result)} technique(s) trouvée(s).")
    return result


def _technique_key(display_name: str) -> str:
    """Clé YAML pour techniques.yaml — même normalisation que le reste
    du projet (minuscule, espaces/ponctuation -> underscore)."""
    s = display_name.lower()
    s = re.sub(r"[.\u2019'()]", "", s)
    s = re.sub(r"[^a-z0-9]+", "_", s)
    return s.strip("_")


# ------------------------------------------------------------------ #
#  2. Page technique — paragraphe d'intro + tags de catégorie          #
# ------------------------------------------------------------------ #

def _first_sentences(text: str, max_sentences: int = 3) -> str:
    text = text.strip()
    if not text:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", text)
    return " ".join(parts[:max_sentences]).strip()


def parse_technique_page(html: str, known_character_names: Set[str]) -> Tuple[str, List[str]]:
    """
    Retourne (description, character_specific_keys).

    description : 2-3 premières phrases des paragraphes d'intro (avant
    le premier <h2>) — définition + usage de base de la technique.

    character_specific_keys : clés characters.yaml détectées parmi les
    liens de catégorie en bas de page (div.mw-normal-catlinks,
    convention MediaWiki standard). Liste vide = technique universelle.
    """
    soup = BeautifulSoup(html, "html.parser")

    candidates = soup.find_all("div", class_="mw-parser-output")
    print(f"   ↳ diag : {len(candidates)} élément(s) avec class=\"mw-parser-output\" trouvé(s)")

    content = None
    used_fallback = False
    if candidates:
        # BUG POTENTIEL CORRIGÉ (2026-07-31) : soup.find() (singulier)
        # prend le PREMIER élément ayant cette classe dans l'ordre du
        # DOM — si un widget/template annexe (nav, aperçu, infobox
        # partagée) porte la même classe avant le vrai corps d'article,
        # on se retrouvait à parser un élément quasi vide (0 <p>,
        # confirmé empiriquement : "Wavedash" a donné 0 paragraphe
        # partout alors que la page a clairement du texte). Fix : parmi
        # TOUS les candidats, prendre celui qui a le PLUS de <p> — le
        # vrai corps d'article en a forcément plusieurs, un widget
        # annexe n'en a généralement aucun ou très peu.
        content = max(candidates, key=lambda c: len(c.find_all("p")))
        print(f"   ↳ diag : candidat retenu a {len(content.find_all('p'))} <p> (toute profondeur)")

    if content is None:
        content = soup.find("div", id="mw-content-text")
        used_fallback = True

    description = ""
    if content is not None:
        direct_children = content.find_all(["p", "h2"], recursive=False)
        print(f"   ↳ diag : contenu trouvé ({'repli mw-content-text' if used_fallback else 'mw-parser-output'}), "
              f"{len(direct_children)} <p>/<h2> en enfant direct")

        paragraphs = []
        for child in direct_children:
            if child.name == "h2":
                break
            text = child.get_text(separator=" ", strip=True)
            text = re.sub(r"\s+", " ", text)  # normalise espaces multiples résiduels
            if text:
                paragraphs.append(text)

        if not paragraphs:
            # Repli supplémentaire : certains thèmes wrappent le texte
            # dans un niveau de <div> intermédiaire avant les <p> —
            # on retente en cherchant TOUS les <p> du contenu (pas
            # seulement les enfants directs), en s'arrêtant au premier
            # h2 rencontré dans l'ORDRE DU DOCUMENT plutôt qu'en
            # ignorant la profondeur d'imbrication.
            print("   ↳ diag : 0 paragraphe en enfant direct — repli sur une recherche non-récursive stricte")
            all_tags = content.find_all(["p", "h2"])
            print(f"   ↳ diag : {len(all_tags)} <p>/<h2> trouvé(s) au total (toute profondeur)")
            for tag in all_tags:
                if tag.name == "h2":
                    break
                text = tag.get_text(separator=" ", strip=True)
                text = re.sub(r"\s+", " ", text)
                if text:
                    paragraphs.append(text)

        description = _first_sentences(" ".join(paragraphs))
    else:
        print("   ⚠️  Ni <div class=\"mw-parser-output\"> ni <div id=\"mw-content-text\"> trouvé — description vide.")

    character_specific: List[str] = []
    catlinks = soup.find("div", class_="mw-normal-catlinks")
    if catlinks is not None:
        for a in catlinks.find_all("a"):
            cat_text = a.get_text(strip=True)
            norm = re.sub(r"[^a-z0-9]+", "_", cat_text.lower()).strip("_")
            if norm in known_character_names:
                character_specific.append(norm)

    return description, character_specific


# ------------------------------------------------------------------ #
#  Fusion — fichier séparé, pas de header à préserver (nouveau fichier) #
# ------------------------------------------------------------------ #

def load_existing(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception as e:
        print(f"⚠️  Erreur de lecture de {path} : {e} — repart d'un dict vide.")
        return {}


def write_techniques(path: Path, data: dict):
    header = (
        "# ============================================================\n"
        "# SmashRL - Base de connaissances techniques (SmashWiki)\n"
        "# config/techniques.yaml\n"
        "# ============================================================\n"
        "# Généré par tools/scrape_ssbwiki_techniques.py depuis\n"
        "# ssbwiki.com (CC-BY-SA 4.0). Séparé de characters.yaml car ces\n"
        "# techniques ne sont pas attachées à un personnage précis, sauf\n"
        "# quand character_specific est renseigné.\n"
        "# ============================================================\n\n"
    )
    body = yaml.safe_dump(data, default_flow_style=False, allow_unicode=True, sort_keys=True)
    path.write_text(header + body, encoding="utf-8")


# ------------------------------------------------------------------ #
#  Point d'entrée                                                     #
# ------------------------------------------------------------------ #

def main():
    parser = argparse.ArgumentParser(description="Scrape Category:Techniques_(SSBU) sur ssbwiki.com")
    parser.add_argument("--technique", help="Clé d'une seule technique (validation avant --all), ex: wavedash")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--characters-file", default=CHARACTERS_FILE_DEFAULT)
    parser.add_argument("--out", default=TECHNIQUES_FILE_DEFAULT)
    parser.add_argument("--delay", type=float, default=1.0)
    args = parser.parse_args()

    if not args.technique and not args.all:
        print("❌ Précise --technique <clé> pour valider sur une seule page d'abord, ou --all pour tout.")
        sys.exit(1)

    characters_data = load_existing(Path(args.characters_file))
    known_character_names: Set[str] = set(characters_data.keys())
    if not known_character_names:
        print(f"⚠️  {args.characters_file} introuvable ou vide — la détection "
              f"character_specific ne pourra jamais matcher (pas bloquant).")

    out_path = Path(args.out)
    existing = load_existing(out_path)

    print("🔍 Récupération de la liste des techniques...")
    cat_html = fetch(TECHNIQUES_CATEGORY_URL)
    technique_list = scrape_technique_list(cat_html)

    if args.technique:
        match = None
        for display_name, page_title in technique_list.items():
            if _technique_key(display_name) == args.technique:
                match = (display_name, page_title)
                break
        if match is None:
            print(f"❌ Aucune technique résolue vers la clé '{args.technique}'.")
            sys.exit(1)
        targets = [match]
    else:
        targets = list(technique_list.items())

    merged = dict(existing)
    changelog = []

    for i, (display_name, page_title) in enumerate(targets):
        print(f"\n[{i+1}/{len(targets)}] {display_name}")
        key = _technique_key(display_name)
        url = f"https://www.ssbwiki.com/{page_title}"
        try:
            html = fetch(url)
        except Exception as e:
            print(f"   ❌ échec de récupération ({e})")
            continue

        description, char_specific = parse_technique_page(html, known_character_names)
        if not description:
            print("   ⚠️  aucune description extraite — page ignorée.")
            continue

        entry = {
            "name": display_name,
            "description": description,
            "character_specific": sorted(char_specific),
        }
        if merged.get(key) != entry:
            merged[key] = entry
            changelog.append(f"{key} : {'universel' if not char_specific else 'spécifique à ' + ','.join(char_specific)}")
            print(f"   ↳ {entry['description'][:100]}...")
            if char_specific:
                print(f"   ↳ character_specific : {char_specific}")
        else:
            print("   ↳ identique à l'existant, rien à changer.")

        if i < len(targets) - 1:
            time.sleep(args.delay)

    print(f"\n📋 {len(changelog)} technique(s) ajoutée(s)/modifiée(s).")

    if not args.apply:
        print(f"\n💡 DRY-RUN — rien n'a été écrit. Relance avec --apply pour écrire dans {out_path}.")
        return

    write_techniques(out_path, merged)
    print(f"\n✅ {out_path} mis à jour ({len(merged)} technique(s) au total).")


if __name__ == "__main__":
    main()
