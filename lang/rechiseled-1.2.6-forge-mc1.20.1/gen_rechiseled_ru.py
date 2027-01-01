# -*- coding: utf-8 -*-
"""
Task L2 generator: RU translations for
  - rechiseled-1.2.6-forge-mc1.20.1.jar  (assets/rechiseled/lang/en_us.json, 3656 keys)
  - rechiseled_chipped-2.0-1.20.1.jar    (assets/rechiseled_chipped/lang/en_us.json, 0 keys = {})

Sources (read-only): C:\\Users\\macto\\AppData\\Roaming\\FreesmLauncher\\instances\\Verdant Idea\\minecraft\\mods
Outputs (relative to verdant-ru root = parents[2] of this file):
  lang/rechiseled-1.2.6-forge-mc1.20.1/rechiseled.ru.json
  lang/rechiseled_chipped-2.0-1.20.1/rechiseled_chipped.ru.json

Method: python dictionary+templates.
- 45 vanilla bases (from jar chiseling_recipes filenames + lang-only bases
  purpur / mossy_cobblestone) with RU nominative/genitive phrases and material
  adjectives cross-checked against vanilla RU terms and other mods' ru_ru in
  this pack (e.g. Glowstone=светокамень, Deepslate=глубинный сланец,
  Netherrack=незерак (JE), Dark Oak=доски из тёмного дуба,
  Jungle=доски из тропического дерева, Warped=искажённые, Crimson=багряные).
- 119 pattern ids classified as adj-on-base / noun-head / brick-pattern /
  brick-paving / pattern-noun / crate, rendered from RU adjective lexicon
  (with genitive forms) and head-noun lexicon (with genitive forms).
- Stairs/Slab follow shipped pack convention (Botania/AE2/TConstruct ru):
  "Ступени из <genitive>" / "Плита из <genitive>".
- *_connecting keys reuse the phrase of the stripped core (verified against EN).
- Every key is emitted; script asserts exact key coverage, %-placeholder
  preservation, EN stairs/slab=base+" Stairs/Slab" relation, and EN
  adjective/head token sanity for each pattern (mismatches -> overrides).
"""
import json, os, sys, zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
SRC_ROOT = r"C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft\mods"
JAR1, NS1, STEM1 = "rechiseled-1.2.6-forge-mc1.20.1.jar", "rechiseled", "rechiseled-1.2.6-forge-mc1.20.1"
JAR2, NS2, STEM2 = "rechiseled_chipped-2.0-1.20.1.jar", "rechiseled_chipped", "rechiseled_chipped-2.0-1.20.1"
OUT_ROOT = Path(__file__).resolve().parents[2]  # verdant-ru

