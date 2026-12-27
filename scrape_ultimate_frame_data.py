"""
SmashRL - Scraper ultimateframedata.com
==========================================
Peuple config/characters.yaml (section `physics`) depuis
ultimateframedata.com, plutôt que de copier les stats à la main
personnage par personnage.

Trois types d'URL acceptés :

  1. https://ultimateframedata.com/smash
     Scrape la liste complète du roster (slug d'URL + nom affiché)
     depuis les liens <a href> de la page. Sert de table de référence
     interne au script pour résoudre les noms affichés vers des clés
     characters.yaml — AUCUNE tentative de deviner un slug par
     transformation mécanique du nom (confirmé empiriquement que ça
     ne marche pas : "Min Min" -> "minmin" sans underscore, "Mr. Game
     & Watch" -> "mr_game_and_watch", Pokémon Trainer -> "pt_squirtle"
     etc. — aucun pattern fixe fiable).
     N'écrit RIEN dans characters.yaml.

  2. https://ultimateframedata.com/stats
     Scrape TOUS les tableaux de stats (Air Acceleration, Air Speed,
     Fall Speed, Gravity, Jump Height, Jump Durations, Weight,
     Landing, Walk Speed, Dash and Run Speed, Spot Dodges, Forward/
     Backward Rolls, Neutral Air Dodges) pour TOUT le roster en un
     seul passage, et met à jour le bloc `physics` de characters.yaml
     pour chaque personnage reconnu.

  3. N'importe quelle autre page (ex: https://ultimateframedata.com/mario)
     Scrape le bloc "Misc Info" de CE personnage (mêmes stats que
     /stats mais un seul perso, utile pour une mise à jour ciblée) ET
     la frame data par coup (startup, active frames, dégâts, avantage
     sur bouclier, endlag, etc.), classée par section (Ground Attacks,
     Aerial Attacks, Special Attacks, Grabs/Throws, Dodges/Rolls) et
     écrite dans `frame_data` de characters.yaml. Structure CSS
     confirmée depuis un extrait HTML réel (page Captain Falcon,
     fourni par Mehdi) — pas devinée. Les valeurs multi-hit (ex:
     "5/7/9" pour un jab rapide) sont gardées en texte brut plutôt que
     réduites à un seul nombre, pour ne pas perdre d'information.

Utilisation (CMD Windows) :
    py -3.13 tools\\scrape_ultimate_frame_data.py <url>
    py -3.13 tools\\scrape_ultimate_frame_data.py <url> --apply
    py -3.13 tools\\scrape_ultimate_frame_data.py <url> --out config/characters.yaml

Par défaut (sans --apply) : DRY-RUN. Affiche ce qui serait changé sans
toucher au fichier. Relance avec --apply pour écrire réellement.

Dépendances (à installer une fois) :
    pip install requests beautifulsoup4 pyyaml --break-system-packages
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse

import requests
import yaml
from bs4 import BeautifulSoup

ROSTER_URL = "https://ultimateframedata.com/smash"
STATS_URL = "https://ultimateframedata.com/stats"
USER_AGENT = "SmashRL-CharacterDataScraper/1.0 (usage personnel, projet non commercial)"

# ------------------------------------------------------------------ #
#  Overrides slug-du-site -> clé characters.yaml                      #
# ------------------------------------------------------------------ #
#
# La quasi-totalité des slugs du site correspondent DÉJÀ à nos clés
# characters.yaml / CHARACTER_KIND_MAP (les deux ont convergé vers
# les mêmes noms de codename communautaires). Seules les exceptions
# confirmées ci-dessous ont besoin d'un override. Toute nouvelle
# divergence détectée doit être ajoutée ici, jamais devinée à la
# volée dans le code de normalisation.
SLUG_TO_YAML_KEY_OVERRIDES = {
    "dark_samus": "samus_dark",
    "pt_squirtle": "squirtle",
    "pt_ivysaur": "ivysaur",
    "pt_charizard": "charizard",
    "rosalina_and_luma": "rosalina",
    "minmin": "min_min",
    # Ice Climbers : le site n'a qu'UNE page combinée ("ice_climbers"),
    # mais CHARACTER_KIND_MAP a popo et nana comme entrées SÉPARÉES
    # (FIGHTER_KIND_POPO et FIGHTER_KIND_NANA distincts). Cas spécial
    # géré dans merge_physics_into_yaml() : on écrit la même donnée
    # physique dans les deux clés "popo" et "nana".
    "ice_climbers": "__ICE_CLIMBERS_SPECIAL__",
}


def slug_to_yaml_key(slug: str) -> str:
    """Résout un slug d'URL du site vers une clé characters.yaml."""
    return SLUG_TO_YAML_KEY_OVERRIDES.get(slug, slug)


