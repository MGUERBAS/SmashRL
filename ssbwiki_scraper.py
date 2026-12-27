"""
SmashRL - Scraper SmashWiki (ssbwiki.com)
============================================
Phase 2 du chantier "connaissances de combat par personnage" (voir
extract_character_traits.py pour la phase 1, qui a épuisé ce qui était
extractible depuis les `notes` déjà présentes dans characters.yaml).

Source : ssbwiki.com (SmashWiki), licence CC-BY-SA 4.0. PAS
smashbros.com (site officiel Ultimate confirmé quasi vide de texte par
perso — juste images/vidéos, voir howtoplay/index.html) ni Smashpedia
(supersmashbros.fandom.com, contenu plus orienté lore/histoire que
stratégie de combat).

CE QUI EST EXTRAIT — décision de Mehdi (2026-07-31) : signal COURT par
coup, pas de paragraphe de playstyle général stocké dans characters.yaml
(le résumé "Attributes" en haut de chaque page n'est PAS scrapé ici).

Chaque page perso SmashWiki a un tableau "Moveset" avec des SLOTS
UNIVERSELS identiques pour tous les personnages (Neutral attack,
Forward tilt, Up tilt, Down tilt, Dash attack, Forward/Up/Down smash,
Neutral/Forward/Back/Up/Down aerial, Grab, Pummel, Forward/Back/Up/Down
throw, Neutral/Side/Up/Down special, Final Smash) — contrairement aux
noms de coups d'ultimateframedata qui varient par personnage (ex:
"up_b_falcon_dive" n'a pas d'équivalent direct côté wiki). Plutôt que
de tenter un matching fragile entre les deux sources, ce scraper écrit
dans un champ SÉPARÉ `wiki_notes`, indexé par slot universel — à
consulter en complément de `frame_data`, pas fusionné dedans.

⚠️ SÉLECTEURS NON VALIDÉS EMPIRIQUEMENT — écrits sur la base des
conventions MediaWiki standard (table.wikitable, h2/span.mw-headline),
pas depuis du HTML réel inspecté (contrainte outil : accès seulement au
rendu markdown de la page, pas au HTML brut avec les vraies classes).
Lance en dry-run sur 1-2 personnages d'abord et compare la sortie à la
page réelle avant de faire confiance au résultat sur tout le roster —
même méthode que scrape_ultimate_frame_data.py à ses débuts.

Utilisation :
    py -3.13 tools/ssbwiki_scraper.py --char mario
    py -3.13 tools/ssbwiki_scraper.py --char mario --apply
    py -3.13 tools/ssbwiki_scraper.py --all --apply

Par défaut : DRY-RUN. --char pour un seul perso (validation), --all
pour tout le roster (à ne lancer qu'après validation sur --char).

Dépendances (déjà utilisées par scrape_ultimate_frame_data.py) :
    pip install requests beautifulsoup4 pyyaml --break-system-packages
"""

import argparse
import re
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse, unquote

import requests
import yaml
from bs4 import BeautifulSoup

ROSTER_CATEGORY_URL = "https://www.ssbwiki.com/Category:Characters_(SSBU)"
USER_AGENT = "SmashRL-CharacterKnowledgeScraper/1.0 (usage personnel, projet non commercial, CC-BY-SA respectée)"

# ------------------------------------------------------------------ #
#  Pages de la catégorie qui ne sont PAS des personnages jouables      #
#  individuels avec une entrée directe dans characters.yaml —          #
#  confirmé en lisant la liste réelle de Category:Characters_(SSBU)    #
#  (98 pages), pas deviné. Exclues explicitement plutôt que de laisser #
#  le resolver échouer silencieusement dessus.                         #
# ------------------------------------------------------------------ #
NON_CHARACTER_PAGES = {
    "Aegis",              # article générique Pyra/Mythra, redondant avec les 2 pages séparées
    "Dharkon", "Galeem",  # antagonistes de World of Light, pas jouables
    "Fighter",            # article générique, pas un perso
    "Fighting Mii Team",  # ennemis Mii, pas les Mii jouables (Mii Brawler/Gunner/Swordfighter ont leur page dédiée)
    "Giga Bowser (SSBU)", # transformation Final Smash de Bowser, pas un slot roster séparé
    "Master Hand (SSBU)", # boss, pas jouable
    "Mii Fighter (SSBU)", # article générique Mii, redondant avec les 3 pages dédiées
    "Pokémon Trainer (SSBU)",  # mécanique générale du trio, Squirtle/Ivysaur/Charizard ont leur page dédiée
}