# ---------------- adjective lexicon: key -> (stem, class) ----------------
# classes: HARD (ый/ая/ое/ые; ого/ой/ых), SOFT (ий/яя/ее/ие; его/ей/их),
#          GKH  (к/г/х stem: ий/ая/ое/ие; ого/ой/их), OY (ой/ая/ое/ые; ого/ой/ых)
ADJ = {
    # pattern adjectives
    "diagonal": ("диагональн", "HARD"), "large": ("больш", "OY"),
    "small": ("маленьк", "GKH"), "rotated": ("повёрнут", "HARD"),
    "bordered": ("окаймлённ", "HARD"), "framed": ("обрамлённ", "HARD"),
    "chiseled": ("резн", "OY"), "patterned_adj": ("узорчат", "HARD"),
    "dotted": ("крапчат", "HARD"), "wavy": ("волнист", "HARD"),
    "woven": ("плетён", "HARD"), "smooth": ("гладк", "GKH"),
    "polished": ("полированн", "HARD"), "shiny": ("блестящ", "SOFT"),
    "rocky": ("скалист", "HARD"), "slanted": ("наклонн", "HARD"),
    "inverted": ("инвертированн", "HARD"), "weathered": ("выветренн", "HARD"),
    "dented": ("помят", "HARD"), "pulverized": ("измельчённ", "HARD"),
    "crushed": ("крошен", "HARD"), "compacted": ("уплотнённ", "HARD"),
    "cobbled": ("булыжн", "HARD"), "carved": ("вырезанн", "HARD"),
    "cut": ("тёсан", "HARD"), "edged": ("гранён", "HARD"),
    "decorated": ("декорированн", "HARD"), "bundled": ("связанн", "HARD"),
    "striped": ("полосат", "HARD"), "slated": ("сланцев", "HARD"),
    "glossy": ("глянцев", "HARD"), "swirling": ("завихрённ", "HARD"),
    "spotted": ("пятнист", "HARD"), "muddy": ("грязн", "HARD"),
    "tilled": ("вспаханн", "HARD"), "sheared": ("срезанн", "HARD"),
    "processed": ("обработанн", "HARD"), "reinforced": ("усиленн", "HARD"),
    "indented": ("вдавленн", "HARD"), "meteoric": ("метеоритн", "HARD"),
    "jagged": ("зубчат", "HARD"), "organic": ("органическ", "GKH"),
    "spiral": ("спиральн", "HARD"), "sided": ("боков", "OY"),
    "compressed": ("сжат", "HARD"), "brick_adj": ("кирпичн", "HARD"),
    # material adjectives
    "oak_m": ("дубов", "HARD"), "spruce_m": ("елов", "HARD"),
    "birch_m": ("берёзов", "HARD"), "jungle_m": ("тропическ", "GKH"),
    "acacia_m": ("акациев", "HARD"), "darkoak_m": ("тёмно-дубов", "HARD"),
    "mangrove_m": ("мангров", "HARD"), "cherry_m": ("вишнёв", "HARD"),
    "bamboo_m": ("бамбуков", "HARD"), "crimson_m": ("багрян", "HARD"),
    "warped_m": ("искажённ", "HARD"),
    "amethyst_m": ("аметистов", "HARD"), "bone_m": ("костян", "OY"),
    "coal_m": ("угольн", "HARD"), "copper_m": ("медн", "HARD"),
    "diamond_m": ("алмазн", "HARD"), "emerald_m": ("изумрудн", "HARD"),
    "gold_m": ("золот", "OY"), "iron_m": ("железн", "HARD"),
    "lapis_m": ("лазуритов", "HARD"), "netherite_m": ("незеритов", "HARD"),
    "purpur_m": ("пурпурн", "HARD"), "quartz_m": ("кварцев", "HARD"),
    "redstone_m": ("редстоунов", "HARD"),
    "andesite_m": ("андезитов", "HARD"), "basalt_m": ("базальтов", "HARD"),
    "blackstone_m": ("чернокамен", "HARD"), "diorite_m": ("диоритов", "HARD"),
    "dirt_m": ("землян", "OY"), "glowstone_m": ("светокаменн", "HARD"),
    "granite_m": ("гранитн", "HARD"), "obsidian_m": ("обсидианов", "HARD"),
    "stone_m": ("каменн", "HARD"), "sandstone_m": ("песчаников", "HARD"),
    "prismarine_m": ("призмаринов", "HARD"),
}
# full-form overrides for irregular adjectives: key -> {(case,gender,number): form}
ADJ_FORMS = {
    "cracked": {
        ("nom", "m", "sg"): "потрескавшийся", ("nom", "f", "sg"): "потрескавшаяся",
        ("nom", "n", "sg"): "потрескавшееся", ("nom", "pl", "pl"): "потрескавшиеся",
        ("gen", "m", "sg"): "потрескавшегося", ("gen", "f", "sg"): "потрескавшейся",
        ("gen", "n", "sg"): "потрескавшегося", ("gen", "pl", "pl"): "потрескавшихся"},
    "dark": {
        ("nom", "m", "sg"): "тёмный", ("nom", "f", "sg"): "тёмная",
        ("nom", "n", "sg"): "тёмное", ("nom", "pl", "pl"): "тёмные",
        ("gen", "m", "sg"): "тёмного", ("gen", "f", "sg"): "тёмной",
        ("gen", "n", "sg"): "тёмного", ("gen", "pl", "pl"): "тёмных"},
    "waxed": {
        ("nom", "m", "sg"): "вощёный", ("nom", "f", "sg"): "вощёная",
        ("nom", "n", "sg"): "вощёное", ("nom", "pl", "pl"): "вощёные",
        ("gen", "m", "sg"): "вощёного", ("gen", "f", "sg"): "вощёной",
        ("gen", "n", "sg"): "вощёного", ("gen", "pl", "pl"): "вощёных"},
}

def adj_form(key, case, gender, number):
    if key in ADJ_FORMS:
        return ADJ_FORMS[key][(case, gender, number)]
    stem, cls = ADJ[key]
    if case == "nom":
        if cls == "HARD": suf = {"m": "ый", "f": "ая", "n": "ое", "pl": "ые"}
        elif cls == "SOFT": suf = {"m": "ий", "f": "яя", "n": "ее", "pl": "ие"}
        elif cls == "GKH": suf = {"m": "ий", "f": "ая", "n": "ое", "pl": "ие"}
        else: suf = {"m": "ой", "f": "ая", "n": "ое", "pl": "ые"}  # OY
    else:
        if cls == "SOFT": suf = {"m": "его", "f": "ей", "n": "его", "pl": "их"}
        elif cls == "GKH": suf = {"m": "ого", "f": "ой", "n": "ого", "pl": "их"}
        else: suf = {"m": "ого", "f": "ой", "n": "ого", "pl": "ых"}
    return stem + suf["pl" if number == "pl" else gender]

