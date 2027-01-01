# QA4 — validate_ru.py: checks implemented and sample runs

Tool: `build-tools\validate_ru.py` (Python 3 stdlib only; KubeJS syntax via
`node --check` subprocess when `node` is on PATH, tested with node v26.15.1;
without node the kubejs section is skipped with a note, not an error).
Snapshot date for run 4: 2027-01-01 16:50 +01:00 (the `verdant-ru` tree was
still being populated by other agents concurrently, so run-4 file counts are
a snapshot; re-run to refresh).

## Usage

```
python build-tools\validate_ru.py [--src DIR] [--instance DIR]
                                  [--only snbt,lang,patchouli,kubejs]
                                  [--strict-missing] [--no-node-check]
                                  [--max-report N]
```

Defaults: `--src` = parent of `build-tools\` (the `verdant-ru` root);
`--instance` = `C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft`.
Human-readable per-file lines + final SUMMARY. Exit codes: `0` = no errors
(warnings allowed), `1` = errors found, `2` = bad args / missing directories.
`--max-report` (default 200) caps printed error/warning lines; summary counts
always show full totals.

## Checks implemented

### (a) SNBT — `quests\**\*.snbt` vs `config\ftbquests\quests\` originals
- Same line count.
- Same sequence of `id:` values (quoted or bare).
- Same sequence of all numeric tokens outside strings, and same `x:` / `y:`
  value sequences (exact token text, e.g. `1.0f`, `-0.5d`).
- String literals aligned by occurrence order (escape-aware lexer, handles
  `\"` inside embedded JSON component text): per-string count of `&` codes
  (`&0`-`&f`, `&k`-`&o`, `&r`, `&x`, `&#RRGGBB`) must be preserved — error.
  Per-string `§` code count mismatch is a warning (bonus check).
- Beauty fragments `quests\<name>.part<N>.snbtfrag` are concatenated in part
  order and checked as one file against the unique `<name>.snbt` original.