# Overrides nom-affiché -> clé characters.yaml, pour les cas où la
# normalisation automatique (minuscule + espaces->underscore) ne suffit
# pas. Même logique que SLUG_TO_YAML_KEY_OVERRIDES dans
# scrape_ultimate_frame_data.py.
NAME_TO_YAML_KEY_OVERRIDES = {
    "R.O.B.": "rob",
    "Mr. Game & Watch": "mr_game_and_watch",
    "King K. Rool": "king_k_rool",
    "Rosalina & Luma": "rosalina",
    "Banjo & Kazooie": "banjo_and_kazooie",
    # Même divergence de clé déjà gérée dans SLUG_TO_YAML_KEY_OVERRIDES
    # de scrape_ultimate_frame_data.py — characters.yaml utilise
    # "samus_dark", pas "dark_samus" (confirmé empiriquement : sans cet
    # override, le run --all du 2026-07-31 a ignoré ce perso).
    "Dark Samus": "samus_dark",
    # Ice Climbers : une seule page wiki, mais characters.yaml a popo ET
    # nana séparément (même cas spécial que scrape_ultimate_frame_data.py).
    "Ice Climbers": "__ICE_CLIMBERS_SPECIAL__",
}


def fetch(url: str) -> str:
    print(f"  → GET {url}")
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
    resp.raise_for_status()
    return resp.text


# ------------------------------------------------------------------ #
#  1. Roster — résolution nom affiché -> URL de page perso             #
# ------------------------------------------------------------------ #

def scrape_roster(html: str) -> Dict[str, str]:
    """
    Retourne {nom_affiché: page_title} depuis la section "Pages in
    category" de Category:Characters_(SSBU) — PAS les sous-catégories
    ni les fichiers média, qui apparaissent avant/après cette section
    sur la même page avec une structure différente.

    MediaWiki structure standard : la liste de pages d'une catégorie
    vit dans <div id="mw-pages">. Non vérifié empiriquement sur CE
    wiki précis (contrainte d'accès HTML, voir docstring du module) —
    à confirmer en dry-run.
    """
    soup = BeautifulSoup(html, "html.parser")
    roster: Dict[str, str] = {}

    pages_div = soup.find("div", id="mw-pages")
    if pages_div is None:
        print("  ⚠️  <div id=\"mw-pages\"> introuvable — structure MediaWiki "
              "différente de ce qui était attendu. Repli sur un scan de tous "
              "les liens de la page (moins précis, peut inclure des faux positifs).")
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
        if not display_name or display_name in NON_CHARACTER_PAGES:
            continue
        roster[display_name] = path

    print(f"  {len(roster)} page(s) de personnage trouvée(s) (après exclusion des pages non-perso).")
    return roster


def build_name_resolver(roster: Dict[str, str]):
    """Même principe que build_name_resolver() dans
    scrape_ultimate_frame_data.py : normalisation légère, jamais de
    slug inventé. Retourne resolve(display_name_ou_yaml_key) -> yaml_key | None."""

    SSBU_SUFFIX = re.compile(r"\s*\(SSBU\)\s*$", re.IGNORECASE)

    def _strip_suffix(s: str) -> str:
        # BUG CORRIGÉ (2026-07-31) : les titres de page réels sont du
        # type "Mario (SSBU)", pas juste "Mario" — sans ce retrait,
        # la normalisation produisait "mario_ssbu" au lieu de "mario"
        # et AUCUNE résolution ne matchait jamais une clé characters.yaml
        # (confirmé empiriquement : 89 pages trouvées, 0 résolue).
        return SSBU_SUFFIX.sub("", s).strip()

    def _norm(s: str) -> str:
        s = s.lower()
        s = re.sub(r"[.\u2019']", "", s)
        s = re.sub(r"[^a-z0-9]+", "_", s)
        return s.strip("_")

    def resolve(display_name: str) -> Optional[str]:
        stripped = _strip_suffix(display_name)
        override = NAME_TO_YAML_KEY_OVERRIDES.get(stripped)
        if override:
            return override
        return _norm(stripped)

    return resolve


