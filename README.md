# ⚠️ This app requires a Pro account. Make sure you have one before getting started.
From the 1st December, holding a Last.fm API key will require a Last.fm Pro subscription. Creating a new key will require a Pro account, and existing keys without it will stop working until you subscribe

**Coming soon:** a new version with no API keys needed. Just install and go.

# Discord Last.fm Widget
![Widget preview](assets/WidgetPreview.png)

This repository contains a Windows tray app that sets up and keeps updated a [Last.FM](https://www.last.fm) widget on your Discord profile, showing your scrobbles, artists, tracks, albums, top track and top album.

## Getting Started
You have three options:
- **Run it from source** — just run `discord_lastfm_tray.py` with Python (requires Python + the dependencies in `requirements.txt`)
- **Build it yourself** — package it into a standalone `.exe` (see `BUILD_EXE_INSTRUCTIONS.md`)
- **Download a prebuilt `.exe`** from the [Releases](../../releases) page — no Python or dependencies required, just run it

Instructions are available in two languages:
-  [English instructions](InfoEN.md)
-  [Русская инструкция](InfoRU.md)

Big thanks to TroubleChute for making a [post about this](https://hub.tcno.co/discord/widgets/) and for making a [video tutorial](https://youtu.be/CzOAaizTn_w?si=qxoj1zZcvrvS_BO6) as well.
And credits to [author](https://www.figma.com/community/file/817778012095458763) of icons i used in this widget.

## Requirements
Python 3.10+
`requests`, `Pillow`, `pystray` (see `requirements.txt` — `pip install -r requirements.txt`)
A Discord [developer application](https://discord.com/developers/applications)
and [Last.fm API account](https://last.fm/api/account/create)

## Project Files
| File | Purpose |
|---|---|
| `discord_lastfm_tray.py` | Main app — tray icon + background auto-updater |
| `requirements.txt` | Python dependencies |
| `BUILD_EXE_INSTRUCTIONS.md` | How to package the tray app into a single `.exe` |
| `InfoEN.md` | Full setup instructions (English) |
| `InfoRU.md` | Полная инструкция по установке (Русский) |

## Resources
- [TroubleChute's Blog Post](https://hub.tcno.co/discord/widgets/)
- [TroubleChute's YouTube video on Widgets](https://www.youtube.com/watch?v=CzOAaizTn)
- [Chloe Cinders' Blog Post](https://chloecinders.com/blog/discord-widgets)
- [No Text To Speech's YouTube video on Widgets](https://www.youtube.com/watch?v=gYv7D83u7yQ)
- [Discord Developer Portal](https://discord.com/developers/applications)
- [Last.FM API Account Creation](https://last.fm/api/account/create)

## Automatic Stat Updates
Unlike a plain scheduled script, this project ships with its own tray app (`discord_lastfm_tray.py`) — it runs continuously in the background and updates the widget on a timer you control (1/5/15/30/60 min) right from the tray menu, no Task Scheduler needed.
