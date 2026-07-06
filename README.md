🇷🇺 [Русский](#русский) | 🇬🇧 [English](#english)

---

## Русский

# Discord Last.fm Widget

Трей-приложение для Windows, которое подтягивает статистику с Last.fm
(скробблы, артисты, треки, альбомы, топ-трек, топ-альбом) и автоматически
обновляет ими кастомный виджет в профиле Discord (экспериментальная фича
widgets v2).

Живёт в системном трее рядом с часами: тултип по наведению показывает
текущее число скробблов, через правый клик — меню с настройками.

### Возможности

- Автоматическое обновление виджета с заданным интервалом
- Включение/выключение автообновления без перезапуска программы
- Выбор интервала прямо из трея: 1 / 5 / 15 / 30 / 60 минут
- Кнопка "Обновить сейчас" — форс-обновление вне расписания
- Тултип на иконке с текущим количеством скробблов — быстрая проверка,
  что всё работает
- Числа автоматически сокращаются (6443 → `6.4k`, 1 500 000 → `1.5M`)
- Настройки хранятся в обычном `config.json` рядом с программой

### Файлы проекта

| Файл | Назначение |
|---|---|
| `discord_lastfm_tray.py` | Основное приложение (трей-иконка + фоновое обновление) |
| `lastfm_stats.py` | Отдельный скрипт для разовой проверки статистики Last.fm из консоли |
| `discord_lastfm_widget.py` | Более ранняя версия без трея — просто консольный скрипт с циклом |
| `config.json` | Настройки и ключи/токены (создаётся автоматически при первом запуске) |
| `BUILD_EXE_INSTRUCTIONS.md` | Как собрать `.exe` через PyInstaller |

Для повседневного использования достаточно `discord_lastfm_tray.py` —
остальные скрипты вспомогательные/промежуточные.

### Установка

```
pip install pystray pillow requests
```

### Запуск

```
python discord_lastfm_tray.py
```

или без окна консоли:

```
pythonw discord_lastfm_tray.py
```

При первом запуске рядом со скриптом создастся `config.json`, и он
автоматически откроется в редакторе — впиши туда свои данные:

```json
{
  "lastfm_api_key": "",
  "lastfm_username": "",
  "discord_application_id": "",
  "discord_user_id": "",
  "discord_bot_token": "",
  "update_interval_minutes": 5,
  "enabled": true
}
```

Сохрани файл — программа сама подхватит изменения на следующем цикле,
перезапуск не нужен.

#### Откуда взять эти значения

- **lastfm_api_key** — https://www.last.fm/api/account/create (создать
  свой API-аккаунт, скопировать `API key`)
- **lastfm_username** — твой юзернейм на last.fm
- **discord_application_id** — ID приложения из Discord Developer Portal
- **discord_user_id** — твой Discord User ID (Settings → Advanced →
  Developer Mode, потом правый клик на своём профиле → Copy User ID)
- **discord_bot_token** — токен бота из вкладки Bot в Developer Portal
  своего приложения

⚠️ **discord_bot_token — секретные данные.** Никому не показывай и не
выкладывай этот файл (например, в публичный репозиторий) — с этим
токеном можно управлять твоим Discord-приложением.

### Меню в трее (правый клик по иконке)

- **Статус** (верхняя строка, не кликается) — что произошло при
  последнем обновлении: успех со статистикой или текст ошибки
- **Автообновление включено** — галочка, вкл/выкл одним кликом
- **Интервал обновления** — подменю с готовыми вариантами в минутах
- **Обновить сейчас** — обновить немедленно, не дожидаясь таймера
- **Открыть настройки (config.json)** — открыть файл настроек в
  редакторе по умолчанию
- **Выход** — закрыть программу

Наведение на саму иконку (без клика) показывает короткий тултип с
текущим числом скробблов — быстрый способ убедиться, что всё живо.

### Сборка в один .exe (по желанию)

Подробности — в `BUILD_EXE_INSTRUCTIONS.md`. Коротко:

```
pip install pyinstaller
pyinstaller --onefile --windowed --name "LastfmDiscordWidget" discord_lastfm_tray.py
```

Готовый файл появится в `dist/LastfmDiscordWidget.exe`. Держи
`config.json` в той же папке, что и `.exe`.

### Автозапуск при старте Windows

`Win + R` → `shell:startup` → положи туда `.exe` (или ярлык на него,
если запускаешь через `python`/`pythonw`).

### Как это устроено под капотом

1. **Discord widgets v2** — экспериментальная недокументированная фича.
   Через Application в Developer Portal + включённый через devtools
   эксперимент `2026-03-application-widget-v2-renderer` открывается
   визуальный редактор виджета, где задаются поля (тип `String`/`Number`
   и название)
2. Реальные данные заливаются PATCH-запросом на
   `https://discord.com/api/v9/applications/{app_id}/users/{user_id}/identities/0/profile`
   с телом вида `{"data": {"dynamic": [{"type": 1, "name": "...", "value": "..."}]}}`
3. Программа раз в N минут дёргает Last.fm API
   (`user.getInfo`, `user.getTopArtists/Albums/Tracks` с `period=overall`)
   и пушит свежие цифры на этот эндпоинт

### Известные ограничения

- Это экспериментальная недокументированная фича Discord — она может
  быть отключена или изменена в любой момент без предупреждения
- Числовые поля (`type: 2`, Number) у некоторых видов виджета почему-то
  не рендерятся — поэтому все значения в этом проекте отправляются как
  строки (`type: 1`)
