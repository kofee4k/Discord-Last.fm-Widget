

# Discord Last.fm Widget
![Widget preview](assets/WidgetPreview.png)

This repository contains a Windows tray app that sets up and keeps updated a [Last.FM](https://www.last.fm) widget on your Discord profile, showing your scrobbles, artists, tracks, albums, top track and top album.

Instructions are available in two languages:
-  [English instructions](InfoEN.md)
-  [Русская инструкция](InfoRU.md)

Big thanks to [TroubleChute](https://hub.tcno.co/discord/widgets/) for making a post about this and for making a [video tutorial](https://www.youtube.com/watch?v=CzOAaizTn_w&t=222s) as well.
And credits to [author](https://www.figma.com/community/file/817778012095458763) of icons i used in this widget.

## Requirements
Python 3.10+
`requests`, `Pillow`, `pystray` (see `requirements.txt` — `pip install -r requirements.txt`)
A Discord [developer application](https://discord.com/developers/applications)
A [Last.fm API account](https://last.fm/api/account/create)

## Project Files
| File | Purpose |
|---|---|
| `discord_lastfm_tray.py` | Main app — tray icon + background auto-updater |
| `requirements.txt` | Python dependencies |
| `BUILD_EXE_INSTRUCTIONS.md` | How to package the tray app into a single `.exe` |
| `InfoEU.md` | Full setup instructions (English) |
| `infoRU.md` | Полная инструкция по установке (Русский) |

## Resources
- [TroubleChutes' Blog Post](https://hub.tcno.co/discord/widgets/)
- [TroubleChutes' YouTube video on Widgets](https://www.youtube.com/watch?v=CzOAaizTn_w&t=222s)
- [Chloe Cinders' Blog Post](https://chloecinders.com/blog/discord-widgets)
- [No Text To Speech's YouTube video on Widgets](https://www.youtube.com/watch?v=gYv7D83u7yQ)
- [Discord Developer Portal](https://discord.com/developers/applications)
- [Last.FM API Account Creation](https://last.fm/api/account/create)

## Automatic Stat Updates
Unlike a plain scheduled script, this project ships with its own tray app (`discord_lastfm_tray.py`) — it runs continuously in the background and updates the widget on a timer you control (1/5/15/30/60 min) right from the tray menu, no Task Scheduler needed.

If you'd rather run it the "classic" way (a scheduled script instead of a persistent tray app), these guides cover that approach:
### [Windows](https://community.esri.com/t5/python-documents/schedule-a-python-script-using-windows-task/ta-p/915861) 
### [macOS + Linux](https://www.advsyscon.com/blog/python-job-scheduling/)

For full setup steps, pick your language above: [English](InfoEU.md) / [Русский](infoRU.md).