# ---------------- head nouns: key -> (gender, nom_sg, gen_sg, nom_pl, gen_pl) ----------------
HEADS = {
    "bricks_h": ("m", "кирпич", "кирпича", "кирпичи", "кирпичей"),
    "tiles_h": ("f", "плитка", "плитки", "плитки", "плиток"),
    "beams_h": ("f", "балка", "балки", "балки", "балок"),
    "squares_h": ("m", "квадрат", "квадрата", "квадраты", "квадратов"),
    "stripes_h": ("f", "полоса", "полосы", "полосы", "полос"),
    "circles_h": ("m", "круг", "круга", "круги", "кругов"),
    "ovals_h": ("m", "овал", "овала", "овалы", "овалов"),
    "crosses_h": ("m", "крест", "креста", "кресты", "крестов"),
    "gears_h": ("f", "шестерня", "шестерни", "шестерни", "шестерней"),
    "lines_h": ("f", "линия", "линии", "линии", "линий"),
    "rows_h": ("m", "ряд", "ряда", "ряды", "рядов"),
    "blobs_h": ("f", "капля", "капли", "капли", "капель"),
    "clumps_h": ("f", "грудка", "грудки", "грудки", "грудок"),
    "chunks_h": ("m", "кусок", "куска", "куски", "кусков"),
    "grooves_h": ("f", "бороздка", "бороздки", "бороздки", "бороздок"),
    "rhombuses_h": ("m", "ромб", "ромба", "ромбы", "ромбов"),
    "cubes_h": ("m", "куб", "куба", "кубы", "кубов"),
    "pillar_h": ("m", "столб", "столба", "столбы", "столбов"),
    "plating_h": ("f", "пластина", "пластины", "пластины", "пластин"),
    "scales_h": ("f", "чешуйка", "чешуйки", "чешуйки", "чешуек"),
    "ribs_h": ("n", "ребро", "ребра", "рёбра", "рёбер"),
    "waves_h": ("f", "волна", "волны", "волны", "волн"),
    "clovers_h": ("m", "клевер", "клевера", "клеверы", "клеверов"),
    "pipes_h": ("f", "труба", "трубы", "трубы", "труб"),
    "mosaic_h": ("f", "мозаика", "мозаики", "мозаики", "мозаики"),
    "pattern_h": ("m", "узор", "узора", "узоры", "узоров"),
    "fabric_h": ("f", "ткань", "ткани", "ткани", "тканей"),
    "cone_h": ("m", "конус", "конуса", "конусы", "конусов"),
    "mesh_h": ("f", "сетка", "сетки", "сетки", "сеток"),
    "crystal_h": ("m", "кристалл", "кристалла", "кристаллы", "кристаллов"),
    "skull_h": ("m", "череп", "черепа", "черепа", "черепов"),
    "path_h": ("f", "тропа", "тропы", "тропы", "троп"),
    "flooring_h": ("n", "покрытие", "покрытия", "покрытия", "покрытий"),
    "paving_h": ("f", "кладка", "кладки", "кладки", "кладок"),
}
def head_form(key, case, number):
    g, ns, gs, np_, gp = HEADS[key]
    if number == "pl": return (np_ if case == "nom" else gp), g, "pl"
    return (ns if case == "nom" else gs), g, "sg"

# ---------------- bases: nom_lower, gen_lower, head_gender, head_number, mat_adj|None, noun_tail|None ----------------
BASES = {
    # planks (head = доски, pl)
    "oak_planks": ("дубовые доски", "дубовых досок", "pl", "pl", "oak_m", None),
    "spruce_planks": ("еловые доски", "еловых досок", "pl", "pl", "spruce_m", None),
    "birch_planks": ("берёзовые доски", "берёзовых досок", "pl", "pl", "birch_m", None),
    "jungle_planks": ("доски из тропического дерева", "досок из тропического дерева", "pl", "pl", "jungle_m", None),
    "acacia_planks": ("акациевые доски", "акациевых досок", "pl", "pl", "acacia_m", None),
    "dark_oak_planks": ("доски из тёмного дуба", "досок из тёмного дуба", "pl", "pl", "darkoak_m", None),
    "mangrove_planks": ("мангровые доски", "мангровых досок", "pl", "pl", "mangrove_m", None),
    "cherry_planks": ("вишнёвые доски", "вишнёвых досок", "pl", "pl", "cherry_m", None),
    "bamboo_planks": ("бамбуковые доски", "бамбуковых досок", "pl", "pl", "bamboo_m", None),
    "crimson_planks": ("багряные доски", "багряных досок", "pl", "pl", "crimson_m", None),
    "warped_planks": ("искажённые доски", "искажённых досок", "pl", "pl", "warped_m", None),
    # *_block bases (head = блок, m sg; bone = костяной блок)
    "amethyst_block": ("блок аметиста", "блока аметиста", "m", "sg", "amethyst_m", None),
    "bone_block": ("костяной блок", "костяного блока", "m", "sg", "bone_m", None),
    "coal_block": ("блок угля", "блока угля", "m", "sg", "coal_m", None),
    "copper_block": ("блок меди", "блока меди", "m", "sg", "copper_m", None),
    "diamond_block": ("блок алмазов", "блока алмазов", "m", "sg", "diamond_m", None),
    "emerald_block": ("блок изумруда", "блока изумруда", "m", "sg", "emerald_m", None),
    "gold_block": ("блок золота", "блока золота", "m", "sg", "gold_m", None),
    "iron_block": ("блок железа", "блока железа", "m", "sg", "iron_m", None),
    "lapis_block": ("блок лазурита", "блока лазурита", "m", "sg", "lapis_m", None),
    "netherite_block": ("блок незерита", "блока незерита", "m", "sg", "netherite_m", None),
    "purpur": ("блок пурпура", "блока пурпура", "m", "sg", "purpur_m", None),
    "quartz_block": ("блок кварца", "блока кварца", "m", "sg", "quartz_m", None),
    "redstone_block": ("блок редстоуна", "блока редстоуна", "m", "sg", "redstone_m", None),
    # plain materials
    "andesite": ("андезит", "андезита", "m", "sg", "andesite_m", None),
    "basalt": ("базальт", "базальта", "m", "sg", "basalt_m", None),
    "blackstone": ("чёрный камень", "чёрного камня", "m", "sg", "blackstone_m", None),
    "blue_ice": ("синий лёд", "синего льда", "m", "sg", None, None),
    "cobbled_deepslate": ("булыжник из глубинного сланца", "булыжника из глубинного сланца", "m", "sg", "cobbled", "из глубинного сланца"),
    "cobblestone": ("булыжник", "булыжника", "m", "sg", None, None),
    "dark_prismarine": ("тёмный призмарин", "тёмного призмарина", "m", "sg", None, None),
    "diorite": ("диорит", "диорита", "m", "sg", "diorite_m", None),
    "dirt": ("земля", "земли", "f", "sg", "dirt_m", None),
    "end_stone": ("камень Края", "камня Края", "m", "sg", None, None),
    "glowstone": ("светокамень", "светокамня", "m", "sg", "glowstone_m", None),
    "granite": ("гранит", "гранита", "m", "sg", "granite_m", None),
    "mossy_cobblestone": ("замшелый булыжник", "замшелого булыжника", "m", "sg", None, None),
    "netherrack": ("незерак", "незерака", "m", "sg", None, None),
    "obsidian": ("обсидиан", "обсидиана", "m", "sg", "obsidian_m", None),
    "sandstone": ("песчаник", "песчаника", "m", "sg", "sandstone_m", None),
    "red_sandstone": ("красный песчаник", "красного песчаника", "m", "sg", None, None),
    "stone": ("камень", "камня", "m", "sg", "stone_m", None),
    # bricks bases (head pl)
    "nether_bricks": ("незер-кирпичи", "незер-кирпичей", "pl", "pl", None, None),
    "prismarine_bricks": ("призмариновые кирпичи", "призмариновых кирпичей", "pl", "pl", "prismarine_m", None),
    "red_nether_bricks": ("красные незер-кирпичи", "красных незер-кирпичей", "pl", "pl", None, None),
}

