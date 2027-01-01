#!/usr/bin/env python3
# QA1: build terminology glossary from EXISTING ru_ru of major mods in instance jars.
# Extraction: align en_us/ru_ru per jar (same key), keep short name pairs; then a hand-curated
# selection (CURATED below: EN + source mod [+ expected RU to disambiguate variants]) is
# resolved against the jars -- RU in the output is NEVER typed by hand, it is copied from the
# jar that contains it (verification fails if EN/source/expected is not found verbatim).
# Usage: python extract_glossary.py [--mods <dir>] [--out <path>]
import zipfile, json, os, re, sys, argparse, collections

DEFAULT_MODS = r"C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft\mods"

SOURCES = {
 "Botania": "Botania-1.20.1-448-FORGE.jar",
 "Ars Nouveau": "ars_nouveau-1.20.1-4.12.7-all.jar",
 "PneumaticCraft": "pneumaticcraft-repressurized-6.0.22+mc1.20.1.jar",
 "Mekanism": "Mekanism-1.20.1-10.4.15.75.jar",
 "ImmersiveEngineering": "ImmersiveEngineering-1.20.1-10.2.0-183.jar",
 "AE2": "appliedenergistics2-forge-15.4.10.jar",
 "TConstruct": "TConstruct-1.20.1-3.11.2.166.jar",
 "MysticalAgriculture": "MysticalAgriculture-1.20.1-7.0.24.jar",
 "ProductiveBees": "productivebees-1.20.1-12.6.0.jar",
 # supplements: vanilla patterns (woods/biomes/structures/metals) in other ru files of the pack
 "Atmospheric": "atmospheric-1.20.1-6.1.1.jar",
 "Environmental": "environmental-1.20.1-4.1.2.jar",
 "FarmersDelight": "FarmersDelight-1.20.1-1.3.4.jar",
 "UpgradeAquatic": "upgrade_aquatic-1.20.1-6.0.3.jar",
 "ThermalFoundation": "thermal_foundation-1.20.1-11.0.6.70.jar",
 "ActuallyAdditions": "ActuallySubtractions-1.20.1-1.2.14.20+mc1.20.1.jar",
 "EMI Loot": "emi_loot-0.7.5+1.20.1+fix1+forge.jar",
 "VanillaBackport": "VanillaBackport-forge-1.20.1-1.2.2.jar",
}
DISPLAY = {"ImmersiveEngineering": "Immersive Engineering", "AE2": "Applied Energistics 2 (AE2)",
           "EMI Loot": "EMI Loot (vanilla pattern)", "VanillaBackport": "Vanilla Backport (vanilla pattern)"}

# Curated selection. Line format: EN term :: Source :: expected RU (optional, disambiguation only)
GROUPS = []
def grp(title, body):
    rows = []
    for line in body.strip().splitlines():
        line = line.strip()
        if not line: continue
        parts = [p.strip() for p in line.split("::")]
        en, src = parts[0], parts[1]
        exp = parts[2] if len(parts) > 2 else None
        rows.append((en, src, exp))
    GROUPS.append((title, rows))

grp("1. Shared magic core: mana / essence / source / rune / star", """
Mana Pool :: Botania
Diluted Mana Pool :: Botania
Mana Spreader :: Botania :: Распространитель маны
Elven Mana Spreader :: Botania
Gaia Mana Spreader :: Botania
Mana Burst :: Botania
Mana Lens :: Botania
Mana Mirror :: Botania
Mana Pearl :: Botania
Mana Tablet :: Botania
Mana Diamond :: Botania
Mana Quartz :: Botania
Mana Prism :: Botania :: Манапризма
Mana Pylon :: Botania
Mana Infused String :: Botania
Manastar :: Botania
Falling Star :: Botania
Starfield Creator :: Botania
Floating Manastar :: Botania
Rune of Water :: Botania
Rune of Fire :: Botania
Rune of Earth :: Botania
Rune of Air :: Botania
Rune of Mana :: Botania
Rune of Spring :: Botania
Gaia Spirit :: Botania
Lexica Botania :: Botania
Air Essence :: Ars Nouveau
Fire Essence :: Ars Nouveau
Water Essence :: Ars Nouveau
Earth Essence :: Ars Nouveau
Abjuration Essence :: Ars Nouveau
Manipulation Essence :: Ars Nouveau
Conjuration Essence :: Ars Nouveau
Source Jar :: Ars Nouveau
Source Gem :: Ars Nouveau
Source Relay :: Ars Nouveau
Rune :: Ars Nouveau
Ender Star :: ActuallyAdditions
""")