# ------------------------------------------------------------------ #
#  HTTP helper                                                        #
# ------------------------------------------------------------------ #

def fetch(url: str) -> str:
    print(f"  → GET {url}")
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=20)
    resp.raise_for_status()
    return resp.text


# ------------------------------------------------------------------ #
#  1. Roster (/smash) — résolution nom affiché -> slug                #
# ------------------------------------------------------------------ #

def scrape_roster(html: str) -> Dict[str, str]:
    """
    Retourne {nom_affiché: slug} depuis les <a href> de la page /smash.

    Le nom affiché sert de clé de recherche pour retrouver le slug
    quand on ne connaît que le nom tel qu'il apparaît dans les
    tableaux de /stats (ex: "Zero Suit Samus", "Mr. Game & Watch").
    """
    soup = BeautifulSoup(html, "html.parser")
    roster: Dict[str, str] = {}

    for a in soup.find_all("a", href=True):
        href = a["href"]
        parsed = urlparse(href)

        # Accepte les liens ABSOLUS (https://ultimateframedata.com/mario)
        # ET RELATIFS (/mario, mario) — confirmé empiriquement que 0
        # personnage était trouvé avec un filtre substring strict sur
        # "ultimateframedata.com/", ce qui indique que la page utilise
        # des hrefs relatifs (netloc vide côté urlparse). Un lien
        # EXTERNE a un netloc non vide et différent du site — celui-là
        # est rejeté, un lien interne relatif ou absolu est accepté.
        if parsed.netloc and "ultimateframedata.com" not in parsed.netloc:
            continue

        slug = parsed.path.strip("/")
        if not slug or slug in ("smash", "stats"):
            continue
        # Le titre de l'attribut title="" est plus fiable que le texte
        # du lien (le texte contient parfois des easter eggs, ex:
        # "Bowser big jars" au lieu de "Bowser" — vu en pratique sur
        # cette page). L'attribut title reste propre.
        display_name = a.get("title") or a.get_text(strip=True)
        if display_name:
            roster[display_name.strip()] = slug

    print(f"  {len(roster)} personnage(s) trouvé(s) sur la page roster.")
    return roster


def build_name_resolver(roster: Dict[str, str]):
    """
    Construit une fonction resolve(display_name) -> yaml_key | None,
    en combinant le roster scrapé (nom -> slug réel) avec les
    overrides connus (slug -> clé yaml).

    Gère aussi quelques variantes mineures de ponctuation qui
    diffèrent entre les tableaux de /stats et les title="" de /smash
    (ex: "R.O.B." vs "ROB", espaces multiples) via une normalisation
    légère AVANT recherche exacte — mais ne fabrique jamais un slug
    à partir de rien : si aucune correspondance n'est trouvée après
    normalisation, retourne None plutôt que de deviner.
    """
    # Table de recherche normalisée : nom en minuscules, espaces et
    # ponctuation compressés, pour absorber les petites variances
    # orthographiques entre les pages sans jamais inventer un mapping.
    def _norm(s: str) -> str:
        s = s.lower()
        s = re.sub(r"[.\u2019']", "", s)   # points, apostrophes
        s = re.sub(r"[^a-z0-9]+", " ", s)  # tout le reste -> espace
        return s.strip()

    normalized_lookup = {_norm(name): slug for name, slug in roster.items()}

    def resolve(display_name: str) -> Optional[str]:
        slug = roster.get(display_name.strip())
        if slug is None:
            slug = normalized_lookup.get(_norm(display_name))
        if slug is None:
            return None
        return slug_to_yaml_key(slug)

    return resolve