# ---------------- patterns: id -> (kind, [adj_keys], head_key, number, en_head_token|None, [en_adj_tokens]) ----------------
# kinds: adj_base | noun | brick_paving | brick_pattern | pattern_noun | crate | base_only
PATTERNS = {
    "tiles": ("noun", [], "tiles_h", "pl", "Tiles", []),
    "rotated_bricks": ("noun", ["rotated"], "bricks_h", "pl", "Bricks", ["Rotated"]),
    "brick_paving": ("brick_paving", [], None, "sg", "Brick Paving", []),
    "bricks": ("noun", [], "bricks_h", "pl", "Bricks", []),
    "small_tiles": ("noun", ["small"], "tiles_h", "pl", "Tiles", ["Small"]),
    "brick_pattern": ("brick_pattern", [], None, "sg", "Brick Pattern", []),
    "squares": ("noun", [], "squares_h", "pl", "Squares", []),
    "beams": ("noun", [], "beams_h", "pl", "Beams", []),
    "large_tiles": ("noun", ["large"], "tiles_h", "pl", "Tiles", ["Large"]),
    "diagonal_tiles": ("noun", ["diagonal"], "tiles_h", "pl", "Tiles", ["Diagonal"]),
    "pattern": ("pattern_noun", [], None, "sg", "Pattern", []),
    "dotted": ("adj_base", ["dotted"], None, None, None, ["Dotted"]),
    "small_bricks": ("noun", ["small"], "bricks_h", "pl", "Bricks", ["Small"]),
    "wavy": ("adj_base", ["wavy"], None, None, None, ["Wavy"]),
    "polished": ("adj_base", ["polished"], None, None, None, ["Polished"]),
    "smooth": ("adj_base", ["smooth"], None, None, None, ["Smooth"]),
    "woven": ("adj_base", ["woven"], None, None, None, ["Woven"]),
    "pillar": ("noun", [], "pillar_h", "sg", "Pillar", []),
    "crate": ("crate", [], None, "sg", "Crate", []),
    "diagonal_stripes": ("noun", ["diagonal"], "stripes_h", "pl", "Stripes", ["Diagonal"]),
    "flooring": ("noun", [], "flooring_h", "sg", "Flooring", []),
    "mosaic": ("noun", [], "mosaic_h", "sg", "Mosaic", []),
    "diagonal_bricks": ("noun", ["diagonal"], "bricks_h", "pl", "Bricks", ["Diagonal"]),
    "bordered": ("adj_base", ["bordered"], None, None, None, ["Bordered"]),
    "chiseled": ("adj_base", ["chiseled"], None, None, None, ["Chiseled"]),
    "paving": ("noun", [], "paving_h", "sg", "Paving", []),
    "patterned": ("adj_base", ["patterned_adj"], None, None, None, ["Patterned"]),
    "stripes": ("noun", [], "stripes_h", "pl", "Stripes", []),
    "crushed": ("adj_base", ["crushed"], None, None, None, ["Crushed"]),
    "scales": ("noun", [], "scales_h", "pl", "Scales", []),
    "chiseled_squares": ("noun", ["chiseled"], "squares_h", "pl", "Squares", ["Chiseled"]),
    "decorated": ("adj_base", ["decorated"], None, None, None, ["Decorated"]),
    "circles": ("noun", [], "circles_h", "pl", "Circles", []),
    "pulverized": ("adj_base", ["pulverized"], None, None, None, ["Pulverized"]),
    "crosses": ("noun", [], "crosses_h", "pl", "Crosses", []),
    "lines": ("noun", [], "lines_h", "pl", "Lines", []),
    "rows": ("noun", [], "rows_h", "pl", "Rows", []),
    "cobbled": ("adj_base", ["cobbled"], None, None, None, ["Cobbled"]),
    "shiny": ("adj_base", ["shiny"], None, None, None, ["Shiny"]),
    "shiny_bordered": ("adj_base", ["bordered", "shiny"], None, None, None, ["Bordered", "Shiny"]),
    "cone": ("noun", [], "cone_h", "sg", "Cone", []),
    "cracked": ("adj_base", ["cracked"], None, None, None, ["Cracked"]),
    "inverted_tiles": ("noun", ["inverted"], "tiles_h", "pl", "Tiles", ["Inverted"]),
    "compacted": ("adj_base", ["compacted"], None, None, None, ["Compacted"]),
    "worn_stripes": ("noun", ["weathered"], "stripes_h", "pl", "Stripes", ["Weathered"]),
    "dented": ("adj_base", ["dented"], None, None, None, ["Dented"]),
    "gears": ("noun", [], "gears_h", "pl", "Gears", []),
    "blobs": ("noun", [], "blobs_h", "pl", "Blobs", []),
    "striped": ("adj_base", ["striped"], None, None, None, ["Striped"]),
    "large_bricks": ("noun", ["large"], "bricks_h", "pl", "Bricks", ["Large"]),
    "chiseled_circles": ("noun", ["chiseled"], "circles_h", "pl", "Circles", ["Chiseled"]),
    "pillars": ("noun", [], "pillar_h", "pl", "Pillars", []),
    "bordered_diagonal_tiles": ("noun", ["bordered", "diagonal"], "tiles_h", "pl", "Tiles", ["Bordered", "Diagonal"]),
    "cut": ("adj_base", ["cut"], None, None, None, ["Cut"]),
    "edged": ("adj_base", ["edged"], None, None, None, ["Edged"]),
    "jewel": ("override", [], None, None, None, []),
    "bordered_polished": ("adj_base", ["bordered", "polished"], None, None, None, ["Bordered", "Polished"]),
    "chiseled_piglin": ("override", [], None, None, None, []),
    "rocky": ("adj_base", ["rocky"], None, None, None, ["Rocky"]),
    "slanted_tiles": ("noun", ["slanted"], "tiles_h", "pl", "Tiles", ["Slanted"]),
    "bundled": ("adj_base", ["bundled"], None, None, None, ["Bundled"]),
    "decorated_bordered": ("adj_base", ["bordered", "decorated"], None, None, None, ["Bordered", "Decorated"]),
    "rib": ("noun", [], "ribs_h", "pl", "Ribs", []),
    "skull": ("noun", [], "skull_h", "sg", "Skull", []),
    "carved": ("adj_base", ["carved"], None, None, None, ["Carved"]),
    "ovals": ("noun", [], "ovals_h", "pl", "Ovals", []),
    "chiseled_border": ("adj_base", ["chiseled", "bordered"], None, None, None, ["Chiseled", "Bordered"]),
    "inverted_dented": ("adj_base", ["inverted", "dented"], None, None, None, ["Inverted", "Dented"]),
    "large_squares": ("noun", ["large"], "squares_h", "pl", "Squares", ["Large"]),
    "sheared": ("adj_base", ["sheared"], None, None, None, ["Sheared"]),
    "bars": ("override", [], None, None, None, []),
    "shafts": ("override", [], None, None, None, []),
    "fabric": ("noun", [], "fabric_h", "sg", "Fabric", []),
    "chiseled_cubes": ("noun", ["chiseled"], "cubes_h", "pl", "Cubes", ["Chiseled"]),
    "grid": ("override", [], None, None, None, []),
    "rhombuses": ("noun", [], "rhombuses_h", "pl", "Rhombuses", []),
    "chunks": ("noun", [], "chunks_h", "pl", "Chunks", []),
    "clumps": ("noun", [], "clumps_h", "pl", "Clumps", []),
    "grooves": ("noun", [], "grooves_h", "pl", "Grooves", []),
    "muddy": ("adj_base", ["muddy"], None, None, None, ["Muddy"]),
    "smooth_clumps": ("noun", ["smooth"], "clumps_h", "pl", "Clumps", ["Smooth"]),
    "soil": ("override", [], None, None, None, []),
    "tilled": ("adj_base", ["tilled"], None, None, None, ["Tilled"]),
    "bordered_crosses": ("noun", ["bordered"], "crosses_h", "pl", "Crosses", ["Bordered"]),
    "bordered_plating": ("noun", ["bordered"], "plating_h", "pl", "Plating", ["Bordered"]),
    "clovers": ("noun", [], "clovers_h", "pl", "Clovers", []),
    "crystal": ("noun", [], "crystal_h", "sg", "Crystal", []),
    "patterned_squares": ("noun", ["patterned_adj"], "squares_h", "pl", "Squares", ["Patterned"]),
    "plating": ("noun", [], "plating_h", "pl", "Plating", []),
    "waxed": ("adj_base", ["waxed"], None, None, None, ["Waxed"]),
    "mesh": ("noun", [], "mesh_h", "sg", "Mesh", []),
    "spiral_pattern": ("pattern_noun", ["spiral"], None, "sg", "Pattern", ["Spiral"]),
    "framed": ("adj_base", ["framed"], None, None, None, ["Framed"]),
    "pipes": ("noun", [], "pipes_h", "pl", "Pipes", []),
    "plated": ("override", [], None, None, None, []),
    "processed": ("adj_base", ["processed"], None, None, None, ["Processed"]),
    "reinforced": ("adj_base", ["reinforced"], None, None, None, ["Reinforced"]),
    "sheets": ("override", [], None, None, None, []),
    "glossy": ("adj_base", ["glossy"], None, None, None, ["Glossy"]),
    "swirling": ("adj_base", ["swirling"], None, None, None, ["Swirling"]),
    "indented": ("adj_base", ["indented"], None, None, None, ["Indented"]),
    "meteoric": ("adj_base", ["meteoric"], None, None, None, ["Meteoric"]),
    "chiseled_creeper": ("override", [], None, None, None, []),
    "chiseled_skeleton": ("override", [], None, None, None, []),
    "dark": ("adj_base", ["dark"], None, None, None, ["Dark"]),
    "spots": ("adj_base", ["spotted"], None, None, None, ["Spotted"]),
    "chiseled_pillar": ("noun", ["chiseled"], "pillar_h", "sg", "Pillar", ["Chiseled"]),
    "brick_bordered": ("override", [], None, None, None, []),
    "chiseled_clovers": ("noun", ["chiseled"], "clovers_h", "pl", "Clovers", ["Chiseled"]),
    "compressed": ("adj_base", ["compressed"], None, None, None, ["Compressed"]),
    "big_tiles": ("noun", ["large"], "tiles_h", "pl", "Tiles", ["Large"]),
    "path": ("noun", [], "path_h", "sg", "Path", []),
    "slated": ("adj_base", ["slated"], None, None, None, ["Slated"]),
    "smooth_brick_paving": ("brick_paving", ["smooth"], None, "sg", "Brick Paving", ["Smooth"]),
    "smooth_large_tiles": ("noun", ["large", "smooth"], "tiles_h", "pl", "Tiles", ["Large", "Smooth"]),
    "smooth_rotated_bricks": ("noun", ["rotated", "smooth"], "bricks_h", "pl", "Bricks", ["Rotated", "Smooth"]),
    "smooth_tiles": ("noun", ["smooth"], "tiles_h", "pl", "Tiles", ["Smooth"]),
    "waves": ("noun", [], "waves_h", "pl", "Waves", []),
    "jagged_pattern": ("pattern_noun", ["jagged"], None, "sg", "Pattern", ["Jagged"]),
    "organic_pattern": ("pattern_noun", ["organic"], None, "sg", "Pattern", ["Organic"]),
    "chiseled_bricks": ("noun", ["chiseled"], "bricks_h", "pl", "Bricks", ["Chiseled"]),
    "": ("base_only", [], None, None, None, []),
}