grp("2. Botania: living materials, flora and late-game metals", """
Livingrock :: Botania
Livingwood :: Botania
Livingwood Log :: Botania
Livingrock Bricks :: Botania
Livingrock Petal Apothecary :: Botania
Pure Daisy :: Botania :: Чистая маргаритка
Endoflame :: Botania
Agricarnation :: Botania
Hopperhock :: Botania
Munchdew :: Botania
Spectranthemum :: Botania
Rannuncarpus :: Botania
Jaded Amaranthus :: Botania
Heisei Dream :: Botania
Tangleberrie :: Botania
Block of Manasteel :: Botania
Block of Terrasteel :: Botania
Block of Elementium :: Botania
Manasteel Ingot :: Botania
Terrasteel Ingot :: Botania
Elementium Ingot :: Botania
Guardian of Gaia :: Botania
""")

grp("3. Ars Nouveau: source, glyphs, spell books, familiars, weave", """
Blank Glyph :: Ars Nouveau
Magebloom :: Ars Nouveau
Magebloom Fiber :: Ars Nouveau
Magebloom Seed :: Ars Nouveau
Sourceberry :: Ars Nouveau
Sourcestone :: Ars Nouveau
Smooth Sourcestone :: Ars Nouveau
Gilded Sourcestone: Mosaic :: Ars Nouveau
Novice Spell Book :: Ars Nouveau
Archmage Spell Book :: Ars Nouveau
Creative Spell Book :: Ars Nouveau
Arcane Pedestal :: Ars Nouveau
Containment Jar :: Ars Nouveau
Potion Jar :: Ars Nouveau
Jar of Light :: Ars Nouveau
Jar of Voiding :: Ars Nouveau
Bookwyrm :: Ars Nouveau
Starbuncle :: Ars Nouveau :: Звездоух
Whirlisprig :: Ars Nouveau
Drygmy :: Ars Nouveau
Amethyst Golem Familiar :: Ars Nouveau
Bookwyrm Familiar :: Ars Nouveau
Whirlisprig Familiar :: Ars Nouveau
Agronomic Sourcelink :: Ars Nouveau
Alchemical Sourcelink :: Ars Nouveau
Mycelial Sourcelink :: Ars Nouveau
Ghostweave :: Ars Nouveau
Skyweave :: Ars Nouveau
Mirrorweave :: Ars Nouveau
""")

grp("4. PneumaticCraft: pressure/air, drones, Amadron, PCB, logistics frames", """
Drone :: PneumaticCraft
Collector Drone :: PneumaticCraft
Harvesting Drone :: PneumaticCraft
Guard Drone :: PneumaticCraft
Logistics Drone :: PneumaticCraft
Amadron Delivery Drone :: PneumaticCraft
Amadron Tablet :: PneumaticCraft
Drone Interface :: PneumaticCraft
Aerial Interface :: PneumaticCraft
Air Compressor :: PneumaticCraft
Advanced Air Compressor :: PneumaticCraft
Air Canister :: PneumaticCraft
Air Cannon :: PneumaticCraft
Pressure Tube :: PneumaticCraft
Advanced Pressure Tube :: PneumaticCraft
Reinforced Pressure Tube :: PneumaticCraft
Pressure Gauge :: PneumaticCraft
Pressure Chamber Glass :: PneumaticCraft
Pressure Chamber Wall :: PneumaticCraft
Pressure Chamber Valve :: PneumaticCraft
Pressure Chamber Interface :: PneumaticCraft
PCB Blueprint :: PneumaticCraft
Finished PCB :: PneumaticCraft
Failed PCB :: PneumaticCraft
Unassembled PCB :: PneumaticCraft
Empty PCB :: PneumaticCraft
Logistics Core :: PneumaticCraft
Logistics Module :: PneumaticCraft
Logistic Requester Frame :: PneumaticCraft
Logistic Storage Frame :: PneumaticCraft
Logistics Configurator :: PneumaticCraft
Elevator Frame :: PneumaticCraft
Heat Frame :: PneumaticCraft
Memory Essence Bucket :: PneumaticCraft
""")

