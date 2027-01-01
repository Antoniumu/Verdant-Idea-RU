#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chipped (chipped-forge-1.20.1-3.0.7) Russian localisation generator.

Reads assets/chipped/lang/en_us.json from the mod jar (read-only) and writes
chipped.ru.json next to this script with exactly the same keys.

Method (patterned block names):
  value = [pattern adjectives] + [base material] + [shape/head noun]
Russian adjectives must agree with the head noun, so the translator:
  1. splits off the head noun phrase (longest suffix match) and its gender;
  2. if the base material is a compound base block (Amethyst Block,
     Ancient Debris, Dried Kelp Block, ...), renders it as a genitive after
     the head noun ("Кирпичи из аметистового блока");
  3. otherwise renders every remaining token as an adjective agreeing with
     the head noun ("Злой булыжник", "Дубовая дверь"), preserving order.
Base terms cross-checked against vanilla 1.20.1 ru_ru (client-*-extra.jar +
asset index ru_ru object) and ru_ru of other mods in the pack
(TConstruct/MysticalAgriculture/EMI/Botania/...):
  Oak=дуб/дубовый, End Stone=Эндерняк, Blackstone=Чернит, Netherrack=Незерак,
  Dripstone Block=Натёчный камень, Froglight=квампа, Terracotta=керамика,
  Magma Block=Магма, Purpur Block=Пурпур, Mushroom Block=Блок ... гриба,
  Light Blue=голубой, Cyan=бирюзовый, Magenta=пурпурный, Lime=лаймовый,
  Mud Bricks=Саманные кирпичи, Packed Ice=Плотный лёд, Sea Lantern=Морской фонарь,
  Exposed Copper=Потемневший, Weathered=Состаренный, Oxidized=Окисленный,
  Waxed=Вощёный, Deepslate=Глубинный сланец, Stem=Ножка, Bookshelf=Книжная полка,
  Verdant Froglight=Малахитовая квампа, Ochre=Охристая, Pearlescent=Перламутровая.