# irregular (base, pattern) -> (nom_lower, gen_lower)
OVERRIDES = {
    ("amethyst_block", "jewel"): ("ювелирный блок аметиста", "ювелирного блока аметиста"),
    ("diamond_block", "jewel_block"): ("ювелирный блок алмазов", "ювелирного блока алмазов"),
    ("diamond_block", "grid"): ("алмазная решётка", "алмазной решётки"),
    ("basalt", "chiseled_piglin"): ("резной базальтовый пиглин", "резного базальтового пиглина"),
    ("obsidian", "chiseled_creeper"): ("резное обсидиановое лицо крипера", "резного обсидианового лица крипера"),
    ("obsidian", "chiseled_skeleton"): ("резное обсидиановое лицо скелета", "резного обсидианового лица скелета"),
    ("copper_block", "bars"): ("медные прутья", "медных прутьев"),
    ("copper_block", "shafts"): ("медные стержни", "медных стержней"),
    ("iron_block", "sheets"): ("листы железа", "листов железа"),
    ("iron_block", "plated"): ("покрытый пластинами блок железа", "покрытого пластинами блока железа"),
    ("lapis_block", "mosaic"): ("мозаичный блок лазурита", "мозаичного блока лазурита"),
    ("lapis_block", "stripes"): ("полосатый блок лазурита", "полосатого блока лазурита"),
    ("dirt", "soil"): ("уплотнённая земля", "уплотнённой земли"),
    ("redstone_block", "brick_bordered"): ("окаймлённый кирпичный блок редстоуна", "окаймлённого кирпичного блока редстоуна"),
    ("purpur", "pillar"): ("боковой пурпурный столб", "бокового пурпурного столба"),
    ("iron_block", "small_bricks"): ("маленькие железные плитки", "маленьких железных плиток"),  # EN value: Small Iron Block Tiles
    ("mossy_cobblestone", "worn_stripes"): ("выветренный замшелый булыжник", "выветренного замшелого булыжника"),  # EN value has no Stripes
}
PATTERNS["jewel_block"] = PATTERNS["jewel"]

