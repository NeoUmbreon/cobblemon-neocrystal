import json
import pyjson5
import re
import subprocess
from pathlib import Path
import pandas as pd
import os
import time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import math

PROJECT_ROOT = Path(__file__).resolve().parent

TBCS_TRAINERS_EXPORT_DIR = (
    PROJECT_ROOT
    / "data"
    / "molang"
    / "challengemode_trainers"
)

TRAINER_REGISTRY = (
    PROJECT_ROOT
    / "data"
    / "molang"
    / "trainers.json"
)

INTERACTIONS_DIR = (
    PROJECT_ROOT
    / "datapacks"
    / "CobblemonJohto"
    / "data"
    / "cobblemon"
    / "dialogues"
    / "interactions"
)

NPC_DIR = (
    PROJECT_ROOT
    / "datapacks"
    / "CobblemonJohto"
    / "data"
    / "cobblemon"
    / "npcs"
    / "trainers"
)

KANTO_FOLDERS = {
    "route1","route2","route3","route4","route5","route6","route7","route8","route9",
    "route10","route11","route12","route13","route14","route15","route17","route18",
    "route19","route20","route21","route24","route25",
    "pewtergym","ceruleangym","vermiliongym","celadongym",
    "fuchsiagym","saffrongym","cinnabargym",
    "seafoamislands","pokemonmansion","viridianforest"
}

SPAWNS_SRC_DIR = (
    PROJECT_ROOT
    / "datapacks"
    / "CobblemonJohto"
    / "data"
    / "cobblemon"
    / "spawn_pool_world"
)

CHALLENGE_SPAWNS_OUT_DIR = (
    PROJECT_ROOT
    / "datapacks"
    / "CobblemonJohtoChallengeSpawns"
    / "data"
    / "cobblemon"
    / "spawn_pool_world"
)

SPAWN_LEVEL_RATIO = 0.80
SKIP_SPAWN_DIRS = {"safari_zone", "special"}
SKIP_BUCKETS = {"swarm"}

# Checked in order against each spawn's id, context, and presets
ENCOUNTER_RULES = [
    ("sound", ("sound_active",)),
    ("swarm", ("swarm_active",)),
    ("old_rod", ("old_rod",)),
    ("good_rod", ("good_rod",)),
    ("super_rod", ("super_rod",)),
    ("surf", ("surf",)),
    ("grass", ("grass", "indoor", "grounded")),
]

ROD_LEVEL_INCREASE = {
    "old_rod": 5,    # Level 15 - Route 32
    "good_rod": 10,  # Level 30 - Olivine City
    "super_rod": 15, # Level 55 - Route 12 (Kanto)
}