# ------------------------------------------------------------------ #
#  2. Page perso — tableau Moveset, extraction par slot universel      #
# ------------------------------------------------------------------ #

# Libellés de slot tels qu'affichés dans la colonne 1 du tableau
# Moveset -> clé normalisée pour wiki_notes. Liste basée sur la
# structure observée (page Mario) — à étendre si un slot manquant
# apparaît sur d'autres pages (ex: personnages avec des mécaniques
# spéciales comme Pokémon Trainer côté switch, Steve côté craft).
SLOT_LABEL_TO_KEY = {
    "neutral attack": "neutral_attack",
    "forward tilt": "forward_tilt",
    "up tilt": "up_tilt",
    "down tilt": "down_tilt",
    "dash attack": "dash_attack",
    "forward smash": "forward_smash",
    "up smash": "up_smash",
    "down smash": "down_smash",
    "neutral aerial": "neutral_aerial",
    "forward aerial": "forward_aerial",
    "back aerial": "back_aerial",
    "up aerial": "up_aerial",
    "down aerial": "down_aerial",
    "grab": "grab",
    "pummel": "pummel",
    "forward throw": "forward_throw",
    "back throw": "back_throw",
    "up throw": "up_throw",
    "down throw": "down_throw",
    "neutral special": "neutral_special",
    "side special": "side_special",
    "up special": "up_special",
    "down special": "down_special",
    "final smash": "final_smash",
}


def _first_sentences(text: str, max_sentences: int = 2) -> str:
    """
    Garde les 1-2 premières phrases d'une description — suffisant pour
    le point stratégique clé (les descriptions SmashWiki commencent
    presque toujours par le point le plus important, ex: "His only
    recovery move, but leaves him helpless."), sans stocker le
    paragraphe entier. Décision de Mehdi : signal court par coup.
    """
    text = text.strip()
    if not text:
        return ""
    # Découpage simple sur '. ' — pas parfait (abrévie mal "vs." etc.)
    # mais suffisant ici, pas de besoin de NLP pour ce cas d'usage.
    parts = re.split(r"(?<=[.!?])\s+", text)
    return " ".join(parts[:max_sentences]).strip()