UI = {
    "rechiseled.item_group": "Rechiseled",
    "rechiseled.tooltip.connecting": "Соединяется",
    "rechiseled.chiseling.preview.mode_0": "Предпросмотр 1×1",
    "rechiseled.chiseling.preview.mode_1": "Предпросмотр 3×1",
    "rechiseled.chiseling.preview.mode_2": "Предпросмотр 3×3",
    "rechiseled.chiseling.connecting": "Соединённые текстуры: %s",
    "rechiseled.chiseling.connecting.on": "Вкл.",
    "rechiseled.chiseling.connecting.off": "Выкл.",
    "rechiseled.chiseling.chisel_all": "Вырезать всё",
    "rechiseled.chiseling.chisel_all.shift": "%s для всех форм",
    "rechiseled.chiseling.chisel_all.items": "%s предметов",
    "rechiseled.chiseling.select_block": "Выбрать %s",
    "rechiseled.chiseling.preview": "Предпросмотр блока",
    "rechiseled.chiseling.select_shape": "Форма: %s",
    "rechiseled.chiseling.filter": "Параметры фильтра",
    "rechiseled.chiseling.filter.clear": "ПКМ — очистить",
    "rechiseled.chiseling.filter.show_blocks": "показывать блоки",
    "rechiseled.chiseling.filter.show_stairs": "показывать ступени",
    "rechiseled.chiseling.filter.show_slabs": "показывать плиты",
    "rechiseled.chiseling.filter.show_non_connecting": "показывать несоединяющиеся",
    "rechiseled.chiseling.scrollbar": "Ползунок",
    "rechiseled.chiseling.entry.recipe": "Рецепт: %s",
    "rechiseled.chiseling.entry.owner": "Плагин: %s",
    "rechiseled.recipe_category.title": "Резьба",
    "rechiseled.recipe_category.conversion_value": "Значение пересчёта: %s",
    "rechiseled.item.chisel": "Долото",
    "rechiseled.chiseling.shape.block": "Блок",
    "rechiseled.chiseling.shape.stairs": "Ступени",
    "rechiseled.chiseling.shape.slab": "Плита",
}

