# QA2 audit — player-visible English outside Q/L/K/P assignments

Instance scanned (read-only): `Verdant Idea\minecraft`. Scope per task: `config\` (excl. ftbquests quests),
`defaultconfigs\`, `fancymenu_data\`, `kubejs\data\`, `kubejs\assets\*\lang\`, `resourcepacks\`,
`options.txt`/controls, `local\` — plus adjacent `ldlib\` (MBD2 machine binaries live there, found during scan).
Method: scripted extraction of (a) JSON/TOML/CFG/INI string *values* with ≥2-word prose, (b) `*_comment`/`__comment`/
`description` fields, (c) comment lines, (d) SNBT string fields, (e) printable strings + `{"translate":...}` literals
in `ldlib` binaries, (f) zip `pack.mcmeta` descriptions. Coverage claims below were verified against the actual
outputs already present in `verdant-ru\` at audit time (agents running in parallel), not just task assignments.
`saves\`, `logs\`, `screenshots\` are runtime user data — out of shipped-translation scope, not string-scanned.

Translation rule applied for `qa\extra\`: per-item ≤50 strings (stated assumption). Translated total = **72 strings**
(2+14+40+11+5). Under a strict ≤50-total reading, drop the separable `qa\extra\config\ae2\` pair (40) → 32 remain.

## GAP list (summary)

Translated into `qa\extra\` (mirrored paths):

| # | Item | Strings | Extra output |
|---|------|---------|--------------|
| G1 | FancyMenu title screen: `Make a Server`, `… mods loaded` | 2 | `config\fancymenu\customization\title_screen_layout.txt` (full copy, only these 2 lines changed) |
| G2 | Konkrete locals (no `ru_ru.local` anywhere; L only covers jar `en_us.json`, not `.local`) | 14 | `config\konkrete\locals\ru_ru.local` (new file) |
| G3 | AE2 config `_comment` descriptions: `client.json` 20 + `common.json` 20 | 40 | `config\ae2\client.json`, `config\ae2\common.json` (only `_comment` values changed) |
| G4 | ldlib MBD2 English-as-translate-key literals (Eco-Stabilizer GUI tooltips) | 11 keys / 21 occurrences | `kubejs\assets\wasteland\lang\ru_ru.json` — **supplement only: union into K's 106-key wasteland `ru_ru.json`** (no key collisions, verified) |
| G5 | `kubejs\data\disabled_*.zip` pack descriptions (datapack screen, if enabled) | 5 | `kubejs\data\disabled_*.zip` ×5 (rebuilt zips, only `pack.description` changed) |

Not translated (listed only):

| # | Item | Size estimate | Why not translated |
|---|------|---------------|--------------------|
| G6 | ldlib plain-text label fields in `ecostabilizer.mb` (8 fields) + `improved_ecostabilizer.mb` (10 fields): Stage/Tasks button faces, `Automation`, `Upgrade Modules` | 18 fields, 10 unique strings (2 binary files, 46–52 KB) | Binary MBD2 serialization (length-prefixed). Needs MBD2-editor re-export or a length-prefix byte patch + in-game test; a text mirror would be unsafe. Russian texts are ready in G4 supplement (same strings). G4 already fixes the tooltip (`{"translate":…}`) instances of the same strings. |

## Inventory

| Path | What English | Verdict | Covered-by / GAP |
|------|--------------|---------|------------------|
| `config\ftbquests\quests\**` (13 files incl. `data.snbt` title `Verdant Idea`, reward-table titles) | quest/chapter/group text | player-visible | **Q** |
| `config\**` TOML/CFG/INI/JSONC/SNBT/CSS comments (208 files, 3,442 comment-prose lines, excl. ftbquests quests) | config documentation comments (e.g. Ars Nouveau glyph tomls, Mekanism, JEI ini `# Description:`) | internal-only — Forge/custom config GUIs render lang keys or derived names, never file comments; visible only in text editors | — correct to leave |
| `config\ae2\client.json` | 20 `*_comment` values (AE2 config-GUI descriptions; `ConfigSection` in jar reads `_comment`) | player-visible (config GUI) | **GAP G3 → translated** |
| `config\ae2\common.json` | 20 `*_comment` values (incl. 2 section-level `_comment`) | player-visible (config GUI) | **GAP G3 → translated** |
| `config\actuallyadditions-common.toml` | comments only; `'Press Control for more Info'` occurs inside a comment, not a value (real tooltip text is mod lang) | internal-only | L (mod lang) |
| `config\balm-client.toml`, `config\balm-common.toml` | example demo props: `Hello World`, `I am inside`, `Hello`/`World` | internal-only (unused example defaults) | — |
| `config\titanium\titanium.toml` | demo prop `lil dab` | internal-only | — |
| `config\pneumaticcraft\ProgrammingPuzzleBlacklist.cfg`, `ArmorFeatureStatus.cfg`, `PneumaticArmorHUDLayout.cfg` | 1× `description`/`Description` doc string each | internal-only (file documentation) | — |
| `config\jade\hide-blocks.json`, `hide-entities.json` | 1× `__comment` instruction each | internal-only | — |
| `config\cucumber-tags.json` | 1× `__comment` (docs URL) | internal-only | — |
| `config\jei\jei-client.ini` etc. | `# Description:` comments; values are enum tokens (`MOD_NAME, INGREDIENT_TYPE…`); `jei-mod-id-format.ini`: `blue italic` = formatting tokens | internal-only | L (JEI lang) |
| `config\emi.css` | CSS doc comments (EMI config descriptions live in lang) | internal-only | L |
| `config\embeddium-mixins.properties`, `config\modernfix-mixins.properties`, `config\lightoverlay.properties`, `config\oculus.properties` | header comments / ids; `oculus.properties` references a shaderpack zip that is absent from `shaderpacks\` (0 files) | internal-only | — |
| `config\fzzy_config\keybinds.toml` | GUI-keybind comments; values are key ids | internal-only | L (key names) |
| `config\sidebar_buttons.json`, `config\jade\plugins.json`/`sort-order.json`, `config\mysticalcustomization\*.json`, all other `config\*.toml/.json/.json5` | registry ids, enum tokens, numbers — zero prose string values (scripted sweep) | internal-only | L (labels via lang) |
| `config\ftbxmodcompat.snbt` | enum values (`default`, `ftb_ranks`…) + comments | internal-only | — |
| `config\konkrete\locals\en_us.local` | 14 keys: Width/Height/On/Off, Done, Confirm/Cancel, Accept, BACK/Choose File/Choose/…, Enabled/Disabled (Konkrete/FancyMenu GUI). Identical copy ships inside the Konkrete jar (`assets/keksuccino/konkretelocals/`); `de/pl/pt` config copies are incomplete (missing 2 keys) — precedent for partial files | player-visible (FancyMenu/Konkrete widgets, file chooser) | **GAP G2 → `ru_ru.local` created in extra** (merger: config-locals copy suffices; optionally also into jar-locales pack) |
| `config\fancymenu\customization\title_screen_layout.txt` | `label = Make a Server`; `source = Verdant Idea Beta%n%{"placeholder":"loadedmods"} mods loaded` | player-visible (title screen, every launch) | **GAP G1 → translated** (`Создать сервер`; `… модов загружено`, `%n%`+placeholder JSON untouched) |
| `config\fancymenu\options.txt` | `custom_window_title = Verdant Idea (Minecraft 1.20.1)`; rest ids/flags | brand/proper names — exempt | — |
| `config\fancymenu\ui_themes\dark.json`, `light.json` | `display_name` = translation keys `fancymenu.ui.themes.*`; rest hex colors | internal (keys) | L (fancymenu lang) |
| `config\fancymenu\assets\logo-full.png`, `logo-text.png` | baked-in image text `VERDANT IDEA` | brand exempt (name not translated per glossary); images not text-translatable | — |
| `config\fancymenu\{custom_gui_screens,customizablemenus,legacy_checklist}.txt`, `layout_editor\…lewidget`, `user_variables.db` | empty/settings/ids only | internal-only | — |
| `defaultconfigs\` (24 files) | TOML comments + values; 5 FTB SNBT files are empty `{ }` stubs with header comments. Prose-value sweep: zero | internal-only | — |
| `fancymenu_data\default_scale_set.fm` | `You're not supposed to be here! Shoo!` (sentinel content, never rendered) | internal-only | — |
| `fancymenu_data\last_world.fmdata` | last server address | internal-only (user data) | — |
| `kubejs\data\wasteland\advancements\ecostabilizer\*.json` (26 files) | `display.title/description` as `{"translate":"advancements.ecostabilizer.…"}`, `announce_to_chat:false` | player-visible (advancement screen) | **K** (verified: RU outputs present in `verdant-ru\kubejs\data\wasteland\advancements\`, e.g. `Этап подготовки завершён`) |
| `kubejs\data\` — all other namespaces/files | No other `advancements\` dirs exist. Prose sweep over ~1,100 JSONs: only 6 hits, all internal — `__comment` in `botania/loot_tables/inject/spawn_bonus_chest.json`, modifier tokens `temperate, cold` (`veggiesdelight/agricraft/plants/bellpepper.json`), circle-shape patterns `XXX` (`wasteland/enchanted/circle_magic/shape/*.json`). Ecosystem/task/rite/loot/biome JSONs contain ids only | internal-only | K (logic unchanged) |
| `kubejs\data\disabled_*.zip` ×5 (`pack.mcmeta`) | pack descriptions: `AgriCraft seeds removal`, `Data pack that removes all of Atmospheric's worldgen changes`, … | marginal player-visible (only if pack enabled in datapack screen) | **GAP G5 → zips rebuilt translated in extra** |
| `kubejs\assets\wasteland\lang\en_us.json` | 106 keys (`biome.wasteland.*` 53 + `biome.recovering.*` 53) — none overlap the jar's 27 `en_us` keys | player-visible (F3/minimap/Jade biome names) | **K** (verified: `verdant-ru\kubejs\assets\wasteland\lang\ru_ru.json` has all 106/106 keys) |
| `kubejs\assets\*\lang\` other namespaces | do not exist (wasteland is the only `lang\` under `kubejs\assets\`) | — | — |
| `kubejs\assets\enchanted\patchouli_books\extraction\en_us\entries\{demonic_blood,refined_evil}.json` | `name` ×2 (pages are recipe-type only, no text) | player-visible | **P + K** (verified RU outputs in both `patchouli\enchanted…\ru_ru\` and `kubejs\assets\…\ru_ru\`; kubejs copies differ from jar only in recipe page list — logic, not English) |
| `kubejs\assets\pneumaticcraft\patchouli_books\book\en_us\entries\programming\purify.json` | `name` + 2 page texts (not present in any jar) | player-visible | **K** (verified RU output `Виджет «Очистить»…` in `verdant-ru\kubejs\assets\pneumaticcraft\…\ru_ru\`) |
| `kubejs\assets\emi\**`, `kubejs\assets\*\models\`, blockstates | ids only, zero prose | internal-only | — |
| `kubejs\assets\wasteland\textures\quest\*.png` (~25 images) | diagrams/screenshots referenced from quests | image-baked text — exempt, not string-translatable | Q (references) |
| `kubejs\config\client.properties`, `common.properties` | ids/colors/booleans (`title=` empty) | internal-only | — |
| `kubejs\config\overworld_biomes.json` (4.3 MB) | biome ids + noise params | internal-only | — |
| `kubejs\README.txt` | upstream KubeJS readme | internal-only (not in-game) | — |
| `resourcepacks\` | **empty (0 files)**; likewise `server-resource-packs\`, `texturepacks\`, `shaderpacks\`, root `patchouli_books\` — 0 files each, no pack names/descriptions exist to translate | — | — |
| `options.txt` | `lang:ru_ru` already set; all values are codes/enums/numbers; `key_key.*:` lines are keybind translation-key ids; `resourcePacks:[]` | no prose | vanilla + L |
| `local\ftbchunks\client-config.snbt`, `local\ftblibrary-client.snbt`, `local\ftbquests\client-config.snbt` | SNBT comments + enum/bool/number values, zero prose strings | internal-only | — |
| `local\ftbchunks\data\<uuid>\{biome_map,block_map,dimensions}.txt`, `waypoints.json` | registry ids (`wasteland:birch_forest`…), empty waypoints — minimap display names resolve via `biome.*` lang keys | internal-only | L/K (lang) |
| `local\kubejs\dev.properties` | dev flags | internal-only | — |
| `ldlib\assets\mbd2\multiblock\ecostabilizer.mb`, `improved_ecostabilizer.mb` | English literals used as translate keys in GUI tooltips: `Groundwork/Biomass/Habitation/Biosphere Stage (+Tasks)`, `Automation`, `Upgrade Modules` (9 + 10 tooltip occurrences); plus same strings as plain widget `text` label fields (8 + 10 fields) | player-visible (Eco-Stabilizer GUI) | **GAP G4 (tooltips → supplement keys translated) + G6 (plain labels → not translated, binary)**. Stage terms aligned with K/Q: `Этап подготовки / биомассы / обитания / биосферы` |
| `ldlib\assets\mbd2\multiblock\aquarium.mb` | `{"translate":"Any Glass Block"}` ×1 | player-visible (predicate tooltip) | **GAP G4 → supplement** (`Любой стеклянный блок`) |
| `ldlib\assets\mbd2\{machine,multiblock,recipe_type}\*.sm/.mb/.rt` | `editor.machine.name`, `container.inventory` are proper keys; `Machine Name`/`Hello KilaBash!` (`ldlib.author`) are MBD2-editor template leftovers in every binary | internal/editor-only (`editor.machine.name` itself) | L (mbd2/ldlib lang) |
| `ldlib\assets\mbd2\models\`, `geo\`, `animations\` | bone/model names, `Made with Blockbench` credit strings | internal-only | — |
| root files: `patchouli_data.json`, `rhino.local.properties`, `servers.dat`, `usercache.json`, `icon.png` | GUI-scale flag, dev props, server/user runtime data, brand icon | internal-only / brand exempt | — |

## Notes for merger

- G4 supplement keys are the literal English strings (`"Groundwork Stage"` etc.). They must be **unioned** into the
  wasteland `ru_ru.json` (K's file) — they do not collide with its 106 biome keys (verified absent).
- G2 `ru_ru.local`: Konkrete's config-locals copy overrides the jar copy; placing `ru_ru.local` next to
  `config\konkrete\locals\en_us.local` is sufficient. (Jar-side placement would also work via a resource pack.)
- G3 AE2 files: only `*_comment` values differ from originals (validated: JSON parses; comment-stripped structures
  identical to source). Safe to drop if the ≤50-total reading is enforced.
- G6: do not byte-patch `.mb` files without an in-game test; preferred fix is re-export from the MBD2 editor with
  RU label texts (identical strings to G4 values).
- Spot-checked existing outputs: K wasteland advancements + kubejs lang (106/106), K kubejs patchouli (3 files),
  P enchanted extraction names, Q stage terminology (`этап биомассы`, `этап биосферы`, `обитание`),
  AE2 RU item names (`Крохотный динамит`, `Материальная пушка`, `Вибрационная камера`,
  `Генератор резонанса кристаллов`) — used for G3/G4 wording.