Jungle uses the vanilla genitive construction ("из джунглевого дерева").
"""
import json
import random
import re
import sys
import zipfile
from pathlib import Path

JAR = Path(r"C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea"
           r"\minecraft\mods\chipped-forge-1.20.1-3.0.7.jar")
OUT = Path(__file__).with_name("chipped.ru.json")

M, F, N, PL = "m", "f", "n", "pl"

# ---------------------------------------------------------------- adjective derivation
def _derive_word(word):
    """masculine nominative lemma -> (m, f, n, pl) for a single word."""
    if word.endswith("ся"):  # reflexive participle: пузырящийся -> пузырящаяся ...
        base = _derive_word(word[:-2])
        return tuple(f + "ся" for f in base)
    if word.endswith("ый"):
        stem = word[:-2]
        pl_end = "ие" if stem and stem[-1] in "шжхцчщ" else "ые"
        return word, stem + "ая", stem + "ое", stem + pl_end
    if word.endswith("ий"):
        stem = word[:-2]
        if stem and stem[-1] in "кгхшжцчщ":
            return word, stem + "ая", stem + "ое", stem + "ие"
        return word, stem + "яя", stem + "ее", stem + "ие"
    if word.endswith("ой"):
        stem = word[:-2]
        pl_end = "ие" if stem and stem[-1] in "шжхцчщ" else "ые"
        return word, stem + "ая", stem + "ое", stem + pl_end
    raise ValueError(f"cannot derive adjective forms for {word!r}")


def adj_forms(lemma):
    """lemma (may be multiword: adjective word + invariable rest) -> 4 forms."""
    parts = lemma.split(" ")
    m, f, n, pl = _derive_word(parts[0])
    rest = (" " + " ".join(parts[1:])) if len(parts) > 1 else ""
    return m + rest, f + rest, n + rest, pl + rest


def invariable(phrase):
    return (phrase, phrase, phrase, phrase)


# token -> masculine lemma (single-token adjectives and material adjectives)
TOK_ADJ = {
    "Acacia": "акациевый", "Airy": "воздушный", "Amethyst": "аметистовый",
    "Andesite": "андезитовый", "Angled": "скошенный", "Angry": "злой",
    "Anguished": "страдающий", "Ancient": "древний", "Antique": "античный",
    "Arched": "арочный", "Arrow": "стреловидный", "Ash": "пепельный",
    "Bamboo": "бамбуковый", "Barbed": "колючий", "Bared": "оголённый",
    "Barky": "корявый", "Barred": "решётчатый", "Basalt": "базальтовый",
    "Basket": "корзинный", "Beach": "пляжный", "Big": "крупный",
    "Birch": "берёзовый", "Black": "чёрный", "Blackstone": "чернитовый",
    "Blank": "однотонный", "Blobby": "каплевидный", "Blue": "синий",
    "Bolby": "пузырчатый", "Bone": "костный", "Bordered": "обрамлённый",
    "Borderless": "бесшовный", "Botanical": "ботанический",
    "Bowl": "чашеобразный", "Boxed": "коробчатый", "Brick": "кирпичный",
    "Bricky": "кирпичный", "Bricks": "кирпичный", "Bright": "яркий",
    "Broken": "сломанный", "Brown": "коричневый", "Bubbling": "пузырящийся",
    "Budding": "цветущий", "Bulbed": "луковичный", "Bulby": "пузырчатый",
    "Bundled": "связанный", "Burning": "горящий", "Bushy": "кустистый",
    "Button": "пуговичный", "Cage": "клеточный", "Calcite": "кальцитовый",
    "Carpenters": "плотницкий", "Carved": "вырезанный", "Center": "центральный",
    "Centered": "центрированный", "Chained": "цепной",
    "Checkered": "клетчатый", "Cherry": "вишнёвый", "Chipped": "обколотый",
    "Chiseled": "резной", "Chunky": "коренастый", "Circle": "круглый",
    "Circular": "круглый", "Classic": "классический", "Clay": "глиняный",
    "Clear": "чистый", "Clustered": "сгруппированный", "Coal": "угольный",
    "Cobbled": "колотый", "Cobweb": "паутинный", "Compact": "компактный",
    "Concrete": "бетонный", "Copper": "медный", "Cornered": "угловатый",
    "Corny": "кукурузный", "Corrupted": "испорченный", "Cracked": "треснувший",
    "Crated": "ящичный", "Creeper": "криперский", "Crimson": "багровый",
    "Crooked": "кривой", "Cross": "перекрёстный", "Crossed": "пересечённый",
    "Crumbled": "крошащийся", "Crunchy": "хрустящий",
    "Crusted": "покрытый коркой", "Crying": "плачущий", "Cubed": "кубический",
    "Curly": "завитой", "Curvy": "изогнутый", "Cute": "милый",
    "Cut": "резаный", "Cyan": "бирюзовый", "Damaged": "повреждённый",
    "Dark": "тёмный", "Dead": "мёртвый", "Decorated": "украшенный",
    "Deepslate": "глубинносланцевый", "Dense": "плотный",
    "Desert": "пустынный", "Detailed": "детализированный",
    "Devious": "коварный", "Diamond": "алмазный", "Diagonal": "диагональный",
    "Diorite": "диоритовый", "Dirt": "земляной", "Dirty": "грязный",
    "Disordered": "беспорядочный", "Distorted": "деформированный",
    "Dotted": "точечный", "Double": "двойной", "Dried": "сушёный",
    "Dripstone": "натёчный", "Droopy": "поникший", "Dusted": "припылённый",
    "Dusty": "пыльный", "Edged": "окаймлённый", "Emerald": "изумрудный",
    "Empty": "пустой", "Enclosed": "закрытый", "End": "эндерский",
    "Ender": "эндерский", "Engraved": "гравированный", "Eroded": "выветренный",
    "Erratic": "неравномерный", "Etched": "травлёный", "Exposed": "потемневший",
    "Eye": "глазной", "Eyed": "глазастый", "Faded": "выцветший",
    "Fancy": "нарядный", "Fertile": "плодородный", "Fine": "тонкий",
    "Fish": "рыбный", "Flat": "плоский", "Floral": "цветочный",
    "Flower": "цветочный", "Flowered": "украшенный цветами",
    "Flowering": "цветущий", "Flowery": "цветочный", "Fruit": "фруктовый",
    "Full": "полный", "Fungus": "грибной", "Giant": "гигантский",
    "Gilded": "золочёный", "Glad": "весёлый", "Glass": "стеклянный",
    "Glazed": "глазурованный", "Glittering": "блестящий",
    "Glow": "светящийся", "Glowing": "светящийся", "Gold": "золотой",
    "Golden": "золотой", "Granite": "гранитный", "Gravel": "гравийный",
    "Gray": "серый", "Green": "зелёный", "Grid": "сетчатый",
    "Grizly": "медвежий", "Grown": "выросший", "Haired": "волосатый",
    "Hanging": "висячий", "Happy": "счастливый", "Hard": "жёсткий",
    "Hardened": "закалённый", "Harp": "арфовый", "Harsh": "грубый",
    "Hay": "сенной", "Hazard": "сигнальный", "Heart": "сердечный",
    "Heavy": "тяжёлый", "Herringbone": "ёлочный", "Hewn": "обтёсанный",
    "Hexagonical": "шестиугольный", "High": "высокий", "Historical": "исторический",
    "Hived": "сотовый", "Horned": "рогатый", "Horrified": "ужаснувшийся",
    "Ice": "ледяной", "Inlayed": "инкрустированный", "Iron": "железный",
    "Ivy": "плющевый", "Kelp": "ламинариевый", "Kitty": "кошачий",
    "Knitted": "вязанный", "Knotted": "сучковатый", "Laced": "шнурованный",
    "Lapis": "лазуритовый", "Large": "большой", "Lauching": "запускающий",
    "Layered": "слоистый", "Layed": "выложенный", "Lead": "свинцовый",
    "Leaded": "свинцовый", "Leaf": "листовой", "Leafy": "лиственный",
    "Leaning": "наклонный", "Lightstick": "светящийся", "Lime": "лаймовый",
    "Linked": "связанный", "Loded": "нагруженный", "Loose": "разболтанный",
    "Loreful": "легендарный", "Lumpy": "комковатый", "Lush": "пышный",
    "Magenta": "пурпурный", "Magma": "магмовый", "Mangled": "измятый",
    "Mangrove": "мангровый", "Massive": "массивный", "Melon": "арбузный",
    "Meming": "мемный", "Metal": "металлический", "Mini": "миниатюрный",
    "Minimized": "уменьшенный", "Mixed": "смешанный", "Moss": "моховой",
    "Mossy": "мшистый", "Muddy": "грязный", "Mushroom": "грибной",
    "Nailed": "прибитый", "Natural": "натуральный", "Nether": "незерский",
    "Netherite": "незеритовый", "Nice": "приятный", "Oak": "дубовый",
    "Ochre": "охристый", "Offset": "смещённый", "Old": "старый",
    "Orange": "оранжевый", "Ornate": "узорный",
    "Overlapping": "перекрывающийся", "Overgrown": "заросший",
    "Overjoyed": "ликующий", "Oxidized": "окисленный", "Pacman": "пакманский",
    "Paddle": "веслообразный", "Packed": "плотный", "Pale": "бледный",
    "Pancake": "сплющенный", "Panelled": "панельный", "Paper": "бумажный",
    "Patched": "залатанный", "Patterned": "узорчатый", "Patient": "терпеливый",
    "Pearl": "жемчужный", "Pearlescent": "перламутровый",
    "Pink": "розовый", "Placed": "расположенный", "Plank": "дощатый",
    "Planked": "дощатый", "Planks": "дощатый", "Plated": "пластинчатый",
    "Pointed": "заострённый", "Pointless": "бесполезный",
    "Polished": "полированный", "Porous": "пористый", "Pressed": "прессованный",
    "Prismal": "призматический", "Prismarine": "призмариновый",
    "Pumpkin": "тыквенный", "Purple": "фиолетовый", "Purpur": "пурпуровый",
    "Quad": "счетверённый", "Quartz": "кварцевый", "Quilted": "стёганый",
    "Raster": "растровый", "Raw": "рудный", "Reanimated": "оживлённый",
    "Rectangle": "прямоугольный", "Red": "красный", "Redstone": "редстоуновый",
    "Reinforced": "усиленный", "Ribbled": "ребристый", "Rich": "богатый",
    "Ring": "кольцевой", "Ringed": "окольцованный", "Ripe": "спелый", "Rope": "верёвочный",
    "Ropeplank": "верёвочно-дощатый", "Roped": "верёвочный",
    "Rought": "грубый", "Rough": "грубый", "Rounded": "закруглённый",
    "Runic": "рунический", "Rusted": "ржавый", "Rustic": "деревенский",
    "Sad": "грустный", "Sand": "песчаный", "Sanded": "шлифованный",
    "Sandstone": "песчаниковый", "Scabbed": "шершавый", "Scaled": "чешуйчатый",
    "Scared": "напуганный", "Scattered": "разбросанный", "Seared": "опалённый",
    "Sea": "морской", "Secret": "скрытый", "Seeded": "посевной",
    "Shack": "сарайный", "Shifted": "сдвинутый", "Shimmering": "мерцающий",
    "Shrooming": "грибной", "Shroomy": "грибной", "Shrunken": "сморщенный",
    "Sifted": "просеянный", "Silly": "глупый", "Simple": "простой",
    "Slight": "лёгкий", "Slanted": "наклонный", "Slotted": "щелевой",
    "Small": "маленький", "Smiling": "улыбающийся", "Smol": "малюсенький",
    "Smug": "самодовольный", "Smooth": "гладкий", "Smoothed": "сглаженный",
    "Snow": "снежный", "Soft": "мягкий", "Solid": "сплошной",
    "Spaced": "разрежённый", "Special": "особый", "Speckled": "крапчатый",
    "Spider": "паучий", "Spiral": "спиральный", "Spiraled": "закрученный",
    "Spongy": "губчатый", "Spooky": "страшный", "Spotted": "пятнистый",
    "Sprinkled": "посыпанный", "Sprouting": "прорастающий",
    "Spruce": "еловый", "Square": "квадратный",
    "Stacked": "сложенный стопкой", "Stained": "окрашенный",
    "Star": "звёздный", "Starry": "усеянный звёздами", "Stern": "строгий",
    "Sticky": "липкий", "Stiped": "полосатый", "Stone": "каменный",
    "Striped": "полосатый", "Strong": "прочный", "Stripped": "обтёсанный",
    "Sturdy": "крепкий", "Sugarcane": "тростниковый", "Sunny": "солнечный",
    "Suspicious": "подозрительный", "Swampy": "болотный", "Sweet": "сладкий",
    "Symbol": "символический", "Symbolic": "символический",
    "Tall": "высокий", "Tar": "смоляной", "Terracotta": "керамический",
    "Thicc": "толстенный", "Thick": "толстый", "Thin": "тоненький",
    "Thorned": "шипастый", "Tied": "связанный", "Tile": "плиточный",
    "Tiles": "плиточный", "Tiled": "облицованный плиткой", "Tiny": "крошечный",
    "Tinkering": "ремонтный", "Traditional": "традиционный",
    "Trampled": "вытоптанный", "Tripped": "споткнувшийся",
    "Trodden": "вытоптанный", "Tube": "трубчатый", "Twisted": "скрученный",
    "Umbrella": "зонтичный", "Unamused": "недовольный",
    "Varnished": "лакированный", "Verdant": "малахитовый",
    "Versailles": "версальский", "Vertical": "вертикальный",
    "Victorian": "викторианский", "Vine": "лозовый",
    "Vined": "увитый лозой", "Wart": "наростный", "Warted": "бородавчатый",
    "Warm": "тёплый", "Warning": "предупреждающий", "Warped": "искажённый",
    "Warty": "бородавчатый", "Waved": "волнистый", "Wavy": "волнистый",
    "Waxed": "вощёный", "Weathered": "состаренный", "Weaved": "тканый",
    "Webbed": "опутанный паутиной", "Wet": "мокрый", "White": "белый",
    "Wide": "широкий", "Wickered": "плетёный", "Wiggly": "извивающийся",
    "Wilted": "увядший", "Windmill": "ветряной", "Wise": "мудрый",
    "Wither": "иссушающий", "Wooden": "деревянный", "Woved": "тканый",
    "Woven": "тканый", "Wrought": "кованый", "Yellow": "жёлтый",
    "Young": "молодой",
    "Apple": "яблочный", "Blocky": "блочный", "Blooming": "цветущий",
    "Boarded": "забитый досками", "Bolted": "прикрученный болтами",
    "Bricked": "выложенный кирпичом", "Coarse": "крупнозернистый",
    "Crafted": "ремесленный", "Creeping": "ползучий", "Creepy": "жуткий",
    "Crossbolted": "скреплённый поперечными болтами", "Crunched": "смятый",
    "Curled": "закрученный", "Dot": "точечный", "Dual": "двойной",
    "Edge": "кромочный", "Elemental": "стихийный", "Embossed": "тиснёный",
    "Endstone": "эндерняковый", "Fired": "обожжённый", "Firewood": "дровяной",
    "Flimsy": "хлипкий", "Fortified": "укреплённый", "Fractured": "расколотый",
    "Freckled": "веснушчатый", "Frosted": "заиндевевший",
    "Graveled": "гравийный", "Grill": "решётчатый", "Grimy": "замызганный",
    "Horizontal": "горизонтальный", "Light": "светлый",
    "Lighted": "подсвеченный", "Line": "линейный", "Lined": "линованный",
    "Long": "длинный", "Loom": "ткацкий", "Meshed": "сетчатый",
    "Mosaic": "мозаичный", "Netherwart": "незерско-наростный",
    "Paneled": "панельный", "Paved": "мощёный", "Pillar": "пилонный",
    "Poisonous": "ядовитый", "Rotted": "гнилой",
    "Rotten": "гнилой", "Round": "круглый", "Rune": "рунический",
    "Sandy": "песочный", "Scaly": "чешуйчатый", "Sheet": "листовой",
    "Short": "короткий", "Sliding": "сдвижной", "Squished": "сплющенный",
    "Stepped": "ступенчатый", "Stretched": "растянутый",
    "Stringy": "волокнистый", "Supported": "поддержанный",
    "Triangular": "треугольный", "Tropics": "тропический",
    "Tubed": "трубчатый", "Tuff": "туфовый", "Watching": "наблюдающий",
    "Whirlwind": "вихревой", "Wicked": "зловещий", "Alchemy": "алхимический",
    "Botanist": "ботанический", "Bloomed": "расцветший",
    "Lily": "лилейный", "Stem": "стебельный",
    # materials / odd tokens whose adjective is used before a shape head
    "Cobblestone": "булыжный", "Obsidian": "обсидиановый",
    "Netherrack": "незерраковый", "Lodestone": "магнетитовый",
    "Glowstone": "светокаменный", "Shroomlight": "грибосветный",
    "Mud": "саманный", "Duh": "туповатый",
    "Franken": "франкенштейновский",
    "Owo": "милый",          # fallback; face values use postpositive override
}

# invariable / special-form tokens
TOK_EXPLICIT = {
    "Donut": invariable("в форме пончика"),
    "Framed": invariable("в рамке"),
    "Gated": invariable("с воротами"),
    "Hooded": invariable("с колпаком"),
    "Inscribed": invariable("с надписями"),
    "Keyhole": invariable("с замочной скважиной"),
    "Micro": invariable("микро"),
    "Pegged": invariable("на колышках"),
    "Piked": invariable("с пиками"),
    "Railed": invariable("с перилами"),
    "Shuttered": invariable("со ставнями"),
    "Stop": invariable("стоп"),
    "Stringed": invariable("со струнами"),
    "Vertically": invariable("вертикально"),
    "Wider": ("более широкий", "более широкая", "более широкое", "более широкие"),
    "Windowed": invariable("с окнами"),
    "Zippered": invariable("на молнии"),
    "Laced": invariable("со шнуровкой"),
    "Faced": invariable("с лицом"),
    "Screen": invariable("с сеткой"),
    "Shelved": invariable("с полками"),
    "Sighthole": invariable("с прицелом"),
    "Sided": invariable("со сторонами"),
    "Sigil": invariable("с сигилом"),
    "Snowflake": invariable("в форме снежинки"),
    "Wired": invariable("с проводами"),
    "Floral": invariable("с цветами"),
}

# multi-token adjective phrases (tuple -> lemma or explicit 4-tuple)
PHRASE_ADJ = {
    ("Light", "Blue"): "голубой",
    ("Light", "Gray"): "светло-серый",
    ("Dark", "Oak"): "тёмно-дубовый",
    ("Brick", "Bond"): "кирпично-перевязанный",
    ("Brick", "Bordered"): "окантованный кирпичом",
    ("Cross", "Haired"): invariable("с перекрёстным ворсом"),
    ("Half", "Grown"): "полувыросший",
    ("Upside", "Down"): "перевёрнутый",
}

GIDX = {M: 0, F: 1, N: 2, PL: 3}

# ---------------------------------------------------------------- heads: token -> (ru, gender)
HEAD1 = {
    "Andesite": ("андезит", M), "Arch": ("арка", F), "Autumnkin": ("Автумнкин", M),
    "Barrel": ("бочка", F), "Bars": ("прутья", PL), "Basalt": ("базальт", M),
    "Bench": ("скамья", F), "Blackstone": ("чернит", M), "Block": ("блок", M),
    "Blocks": ("блоки", PL), "Bloom": ("цветение", N),
    "Bookshelf": ("книжная полка", F), "Bookshelves": ("книжные полки", PL),
    "Bramble": ("терновник", M), "Brick": ("кирпич", M), "Bricks": ("кирпичи", PL),
    "Bud": ("почка", F), "Bulb": ("луковица", F), "Bushel": ("пучок", M),
    "Calcite": ("кальцит", M), "Carpet": ("ковёр", M), "Carpets": ("ковры", PL),
    "Carving": ("резьба", F), "Clay": ("глина", F), "Cluster": ("гроздь", F),
    "Cobblestone": ("булыжник", M), "Cobweb": ("паутина", F),
    "Cobwebs": ("паутины", PL), "Column": ("колонна", F), "Concrete": ("бетон", M),
    "Copper": ("медь", F), "Crate": ("ящик", M), "Crates": ("ящики", PL),
    "Debris": ("обломки", PL), "Deepslate": ("глубинный сланец", M),
    "Dewkin": ("Дьюкин", M), "Diorite": ("диорит", M), "Dirt": ("земля", F),
    "Door": ("дверь", F), "Doors": ("двери", PL), "Dripstone": ("капельник", M),
    "Floret": ("цветочек", M), "Floor": ("пол", M), "Froglight": ("квампа", F),
    "Fungus": ("гриб", M), "Glass": ("стекло", N), "Glassblower": ("стеклодув", M),
    "Glowstone": ("светокамень", M), "Goldkin": ("Голдкин", M),
    "Granite": ("гранит", M), "Gravel": ("гравий", M), "Ice": ("лёд", M),
    "Kabotchkin": ("Каботчкин", M), "Ladder": ("лестница", F), "Lamp": ("лампа", F),
    "Lantern": ("фонарь", M), "Lanterns": ("фонари", PL), "Leaves": ("листья", PL),
    "Lodestone": ("магнетит", M), "Log": ("бревно", N), "Logs": ("бревна", PL),
    "Lumpkin": ("Лампкин", M), "Melon": ("арбуз", M), "Mosaic": ("мозаика", F),
    "Mud": ("грязь", F), "Mushroom": ("гриб", M), "Mushrooms": ("грибы", PL),
    "Netherrack": ("незеррак", M), "Obsidian": ("обсидиан", M),
    "Pad": ("накладка", F), "Pads": ("накладки", PL), "Pane": ("панель", F),
    "Panes": ("панели", PL), "Panel": ("панель", F), "Panels": ("панели", PL),
    "Pics": ("пики", PL), "Pikes": ("пики", PL), "Pillar": ("пилон", M),
    "Pimpkin": ("Пимпкин", M), "Plank": ("доска", F), "Planks": ("доски", PL),
    "Prismarine": ("призмарин", M), "Pumpkin": ("тыква", F),
    "Pumpkins": ("тыквы", PL), "Rosekin": ("Роузкин", M), "Safe": ("сейф", M),
    "Sand": ("песок", M), "Sandstone": ("песчаник", M), "Scales": ("чешуя", F),
    "Shavings": ("стружка", F), "Shroomlight": ("грибосвет", M),
    "Side": ("сторона", F), "Sides": ("стороны", PL), "Sigil": ("сигил", M),
    "Slabs": ("плиты", PL), "Sponge": ("губка", F), "Sprouts": ("ростки", PL),
    "Stem": ("ножка", F), "Stems": ("ножки", PL), "Stone": ("камень", M),
    "Table": ("стол", M), "Terracotta": ("керамика", F), "Tile": ("плитка", F),
    "Tiles": ("плитки", PL), "Top": ("верх", M), "Torch": ("факел", M),
    "Trapdoor": ("люк", M), "Trapdoors": ("люки", PL), "Trio": ("трио", N),
    "Tuff": ("туф", M), "Vine": ("лоза", F), "Vines": ("лозы", PL),
    "Weeds": ("сорняки", PL), "Wool": ("шерсть", F), "Workbench": ("верстак", M),
    "Shack": ("лачуга", F),
    "Barrels": ("бочки", PL), "Froglights": ("квампы", PL),
    "Ladders": ("лестницы", PL), "Lamps": ("лампы", PL),
    "Melons": ("арбузы", PL), "Remnants": ("остатки", PL),
    "Roots": ("корни", PL), "Shroomlights": ("грибосветы", PL),
    "Sponges": ("губки", PL), "Torches": ("факелы", PL),
}

# multi-token head phrases: tuple -> (ru, gender)
HEAD_PHRASES = {
    ("Jack", "O", "Lantern"): ("светильник Джека", M),
    ("Carved", "Pumpkin"): ("вырезанная тыква", F),
    ("Stained", "Glass", "Pane"): ("стеклянная панель", F),
    ("Stained", "Glass", "Panes"): ("стеклянные панели", PL),
    ("Glass", "Pane"): ("стеклянная панель", F),
    ("Dried", "Kelp", "Block"): ("блок сушёной ламинарии", M),
    ("Nether", "Wart", "Block"): ("блок незерского нароста", M),
    ("Warped", "Wart", "Block"): ("блок искажённого нароста", M),
    ("Red", "Mushroom", "Block"): ("блок красного гриба", M),
    ("Brown", "Mushroom", "Block"): ("блок коричневого гриба", M),
    ("Raw", "Iron", "Block"): ("блок рудного железа", M),
    ("Raw", "Gold", "Block"): ("блок рудного золота", M),
    ("Raw", "Copper", "Block"): ("блок рудной меди", M),
    ("Dripstone", "Block"): ("натёчный камень", M),
    ("Magma", "Block"): ("магма", F),
    ("Purpur", "Block"): ("пурпур", M),
    ("Hay", "Block"): ("сноп сена", M),
    ("Soul", "Sand"): ("песок душ", M),
    ("Soul", "Lantern"): ("фонарь душ", M),
    ("Sea", "Lantern"): ("морской фонарь", M),
    ("End", "Stone"): ("эндерняк", M),
    ("Lily", "Pad"): ("кувшинка", F),
    ("Lily", "Pads"): ("кувшинки", PL),
    ("Pillar", "Top"): ("верх пилона", M),
    ("Pillar", "Sides"): ("стороны пилона", PL),
    ("Glazed", "Terracotta"): ("глазурованная керамика", F),
    ("Stained", "Glass"): ("стекло", N),
    ("Waxed", "Exposed", "Copper", "Block"): ("вощёный потемневший медный блок", M),
    ("Waxed", "Weathered", "Copper", "Block"): ("вощёный состаренный медный блок", M),
    ("Waxed", "Oxidized", "Copper", "Block"): ("вощёный окисленный медный блок", M),
}

# ---------------------------------------------------------------- compound materials -> genitive
# tuple -> (genitive phrase, preposition)  preposition is "из" or ""
GEN_PHRASES = {}
def _gen(tokens, gen, prep="из"):
    GEN_PHRASES[tuple(tokens.split())] = (gen, prep)

_gen("Jungle", "джунглевого дерева")
_gen("Netherrack", "незерака")
_gen("Dirt", "земли")
_gen("Glowstone", "светокамня")
_gen("Shroomlight", "грибосвета")
_gen("Cobweb", "паутины")
_gen("Bricks", "кирпичей")
_gen("Soul", "душ", prep="")
_gen("Ancient Debris", "древних обломков")
_gen("Crying Obsidian", "плачущего обсидиана")
_gen("Dark Prismarine", "тёмного призмарина")
_gen("Gilded Blackstone", "золочёного чернита")
_gen("Blue Ice", "синего льда")
_gen("Packed Ice", "плотного льда")
_gen("Smooth Stone", "гладкого камня")
_gen("Mossy Cobblestone", "мшистого булыжника")
_gen("Red Sandstone", "красного песчаника")
_gen("End Stone", "эндерняка")
_gen("Soul Sand", "песка душ")
_gen("Mud Bricks", "саманных кирпичей")
_gen("Stone Bricks", "каменных кирпичей")
_gen("Nether Bricks", "незерских кирпичей")
_gen("Borderless Bricks", "бесшовных кирпичей")
_gen("Mossy Stone Bricks", "мшистых каменных кирпичей")
_gen("Red Nether Bricks", "красных незерских кирпичей")
_gen("Glass Pane", "стеклянной панели")
_gen("Stained Glass Pane", "окрашенной стеклянной панели")
_gen("Stained Glass", "окрашенного стекла")
_gen("Amethyst Block", "аметистового блока")
_gen("Coal Block", "угольного блока")
_gen("Copper Block", "медного блока")
_gen("Diamond Block", "блока алмазов")
_gen("Emerald Block", "блока изумрудов")
_gen("Gold Block", "золотого блока")
_gen("Iron Block", "железного блока")
_gen("Lapis Block", "лазуритового блока")
_gen("Quartz Block", "кварцевого блока")
_gen("Redstone Block", "блока красного камня")
_gen("Netherite Block", "незеритового блока")
_gen("Snow Block", "блока снега")
_gen("Magma Block", "магмы")
_gen("Dripstone Block", "натёчного камня")
_gen("Purpur Block", "пурпура")
_gen("Bone Block", "костного блока")
_gen("Dried Kelp Block", "сушёной ламинарии")
_gen("Dried Kelp", "сушёной ламинарии", prep="")
_gen("Raw Copper Block", "блока рудной меди")
_gen("Raw Gold Block", "блока рудного золота")
_gen("Raw Iron Block", "блока рудного железа")
_gen("Waxed Copper Block", "вощёного медного блока")
_gen("Waxed Exposed Copper", "вощёного потемневшего медного блока")
_gen("Waxed Weathered Copper", "вощёного состаренного медного блока")
_gen("Waxed Oxidized Copper", "вощёного окисленного медного блока")
_gen("Nether Wart Block", "блока незерского нароста")
_gen("Warped Wart Block", "блока искажённого нароста")
_gen("Red Mushroom Block", "блока красного гриба")
_gen("Brown Mushroom Block", "блока коричневого гриба")
_gen("Red Mushroom", "красного гриба")
_gen("Brown Mushroom", "коричневого гриба")
_gen("Crimson Fungus", "багрового гриба")
_gen("Warped Fungus", "искажённого гриба")
_gen("Crimson Roots", "багровых корней")
_gen("Warped Roots", "искажённых корней")
_gen("Mangrove Roots", "мангровых корней")
_gen("Nether Sprouts", "незерских ростков")
_gen("Iron Bars", "железных прутьев")
_gen("Sea Lantern", "морского фонаря")
_gen("Oak Planks", "дубовых досок")
_gen("Birch Planks", "берёзовых досок")
_gen("Spruce Planks", "еловых досок")
_gen("Acacia Planks", "акациевых досок")
_gen("Mangrove Planks", "мангровых досок")
_gen("Cherry Planks", "вишнёвых досок")
_gen("Bamboo Planks", "бамбуковых досок")
_gen("Crimson Planks", "багровых досок")
_gen("Warped Planks", "искажённых досок")
_gen("Dark Oak Planks", "тёмно-дубовых досок")
_gen("Jungle Planks", "досок джунглевого дерева")

# ---------------------------------------------------------------- exact-value overrides
OVERRIDES = {
    "Mossy Cobblestone": "Замшелый булыжник",
    "Cut Sandstone": "Пиленый песчаник",
    "Pointed Dripstone": "Капельник",
    "Ad Astra Ochre Froglight": "Охристая квампа «Ад Астра»",
    "Ad Astra Pearlescent Froglight": "Перламутровая квампа «Ад Астра»",
    "Ad Astra Verdant Froglight": "Малахитовая квампа «Ад Астра»",
    "Wooden Cage Lantern": "Деревянный фонарь в клетке",
    "Wooden Cage Soul Lantern": "Деревянный фонарь душ в клетке",
    "Victorian Iron Bars Pikes": "Викторианские пики из железных прутьев",
    "End Pumpkin Purple": "Фиолетовая тыква из Края",
    "Pacman Lily Pad": "Кувшинка «Пакман»",
    "Kelp Sand": "Песок с ламинарией",
    "Semi Spongy Nether Wart Block": "Полугубчатый блок незерского нароста",
    "Semi Spongy Warped Wart Block": "Полугубчатый блок искажённого нароста",
    "Jack o' Lanterns": "Светильники Джека",
    "Glassblower": "Стеклодув",
    "Mason Table": "Стол каменщика",
    "Botanist Workbench": "Верстак ботаника",
    "Alchemy Bench": "Алхимический верстак",
    # tag labels (plural / mass-noun bases)
    "Hay Blocks": "Снопы сена",
    "Magma Blocks": "Блоки магмы",
    "Raw Copper Blocks": "Блоки рудной меди",
    "Raw Gold Blocks": "Блоки рудного золота",
    "Raw Iron Blocks": "Блоки рудного железа",
    "Nether Wart Blocks": "Блоки незерского нароста",
    "Warped Wart Blocks": "Блоки искажённого нароста",
}

# face-expression prefixes rendered postpositively for pumpkin/jack-o'-lantern bases
FACE_POST = {
    ("Bad", "Time"): "«Плохое время»",
    ("Boo",): "«Бу»",
    ("Kitty", "Faced"): "с кошачьей мордочкой",
    ("Owo",): "«Ово»",
    ("Slight", "Smile"): "с лёгкой улыбкой",
    ("Wide", "Eyed"): "с широко раскрытыми глазами",
}
FACE_BASES = {
    ("Carved", "Pumpkin"): "Вырезанная тыква",
    ("Jack", "O", "Lantern"): "Светильник Джека",
}

# letter-sign template: "[L] Sign Stripped <wood> Log/Stem"
SIGN_GEN = {
    ("Acacia", "Log"): "обтёсанного акациевого бревна",
    ("Birch", "Log"): "обтёсанного берёзового бревна",
    ("Cherry", "Log"): "обтёсанного вишнёвого бревна",
    ("Crimson", "Stem"): "обтёсанной багровой ножки",
    ("Dark", "Oak", "Log"): "обтёсанного тёмно-дубового бревна",
    ("Jungle", "Log"): "обтёсанного бревна джунглевого дерева",
    ("Mangrove", "Log"): "обтёсанного мангрового бревна",
    ("Oak", "Log"): "обтёсанного дубового бревна",
    ("Spruce", "Log"): "обтёсанного елового бревна",
    ("Warped", "Stem"): "обтёсанной искажённой ножки",
}

UNCOVERED = []


def cap(s):
    return s[:1].upper() + s[1:] if s else s


def collapse_adjacent(s):
    """Drop consecutive duplicate words (EN recursions like 'Crying Crying Obsidian')."""
    out = []
    for w in s.split():
        if out and out[-1].lower().strip("«»\"") == w.lower().strip("«»\""):
            continue
        out.append(w)
    return " ".join(out)


def parse_adjectives(tokens, gender):
    """Translate a token sequence into space-joined adjectives agreeing with gender."""
    out = []
    i = 0
    while i < len(tokens):
        # longest phrase adjective first
        matched = False
        for ln in (3, 2):
            chunk = tuple(tokens[i:i + ln])
            if chunk in PHRASE_ADJ:
                val = PHRASE_ADJ[chunk]
                out.append(val[GIDX[gender]] if isinstance(val, tuple)
                           else adj_forms(val)[GIDX[gender]])
                i += ln
                matched = True
                break
        if matched:
            continue
        tok = tokens[i]
        if len(tok) == 1 and tok.isalpha() and tok.isupper():
            out.append(tok)  # letter sign graphic
            i += 1
            continue
        if tok in TOK_EXPLICIT:
            out.append(TOK_EXPLICIT[tok][GIDX[gender]])
            i += 1
            continue
        if tok == "Diamond":
            nxt = tokens[i + 1] if i + 1 < len(tokens) else None
            lemma = "алмазный" if nxt in (None, "Block") else "ромбовидный"
            out.append(adj_forms(lemma)[GIDX[gender]])
            i += 1
            continue
        if tok in TOK_ADJ:
            out.append(adj_forms(TOK_ADJ[tok])[GIDX[gender]])
            i += 1
            continue
        UNCOVERED.append(tok)
        out.append(tok)  # placeholder; run fails on UNCOVERED at the end
        i += 1
    return out


def find_gen_phrase(tokens):
    """Longest GEN_PHRASES occurrence in tokens; rightmost on ties. -> (start, end, gen, prep)"""
    for ln in (3, 2, 1):
        for start in range(len(tokens) - ln, -1, -1):
            chunk = tuple(tokens[start:start + ln])
            if chunk in GEN_PHRASES:
                gen, prep = GEN_PHRASES[chunk]
                return start, start + ln, gen, prep
    return None


def translate_value(value):
    if value in OVERRIDES:
        return OVERRIDES[value]
    tokens = [t.strip("'") if t not in ("O'",) else "O" for t in value.split()]
    tokens = [t.rstrip("'") for t in tokens]

    # face expressions on pumpkin bases -> postpositive
    for base, base_ru in FACE_BASES.items():
        if tuple(tokens[-len(base):]) == base:
            prefix = tuple(tokens[:-len(base)])
            if prefix in FACE_POST:
                return f"{base_ru} {FACE_POST[prefix]}"

    # letter signs: "[L] Sign Stripped <wood> Log|Stem" / "Sign Stripped ..."
    if "Sign" in tokens and tokens.index("Sign") <= 1:
        idx = tokens.index("Sign")
        letter = tokens[0] if idx == 1 else None
        rest = tuple(tokens[idx + 1:])
        if rest[:1] == ("Stripped",) and rest[1:] in SIGN_GEN:
            gen = SIGN_GEN[rest[1:]]
            if letter:
                return f"Табличка с буквой {letter} из {gen}"
            return f"Табличка из {gen}"

    # waxed copper: "... <pat> Waxed [state] Copper" -> head phrase "медный блок"
    if tokens[-1] == "Copper" and "Waxed" in tokens:
        head_ru, gender = "медный блок", M
        head_tok = "Copper"
        rest = tokens[:-1]
    else:
        head_ru = gender = head_tok = None
        rest = tokens
        for ln in (4, 3, 2):
            chunk = tuple(tokens[-ln:])
            if chunk in HEAD_PHRASES:
                head_ru, gender = HEAD_PHRASES[chunk]
                head_tok = chunk[-1]
                rest = tokens[:-ln]
                break
        if head_ru is None:
            last = tokens[-1]
            if last not in HEAD1:
                UNCOVERED.append("HEAD:" + last)
                return value
            head_ru, gender = HEAD1[last]
            head_tok = last
            rest = tokens[:-1]

    # drop duplicated head noun inside the base (e.g. "... Bricks Bricks")
    while rest and rest[-1] == head_tok:
        rest = rest[:-1]

    found = find_gen_phrase(rest)
    if found:
        start, end, gen, prep = found
        adj_tokens = rest[:start] + rest[end:]
        adjs = parse_adjectives(adj_tokens, gender)
        parts = adjs + [head_ru]
        if prep:
            parts.append(prep)
        parts.append(gen)
        return cap(" ".join(parts))

    adjs = parse_adjectives(rest, gender)
    return cap(" ".join(adjs + [head_ru])) if adjs else cap(head_ru)


# ---------------------------------------------------------------- non-pattern keys
MANUAL = {
    "container.chipped.alchemy_bench": "Алхимический верстак",
    "container.chipped.botanist_workbench": "Верстак ботаника",
    "container.chipped.carpenters_table": "Верстак плотника",
    "container.chipped.glassblower": "Верстак стеклодува",
    "container.chipped.loom_table": "Верстак пастуха",
    "container.chipped.mason_table": "Верстак каменщика",
    "container.chipped.tinkering_table": "Ремонтный стол",
    "itemGroup.chipped.main": "Чиппед",
    "text.chipped.craft": "Создать",
    "text.chipped.craft_all": "Создать все",
    "text.chipped.horizontal": "Горизонтально",
    "text.chipped.preview": "Предварительный просмотр",
    "text.chipped.single": "Один",
    "text.chipped.two_by_two": "Два на два",
    "text.chipped.vertical": "Вертикально",
}


def main():
    sample_n = 0
    if len(sys.argv) > 2 and sys.argv[1] == "--sample":
        sample_n = int(sys.argv[2])
    with zipfile.ZipFile(JAR) as z:
        en = json.loads(z.read("assets/chipped/lang/en_us.json"))
    ru = {}
    for key, value in en.items():
        if key in MANUAL:
            ru[key] = MANUAL[key]
        else:
            ru[key] = collapse_adjacent(translate_value(value))
    if UNCOVERED:
        uniq = sorted(set(UNCOVERED))
        print(f"UNCOVERED tokens ({len(uniq)}):", file=sys.stderr)
        for t in uniq:
            print("  ", t, file=sys.stderr)
        sys.exit(1)
    OUT.write_text(json.dumps(ru, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # validation
    check = json.loads(OUT.read_text(encoding="utf-8"))
    assert list(check.keys()) == list(en.keys()), "key order/count mismatch"
    assert len(check) == len(en) == 7258, (len(check), len(en))
    latin = [(k, v) for k, v in check.items() if re.search(r"[A-Za-z]", v)]
    print(f"wrote {OUT}  keys={len(check)} (en={len(en)})")
    print(f"values containing Latin letters: {len(latin)}")
    for k, v in latin:
        print(f"  {k} = {v!r}   (en: {en[k]!r})")
    if sample_n:
        rng = random.Random(42)
        keys = rng.sample(list(en.keys()), sample_n)
        print(f"--- spot-check sample (seed=42, n={sample_n}) ---")
        for k in keys:
            print(f"{en[k]!r} => {check[k]!r}")


if __name__ == "__main__":
    main()