_cache = {}
def combo_phrase(base_id, pattern_id):
    key = (base_id, pattern_id)
    if key in _cache: return _cache[key]
    if key in OVERRIDES:
        _cache[key] = OVERRIDES[key]; return OVERRIDES[key]
    nom_b, gen_b, hg, hn, mat_adj, noun_tail = BASES[base_id]
    kind, pat_adjs, head_key, number, _, _ = PATTERNS[pattern_id]
    if kind == "base_only" or pattern_id == "":
        res = (nom_b, gen_b)
    elif kind == "adj_base":
        nom = " ".join([adj_form(a, "nom", hg, hn) for a in pat_adjs] + [nom_b])
        gen = " ".join([adj_form(a, "gen", hg, hn) for a in pat_adjs] + [gen_b])
        res = (nom, gen)
    elif kind == "crate":
        res = ("ящик из " + gen_b, "ящика из " + gen_b)
    elif kind in ("noun", "brick_paving", "brick_pattern", "pattern_noun"):
        if kind == "brick_paving":
            head_key, number = "paving_h", "sg"
        elif kind in ("brick_pattern", "pattern_noun"):
            head_key, number = "pattern_h", "sg"
        def render(case):
            hf, hgender, hnumber = head_form(head_key, case, number)
            parts = [adj_form(a, case, hgender, hnumber) for a in pat_adjs]
            if mat_adj:
                parts.append(adj_form(mat_adj, case, hgender, hnumber))
                if kind == "brick_paving": parts.append(adj_form("brick_adj", case, hgender, hnumber))
                if kind == "brick_pattern": parts.append(adj_form("brick_adj", case, hgender, hnumber))
                parts.append(hf)
                if noun_tail: parts.append(noun_tail)
            else:
                if kind == "brick_paving": parts.append(adj_form("brick_adj", case, hgender, hnumber))
                if kind == "brick_pattern": parts.append(adj_form("brick_adj", case, hgender, hnumber))
                parts.append(hf)
                parts.append("из " + gen_b)
            return " ".join(parts)
        res = (render("nom"), render("gen"))
    else:
        raise KeyError(f"pattern {pattern_id!r} kind {kind!r} has no override")
    _cache[key] = res
    return res

BASE_IDS_SORTED = sorted(BASES.keys(), key=len, reverse=True)
def split_core(core):
    if core == "purpur_tiles":  # connecting-only vanilla purpur block variant
        return "purpur", ""
    for b in BASE_IDS_SORTED:
        if core == b: return b, ""
        if core.startswith(b + "_"):
            pat = core[len(b) + 1:]
            if pat == "connecting": pat = ""
            return b, pat
    raise KeyError(f"cannot split core {core!r}")

def cap(s):
    return s[0].upper() + s[1:] if s else s

def translate_key(k, en):
    if k in UI: return UI[k]
    if k.startswith("rechiseled.block."):
        s = k[len("rechiseled.block."):]
        core = s[:-len("_connecting")] if s.endswith("_connecting") else s
        base_id, pat = split_core(core)
        nom, _gen = combo_phrase(base_id, pat)
        return cap(nom)
    if k.startswith("block.rechiseled."):
        s = k[len("block.rechiseled."):]
        if s.endswith("_stairs_connecting"): core, typ = s[:-len("_stairs_connecting")], "stairs"
        elif s.endswith("_slab_connecting"): core, typ = s[:-len("_slab_connecting")], "slab"
        elif s.endswith("_stairs"): core, typ = s[:-len("_stairs")], "stairs"
        elif s.endswith("_slab"): core, typ = s[:-len("_slab")], "slab"
        else: raise KeyError(f"block key without stairs/slab suffix: {k}")
        base_id, pat = split_core(core)
        _nom, gen = combo_phrase(base_id, pat)
        return ("Ступени из " if typ == "stairs" else "Плита из ") + gen
    raise KeyError(f"unknown key namespace: {k}")