def parse_moveset_notes(html: str) -> Dict[str, dict]:
    """
    Retourne {slot_key: {"move_name": str, "wiki_notes": str}} pour
    UNE page perso. move_name = nom du coup spécifique à ce perso (ex:
    "Fireball" pour le neutral_special de Mario) ; wiki_notes = les
    1-2 premières phrases de la description, PAS le paragraphe entier.

    Structure de table attendue (non confirmée empiriquement — voir
    avertissement en tête de fichier) : un <h2> avec
    <span class="mw-headline" id="Moveset">, suivi quelque part d'un
    <table class="wikitable"> dont chaque <tr> a la forme
    [icône, slot, nom du coup, dégâts, description].
    """
    soup = BeautifulSoup(html, "html.parser")
    result: Dict[str, dict] = {}

    moveset_header = soup.find("span", id="Moveset", class_="mw-headline")
    if moveset_header is None:
        print("  ⚠️  Section 'Moveset' introuvable (span#Moveset absent) — page ignorée.")
        return result

    # Le tableau suit la section Moveset dans le document, pas
    # forcément un frère direct du h2 (peut y avoir des sous-titres
    # "Stats" etc. entre les deux sur certaines pages) — on cherche le
    # premier table.wikitable après ce point dans le DOM.
    h2 = moveset_header.find_parent("h2")
    table = h2.find_next("table", class_="wikitable") if h2 else None
    if table is None:
        print("  ⚠️  <table class=\"wikitable\"> introuvable après la section Moveset — page ignorée.")
        return result

    rows_seen = 0
    rows_with_enough_cells = 0
    slots_matched = 0

    for tr in table.find_all("tr"):
        rows_seen += 1
        # BUG CORRIGÉ (2026-07-31) : find_all("td") seul ratait TOUT —
        # confirmé empiriquement par Mehdi (89/89 personnages, 0 note
        # extraite). Cause probable : la cellule de gauche (le "slot",
        # ex: "Neutral attack") est un <th> (en-tête de ligne sémantique),
        # pas un <td> — donc cells[0] devenait la cellule ICÔNE (vide) au
        # lieu du slot, et plus aucun texte ne matchait jamais
        # SLOT_LABEL_TO_KEY. Même pattern déjà utilisé correctement
        # ailleurs dans le projet (parse_section_tables() de
        # scrape_ultimate_frame_data.py utilise déjà find_all(["th","td"])
        # pour cette même raison) — incohérence corrigée ici.
        cells = tr.find_all(["th", "td"])
        if len(cells) < 4:
            continue
        rows_with_enough_cells += 1

        slot_text = ""
        for cell in cells:
            text = cell.get_text(separator=" ", strip=True)
            text = re.sub(r"\s+", " ", text)
            if text:
                slot_text = text
                break
        slot_key = SLOT_LABEL_TO_KEY.get(slot_text.lower())
        if slot_key is None:
            continue  # slot non reconnu (icône seule, ligne de titre, etc.)
        slots_matched += 1

        # Nom du coup (2e cellule textuelle) et description (dernière
        # cellule) — approximation raisonnable de la structure
        # observée, PAS garantie sur toutes les pages.
        # BUG CORRIGÉ (2026-07-31) : même correctif que
        # scrape_ssbwiki_techniques.py — get_text() sans separator=" "
        # colle les mots aux frontières de balises (ex: liens wiki
        # imbriqués dans la description), confirmé sur ce même wiki.
        texts = []
        for c in cells:
            t = c.get_text(separator=" ", strip=True)
            t = re.sub(r"\s+", " ", t)
            if t:
                texts.append(t)
        move_name = texts[1] if len(texts) > 1 else ""
        description = texts[-1] if texts else ""

        result[slot_key] = {
            "move_name": move_name,
            "wiki_notes": _first_sentences(description),
        }

    # Diagnostic systématique — utile pour la prochaine validation même
    # en cas de succès partiel (ex: 12 slots trouvés sur 24 attendus).
    print(f"   ↳ diag : {rows_seen} ligne(s) de table vues, "
          f"{rows_with_enough_cells} avec ≥4 cellules, "
          f"{slots_matched} slot(s) reconnu(s)")

    return result


# ------------------------------------------------------------------ #
#  Fusion dans characters.yaml — même pattern que                     #
#  scrape_ultimate_frame_data.py (préserve l'en-tête de commentaires) #
# ------------------------------------------------------------------ #

def load_yaml_preserving_header(path: Path) -> Tuple[str, dict]:
    if not path.exists():
        return "", {}
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines(keepends=True)
    header_lines = []
    body_start = 0
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            body_start = i
            break
        header_lines.append(line)
    else:
        body_start = len(lines)
    header = "".join(header_lines)
    body_text = "".join(lines[body_start:])
    data = yaml.safe_load(body_text) or {}
    return header, data


def merge_wiki_notes(existing: dict, yaml_key: str, notes: Dict[str, dict]) -> Tuple[dict, List[str]]:
    merged = dict(existing)
    changelog = []

    target_keys = ["popo", "nana"] if yaml_key == "__ICE_CLIMBERS_SPECIAL__" else [yaml_key]
    for key in target_keys:
        entry = merged.setdefault(key, {})
        old = entry.get("wiki_notes", {})
        # Diagnostic (2026-07-31) : rend explicite POURQUOI le
        # changelog peut être vide — soit le contenu existant est
        # déjà identique (cas normal, ré-exécution idempotente), soit
        # quelque chose d'inattendu se passe (à distinguer clairement
        # plutôt que de laisser un silence ambigu).
        if old == notes and old:
            print(f"   ↳ {key} : {len(notes)} slot(s) extrait(s), IDENTIQUE à "
                  f"l'existant — rien à changer (ré-exécution idempotente).")
        elif old == notes and not old:
            print(f"   ↳ {key} : old et notes vides tous les deux — inattendu, "
                  f"vérifier que notes contient bien des données.")
        if old != notes:
            entry["wiki_notes"] = notes
            changelog.append(f"{key}.wiki_notes : {len(notes)} slot(s)")

    return merged, changelog


def write_yaml(header: str, data: dict, path: Path):
    body = yaml.safe_dump(data, default_flow_style=False, allow_unicode=True, sort_keys=True)
    path.write_text(header + "\n" + body, encoding="utf-8")