grp("5. Mekanism: tiers, control circuits, alloys, machines", """
Basic Control Circuit :: Mekanism
Advanced Control Circuit :: Mekanism
Elite Control Circuit :: Mekanism
Ultimate Control Circuit :: Mekanism
Infused Alloy :: Mekanism
Reinforced Alloy :: Mekanism
Atomic Alloy :: Mekanism
Basic Tier Installer :: Mekanism
Elite Tier Installer :: Mekanism
Ultimate Tier Installer :: Mekanism
Basic Energy Cube :: Mekanism
Advanced Energy Cube :: Mekanism
Elite Energy Cube :: Mekanism
Ultimate Energy Cube :: Mekanism
Basic Combining Factory :: Mekanism
Ultimate Combining Factory :: Mekanism
Enrichment Chamber :: Mekanism
Osmium Compressor :: Mekanism
Crusher :: Mekanism
Purification Chamber :: Mekanism
Combiner :: Mekanism
Precision Sawmill :: Mekanism
Basic Fluid Tank :: Mekanism
Ultimate Chemical Tank :: Mekanism
Dynamic Tank :: Mekanism
Teleporter :: Mekanism
Portable Teleporter :: Mekanism
Teleporter Frame :: Mekanism
Scuba Tank :: Mekanism
""")

grp("6. Immersive Engineering: wires/connectors, conveyors, press, coke & blast", """
Logic Circuit :: ImmersiveEngineering
Circuit Backplane :: ImmersiveEngineering
Engineer's Circuit Table :: ImmersiveEngineering
LV Wire Connector :: ImmersiveEngineering
MV Wire Connector :: ImmersiveEngineering
HV Wire Connector :: ImmersiveEngineering
LV Wire Relay :: ImmersiveEngineering
HV Wire Relay :: ImmersiveEngineering
Conveyor Belt :: ImmersiveEngineering
Covered Conveyor Belt :: ImmersiveEngineering
Vertical Conveyor Belt :: ImmersiveEngineering
Splitting Conveyor Belt :: ImmersiveEngineering
Extracting Conveyor Belt :: ImmersiveEngineering
Dropping Conveyor Belt :: ImmersiveEngineering
Redstone Controlled Conveyor Belt :: ImmersiveEngineering
Metal Press :: ImmersiveEngineering
Metal Press Mold: Plate :: ImmersiveEngineering
Metal Press Mold: Gear :: ImmersiveEngineering
Metal Press Mold: Rod :: ImmersiveEngineering
Metal Press Mold: Wire :: ImmersiveEngineering
Coke Oven :: ImmersiveEngineering
Coke Brick :: ImmersiveEngineering
Blast Brick :: ImmersiveEngineering
Crude Blast Furnace :: ImmersiveEngineering
Improved Blast Furnace :: ImmersiveEngineering
Razor Wire :: ImmersiveEngineering
Excavator :: ImmersiveEngineering
Refinery :: ImmersiveEngineering
""")