def load_lang(jar_rel, ns):
    path = os.path.join(SRC_ROOT, jar_rel)
    with zipfile.ZipFile(path) as z:
        return json.loads(z.read(f"assets/{ns}/lang/en_us.json").decode("utf-8"))

def main():
    en1 = load_lang(JAR1, NS1)
    en2 = load_lang(JAR2, NS2)
    assert len(en1) == 3656, f"rechiseled en keys !=3656: {len(en1)}"
    ru1 = {}
    warnings = []
    for k, v in en1.items():
        ru1[k] = translate_key(k, en1)
        # placeholder preservation
        if v.count("%s") != ru1[k].count("%s") or v.count("%d") != ru1[k].count("%d"):
            warnings.append(f"placeholder mismatch {k}: {v!r} -> {ru1[k]!r}")
        if not ru1[k].strip():
            warnings.append(f"empty translation {k}")
    # exact coverage
    assert list(ru1.keys()) == list(en1.keys()), "key coverage/order mismatch (rechiseled)"
    # EN relation checks + pattern sanity
    for k, v in en1.items():
        if k.startswith("block.rechiseled."):
            s = k[len("block.rechiseled."):]
            for suf, word in (("_stairs_connecting", "Stairs"), ("_slab_connecting", "Slab"),
                              ("_stairs", "Stairs"), ("_slab", "Slab")):
                if s.endswith(suf):
                    core = s[:-len(suf)]
                    cand = [en1.get("rechiseled.block." + core), en1.get("rechiseled.block." + core + "_connecting")]
                    if not any(c == v[: -len(word) - 1] for c in cand if c is not None):
                        warnings.append(f"EN stairs/slab relation mismatch {k}: {v!r} cand={cand}")
                    break
        if k.startswith("rechiseled.block.") and not k.endswith("_connecting"):
            core = k[len("rechiseled.block."):]
            base_id, pat = split_core(core)
            if (base_id, pat) in OVERRIDES: continue
            kind, _a, _h, _n, en_head, en_adjs = PATTERNS[pat]
            if kind == "override":
                warnings.append(f"override-kind pattern without override: {k} ({base_id},{pat}) = {v!r}")
                continue
            if en_head and en_head not in v:
                warnings.append(f"EN head token {en_head!r} missing in {k} = {v!r}")
            for tok in en_adjs:
                if tok not in v:
                    warnings.append(f"EN adj token {tok!r} missing in {k} = {v!r}")
        if k.endswith("_connecting") and not k.startswith("rechiseled.chiseling"):
            candk = k[:-len("_connecting")]
            if candk in en1 and en1[candk] != v:
                warnings.append(f"EN connecting != base {k}: {v!r} vs {en1[candk]!r}")
    # rechiseled_chipped: en_us.json is {} in jar -> ru must be exactly {}
    assert en2 == {}, f"rechiseled_chipped en unexpected: {len(en2)} keys"
    ru2 = {}
    for k in en2: ru2[k] = translate_key(k, en2)  # no-op for empty dict

    if warnings:
        print(f"WARNINGS ({len(warnings)}):")
        for w in warnings: print(" ", w)
        raise SystemExit(1)

    out1 = OUT_ROOT / "lang" / STEM1; out1.mkdir(parents=True, exist_ok=True)
    out2 = OUT_ROOT / "lang" / STEM2; out2.mkdir(parents=True, exist_ok=True)
    p1 = out1 / f"{NS1}.ru.json"; p2 = out2 / f"{NS2}.ru.json"
    p1.write_text(json.dumps(ru1, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    p2.write_text(json.dumps(ru2, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # re-parse validation
    r1 = json.loads(p1.read_text(encoding="utf-8")); r2 = json.loads(p2.read_text(encoding="utf-8"))
    assert list(r1.keys()) == list(en1.keys()) and list(r2.keys()) == list(en2.keys())
    combos = len({split_core(k[len('rechiseled.block.'):]) for k in en1 if k.startswith('rechiseled.block.')})
    print(f"rechiseled: en={len(en1)} ru={len(r1)} keys OK; output={p1}")
    print(f"rechiseled_chipped: en={len(en2)} ru={len(r2)} keys OK (source en_us.json is empty {{}}); output={p2}")
    print(f"UI keys={len(UI)}, bases={len(BASES)}, patterns={len(PATTERNS)}, cached combos computed={len(_cache)}")
    for probe in [k for k in en1 if k.startswith("rechiseled.block.")][:3]:
        print(" sample", probe, "=", ru1[probe])
    for probe in ["block.rechiseled.oak_planks_beams_stairs", "block.rechiseled.amethyst_block_cut_slab_connecting",
                  "rechiseled.block.bone_block_chiseled", "block.rechiseled.andesite_polished_stairs_connecting"]:
        if probe in ru1: print(" sample", probe, "=", ru1[probe])

if __name__ == "__main__":
    main()
