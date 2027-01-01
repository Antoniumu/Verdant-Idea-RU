# Verdant Idea — русский перевод (100%)

Полный фан-перевод сборки **Verdant Idea 0.10 Alpha 4** (Forge 1.20.1): квестбук, локализация всех модов, кастомные скрипты KubeJS и книги Patchouli. Сделано роем из 50 субагентов + проверки в реальном клиенте на локальном сервере.

## Что внутри

| Папка | Содержание |
|---|---|
| `quests/` | Переведённый квестбук FTB Quests (17 файлов `.snbt`, включая главу Botany из 3 фрагментов) |
| `lang/` | Русские локали модов: все 28 jar без `ru_ru` (Chipped 7258 ключей, Rechisified 3656 — паттернными генераторами) + все недостающие ключи частичных локалей (Botania, ProductiveBees, VanillaBackport и др.) |
| `kubejs/` | Переведённые KubeJS-скрипты (клиентские подсказки, JEI-категории), кастомный lang мода `wasteland` (117 ключей), достижения |
| `patchouli/` | Все книги Patchouli: Botania, Ars Nouveau, PneumaticCraft, Enchanted, ProductiveBees, MysticalAgriculture, ActuallyAdditions (1103 файла, токены `$(...)` сохранены 1-в-1 с EN) |
| `qa/` | Глоссарий терминов (379), аудит непокрытого английского, образцы валидации, патч бинарных меток `.mb` |
| `build-tools/` | Сборщик и валидаторы (ниже) |

## Установка

Готовая сборка лежит в `build-tools/final-out/`:

1. **`VerdantIdea-RU.zip`** → в `resourcepacks/` инстанса, включить в настройках ресурспаков (выше остальных). Язык игры — Русский.
2. **`quests-ready/config/ftbquests/quests/`** → поверх `config/ftbquests/quests/` в инстансе. ⚠️ Для многопользовательской игры квесты синкаются **с сервера**: те же файлы нужны в `config/ftbquests/quests/` на сервере + рестарт сервера.
3. **`kubejs-ready/`** → поверх папки `kubejs/` инстанса (и сервера).
4. **`mbd2-patched/assets/mbd2/multiblock/`** → поверх `ldlib/assets/mbd2/multiblock/` (русские подписи в GUI экостабилизатора; оригиналы — в бэкапе при установке).

Подробная инструкция с откатом — `build-tools/BUILD-README.md`.

## Сборка и проверка

```bash
python build-tools/build_ru_pack.py   # собирает final-out из исходных папок
python build-tools/validate_ru.py     # SNBT/lang/patchouli/kubejs: структура, ключи, токены, плейсхолдеры
```

Статус на момент публикации: валидатор — **0 ошибок** по всем категориям; перепроверено в реальном клиенте (сайдбар квестбука, биомы, инвентарь, Jade-подсказки).

## Заметки

- `README-TASKS.md` — правила перевода и разбивка задач по агентам.
- Бэкапы оригинальных файлов (install-backup), скриншоты проверки и локальный RCON-пароль в репозиторий не входят (см. `.gitignore`).

Версия сборки-оригинала: Verdant Idea 0.10 Alpha 4, Minecraft 1.20.1, Forge 47.4.22.