grp("7. AE2: processors/circuits, cables, cells, quartz/sky stone", """
Calculation Processor :: AE2
Engineering Processor :: AE2
Logic Processor :: AE2
Printed Calculation Circuit :: AE2
Printed Engineering Circuit :: AE2
Printed Logic Circuit :: AE2
Energy Cell :: AE2
Dense Energy Cell :: AE2
Creative Energy Cell :: AE2
16k ME Item Storage Cell :: AE2
64k ME Item Storage Cell :: AE2
1k ME Fluid Storage Cell :: AE2
Cell Workbench :: AE2
Certus Quartz Crystal :: AE2
Charged Certus Quartz Crystal :: AE2
Certus Quartz Dust :: AE2
Fluix Crystal :: AE2
Sky Stone :: AE2
Sky Stone Dust :: AE2
ME Interface :: AE2 :: МЭ-интерфейс
Wireless Terminal :: AE2
Wireless Crafting Terminal :: AE2
ME Wireless Access Point :: AE2
Black ME Covered Cable :: AE2
Black ME Glass Cable :: AE2
Black ME Smart Cable :: AE2
Black ME Dense Covered Cable :: AE2
Cable Facade :: AE2
""")

grp("8. TConstruct: slime kinds, seeds, crystals, casts, smeltery", """
Earthslime Seeds :: TConstruct
Skyslime Seeds :: TConstruct
Bloody Seeds :: TConstruct
Enderslime Seeds :: TConstruct
Ichor Seeds :: TConstruct
Congealed Slime Block :: TConstruct
Congealed Skyslime Block :: TConstruct
Congealed Enderslime Block :: TConstruct
Earthslime Crystal :: TConstruct
Budding Earthslime Crystal :: TConstruct
Ichor Crystal :: TConstruct
Tool Handle :: TConstruct
Broad Blade :: TConstruct
Tool Handle Gold Cast :: TConstruct
Broad Blade Gold Cast :: TConstruct
Blank Gold Cast :: TConstruct
Blank Sand Cast :: TConstruct
Gear Gold Cast :: TConstruct
Casting Tank :: TConstruct
Cast Chest :: TConstruct
Smeltery Controller :: TConstruct
Seared Brick :: TConstruct
Seared Bricks :: TConstruct
Creeper Slimeskull :: TConstruct
Block of Knightslime :: TConstruct
Cinderslime Ingot :: TConstruct
""")

grp("9. MysticalAgriculture: essence tiers, farmland, agglomeratio, infusion", """
Inferium Essence :: MysticalAgriculture
Prudentium Essence :: MysticalAgriculture
Tertium Essence :: MysticalAgriculture
Imperium Essence :: MysticalAgriculture
Supremium Essence :: MysticalAgriculture
Awakened Supremium Essence :: MysticalAgriculture
Fertilized Essence :: MysticalAgriculture
Essence Vessel :: MysticalAgriculture
Inferium Farmland :: MysticalAgriculture
Supremium Farmland :: MysticalAgriculture
Prosperity Seed Base :: MysticalAgriculture
Soulium Seed Base :: MysticalAgriculture
Inferium Ore :: MysticalAgriculture
Prosperity Ore :: MysticalAgriculture
Soulium Ore :: MysticalAgriculture
Air Agglomeratio :: MysticalAgriculture
Water Agglomeratio :: MysticalAgriculture
Earth Agglomeratio :: MysticalAgriculture
Fire Agglomeratio :: MysticalAgriculture
Nature Agglomeratio :: MysticalAgriculture
Nether Agglomeratio :: MysticalAgriculture
Infusion Altar :: MysticalAgriculture
Awakening Altar :: MysticalAgriculture
Infusion Crystal :: MysticalAgriculture
Master Infusion Crystal :: MysticalAgriculture
Infusion Pedestal :: MysticalAgriculture
Mystical Fertilizer :: MysticalAgriculture
Supremium Growth Accelerator :: MysticalAgriculture
Harvester :: MysticalAgriculture
Soul Extractor :: MysticalAgriculture
""")

