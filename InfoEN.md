## English

# Discord Last.fm Widget

A Windows tray app that pulls stats from Last.fm (scrobbles, artists,
tracks, albums, top track, top album) and automatically pushes them into
a custom Discord profile widget.

Lives in the system tray next to the clock.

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
| `config.json` | Settings and keys/tokens (auto-created on first run) |
| `BUILD_EXE_INSTRUCTIONS.md` | How to build a `.exe` with PyInstaller |

For everyday use, `discord_lastfm_tray.py` is all you need — the other
script are supporting/intermediate version.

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

## Setting Up Fields in the Discord Widget Editor
 
The script sends data matched by the **exact field name** (`name`) you set in the widget editor. If the name doesn't match character-for-character (including case), that field simply won't update.
 
Create exactly these 6 fields in the editor (`Widget → Sample Data → Add Field`), **all with type `String`**:
 
| Field name — type it exactly like this | Type | What gets sent |
|---|---|---|
| `num of scrobbles` | String | Total scrobble count |
| `num of artists` | String | Number of unique artists |
| `num of tracks` | String | Number of unique tracks |
| `num of albums` | String | Number of unique albums |
| `name of song` | String | Your most-scrobbled track |
| `name of album` | String | Your most-scrobbled album |

![SampleData](assets/WidgetSampleData.png)
 
⚠️ Important:
- **All** fields must be type **String**, not Number — otherwise the data won't render (see "Known limitations")
- Field names are case-sensitive and must match `build_payload()` in `discord_lastfm_tray.py` exactly
- If you want to rename a field (e.g. `num of scrobbles` → `total scrobbles`), rename it **both** in the editor **and** in `build_payload()` — otherwise the link between them breaks

### Tray menu (right-click the icon)

- **Status** (top line, not clickable) — result of the last update:
  either a success summary or an error message
- **Auto-update enabled** — checkbox, toggles on/off with one click
- **Update interval** — submenu with preset minute values
- **Update now** — trigger an update immediately, skipping the timer
- **Open settings (config.json)** — opens the settings file in your
  default editor
- **Exit** — closes the app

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

### How it works

1. **Discord widgets v2** is an undocumented, experimental feature.
   Through an Application in the Developer Portal plus the
   `2026-03-widget-config-editor` experiment enabled via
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