- Files placed in a flat folder (real tree uses `quests\misc\`) instead of
  the mirrored path are resolved by unique-basename search with a NOTE.

### (b) Lang — `lang\<jar-stem>\<ns>.ru.json` vs jar `assets\<ns>\lang\en_us.json`
- JSON parses and is an object (error otherwise).
- Coverage report per file: en keys, trans keys, jar `ru_ru` keys,
  `missing_covered_by_jar`, `missing_uncovered`, `extra`.
  Extra keys (in trans, not in en_us) = error. Keys missing from both the
  trans output and the jar's `ru_ru` = warning by default, error with
  `--strict-missing` (partial mods legitimately ship only missing keys;
  the jar union must cover en_us).
- Per key present on both sides: placeholder multiset preserved — `%s`, `%d`,
  `%1$s`-style, `%{n}`, `{n}`, `%%` compared as a multiset, so legitimate
  reordering of indexed args (`{1}` before `{0}`) passes; loss/addition errors.
- Per key: `§` code count preserved (error); same count but reordered codes
  = warning.
- Namespace-collision files (`chloride-sodium.ru.json`,
  `embeddium-sodium.ru.json`) resolve via the `-` suffix namespace (`sodium`)
  inside the stem's jar, with a NOTE.

### (c) Patchouli — `patchouli\<jar-stem>\assets\<ns>\patchouli_books\<book>\ru_ru\**\*.json`
- JSON parses (error otherwise); en_us original located in the jar by the
  mirrored path, by `/en_us/` suffix search, or — for `book.json`, which jars
  store without a locale segment under `data\<ns>\patchouli_books\<book>\` —
  by locale-less suffix search.
- `$(...)` and `<link:...>` tokens per file vs the en_us original: exact
  sequence = ok; same multiset reordered = warning; multiset differs = error.
- Key-based books (Botania, Ars Nouveau, ...): en_us entry `text`/`name`
  fields that are translation keys are resolved through the jar's en_us lang
  before token extraction; trans fields are resolved through
  jar `ru_ru` ∪ `<src>\lang\<stem>\<ns>.ru.json` ∪ en_us fallback. Without
  this, every such file false-positives (en side has 0 literal tokens).
- A difference confined to the argument text of `$(t:...)` tooltip tokens
  (token count preserved) = warning, counted as `tooltip_text_files`:
  tooltip text is player-visible, unlike e.g. `$(l:<entry>)` targets.

### (d) KubeJS — `kubejs\**\*.js`
- `node --check` per file when node is on PATH (all 56 originals pass it;
  verified as baseline). Without node: one NOTE, section skipped, exit stays 0.

Verified instance-wide facts the strictness relies on: all 1091 patchouli and
103 lang `en_us.json` originals in the 120 jars strict-parse with `json.loads`.

## Run 1 — originals-as-identity (exit 0)

Staging built in `%TEMP%\opencode\verdant-ru-identity` (originals/instance
untouched): all 17 quest SNBTs mirrored; `the_beauty_of_botany.snbt` split
into 3 fragments of 1775 lines each; lang copied from en_us for
ActuallySubtractions (965 keys), Botania (3472), Enchanted (244);
patchouli 31 files (ActuallySubtractions booklet incl. key-based entries +
Enchanted brewing incl. `$(br2)`); all 56 kubejs `.js`.

Command:
```
python build-tools\validate_ru.py --src %TEMP%\opencode\verdant-ru-identity --instance "C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft"
```
Output (verbatim; exit code 0):
```
Verdant Idea RU validation
src:      C:\Users\macto\AppData\Local\Temp\opencode\verdant-ru-identity
instance: C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft
sections: snbt, lang, patchouli, kubejs
node:     v26.15.1
== snbt ==
== lang ==
  lang/ActuallySubtractions-1.20.1-1.2.14.20+mc1.20.1/actuallyadditions.ru.json: en=965 trans=965 jar_ru=962 missing_covered_by_jar=0 missing_uncovered=0 extra=0
  lang/Botania-1.20.1-448-FORGE/botania.ru.json: en=3472 trans=3472 jar_ru=2951 missing_covered_by_jar=0 missing_uncovered=0 extra=0
  lang/enchanted-forge-1.20.1-3.1.14/enchanted.ru.json: en=244 trans=244 jar_ru=0 missing_covered_by_jar=0 missing_uncovered=0 extra=0
== patchouli ==
== kubejs ==
SUMMARY
  snbt: files=18 errors=0 warnings=0
  lang: files=3 errors=0 warnings=0 missing_uncovered=0 extra_keys=0
  patchouli: files=31 errors=0 warnings=0 orig_tokens=27 en_keys_resolved=37 tooltip_text_files=0
  kubejs: files=56 errors=0 warnings=0 skipped_no_node=0
  TOTAL: errors=0 warnings=0 notes=0
RESULT: OK
```
(`snbt files=18` = 17 files + the beauty file checked once via its 3 fragments.)

## Run 2 — negative test, one seeded break per section (exit 1)

Copy of the identity tree with: honey.snbt reward `count: 9` → `7`;
Botania lang `%s` dropped from `botaniamisc.color`, key
`botaniamisc.optifine_warning` deleted, extra key `zz.extra.key` added;
Enchanted patchouli `$(br2)` removed; `const broken = ;` appended to kubejs
`tooltips.js`. All 5 seeded errors caught; the deleted key is a warning
(default mode), demonstrating `--strict-missing` semantics.

Command: same, with `--src %TEMP%\opencode\verdant-ru-negative`. Output (verbatim; exit code 1):
```
Verdant Idea RU validation
src:      C:\Users\macto\AppData\Local\Temp\opencode\verdant-ru-negative
instance: C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft
sections: snbt, lang, patchouli, kubejs
node:     v26.15.1
== snbt ==
  ERROR: quests/reward_tables/honey.snbt: numbers sequence differs (count orig=4 trans=4; first diff at #2: orig='9' trans='7')
== lang ==
  lang/ActuallySubtractions-1.20.1-1.2.14.20+mc1.20.1/actuallyadditions.ru.json: en=965 trans=965 jar_ru=962 missing_covered_by_jar=0 missing_uncovered=0 extra=0
  lang/Botania-1.20.1-448-FORGE/botania.ru.json: en=3472 trans=3472 jar_ru=2951 missing_covered_by_jar=0 missing_uncovered=1 extra=1
  ERROR: lang/Botania-1.20.1-448-FORGE/botania.ru.json: 1 key(s) not in en_us (extra): zz.extra.key
  WARN:  lang/Botania-1.20.1-448-FORGE/botania.ru.json: 1 en_us key(s) missing from trans output and jar ru_ru: botaniamisc.optifine_warning (warning only; use --strict-missing to fail)
  ERROR: lang/Botania-1.20.1-448-FORGE/botania.ru.json: key 'botaniamisc.color' placeholders differ (only in orig: '%s'x1)
  lang/enchanted-forge-1.20.1-3.1.14/enchanted.ru.json: en=244 trans=244 jar_ru=0 missing_covered_by_jar=0 missing_uncovered=0 extra=0
== patchouli ==
  ERROR: patchouli/enchanted-forge-1.20.1-3.1.14/assets/enchanted/patchouli_books/brewing/ru_ru/entries/brew_of_the_grotesque.json: $(...)/<link:...> tokens differ orig=1 trans=0 (only in orig: '$(br2)'x1)
== kubejs ==
  ERROR: kubejs/client_scripts/tooltips.js: node --check failed: C:\Users\macto\AppData\Local\Temp\opencode\verdant-ru-negative\kubejs\client_scripts\tooltips.js:124 | const broken = ;
SUMMARY
  snbt: files=18 errors=1 warnings=0
  lang: files=3 errors=2 warnings=1 missing_uncovered=1 extra_keys=1
  patchouli: files=31 errors=1 warnings=0 orig_tokens=27 en_keys_resolved=37 tooltip_text_files=0
  kubejs: files=56 errors=1 warnings=0 skipped_no_node=0
  TOTAL: errors=5 warnings=1 notes=0
RESULT: FAIL
```

## Run 3 — no node on PATH (exit 0, skip-with-note)

`PATH` emptied, python invoked by full path, `--only kubejs` on the identity
tree. Output (verbatim; exit code 0):
```
Verdant Idea RU validation
src:      C:\Users\macto\AppData\Local\Temp\opencode\verdant-ru-identity
instance: C:\Users\macto\AppData\Roaming\FreesmLauncher\instances\Verdant Idea\minecraft
sections: kubejs
node:     NOT FOUND (kubejs check will be skipped with a note)
== kubejs ==
  NOTE:  node not found in PATH — kubejs syntax check skipped for 56 file(s) (skip-with-note, not an error)
SUMMARY
  kubejs: files=0 errors=0 warnings=0 skipped_no_node=56
  TOTAL: errors=0 warnings=0 notes=1
RESULT: OK
```

## Run 4 — current partial `verdant-ru` outputs, defaults (exit 1)

Command: `python build-tools\validate_ru.py` (no args; defaults resolve to
the `verdant-ru` root and the instance above). Summary (verbatim):
```
SUMMARY
  snbt: files=17 errors=0 warnings=0
  lang: files=75 errors=0 warnings=0 missing_uncovered=0 extra_keys=0
  patchouli: files=1103 errors=175 warnings=23 orig_tokens=9025 en_keys_resolved=2180 tooltip_text_files=22
  kubejs: files=56 errors=0 warnings=0 skipped_no_node=0
  TOTAL: errors=175 warnings=23 notes=9
RESULT: FAIL
```
Interpretation (snapshot 2027-01-01 16:50 +01:00; tree still growing):
- SNBT: 17 files clean — 9 chapters, 7 flat `quests\misc\` files (resolved
  by basename, 7 NOTEs), and `the_beauty_of_botany` verified via its
  3 concatenated fragments.
- Lang: 75 files, 0 errors/warnings, `missing_uncovered=0 extra_keys=0`
  everywhere (jar-`ru_ru` union coverage works for the partial-key files);
  the 2 sodium-collision files resolved via `-sodium` suffix (2 NOTEs).
- KubeJS: 56 files, all pass `node --check`.
- Patchouli: 1103 files; **all 175 errors are in the single jar-stem
  `Botania-1.20.1-448-FORGE`** (token losses vs lang-resolved en_us, e.g.
  `elf_resources.json orig=49 trans=36`). Manually verified genuine, not a
  checker artifact: `entries/basics/pure_daisy.json` page 3 — en text
  607 chars / 31 tokens vs ru 462 chars / 19 tokens (ending sentences with
  `$(item)Packed Ice$(0)` → `$(l:ender/ender_air)Ender Air$(/l)` dropped).
  Botania patchouli needs rework by its agent; every other mod is clean.
  Plus 22 `tooltip_text_files` warnings (only `$(t:...)` tooltip text
  translated, count preserved — confirm with parent whether acceptable)
  and 1 token-reorder warning (`Botania .../mana/rf_generator.json`).

First error lines of run 4 (verbatim excerpt):
```
  ERROR: patchouli/Botania-1.20.1-448-FORGE/assets/botania/patchouli_books/lexicon/ru_ru/entries/alfhomancy/elf_resources.json: $(...)/<link:...> tokens differ orig=49 trans=36 (only in orig: '$(thing)'x2, '$(0)'x4, '$(item)'x2, '$(l:misc/decorative_blocks)'x1, '$(/l)'x2)
  ERROR: patchouli/Botania-1.20.1-448-FORGE/assets/botania/patchouli_books/lexicon/ru_ru/entries/alfhomancy/flugel_eye.json: $(...)/<link:...> tokens differ orig=24 trans=22 (only in orig: '$(0)'x1, '$(thing)'x1)
  ERROR: patchouli/Botania-1.20.1-448-FORGE/assets/botania/patchouli_books/lexicon/ru_ru/entries/alfhomancy/gaia_ritual.json: $(...)/<link:...> tokens differ orig=49 trans=45 (only in orig: '$(l:basics/terrasteel)'x2, '$(/l)'x3, '$(l:tools/terra_sword)'x1; only in trans: '$(0)'x1, '$(item)'x1)
  ERROR: patchouli/Botania-1.20.1-448-FORGE/assets/botania/patchouli_books/lexicon/ru_ru/entries/alfhomancy/intro.json: $(...)/<link:...> tokens differ orig=60 trans=38 (only in orig: '$(thing)'x5, '$(0)'x4, '$(p)'x1, '$(l:basics/pure_daisy)'x2, '$(/l)'x7; only in trans: '$(item)'x2)
  WARN:  patchouli/pneumaticcraft-repressurized-6.0.22+mc1.20.1/assets/pneumaticcraft/patchouli_books/book/ru_ru/entries/base_concepts/pressure.json: $(...)/<link:...> tokens differ only inside $(t:...) tooltip text (token count preserved): (only in orig: '$(t:This mod uses 0 bar to represent standard atmospheric pressure, also known as Gauge Pressure)'x1; only in trans: '$(t:Этот мод использует 0 бар …)'x1)   [tooltip text elided]
```

## Notes / limitations
- SNBT numbers are compared as exact token text (structure merge will copy
  them verbatim anyway); a reformatted-but-equal number (`1.0f` → `1.00f`)
  would be flagged — intended strictness for this pipeline.
- Lang values that are not strings are skipped for placeholder/§ checks.
- KubeJS check is syntax-only (`node --check`), per spec; it does not diff
  against instance originals.
- The identity/negative staging trees live under
  `%TEMP%\opencode\verdant-ru-identity` / `verdant-ru-negative` (outside the
  deliverable tree); the builder/mutator scripts used can be regenerated
  from runs 1-2 above.