grp("10. ProductiveBees: species suffix patterns and hive products", """
Iron Bee :: ProductiveBees
Copper Bee :: ProductiveBees
Diamond Bee :: ProductiveBees
Emerald Bee :: ProductiveBees
Lapis Bee :: ProductiveBees
Obsidian Bee :: ProductiveBees
Ender Bee :: ProductiveBees
Fluix Bee :: ProductiveBees
Starmetal Bee :: ProductiveBees
Manasteel Bee :: ProductiveBees
Inferium Bee :: ProductiveBees
Osmium Bee :: ProductiveBees
Lead Bee :: ProductiveBees
Aluminium Bee :: ProductiveBees
Brass Bee :: ProductiveBees
Constantan Bee :: ProductiveBees
Invar Bee :: ProductiveBees
Electrum Bee :: ProductiveBees
Arcane Bee :: ProductiveBees
Bloody Bee :: ProductiveBees
Frosty Bee :: ProductiveBees
Glowing Bee :: ProductiveBees
Magmatic Bee :: ProductiveBees
Farmer Bee :: ProductiveBees
Leafcutter Bee :: ProductiveBees
Mason Bee :: ProductiveBees
Collector Bee :: ProductiveBees
Experience Bee :: ProductiveBees
Bumble Bee :: ProductiveBees
CreeBee :: ProductiveBees
Honeycomb :: ProductiveBees
Centrifuge :: ProductiveBees
Powered Centrifuge :: ProductiveBees
Bee Jar :: ProductiveBees
""")

grp("11. Metals and material forms (cross-mod patterns): ingot / nugget / plate / dust / wire", """
Copper Ingot :: ImmersiveEngineering
Steel Ingot :: ImmersiveEngineering
Lead Ingot :: ImmersiveEngineering
Silver Ingot :: ImmersiveEngineering
Nickel Ingot :: ImmersiveEngineering
Uranium Ingot :: ImmersiveEngineering
Aluminium Ingot :: ImmersiveEngineering
Constantan Ingot :: ImmersiveEngineering
Electrum Ingot :: ImmersiveEngineering
Osmium Ingot :: Mekanism
Tin Ingot :: Mekanism
Bronze Ingot :: Mekanism
Refined Obsidian Ingot :: Mekanism
Refined Glowstone Ingot :: Mekanism
Invar Ingot :: ThermalFoundation
Copper Nugget :: ImmersiveEngineering
Steel Nugget :: ImmersiveEngineering
Bronze Nugget :: Mekanism
Inferium Nugget :: MysticalAgriculture
Manasteel Nugget :: Botania
Copper Plate :: ImmersiveEngineering
Iron Plate :: ImmersiveEngineering
Gold Plate :: ImmersiveEngineering
Steel Plate :: ImmersiveEngineering
Copper Dust :: Mekanism
Iron Dust :: Mekanism
Gold Dust :: Mekanism
Coal Dust :: Mekanism
Diamond Dust :: Mekanism
Obsidian Dust :: Mekanism
Tin Dust :: Mekanism
Osmium Dust :: Mekanism
Copper Wire :: ImmersiveEngineering
Aluminium Wire :: ImmersiveEngineering
Electrum Wire :: ImmersiveEngineering
Coke Dust :: ImmersiveEngineering
""")