# ------------------------------------------------------------------ #
#  2. Page /stats — parsing générique par en-têtes de colonnes        #
# ------------------------------------------------------------------ #

def parse_section_tables(html: str) -> Dict[str, List[dict]]:
    """
    Pour chaque <h2> de la page, trouve le <table> suivant dans le
    document et le convertit en liste de dict {en-tête: valeur}.

    Approche volontairement générique (lit les en-têtes réels du
    tableau au lieu de positions fixes) : robuste à un réordonnancement
    de colonnes côté site, contrairement à un parsing par index.
    """
    soup = BeautifulSoup(html, "html.parser")
    sections: Dict[str, List[dict]] = {}

    for h2 in soup.find_all("h2"):
        section_name = h2.get_text(strip=True)
        table = h2.find_next("table")
        if table is None:
            continue

        header_cells = table.find("tr")
        headers = [c.get_text(strip=True) for c in header_cells.find_all(["th", "td"])]
        if not headers:
            continue

        rows = []
        for tr in table.find_all("tr")[1:]:
            cells = [c.get_text(strip=True) for c in tr.find_all(["td", "th"])]
            if len(cells) != len(headers):
                continue  # ligne malformée (fusion de cellules, etc.) — ignorée proprement
            rows.append(dict(zip(headers, cells)))

        sections[section_name] = rows

    print(f"  {len(sections)} section(s) de tableau trouvée(s) : {list(sections.keys())}")
    return sections


def _to_float(raw: str) -> Optional[float]:
    """Convertit une cellule en float, en ignorant les cellules non numériques
    (ex: '**' pour 'non documenté', '--' pour 'sans objet')."""
    raw = raw.strip()
    # Certaines cellules combinent 2 valeurs avec un '/' (ex: '1.5 / 2.4'
    # pour fall/fastfall) — celles-ci sont gérées par l'appelant, pas ici.
    try:
        return float(raw)
    except ValueError:
        return None


def _to_int(raw: str) -> Optional[int]:
    raw = raw.strip()
    try:
        return int(float(raw))
    except ValueError:
        return None


def _parse_startup_intangible_total(row: dict) -> Optional[List[int]]:
    """
    Pour les tableaux Spot Dodges / Rolls / Air Dodges, qui ont tous
    la même forme de colonnes (Startup / Intangible Until / Total).
    Certaines valeurs Startup contiennent une parenthèse (ex: '(3) 7'
    pour Bayonetta qui a un effet spécial sur les 3 premières frames)
    — on garde le PREMIER nombre trouvé, qui est le déclenchement réel
    utilisable comme timing générique.
    """
    def first_int(raw: str) -> Optional[int]:
        # Retire un éventuel préfixe entre parenthèses avant de chercher
        # le nombre : pour '(1) 5' (ex: Bayonetta), le nombre HORS
        # parenthèses (5) est le vrai déclenchement de la roulade/esquive
        # elle-même ; celui entre parenthèses (1) signale une propriété
        # à part (ex: fenêtre de contre-attaque "Bat Within"), pas le
        # timing générique qu'on veut stocker dans characters.yaml.
        without_parens = re.sub(r"\([^)]*\)", "", raw)
        m = re.search(r"\d+", without_parens)
        if m:
            return int(m.group())
        # Repli : chaîne qui ne contient un nombre QUE dans la
        # parenthèse (cas non observé mais couvert par prudence).
        m = re.search(r"\d+", raw)
        return int(m.group()) if m else None

    startup = first_int(row.get("Startup", ""))
    intangible = first_int(row.get("Intangible Until", ""))
    total = first_int(row.get("Total", ""))
    if startup is None or intangible is None or total is None:
        return None
    return [startup, intangible, total]