# ------------------------------------------------------------------ #
#  Point d'entrée                                                     #
# ------------------------------------------------------------------ #

def process_one(display_name: str, page_title: str, resolve, existing: dict,
                 source_label_prefix: str) -> Tuple[dict, List[str]]:
    yaml_key = resolve(display_name)
    if yaml_key is None:
        return existing, [f"⚠️  '{display_name}' non résolu vers une clé characters.yaml — ignoré."]

    check_keys = ["popo", "nana"] if yaml_key == "__ICE_CLIMBERS_SPECIAL__" else [yaml_key]
    if not any(k in existing for k in check_keys):
        return existing, [f"⚠️  '{display_name}' -> clé '{yaml_key}' absente de characters.yaml — ignoré."]

    url = f"https://www.ssbwiki.com/{page_title}"
    try:
        html = fetch(url)
    except Exception as e:
        return existing, [f"❌ '{display_name}' : échec de récupération ({e})"]

    notes = parse_moveset_notes(html)
    if not notes:
        return existing, [f"⚠️  '{display_name}' : aucune note extraite (voir avertissements ci-dessus)."]

    merged, changelog = merge_wiki_notes(existing, yaml_key, notes)
    return merged, changelog


def main():
    parser = argparse.ArgumentParser(
        description="Scrape ssbwiki.com pour ajouter des notes stratégiques courtes par coup à characters.yaml"
    )
    parser.add_argument("--char", help="Clé characters.yaml d'un seul personnage (validation avant --all)")
    parser.add_argument("--all", action="store_true", help="Scrape tout le roster (après validation avec --char)")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--out", default="config/characters.yaml")
    parser.add_argument("--delay", type=float, default=1.0,
                         help="Secondes entre chaque requête (courtoisie envers le wiki)")
    args = parser.parse_args()

    if not args.char and not args.all:
        print("❌ Précise --char <clé_yaml> pour un seul perso (recommandé pour valider d'abord), "
              "ou --all pour tout le roster.")
        sys.exit(1)

    out_path = Path(args.out)
    header, existing = load_yaml_preserving_header(out_path)

    # Diagnostic (2026-07-31) : rend immédiatement visible un problème
    # de chemin ou de fichier vide, plutôt que de laisser deviner
    # pourquoi une clé pourtant réelle ("mario" etc.) apparaît "absente".
    print(f"📂 {out_path.resolve()} : {len(existing)} personnage(s) chargé(s).")
    if not existing:
        print(
            "   ⚠️  ATTENTION : 0 personnage chargé — soit le fichier n'existe "
            "pas à ce chemin, soit il est vide/mal formé. Vérifie que tu "
            "lances la commande depuis le dossier racine du projet (celui "
            "qui contient le sous-dossier config/), et que "
            f"{out_path} contient bien tes personnages."
        )

    print("🔍 Récupération du roster (résolution des noms)...")
    roster_html = fetch(ROSTER_CATEGORY_URL)
    roster = scrape_roster(roster_html)
    resolve = build_name_resolver(roster)

    if args.char:
        # Retrouve le display_name correspondant à la clé demandée
        match = None
        for display_name in roster:
            if resolve(display_name) == args.char:
                match = display_name
                break
        if match is None:
            print(f"❌ Aucune page wiki résolue vers la clé '{args.char}'.")
            sys.exit(1)
        targets = [(match, roster[match])]
    else:
        targets = list(roster.items())

    merged = existing
    all_changelog = []
    for i, (display_name, page_title) in enumerate(targets):
        print(f"\n[{i+1}/{len(targets)}] {display_name}")
        merged, changelog = process_one(display_name, page_title, resolve, merged, "ssbwiki.com")
        all_changelog.extend(changelog)
        for line in changelog:
            print(f"   {line}")
        if i < len(targets) - 1:
            time.sleep(args.delay)

    print(f"\n📋 Résumé : {len(all_changelog)} ligne(s) de changelog.")

    if not args.apply:
        print(f"\n💡 DRY-RUN — rien n'a été écrit. Relance avec --apply pour écrire dans {out_path}.")
        return

    write_yaml(header, merged, out_path)
    print(f"\n✅ {out_path} mis à jour.")


if __name__ == "__main__":
    main()