grp("12. Woods, plants, seeds and crops (vanilla patterns in other ru files)", """
Advanced Oak Beehive :: ProductiveBees
Advanced Birch Beehive :: ProductiveBees
Advanced Spruce Beehive :: ProductiveBees
Advanced Jungle Beehive :: ProductiveBees
Advanced Acacia Beehive :: ProductiveBees
Advanced Bamboo Beehive :: ProductiveBees
Advanced Dark Oak Beehive :: ProductiveBees
Advanced Crimson Beehive :: ProductiveBees
Advanced Warped Beehive :: ProductiveBees
Pale Oak Log :: VanillaBackport
Pale Oak Planks :: VanillaBackport
Pale Oak Sapling :: VanillaBackport
Pale Oak Wood :: VanillaBackport
Aspen Log :: Atmospheric
Aspen Planks :: Atmospheric
Rosewood Log :: Atmospheric
Grimwood Planks :: Atmospheric
Kousa Wood :: Atmospheric
Yucca Log :: Atmospheric
Pine Log :: Environmental
Willow Planks :: Environmental
Plum Sapling :: Environmental
Wisteria Wood :: Environmental
Industrial Hemp Seeds :: ImmersiveEngineering
Pasture Seeds :: Botania
World Seed :: Botania :: Семя мира
Cabbage Seeds :: FarmersDelight
Tomato Seeds :: FarmersDelight
Rice Crops :: FarmersDelight :: Посев риса
Crop Support :: PneumaticCraft
""")

grp("13. Biomes, world and structures (vanilla patterns)", """
Rainforest :: Atmospheric
Sparse Rainforest :: Atmospheric
Rainforest Basin :: Atmospheric
Sparse Rainforest Basin :: Atmospheric
Laurel Forest :: Atmospheric
Kousa Jungle :: Atmospheric
Blossom Woods :: Environmental
Ruined Portal :: EMI Loot
Ocean Ruin :: EMI Loot
Cold Ocean Ruins :: EMI Loot
Warm Ocean Ruins :: EMI Loot
Common Trail Ruins :: EMI Loot
Star Coral :: UpgradeAquatic
Star Coral Block :: UpgradeAquatic
""")