def build_roster_physics(sections: Dict[str, List[dict]], resolve) -> Dict[str, dict]:
    """
    Combine toutes les sections de tableaux en un dict
    {yaml_key: {champ_physics: valeur}} prêt à fusionner dans
    characters.yaml. Ignore silencieusement toute ligne dont le nom
    de personnage ne résout vers aucune clé connue (ex: lignes
    d'en-tête dupliquées, personnages non reconnus par le roster).
    """
    result: Dict[str, dict] = {}

    def get_bucket(character_name: str) -> Optional[dict]:
        key = resolve(character_name)
        if key is None:
            return None
        if key == "__ICE_CLIMBERS_SPECIAL__":
            # Cas spécial : écrit dans popo ET nana (voir override).
            result.setdefault("popo", {})
            result.setdefault("nana", {})
            return None  # traité à part ci-dessous, pas un bucket unique
        return result.setdefault(key, {})

    def set_both_if_ice_climbers(character_name: str, field: str, value):
        key = resolve(character_name)
        if key == "__ICE_CLIMBERS_SPECIAL__":
            result.setdefault("popo", {})[field] = value
            result.setdefault("nana", {})[field] = value
            return True
        return False

    def set_field(character_name: str, field: str, value):
        if value is None:
            return
        if set_both_if_ice_climbers(character_name, field, value):
            return
        bucket = get_bucket(character_name)
        if bucket is not None:
            bucket[field] = value

    # --- Air Acceleration : Base / Additional / Max ---
    for row in sections.get("Air Acceleration", []):
        name = row.get("Character", "")
        set_field(name, "air_acceleration_base", _to_float(row.get("Base", "")))
        set_field(name, "air_acceleration_additional", _to_float(row.get("Additional", "")))
        set_field(name, "air_acceleration_max", _to_float(row.get("Max", "")))

    # --- Air Speed ---
    for row in sections.get("Air Speed", []):
        name = row.get("Character", "")
        set_field(name, "air_speed", _to_float(row.get("Air speed", "")))

    # --- Fall Speed : Regular Fall / Fast Fall ---
    for row in sections.get("Fall Speed", []):
        name = row.get("Character", "")
        set_field(name, "fall_speed", _to_float(row.get("Regular Fall", "")))
        set_field(name, "fast_fall_speed", _to_float(row.get("Fast Fall", "")))

    # --- Gravity ---
    for row in sections.get("Gravity", []):
        name = row.get("Character", "")
        set_field(name, "gravity", _to_float(row.get("Gravity", "")))

    # --- Jump Height : Full Hop / Short Hop / Air Jump ---
    for row in sections.get("Jump Height", []):
        name = row.get("Character", "")
        set_field(name, "full_hop_height", _to_float(row.get("Full Hop", "")))
        set_field(name, "short_hop_height", _to_float(row.get("Short Hop", "")))
        set_field(name, "air_jump_height", _to_float(row.get("Air Jump", "")))

    # --- Jump Durations : Short Hop / Full Hop / SH Fast Fall / FH Fast Fall ---
    for row in sections.get("Jump Durations", []):
        name = row.get("Character", "")
        set_field(name, "short_hop_duration_frames", _to_int(row.get("Short Hop", "")))
        set_field(name, "full_hop_duration_frames", _to_int(row.get("Full Hop", "")))
        set_field(name, "short_hop_fastfall_duration_frames", _to_int(row.get("SH Fast Fall", "")))
        set_field(name, "full_hop_fastfall_duration_frames", _to_int(row.get("FH Fast Fall", "")))

    # --- Weight (hors bloc physics, champ top-level du profil) ---
    for row in sections.get("Weight", []):
        name = row.get("Character", "")
        w = _to_int(row.get("Weight", ""))
        if w is None:
            continue
        if set_both_if_ice_climbers(name, "__weight__", w):
            continue
        bucket = get_bucket(name)
        if bucket is not None:
            bucket["__weight__"] = w  # extrait séparément lors de la fusion

    # --- Landing : Hard Land / Soft Land ---
    for row in sections.get("Landing", []):
        name = row.get("Character", "")
        set_field(name, "landing_lag_hard", _to_int(row.get("Hard Land", "")))
        set_field(name, "landing_lag_soft", _to_int(row.get("Soft Land (Universal)", "")))

    # --- Walk Speed ---
    for row in sections.get("Walk Speed", []):
        name = row.get("Character", "")
        set_field(name, "walk_speed", _to_float(row.get("Walk Speed", "")))

    # --- Dash and Run Speed : Initial Dash / Run Speed / Dash Frames / Pivot Dash Frames ---
    for row in sections.get("Dash and Run Speed", []):
        name = row.get("Character", "")
        set_field(name, "dash_initial_speed", _to_float(row.get("Initial Dash", "")))
        set_field(name, "run_speed", _to_float(row.get("Run Speed", "")))
        set_field(name, "dash_frames", _to_int(row.get("Dash Frames", "")))
        set_field(name, "pivot_frames", _to_int(row.get("Pivot Dash Frames", "")))

    # --- Spot Dodges / Rolls / Air Dodges : [startup, intangible, total] ---
    triplet_sections = {
        "Spot Dodges": "spot_dodge",
        "Forward Rolls": "roll_forward",
        "Backward Rolls": "roll_backward",
        "Neutral Air Dodges": "air_dodge",
    }
    for section_name, field_name in triplet_sections.items():
        for row in sections.get(section_name, []):
            name = row.get("Character", "")
            triplet = _parse_startup_intangible_total(row)
            set_field(name, field_name, triplet)

    return result