- Программа должна быть запущена (и компьютер не должен спать), чтобы
  виджет продолжал обновляться. Для работы 24/7 без привязки к личному
  компьютеру можно перенести скрипт на VPS или Raspberry Pi

### Потребление ресурсов

Совсем небольшое: ~25–40 МБ RAM, около 0% CPU в простое (скрипт активен
доли секунды на каждый цикл обновления, всё остальное время — сон),
несколько КБ трафика за цикл.

[↑ к переключателю языков](#-русский--english)

---

## English

# Discord Last.fm Widget

A Windows tray app that pulls stats from Last.fm (scrobbles, artists,
tracks, albums, top track, top album) and automatically pushes them into
a custom Discord profile widget (the experimental widgets v2 feature).

Lives in the system tray next to the clock: hover for a quick tooltip
with your current scrobble count, right-click for the settings menu.

### Features

- Automatic widget updates on a configurable interval
- Enable/disable auto-update without restarting the app
- Pick the interval right from the tray: 1 / 5 / 15 / 30 / 60 minutes
- "Update now" button — force an update outside the schedule
- Tray icon tooltip showing your current scrobble count — quick way to
  check everything is working
- Numbers are automatically compacted (6443 → `6.4k`, 1,500,000 → `1.5M`)
- Settings live in a plain `config.json` next to the app

### Project files

| File | Purpose |
|---|---|
| `discord_lastfm_tray.py` | Main app (tray icon + background updater) |
| `lastfm_stats.py` | Standalone script for a one-off check of your Last.fm stats from the console |
| `discord_lastfm_widget.py` | Earlier version without a tray icon — just a console script with a loop |
| `config.json` | Settings and keys/tokens (auto-created on first run) |
| `BUILD_EXE_INSTRUCTIONS.md` | How to build a `.exe` with PyInstaller |

For everyday use, `discord_lastfm_tray.py` is all you need — the other
scripts are supporting/intermediate versions.

### Installation

```
pip install pystray pillow requests
```

### Running

```
python discord_lastfm_tray.py
```

or without a console window:

```
pythonw discord_lastfm_tray.py
```

On first run, a `config.json` file is created next to the script and
opened automatically in your default editor — fill it in:

```json
{
  "lastfm_api_key": "",
  "lastfm_username": "",
  "discord_application_id": "",
  "discord_user_id": "",
  "discord_bot_token": "",
  "update_interval_minutes": 5,
  "enabled": true
}
```

Save the file — the app picks up changes on the next cycle, no restart
needed.

#### Where to get these values

- **lastfm_api_key** — https://www.last.fm/api/account/create (create
  your own API account, copy the `API key`)
- **lastfm_username** — your Last.fm username
- **discord_application_id** — your application's ID from the Discord
  Developer Portal
- **discord_user_id** — your Discord User ID (Settings → Advanced →
  Developer Mode, then right-click your own profile → Copy User ID)
- **discord_bot_token** — the bot token from the Bot tab of your
  application in the Developer Portal

⚠️ **discord_bot_token is a secret.** Don't share this file or commit it
anywhere public (e.g. a public repo) — anyone with this token can
control your Discord application.

### Tray menu (right-click the icon)

- **Status** (top line, not clickable) — result of the last update:
  either a success summary or an error message
- **Auto-update enabled** — checkbox, toggles on/off with one click
- **Update interval** — submenu with preset minute values
- **Update now** — trigger an update immediately, skipping the timer
- **Open settings (config.json)** — opens the settings file in your
  default editor
- **Exit** — closes the app

Hovering over the icon itself (no click) shows a short tooltip with your
current scrobble count — a quick way to confirm everything's alive.

### Building a single .exe (optional)

Full details in `BUILD_EXE_INSTRUCTIONS.md`. Short version:

```
pip install pyinstaller
pyinstaller --onefile --windowed --name "LastfmDiscordWidget" discord_lastfm_tray.py
```

The resulting file will be at `dist/LastfmDiscordWidget.exe`. Keep
`config.json` in the same folder as the `.exe`.

### Auto-start with Windows

`Win + R` → `shell:startup` → drop the `.exe` there (or a shortcut to it,
if you're running it via `python`/`pythonw`).

### How it works under the hood

1. **Discord widgets v2** is an undocumented, experimental feature.
   Through an Application in the Developer Portal plus the
   `2026-03-application-widget-v2-renderer` experiment enabled via
   devtools, a visual widget editor becomes available where you define
   fields (type `String`/`Number` and a name)
2. Real data is pushed with a PATCH request to
   `https://discord.com/api/v9/applications/{app_id}/users/{user_id}/identities/0/profile`
   with a body like `{"data": {"dynamic": [{"type": 1, "name": "...", "value": "..."}]}}`
3. The app polls the Last.fm API every N minutes
   (`user.getInfo`, `user.getTopArtists/Albums/Tracks` with
   `period=overall`) and pushes the fresh numbers to that endpoint

### Known limitations

- This relies on an undocumented, experimental Discord feature — it
  could be disabled or changed at any time without notice
- Numeric fields (`type: 2`, Number) don't seem to render correctly on
  some widget layouts — so every value in this project is sent as a
  string (`type: 1`) instead
- The app needs to be running (and your computer needs to stay awake)
  for the widget to keep updating. For 24/7 operation independent of
  your personal machine, consider moving the script to a VPS or a
  Raspberry Pi

### Resource usage

Very light: ~25–40 MB RAM, close to 0% CPU while idle (the script is
only active for a fraction of a second per update cycle, sleeping the
rest of the time), a few KB of network traffic per cycle.

[↑ back to language switcher](#-русский--english)