# spawn filename; (trainer folder, level offset)
GRASS_AREA_FALLBACKS = {
    "route_29": ("route30", -2),
    "route_46": ("route30", -2),
    "dark_cave_route_31_side": ("route31", -1),
    "sprout_tower_2f": ("sprouttower", 0),
    "ruins_of_alph_underground_hall": ("route32", -3),
    "union_cave_1f": ("route32", 0),
    "union_cave_b1f": ("route32", 2),
    "union_cave_b2f": ("unioncave", 0),
    "slowpoke_well_b1f": ("slowpokewell", 0),
    "slowpoke_well_b2f": ("unioncave", 0),
    "burned_tower_1f": ("route37", 1),
    "burned_tower_b1f": ("route37", 2),
    "cliff_cave": ("route47", -2),
    "route_48": ("route47", 0),
    "mount_mortar_1f_entrance": ("route42", 0),
    "mount_mortar_1f_back": ("route42", 0),
    "mount_mortar_b1f": ("route42", 2),
    "mount_mortar_2f": ("mtmortar", 0),
    "ice_path_b1f": ("route44", 0),
    "ice_path_b3f": ("route44", 1),
    "blackthorn": ("route45", 0),
    "dark_cave_route_45_side": ("route45", 0),
    "bell_tower_2f": ("radiotower", 0),
    "whirl_islands_1f": ("radiotower", -1),
    "whirl_islands_b1f": ("radiotower", 0),
    "whirl_islands_b2f": ("radiotower", 1),
    "tohjo_falls": ("route27", -2),
    "victory_road_1f": ("route26", 2),
}
SURF_AREA_FALLBACKS = {
    "new_bark": ("route30", -2),
    "cherrygrove": ("route30", -1),
    "dark_cave_route_31_side": ("route31", -1),
    "violet": ("route31", 0),
    "ruins_of_alph": ("route31", 0),
    "union_cave_1f": ("route32", 0),
    "union_cave_b1f": ("route32", 2),
    "union_cave_b2f": ("unioncave", 0),
    "slowpoke_well_b1f": ("slowpokewell", 0),
    "slowpoke_well_b2f": ("unioncave", 0),
    "ecruteak": ("route37", 0),
    "olivine": ("route39", 0),
    "cianwood": ("cianwoodgym", 0),
    "cliff_edge_gate": ("route47", -2),
    "mount_mortar_1f_entrance": ("route42", 0),
    "mount_mortar_b1f": ("route42", 2),
    "mount_mortar_2f": ("mtmortar", 0),
    "blackthorn": ("route45", 0),
    "dark_cave_route_45_side": ("route45", 0),
    "whirl_islands_1f": ("radiotower", -1),
    "whirl_islands_b2f": ("radiotower", 1),
    "tohjo_falls": ("route27", -2),
}

TEAMS_XLSX_PATH = PROJECT_ROOT / "challengemode_trainers.xlsx"

if TEAMS_XLSX_PATH.exists():
    ENABLE_CHALLENGE_MODE = True
else:
    ENABLE_CHALLENGE_MODE = False

def load_excel_teams(valid_items, valid_moves, excel_file):
    if not ENABLE_CHALLENGE_MODE:
        return {}

    df = excel_file.parse()

    teams = {}

    for row in df.to_dict('records'):
        if pd.isna(row["Folder"]) or pd.isna(row["Trainer"]):
            break
        
        folder = str(row["Folder"]).strip().lower()
        trainer = str(row["Trainer"]).strip().lower()
        
        teams.setdefault(trainer, {"party": {}})
        teams[trainer]["name"] = " ".join([str(row["Trainer Class"]),str(row["Name"])]) if not pd.isna(row["Trainer Class"]) else str(row["Name"])

        if "Bag" in row and not pd.isna(row["Bag"]):
                    bag = parse_bag_items(row["Bag"])
                    if bag:
                        teams[trainer]["bag"] = bag

        if "AI Type" in row and not pd.isna(row["AI Type"]):
            ai = {"type": str(row["AI Type"]).strip().lower()}

            if "AI Data" in row and not pd.isna(row["AI Data"]):
                try:
                    ai["data"] = pyjson5.decode(f"{{{row['AI Data']}}}")
                except:
                    print(f"Error: Couldn't load AI Data for {trainer}")

            teams[trainer]["ai"] = ai

        pokemon = {}

        pokemon["species"] = (
            str(row["Species"])
            .strip()
            .lower()
            .replace("'", "")
            .replace("’", "")
            .replace(".", "")
            .replace(" ", "")
        )
        
        if not pd.isna(row["Gender"]):
            opt = {
                "M": "MALE",
                "F": "FEMALE"
            }
            gender = opt.get(str(row["Gender"]).upper())

            if gender:
                pokemon["gender"] = gender
        
        if not pd.isna(row["Item"]):
            item = (
                str(row["Item"])
                .strip()
                .lower()
                .replace(" ", "_")
                .replace("-", "_")
            )

            if item not in valid_items:
                raise ValueError(f"Invalid item: {item}")
            else:
                pokemon["helditem"] = item

        if not pd.isna(row["Ability"]):
            ability = (
                str(row["Ability"])
                .strip()
                .lower()
                .replace("'", "")
                .replace("’", "")
                .replace(".", "")
                .replace(" ", "")
            )
            # validate?
            pokemon["ability"] = ability
        
        pokemon["level"] = int(row["Level"]) if not pd.isna(row["Level"]) else 1
        
        if not pd.isna(row["EVs"]):
            try:
                evs = pyjson5.decode(f"{{{row['EVs']}}}")
            except:
                species = pokemon["species"]
                print(f"Error: Couldn't load EVs for {trainer}'s {species}")
            else:
                pokemon["evs"] = evs

        if not pd.isna(row["Nature"]):
            nature = (
                str(row["Nature"])
                .strip()
                .lower()
            )
            # validate?
            pokemon["nature"] = nature
        
        if not pd.isna(row["IVs"]):
            try:
                ivs = pyjson5.decode(f"{{{row['IVs']}}}")
            except:
                pokemon["ivs"] = int(row["IVs"])
            else:
                pokemon["ivs"] = ivs

        moveset = []
        for col in ["Move1", "Move2", "Move3", "Move4"]:
            if not pd.isna(row[col]):
                move = (
                    str(row[col])
                    .strip()
                    .lower()
                    .replace(" ", "")
                    .replace("-", "")
                )

                if move not in valid_moves:
                    raise ValueError(f"Invalid move: {move}")
                else:
                    moveset.append(move)

        if moveset:
            pokemon["moveset"] = ",".join(moveset)

        teams[trainer]["party"][len(teams[trainer]["party"])] = pokemon

    return teams


