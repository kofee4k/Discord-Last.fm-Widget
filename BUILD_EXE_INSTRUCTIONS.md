## English

# Building a .exe

Can only be built on Windows (cross-building from Linux/Mac doesn't work).

```
pip install pyinstaller
pyinstaller --onefile --windowed --name "LastfmDiscordWidget" discord_lastfm_tray.py
```

Output file: `dist/LastfmDiscordWidget.exe`

**Keep `config.json` in the same folder as the `.exe`** — otherwise it'll be recreated on every run.

Auto-start: `Win + R` → `shell:startup` → drop the `.exe` (or a shortcut to it) there.

If Windows Defender flags the file — that's a known PyInstaller false positive, just add the `.exe` to your antivirus exclusions.

---

## Русский

# Сборка в .exe

Собирается только на Windows (кросс-сборка с Linux/Mac не работает).

```
pip install pyinstaller
pyinstaller --onefile --windowed --name "LastfmDiscordWidget" discord_lastfm_tray.py
```

Готовый файл: `dist/LastfmDiscordWidget.exe`

**Держи `config.json` в одной папке с `.exe`** — иначе он создастся заново при каждом запуске.

Автозапуск: `Win + R` → `shell:startup` → закинь туда `.exe` или ярлык на него.

Если Windows Defender ругается на файл — это ложное срабатывание, характерное для PyInstaller, добавь `.exe` в исключения.