STYLE_NOTES = [
 "Регистр названий предметов: RU — предложение с заглавной первой буквой, остальные слова строчные («Медный слиток», «Звезда маны»), прописные внутри — только имена собственные (Гайи, Amadron); исключения см. ниже.",
 "Ars Nouveau ломает регистр: «Эссенция Воздуха», «Исходный камень», «Талисман Звездоуха» с прописной посредине — не копировать в новые строки, для Botania/MysticalAgriculture норма — строчная вторая часть («Звезда маны», «Инфериевая эссенция»).",
 "Botania: названия предметов — строчная вторая часть («Распространитель маны», «Чистая маргаритка»), а заголовки статей книги в том же jar'е — с прописной («Распространитель Маны», «Чистая Маргаритка», «Призма маны» вместо предмета «Манапризма»); «Floating Manastar» = «Парящая Звезда маны» — сбой регистра, не образец.",
 "Ruined-биомы (Wasteland, kubejs en_us «Ruined Desert» и т.п.): RU ещё нет, конфликт паттернов — структуры: Ruined Portal = «Разрушенный портал» (прилагательное, род согласуется), Ocean Ruin = «Океанские руины» (существительное мн. ч.), поэтому «Ruined <биом>» строить прилагательным («Разрушенная пустыня»), а не «Руины пустыни», и не смешивать с неймспейсом Wasteland = «Пустошь» из README-TASKS.",
 "«Common Trail Ruins» в EMI Loot = «Общие руины тропы» — калька, не образец для новых строк.",
 "runway: устоявшегося EN-термина в jar'ах нет (полный поиск по всем mods дал 0 совпадений); ближайшие установленные понятия — Aerial Interface и Amadron Delivery Drone, дословный runway при переводе вводить не следует без отдельного решения.",
 "circuit везде = «схема» (Mekanism «схема управления», AE2/IE «логическая/вычислительная схема»), а физическая плата = «печатная плата» (PneumaticCraft Finished PCB, IE Circuit Backplane); «микросхема/цепь» в этих модах не используются.",
 "essence везде = «эссенция» с прилагательным по tier-имени (MysticalAgriculture: «инфериевая/супремиевая эссенция»), у Ars — «Эссенция <стихии>» родительным падежом; смешивать оба паттерна внутри одного мода нельзя.",
 "drone: базовое = «Дрон», роли — дефисом («Дрон-собиратель», «Дрон-доставщик Amadron»), кроме Drone Interface = «Беспилотный интерфейс» (не «Дрон-интерфейс»).",
 "bee species: суффикс Bee передаётся тремя рабочими паттернами — прилагательное+«пчела» (Железная пчела), «пчела из <материала>» (Пчела из манастали, из электрума) для не-прилагательных имён и дефисная роль (Пчела-фермер, Пчела-листорезка); исключения фиксировать по словарю, а не по правилу (Bumble Bee = «Шмель», Experience Bee = «Опытная пчела», CreeBee = «Пчела-крипер»).",
 "nugget — главный кросс-модный конфликт: ImmersiveEngineering/Botania = «самородок», Mekanism/Thermal/MysticalAgriculture = «кусочек <металла>»; внутри одного мода держать один вариант своего jar'а.",
 "AE2 «ME» в RU нестабилен: «МЭ» кириллицей в большинстве строк, но «Black ME Covered Cable» = «Чёрный ME покрытый кабель» латиницей и «ME Interface» встречается и как «МЭ-интерфейс», и как «МЭ интерфейс» — в новых строках один вариант на файл, бренд AE2 латиницей допустим.",
 "seed: FarmersDelight/IE = мн. ч. «Семена капусты», Botania Pasture Seeds = ед. ч. «Луговое семя» (пропущено Pasture у производных), MysticalAgriculture семян культур в lang нет вообще (только Seed Base = «семенная основа») — для её культур паттерн брать из FarmersDelight, не из Botania.",
 "woods: однословные породы — прилагательное («дубовый улей», «сосновая древесина»), двухсловные ванильные — «из <породы>» родительным («Грузовые … из тёмного дуба», «Доски из бледного дуба»), Jungle в ProductiveBees = «тропический», а не «джунглевый» (но Atmospheric Kousa Jungle = «Кизиловые джунгли» — биом, не порода).",
 "tiers: Mekanism Basic/Advanced/Elite/Ultimate = Базовый/Продвинутый/Элитный/Совершенный (не «Ультимативный»); полисемия Sawmill в IE и Precision Sawmill в Mekanism обе = «Лесопилка» — допустимо, Machine в MysticalAgriculture = «механизм/корпус механизма», а не «машина» везде.",
 "PneumaticCraft «Empty PCB» в ru jar'а = «Трекер объектов» (несоответствие EN) — устоявшийся, но ошибочный перевод, вслепую не копировать; Pressure = «напорная/барокамерная» в именах труб и камер, но «давление» в Pressure Gauge = «Датчик давления».",
 "Terrasteel Nugget в Botania ru начинается с латинской «C» («Cамородок террастали») — опечатка jar'а, в глоссарий не включена (проверено по кодпоинтам при сборке).",
]

def load_pairs(mods_dir):
    """src label -> {EN: [(key, RU), ...]} from aligned en_us/ru_ru of every namespace in jar."""
    out = {}
    for label, jar in SOURCES.items():
        path = os.path.join(mods_dir, jar)
        if not os.path.exists(path):
            raise SystemExit(f"MISSING jar for {label}: {path}")
        z = zipfile.ZipFile(path)
        m = collections.defaultdict(list)
        for n in z.namelist():
            if n.endswith('/lang/en_us.json'):
                ns = n.split('/')[1]
                rn = f'assets/{ns}/lang/ru_ru.json'
                if rn not in z.namelist():
                    continue
                en = json.loads(z.read(n).decode('utf-8-sig'))
                ru = json.loads(z.read(rn).decode('utf-8-sig'))
                for k, v in en.items():
                    if k in ru and isinstance(v, str) and isinstance(ru[k], str):
                        m[v].append((k, ru[k]))
        out[label] = m
    return out

def pick(cands, expected):
    """Prefer item/block/entity/biome keys; if expected RU given, it must be among candidates."""
    if expected:
        hit = [r for _, r in cands if r == expected]
        if not hit:
            return None
        return hit[0]
    pref = [(k, r) for k, r in cands if k.startswith(('item.', 'block.', 'entity.', 'biome.'))]
    pool = sorted(pref or cands)
    return pool[0][1] if pool else None