def load_trainer_folder_means(excel_file):
    """Get average trainer Pokemon level per area"""
    df = excel_file.parse()
    levels_by_folder = {}

    for row in df.to_dict("records"):
        if pd.isna(row["Folder"]) or pd.isna(row["Level"]):
            continue
        key = str(row["Folder"]).strip().lower().replace(" ", "")
        levels_by_folder.setdefault(key, []).append(float(row["Level"]))

    return {folder: sum(levels) / len(levels) for folder, levels in levels_by_folder.items()}

def classify_spawn(spawn: dict) -> str:
    """Grass, surf, rods, sound, swarm"""
    parts = [str(spawn.get("id", "")), str(spawn.get("context", ""))]
    for preset in spawn.get("presets", []):
        parts.append(str(preset))
    tags = " ".join(parts).lower()

    for bucket, tokens in ENCOUNTER_RULES:
        for tok in tokens:
            if tok in tags:
                return bucket

    return "other"

def weighted_avg_level(spawns) -> float:
    """Weighted average level of a list of spawns"""
    total_weight = 0.0
    weighted_sum = 0.0

    for spawn in spawns:
        # Level or level range e.g. "4" or "5-10"
        bounds = [int(p) for p in str(spawn["level"]).split("-")]
        midpoint = (bounds[0] + bounds[-1]) / 2.0
        weight = float(spawn.get("weight", 1.0))
        weighted_sum += midpoint * weight
        total_weight += weight

    if total_weight == 0:
        return 0.0
    return weighted_sum / total_weight


def shift_level(level_val, delta: int) -> str:
    """Shift a level or level range by delta"""
    parts = [int(p) for p in str(level_val).split("-")]
    shifted = [max(1, min(100, p + delta)) for p in parts]
    if len(shifted) == 1:
        return str(shifted[0])
    return f"{shifted[0]}-{max(shifted)}"