# ------------------------------------------------------------------ #
#  3. Page personnage individuelle — bloc "Misc Info" + frame data    #
#     brute (non vérifiée)                                            #
# ------------------------------------------------------------------ #

def parse_character_misc_info(html: str) -> dict:
    """
    Extrait le bloc "Misc Info" (Label — Value) d'une page personnage.
    Donne un SOUS-ENSEMBLE des stats de /stats (pas de Base/Additional
    séparés pour l'accélération aérienne, par exemple — seulement le
    Total). Utile pour une mise à jour ciblée d'UN personnage sans
    re-scraper tout le roster.

    Utilise un sélecteur CSS précis (div.movecontainer.plain.misc)
    plutôt qu'un parcours des éléments frères du <h2> — corrige un bug
    réel observé : parcourir tous les frères jusqu'au prochain <h2>
    capturait aussi le texte des balises <script> des publicités
    Google Ads intercalées entre les sections (ex: la ligne
    "(adsbygoogle = window.adsbygoogle || []).push({});" se
    retrouvait dans les données extraites — .get_text() sur un
    <script> renvoie le CODE JS comme texte, pas rien).
    """
    soup = BeautifulSoup(html, "html.parser")
    misc_container = soup.select_one("div.movecontainer.plain.misc")
    if misc_container is None:
        print("  ⚠️  Bloc Misc Info introuvable sur cette page (sélecteur "
              "div.movecontainer.plain.misc sans résultat).")
        return {}

    result = {}
    # recursive=False : ne prend que les <div> DIRECTEMENT enfants de ce
    # bloc (Label — Value), pas le contenu de sous-éléments imbriqués.
    for div in misc_container.find_all("div", recursive=False):
        text = div.get_text(strip=True)
        if "—" not in text:
            continue
        label, _, value = text.partition("—")
        label, value = label.strip(), value.strip()

        if label == "Weight":
            result["__weight__"] = _to_int(value)
        elif label == "Gravity":
            result["gravity"] = _to_float(value)
        elif label == "Walk Speed":
            result["walk_speed"] = _to_float(value)
        elif label == "Run Speed":
            result["run_speed"] = _to_float(value)
        elif label == "Initial Dash":
            result["dash_initial_speed"] = _to_float(value)
        elif label == "Air Speed":
            result["air_speed"] = _to_float(value)
        elif label == "Total Air Acceleration":
            result["air_acceleration_max"] = _to_float(value)
        elif label.startswith("SH / FH / SHFF / FHFF"):
            parts = [p.strip() for p in value.split("/")]
            if len(parts) == 4:
                ints = [_to_int(p) for p in parts]
                if all(v is not None for v in ints):
                    (result["short_hop_duration_frames"],
                     result["full_hop_duration_frames"],
                     result["short_hop_fastfall_duration_frames"],
                     result["full_hop_fastfall_duration_frames"]) = ints
        elif label.startswith("Fall Speed / Fast Fall Speed"):
            parts = [p.strip() for p in value.split("/")]
            if len(parts) == 2:
                fs, ffs = _to_float(parts[0]), _to_float(parts[1])
                if fs is not None:
                    result["fall_speed"] = fs
                if ffs is not None:
                    result["fast_fall_speed"] = ffs

    return result