def md_cell(s):
    return s.replace('|', '\\|').replace('\n', ' ')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mods', default=DEFAULT_MODS)
    ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'GLOSSARY.md'))
    a = ap.parse_args()
    pairs = load_pairs(a.mods)
    fails, resolved, ambig = [], [], []
    for gi, (title, rows) in enumerate(GROUPS):
        grows = []
        for en, src, exp in rows:
            cands = pairs[src].get(en)
            if not cands:
                fails.append(f"NOT FOUND [{src}] {en!r}")
                continue
            distinct = sorted({r for _, r in cands})
            if len(distinct) > 1 and not exp:
                ambig.append(f"AMBIG [{src}] {en!r} -> {distinct}")
            ru = pick(cands, exp)
            if ru is None:
                fails.append(f"EXPECTED RU NOT FOUND [{src}] {en!r} expected={exp!r} candidates={distinct}")
                continue
            grows.append((en, ru, src))
            resolved.append((en, ru, src))
        GROUPS[gi] = (title, grows)
    if fails:
        print("FAILURES:\n" + "\n".join(fails))
        return 1
    if ambig:
        print("AMBIGUOUS (first candidate used):\n" + "\n".join(ambig))
    # duplicate EN across different RU (conflict evidence, reported not fatal)
    by_en = collections.defaultdict(set)
    for en, ru, src in resolved:
        by_en[en].add(ru)
    dup_en = {e: v for e, v in by_en.items() if len(v) > 1}
    total = len(resolved)
    lines = []
    lines.append("# Verdant Idea RU — терминологический глоссарий (QA1)")
    lines.append("")
    lines.append("Источник: существующие `ru_ru.json` внутри jar'ов инстанса «Verdant Idea» "
                 "(Botania, Ars Nouveau, PneumaticCraft, Mekanism, Immersive Engineering, AE2, "
                 "TConstruct, MysticalAgriculture, ProductiveBees) + ванильные паттерны из других "
                 "ru-файлов сборки (Atmospheric, Environmental, FarmersDelight, Thermal Foundation, "
                 "Vanilla Backport, Upgrade Aquatic, EMI Loot, Actually Additions). "
                 "Каждая пара ниже сверена скриптом с jar'ом источника по ключу en_us/ru_ru — "
                 "RU перенесён из jar'а дословно, а не придуман. Скрипт сборки и проверки: "
                 "`qa/extract_glossary.py` (запуск без сети, только python3).")
    lines.append("")
    lines.append(f"Всего терминов: **{total}**. Группы:")
    lines.append("")
    for title, rows in GROUPS:
        lines.append(f"- {title} — {len(rows)}")
    lines.append("")
    if dup_en:
        lines.append("Один EN с разными RU в разных модах (конфликты перевода, см. заметки стиля): "
                     + "; ".join(f"«{e}» = " + " / ".join(sorted(v)) for e, v in sorted(dup_en.items())) + ".")
        lines.append("")
    for title, rows in GROUPS:
        lines.append(f"## {title}")
        lines.append("")
        lines.append("| EN | RU | source mod |")
        lines.append("|---|---|---|")
        for en, ru, src in rows:
            lines.append(f"| {md_cell(en)} | {md_cell(ru)} | {DISPLAY.get(src, src)} |")
        lines.append("")
    lines.append("## Заметки стиля (1 строка каждая)")
    lines.append("")
    for note in STYLE_NOTES:
        lines.append(f"- {note}")
    lines.append("")
    text = "\n".join(lines)
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"WROTE {a.out}: {total} terms, {len(GROUPS)} groups")
    for title, rows in GROUPS:
        print(f"  {title}: {len(rows)}")
    if dup_en:
        print("EN with multiple RU:", dup_en)
    return 0

if __name__ == '__main__':
    sys.exit(main())