def generate_challenge_spawns(folder_means: dict):
    """Scale wild spawn levels to match challenge trainers and export to separate datapack"""
    all_fallbacks = list(GRASS_AREA_FALLBACKS.values()) + list(SURF_AREA_FALLBACKS.values())
    missing = sorted({folder for folder, _ in all_fallbacks if folder not in folder_means})
    if missing:
        raise ValueError(f"Fallback trainer folders missing from Excel: {missing}")

    generated = 0
    skipped = 0

    for src_file in sorted(SPAWNS_SRC_DIR.rglob("*.json")):
        rel_path = src_file.relative_to(SPAWNS_SRC_DIR)
        if any(part in SKIP_SPAWN_DIRS for part in rel_path.parts[:-1]):
            continue

        # Skip if no matching trainer folder in Excel
        stem = src_file.stem.lower()
        default_key = stem.replace("_", "")
        if default_key not in folder_means and stem not in GRASS_AREA_FALLBACKS and stem not in SURF_AREA_FALLBACKS:
            skipped += 1
            continue

        with open(src_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Group spawns by grass, surf, rods
        buckets = {}
        for spawn in data.get("spawns", []):
            if "level" in spawn:
                bucket = classify_spawn(spawn)
                buckets.setdefault(bucket, []).append(spawn)

        if not buckets:
            continue

        for bucket_name, bucket_spawns in buckets.items():
            if bucket_name in SKIP_BUCKETS:
                continue

            if bucket_name in ROD_LEVEL_INCREASE:
                delta = ROD_LEVEL_INCREASE[bucket_name]
            else:
                fallbacks = SURF_AREA_FALLBACKS if bucket_name == "surf" else GRASS_AREA_FALLBACKS
                folder_key, offset = fallbacks.get(stem, (default_key, 0))
                if folder_key not in folder_means:
                    continue

                target = math.floor(folder_means[folder_key] * SPAWN_LEVEL_RATIO) + offset
                delta = max(0, math.floor(target - weighted_avg_level(bucket_spawns)))

            # Shift the whole group up together to reach target avg
            if delta != 0:
                for spawn in bucket_spawns:
                    spawn["level"] = shift_level(spawn["level"], delta)

        out_file = CHALLENGE_SPAWNS_OUT_DIR / rel_path
        out_file.parent.mkdir(parents=True, exist_ok=True)
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        generated += 1

    return generated, skipped

def load_validation_lists(excel_file):
    df = excel_file.parse("Lists")

    def normalize_item(val):
        return (
            str(val)
            .strip()
            .lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

    def normalize_move(val):
        return (
            str(val)
            .strip()
            .lower()
            .replace(" ", "")
            .replace("-", "")
        )
    items = set()
    moves = set()

    if "ItemsList" in df.columns:
        items = {
            normalize_item(v)
            for v in df["ItemsList"]
            if not pd.isna(v)
        }

    if "MovesList" in df.columns:
        moves = {
            normalize_move(v)
            for v in df["MovesList"]
            if not pd.isna(v)
        }

    #print("Sample items:", list(items)[:10])
    #print("Sample moves:", list(moves)[:10])

    return items, moves

def parse_bag_items(bag_str: str) -> list[dict]:
    """Parse Bag column into RCTApi item bag format."""
    bag = []

    for entry in str(bag_str).split(","):
        entry = entry.strip()
        if not entry:
            continue
        if ":" not in entry:
            raise ValueError(f"Invalid bag entry (expected 'item:quantity'): '{entry}'")

        item_part, qty_part = entry.rsplit(":", 1)
        item = (
            item_part.strip()
            .lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        if ":" not in item:
            item = f"cobblemon:{item}"

        try:
            quantity = int(qty_part.strip())
        except ValueError:
            raise ValueError(f"Invalid bag item quantity in '{entry}'")

        if quantity <= 0:
            raise ValueError(f"Bag item quantity must be positive in '{entry}'")

        bag.append({
            "item": item,
            "quantity": quantity
        })
    
    return {str(i): item for i, item in enumerate(bag)}

def index_files_by_name(root: Path, suffix: str = "") -> dict:
    """Map each file's name (minus `suffix`) to the folder holding it"""
    return {path.stem.removesuffix(suffix): path.parent.name for path in root.rglob(f"*{suffix}.json")}

def get_trainer_files(registry: dict, npc_folders: dict, interaction_folders: dict):
    """List the files to rewrite for every registered trainer
    For NPC classes, treat registry key as filename.
    For interaction files, instead use doubles_id if it exists."""
    interaction_files = set()
    npc_files = []

    for npc_class, data in registry.items():
        trainer_id = data.get("doubles_id") or npc_class
        interaction_files.add((trainer_id, interaction_folders[trainer_id]))
        npc_files.append((npc_class, npc_folders[npc_class]))

    return sorted(interaction_files), sorted(npc_files)

def validate_challenge_trainers(trainer_ids, registry: dict, doubles_teams: set):
    problems = []

    # Doubles teams are battled under their shared name
    battleable = {npc_class for npc_class, data in registry.items() if not data.get("doubles_id")} | doubles_teams

    for trainer_id in trainer_ids:
        # Numeric variants (e.g. "azalea_silver1") are keyed off their base NPC class
        base_class = re.sub(r"\d+$", "", trainer_id)

        if trainer_id in battleable or base_class in battleable:
            continue

        doubles_id = registry.get(base_class, {}).get("doubles_id")
        if doubles_id:
            problems.append(f"'{trainer_id}' should be '{doubles_id}'")
        else:
            problems.append(f"'{trainer_id}' is not registered in {TRAINER_REGISTRY.name}")

    if problems:
        raise ValueError("Challenge mode trainers are not registered in the map:\n  " + "\n  ".join(problems))

def get_battle_music(trainer_id: str, folder: str) -> int:
    if trainer_id.startswith("lance") or trainer_id == "red":
        return 16  # Champion music
    if trainer_id.startswith("rocket"):
        return 14  # Rocket music
    if folder == "silver":
        return 13  # Rival music
    if trainer_id.startswith(("falkner","bugsy","whitney","morty","chuck","jasmine","pryce","clair","will","koga","bruno","karen")):
        return 12  # Johto Gym Leader & Elite Four music
    if trainer_id.startswith(("brock","misty","surge","erika","janine","sabrina","blaine","blue")):
        return 18  # Kanto Gym Leader music
    if folder in KANTO_FOLDERS:
        return 17  # Kanto trainer music
    return 11  # Default Johto trainer

def build_battle_action(trainer_id: str, folder: str):
    music_id = get_battle_music(trainer_id, folder)

    actions = [
        "q.dialogue.close;",
        f"q.run_script('cobblemon:start_battle', {music_id});"
    ]

    return actions

def update_npc_class(npc_class: str, folder: str):
    """Point an NPC class's interaction field at the shared molang script"""
    npc_file = NPC_DIR / folder / f"{npc_class}.json"

    with open(npc_file, "r", encoding="utf-8") as f:
        npc_data = json.load(f)

    npc_data["interaction"] = {
        "type": "script",
        "script": "johto:trainer_dialogue_handler"
    }

    # write back
    with open(npc_file, "w", encoding="utf-8") as f:
        json.dump(npc_data, f, indent=4, ensure_ascii=False)

    #print(f"Updated NPC: {npc_file}")

    return True

def export_challenge_trainers(excel_teams):
    TBCS_TRAINERS_EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    for trainer_id, data in excel_teams.items():
        output_file = TBCS_TRAINERS_EXPORT_DIR / f"{trainer_id}.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        #print(f"Exported trainer file: {output_file}")

def update_trainer_interaction(trainer_id: str, folder: str):
    """Modify a trainer's dialogue file to always flow to battle, and to use our battle script"""
    interaction_file = INTERACTIONS_DIR / folder / f"{trainer_id}_interaction.json"

    with open(interaction_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Update battle pages
    battle_action = build_battle_action(trainer_id, folder)

    for page in data.get("pages", []):
        input_data = page.get("input")
        if not isinstance(input_data, dict):
            continue

        options = input_data.get("options")
        if not isinstance(options, list):
            continue

        battle_options = [opt for opt in options if isinstance(opt["action"], list) and any("start_battle(q.player)" in line for line in opt["action"])]
        if not battle_options:
            continue

        # Keep only battle option
        input_data["options"] = battle_options
        input_data["options"][0]["action"] = battle_action

        # Timeout/escape: Goto to battle action
        #page_id = page["id"]
        #value = battle_options[0]["value"]
        
        #goto_battle = [
        #    f"q.dialogue.current_page.id != '{page_id}' ? q.dialogue.set_page('{page_id}');",
        #    f"q.dialogue.input('{value}');"
        #]

        # Add timeout
        #input_data["timeout"] = {
        #    "duration": 3,
        #    "showTimer": True,
        #    "action": f"q.dialogue.input('{value}');",
        #}

        # Add dialogue skip to battle
        data["escapeAction"] = battle_action


    with open(interaction_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    #print(f"Updated interaction: {interaction_file}")
    return True


def get_latest_tag():
    """Get the most recent version tag (X.Y.Z) that is an ancestor of HEAD."""
    try:
        result = subprocess.run(
            ["git", "tag", "-l", "*.*.*", "--merged", "HEAD"],
            capture_output=True, text=True, check=True
        )
        tags = result.stdout.strip().split()
        if not tags:
            return None
        
        def parse_version(tag):
            return tuple(map(int, tag.split('.')))
        
        return max(tags, key=parse_version)
    except subprocess.CalledProcessError:
        return None


def get_version_info():
    """Get version info from git. Returns None if git unavailable or not in a repo."""
    # Check if git is available and we're in a git repo
    try:
        subprocess.run(
            ["git", "rev-parse", "--git-dir"],
            capture_output=True, check=True
        )
    except (subprocess.CalledProcessError, FileNotFoundError, OSError):
        return None

    try:
        sha = subprocess.run(
            ["git", "rev-parse", "--short=7", "HEAD"],
            capture_output=True, text=True, check=True
        ).stdout.strip()

        branch = os.environ.get('GITHUB_REF_NAME') or subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, check=True
        ).stdout.strip()

        dirty = subprocess.run(
            ["git", "status", "--porcelain"],
            capture_output=True, text=True
        ).stdout.strip()
        if dirty:
            sha += "-dirty"

        # "stable" if HEAD on a version tag (X.Y.Z)
        try:
            tag = subprocess.run(
                ["git", "describe", "--tags", "--exact-match", "HEAD"],
                capture_output=True, text=True, check=True
            ).stdout.strip()
            if re.match(r'^\d+\.\d+\.\d+$', tag):
                return {"channel": "stable", "version": tag, "commit": sha, "branch": branch}
        except subprocess.CalledProcessError:
            pass

        # Else, "nightly"
        latest_tag = get_latest_tag()
        base_version = latest_tag if latest_tag else "1.0.0"
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        
        return {
            "channel": "nightly",
            "version": base_version,
            "commit": sha,
            "branch": branch,
            "stamp": stamp
        }
    except subprocess.CalledProcessError:
        return None


def inject_infolist_version(version_info: dict):
    infolist_path = PROJECT_ROOT / "datapacks" / "CobblemonJohto" / "data" / "tools" / "function" / "infolist.mcfunction"
    
    with open(infolist_path, "r", encoding="utf-8") as file:
        lines = file.readlines()

    commit = version_info["commit"]
    # Get full SHA
    full_sha = commit
    try:
        full_sha = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True
        ).stdout.strip()
    except subprocess.CalledProcessError:
        # Fallback: strip -dirty from short SHA if present
        full_sha = commit.replace("-dirty", "")

    if version_info["channel"] == "stable":
        # Version: <tag>
        components = [
            {"text": "Version: "},
            {"text": f'{version_info["version"]}', "color": "aqua"}
        ]
    else:
        # Version: <tag>-nightly <date> <time> <branch> <commit> (full SHA on hover/click)
        components = [
            {"text": "Version: "},
            {"text": f'{version_info["version"]}-nightly ', "color": "gold"},
            {"text": f'{version_info["stamp"]} ', "color": "gray"},
            {"text": f'{version_info["branch"]} ', "color": "dark_aqua"},
            {
                "text": commit,
                "color": "dark_gray",
                "hoverEvent": {"action": "show_text", "value": f"Click to copy: {full_sha}"},
                "clickEvent": {"action": "copy_to_clipboard", "value": full_sha}
            }
        ]

    new_line = f'tellraw @s {json.dumps(components)}\n'

    lines[1] = new_line

    with open(infolist_path, "w", encoding="utf-8") as f:
        f.writelines(lines)


def main():
    start = time.time()

    load_registry_start = time.time()
    with open(TRAINER_REGISTRY, "r", encoding="utf-8") as f:
        registry = json.load(f)

    version_info = get_version_info()
    if version_info:
        print(f"Build version: {version_info['channel']} {version_info['version']} ({version_info['commit']})")
        inject_infolist_version(version_info)
    elif os.environ.get('GITHUB_ACTIONS'):
        raise RuntimeError("Version detection failed in CI environment")
    else:
        print("No git repository or git not available; skipping version injection")

    npc_folders = index_files_by_name(NPC_DIR)
    interaction_folders = index_files_by_name(INTERACTIONS_DIR, "_interaction")
    doubles_teams = {data["doubles_id"] for data in registry.values() if data.get("doubles_id")}
    print(f"Loaded {len(registry)} trainers from {TRAINER_REGISTRY.name} in {time.time() - load_registry_start:.2f}s")

    if ENABLE_CHALLENGE_MODE:
        load_excel_start = time.time()
        excel_file = pd.ExcelFile(TEAMS_XLSX_PATH)
        print(f"Loaded Excel file in {time.time() - load_excel_start:.2f}s")

        validation_start = time.time()
        valid_items, valid_moves = load_validation_lists(excel_file)
        print(f"Validation lists loaded in {time.time() - validation_start:.2f}s")

        if not valid_items:
            raise ValueError("No items loaded from Lists sheet!")

        if not valid_moves:
            raise ValueError("No moves loaded from Lists sheet!")

        process_excel_start = time.time()
        excel_teams = load_excel_teams(valid_items, valid_moves, excel_file)
        
        # Show a few samples
        #for i, (k, v) in enumerate(excel_teams.items()):
        #    print(f"Sample {i}: {k} -> {len(v)} mons")
        #    if i >= 70:
        #        break

        validate_challenge_trainers(excel_teams, registry, doubles_teams)

        export_challenge_trainers(excel_teams)
        print(f"Processed {len(excel_teams)} Excel teams in {time.time() - process_excel_start:.2f}s")

        spawn_start = time.time()
        folder_means = load_trainer_folder_means(excel_file)
        generated_spawns, skipped_spawns = generate_challenge_spawns(folder_means)
        print(f"Generated {generated_spawns} challenge spawn files (skipped {skipped_spawns}) in {time.time() - spawn_start:.2f}s")
    else:
        print("Challenge mode disabled, skipping Excel loading")

    processing_start = time.time()
    interaction_files, npc_files = get_trainer_files(registry, npc_folders, interaction_folders)

    def _update_trainer_interaction(trainer_id: str, folder: str):
        try:
            update_trainer_interaction(trainer_id, folder)
            return True
        except Exception as e:
            print(f"FAILED: {folder}/{trainer_id}_interaction.json")
            print(e)
            return False

    def _update_npc_class(npc_class: str, folder: str):
        try:
            update_npc_class(npc_class, folder)
            return True
        except Exception as e:
            print(f"FAILED: {folder}/{npc_class}.json")
            print(e)
            return False

    with ThreadPoolExecutor(max_workers=8) as executor:
        interaction_futures = [executor.submit(_update_trainer_interaction, *file) for file in interaction_files]
        npc_futures = [executor.submit(_update_npc_class, *file) for file in npc_files]

        interaction_count = sum(1 for future in as_completed(interaction_futures) if future.result())
        npc_count = sum(1 for future in as_completed(npc_futures) if future.result())
    
    print(f"Modified {interaction_count}/{len(interaction_files)} interaction files and {npc_count}/{len(npc_files)} NPC files in {time.time() - processing_start:.2f}s")
    print(f"Done. Total time: {time.time() - start:.2f}s")

if __name__ == "__main__":
    main()