# ------------------------------------------------------------------ #
#  Frame data par coup — structure CONFIRMÉE depuis un extrait HTML   #
#  réel fourni par Mehdi (page Captain Falcon, juillet 2026).         #
# ------------------------------------------------------------------ #
#
# Chaque coup est un <div class="movecontainer"> contenant des
# sous-<div> à classes explicites (startup, totalframes, basedamage,
# shieldlag, shieldstun, advantage, activeframes, endlag, notes...).
# Confirmé — pas deviné — donc contrairement à la première version de
# ce script, on peut mapper les champs avec confiance.

# id du <h2 class="movecategory" id="..."> -> clé de section characters.yaml
MOVE_SECTION_IDS = {
    "groundattacks": "ground_attacks",
    "aerialattacks": "aerial_attacks",
    "specialattacks": "special_attacks",
    "grabs": "grabs_throws",
    "dodges": "dodges_rolls",
    # "misc" volontairement absent — traité par parse_character_misc_info,
    # pas par cette fonction.
}

# Classes CSS à extraire pour chaque <div class="movecontainer">. Toutes
# ne sont pas présentes pour tous les coups (ex: Grab n'a pas de
# shieldlag/shieldstun/advantage — les throws n'ont pas d'activeframes/
# endlag) — gérées comme optionnelles, pas comme une erreur.
MOVE_FIELD_CLASSES = [
    "startup", "totalframes", "landinglag", "notes", "basedamage",
    "shieldlag", "shieldstun", "whichhitbox", "advantage",
    "activeframes", "hopsautocancel", "hopsactionable", "endlag",
]


def _clean_frame_value(raw: Optional[str]):
    """
    Convertit une valeur de cellule frame data.

    Le site utilise plusieurs conventions pour "pas de valeur" : '--',
    '-', '**' (undocumented/varie). Toutes deviennent None (champ omis
    du YAML plutôt que d'y stocker un placeholder inutile).

    Une valeur simple purement numérique devient un int ou un float.
    Une valeur multi-hit (ex: '5/7/9', '7—10', '(3) 7') est gardée
    TELLE QUELLE en string — la collapser en un seul nombre perdrait
    de l'information réelle (plusieurs hitbox/timings distincts), ce
    qui serait une simplification non vérifiée du même genre que ce
    projet évite. Un futur passage pourra affiner si besoin, avec une
    vraie confirmation de comment interpréter chaque cas.
    """
    if raw is None:
        return None
    raw = raw.strip()
    if raw in ("", "--", "-", "**"):
        return None
    if re.fullmatch(r"-?\d+", raw):
        return int(raw)
    if re.fullmatch(r"-?\d+\.\d+", raw):
        return float(raw)
    return raw


def _slugify_move_name(name: str) -> str:
    """'Up B (Falcon Dive)' -> 'up_b_falcon_dive' — clé YAML stable."""
    s = name.lower()
    s = re.sub(r"[()]", "", s)
    s = re.sub(r"[^a-z0-9]+", "_", s)
    return s.strip("_")


def parse_character_frame_data(html: str) -> Dict[str, Dict[str, dict]]:
    """
    Extrait la frame data par coup, organisée par section puis par clé
    de coup : {section: {move_key: {champ: valeur, ...}}}.

    Structure CSS confirmée (pas devinée) — voir commentaire au-dessus
    de MOVE_SECTION_IDS. Les valeurs "--"/"**" sont omises plutôt que
    stockées comme placeholder ; les valeurs multi-hit restent en
    string brute (voir _clean_frame_value).
    """
    soup = BeautifulSoup(html, "html.parser")
    sections: Dict[str, Dict[str, dict]] = {}

    for h2 in soup.find_all("h2", class_="movecategory"):
        section_id = h2.get("id")
        yaml_section = MOVE_SECTION_IDS.get(section_id)
        if yaml_section is None:
            continue

        moves_div = h2.find_next_sibling("div", class_="moves")
        if moves_div is None:
            continue

        section_moves: Dict[str, dict] = {}
        for container in moves_div.find_all("div", class_="movecontainer", recursive=False):
            name_div = container.find("div", class_="movename")
            if name_div is None:
                continue
            move_name = name_div.get_text(strip=True)
            move_key = _slugify_move_name(move_name)

            move_data = {"name": move_name}
            for field in MOVE_FIELD_CLASSES:
                el = container.find("div", class_=field)
                if el is None:
                    continue
                value = _clean_frame_value(el.get_text(strip=True))
                if value is not None:
                    move_data[field] = value

            section_moves[move_key] = move_data

        if section_moves:
            sections[yaml_section] = section_moves

    return sections


# ------------------------------------------------------------------ #
#  Fusion dans characters.yaml — préserve le header de commentaires   #
# ------------------------------------------------------------------ #

def load_yaml_preserving_header(path: Path) -> Tuple[str, dict]:
    """
    Sépare le bloc de commentaires d'en-tête (docstring YAML en haut
    du fichier, avant la première clé réelle) du contenu structuré.
    PyYAML ne préserve pas les commentaires lors d'un dump — sans ça,
    réécrire characters.yaml effacerait toute la documentation de
    schéma en haut du fichier.
    """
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


def merge_physics_into_yaml(existing: dict, new_physics: Dict[str, dict],
                             source_label: str) -> Tuple[dict, List[str]]:
    """
    Fusionne new_physics (par clé characters.yaml) dans le dict existant,
    en ne modifiant QUE les champs effectivement scrapés — jamais un
    profil entier écrasé, jamais un champ existant non concerné touché.

    Returns:
        (dict fusionné, liste de lignes de log décrivant les changements)
    """
    merged = dict(existing)
    changelog = []

    for key, fields in new_physics.items():
        weight = fields.pop("__weight__", None)
        entry = merged.setdefault(key, {})
        entry.setdefault("name", key.replace("_", " ").title())
        entry.setdefault("id", "0x00")
        entry.setdefault("jump_count", 2)

        if weight is not None and entry.get("weight") != weight:
            entry["weight"] = weight
            changelog.append(f"{key}.weight = {weight} (source: {source_label})")

        physics = entry.setdefault("physics", {})
        for field, value in fields.items():
            if physics.get(field) != value:
                physics[field] = value
                changelog.append(f"{key}.physics.{field} = {value} (source: {source_label})")

        entry.setdefault("frame_data", {})
        entry.setdefault("combos", [])

    return merged, changelog


def merge_frame_data_into_yaml(existing: dict, new_frame_data: Dict[str, Dict[str, dict]],
                                source_label: str) -> Tuple[dict, List[str]]:
    """
    Fusionne new_frame_data (par clé characters.yaml -> section ->
    move_key -> champs) dans le dict existant. Fusion à GRAIN FIN par
    coup individuel : si tu relances le scraper après une mise à jour
    du site, seuls les coups qui ont VRAIMENT changé sont loggés, et
    aucune note/complément que tu aurais ajouté à la main sur un autre
    coup n'est perdu.

    Args:
        existing        : dict characters.yaml déjà chargé (potentiellement
                           déjà modifié par merge_physics_into_yaml)
        new_frame_data   : {yaml_key: {section: {move_key: {champ: valeur}}}}
        source_label     : pour le changelog

    Returns:
        (dict fusionné, liste de lignes de log)
    """
    merged = dict(existing)
    changelog = []

    for key, sections in new_frame_data.items():
        entry = merged.setdefault(key, {})
        entry.setdefault("name", key.replace("_", " ").title())
        entry.setdefault("id", "0x00")
        entry.setdefault("jump_count", 2)
        entry.setdefault("physics", {})
        entry.setdefault("combos", [])

        frame_data = entry.setdefault("frame_data", {})
        for section_name, moves in sections.items():
            section_bucket = frame_data.setdefault(section_name, {})
            for move_key, move_fields in moves.items():
                if section_bucket.get(move_key) != move_fields:
                    section_bucket[move_key] = move_fields
                    changelog.append(
                        f"{key}.frame_data.{section_name}.{move_key} "
                        f"(source: {source_label})"
                    )

    return merged, changelog


def write_yaml(header: str, data: dict, path: Path):
    body = yaml.safe_dump(data, default_flow_style=False, allow_unicode=True, sort_keys=True)
    path.write_text(header + "\n" + body, encoding="utf-8")


# ------------------------------------------------------------------ #
#  Point d'entrée                                                     #
# ------------------------------------------------------------------ #

def main():
    parser = argparse.ArgumentParser(
        description="Scrape ultimateframedata.com pour peupler config/characters.yaml"
    )
    parser.add_argument("url", help="URL ultimateframedata.com (/smash, /stats, ou une page personnage)")
    parser.add_argument("--apply", action="store_true",
                         help="Écrit réellement les changements (sinon dry-run)")
    parser.add_argument("--out", default="config/characters.yaml",
                         help="Chemin du fichier characters.yaml (défaut : config/characters.yaml)")
    args = parser.parse_args()

    if "ultimateframedata.com" not in args.url:
        print("❌ Cette URL ne semble pas venir de ultimateframedata.com — abandon.")
        sys.exit(1)

    out_path = Path(args.out)

    print("\n🔍 Récupération du roster (résolution des noms)...")
    roster_html = fetch(ROSTER_URL)
    roster = scrape_roster(roster_html)
    resolve = build_name_resolver(roster)

    path_part = urlparse(args.url).path.strip("/")

    if path_part == "smash" or path_part == "":
        print("\n✅ Roster scrapé — rien à écrire dans characters.yaml pour cette URL.")
        print(f"   {len(roster)} personnages référencés :")
        for name, slug in sorted(roster.items()):
            key = slug_to_yaml_key(slug)
            print(f"   {name:24s} → slug={slug:24s} → clé yaml={key}")
        return

    if path_part == "stats":
        print("\n🔍 Récupération et parsing de /stats (roster complet)...")
        html = fetch(STATS_URL)
        sections = parse_section_tables(html)
        new_physics = build_roster_physics(sections, resolve)
        new_frame_data: Dict[str, Dict[str, dict]] = {}
        source_label = "ultimateframedata.com/stats"

    else:
        print(f"\n🔍 Récupération et parsing de la page personnage ({path_part})...")
        html = fetch(args.url)

        resolved_key = resolve(path_part.replace("_", " ").title()) or slug_to_yaml_key(path_part)
        # Cas spécial Ice Climbers : une seule page site, mais deux clés
        # characters.yaml distinctes (popo/nana, cf. CHARACTER_KIND_MAP).
        # On écrit la MÊME donnée dans les deux, faute de mieux — la
        # page ne distingue pas Popo de Nana individuellement.
        target_keys = (["popo", "nana"] if resolved_key == "__ICE_CLIMBERS_SPECIAL__"
                        else [resolved_key])
        if resolved_key == "__ICE_CLIMBERS_SPECIAL__":
            print("  ℹ️  Page Ice Climbers détectée — données dupliquées dans "
                  "popo ET nana (pas de distinction individuelle sur cette page).")

        misc = parse_character_misc_info(html)
        new_physics = {k: dict(misc) for k in target_keys} if misc else {}

        frame_data_sections = parse_character_frame_data(html)
        new_frame_data = {k: frame_data_sections for k in target_keys} if frame_data_sections else {}

        source_label = f"ultimateframedata.com/{path_part}"

        if frame_data_sections:
            n_moves = sum(len(moves) for moves in frame_data_sections.values())
            print(f"  {n_moves} coup(s) trouvé(s) dans {len(frame_data_sections)} "
                  f"section(s) : {list(frame_data_sections.keys())}")

    if not new_physics and not new_frame_data:
        print("\n⚠️  Aucune donnée exploitable extraite — rien à fusionner.")
        return

    header, existing = load_yaml_preserving_header(out_path)

    merged, changelog_physics = merge_physics_into_yaml(existing, new_physics, source_label)
    merged, changelog_frame_data = merge_frame_data_into_yaml(merged, new_frame_data, source_label)
    changelog = changelog_physics + changelog_frame_data

    print(f"\n📋 {len(changelog)} changement(s) détecté(s) :")
    for line in changelog[:40]:
        print(f"   • {line}")
    if len(changelog) > 40:
        print(f"   ... et {len(changelog) - 40} autres")

    if not args.apply:
        print(f"\n💡 DRY-RUN — rien n'a été écrit. Relance avec --apply pour écrire dans {out_path}.")
        return

    write_yaml(header, merged, out_path)
    print(f"\n✅ {out_path} mis à jour ({len(changelog)} changement(s)).")


if __name__ == "__main__":
    main()
