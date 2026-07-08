import os
import sys
import json
import time
import threading
import subprocess
import traceback
from datetime import datetime
import requests

from PIL import Image, ImageDraw
import pystray


BASE_DIR = (
    os.path.dirname(os.path.abspath(sys.executable))
    if getattr(sys, "frozen", False)
    else os.path.dirname(os.path.abspath(__file__))
)
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
LOG_PATH = os.path.join(BASE_DIR, "error.log")

DEFAULT_CONFIG = {
    "lastfm_api_key": "",
    "lastfm_username": "",
    "discord_application_id": "",
    "discord_user_id": "",
    "discord_bot_token": "",
    "update_interval_minutes": 5,
    "enabled": True,
}

LASTFM_API_URL = "https://ws.audioscrobbler.com/2.0/"
DISCORD_API_URL = (
    "https://discord.com/api/v9/applications/{app_id}/users/{user_id}/identities/0/profile"
)

AVAILABLE_INTERVALS = [1, 5, 15, 30, 60]



def load_config():
    if not os.path.exists(CONFIG_PATH):
        save_config(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    merged = dict(DEFAULT_CONFIG)
    merged.update(cfg)
    return merged


def save_config(cfg):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)


def open_config_in_editor():
    if not os.path.exists(CONFIG_PATH):
        save_config(DEFAULT_CONFIG)

    if sys.platform.startswith("win"):
        os.startfile(CONFIG_PATH)
    elif sys.platform == "darwin":
        subprocess.run(["open", CONFIG_PATH])
    else:
        subprocess.run(["xdg-open", CONFIG_PATH])



def format_exception_details(e):
    """Full error text: traceback + the server's response body, if any"""
    details = traceback.format_exc()

    response = getattr(e, "response", None)
    if response is not None:
        try:
            details += f"\nResponse status: {response.status_code}"
            details += f"\nResponse body: {response.text}"
        except Exception:
            pass

    return details


def log_error(details):
    """Appends an error to error.log next to the app (silently ignores failures)"""
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"\n[{timestamp}]\n{details}\n{'-' * 60}\n")
    except Exception:
        pass


def open_log_in_editor():
    if not os.path.exists(LOG_PATH):
        # Create an empty file so there's something to open if no errors happened yet
        with open(LOG_PATH, "a", encoding="utf-8"):
            pass

    if sys.platform.startswith("win"):
        os.startfile(LOG_PATH)
    elif sys.platform == "darwin":
        subprocess.run(["open", LOG_PATH])
    else:
        subprocess.run(["xdg-open", LOG_PATH])


def lastfm_call(cfg, method, extra_params=None):
    params = {
        "method": method,
        "user": cfg["lastfm_username"],
        "api_key": cfg["lastfm_api_key"],
        "format": "json",
    }
    if extra_params:
        params.update(extra_params)

    resp = requests.get(LASTFM_API_URL, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    if "error" in data:
        raise RuntimeError(f"Last.fm API error {data['error']}: {data.get('message')}")

    return data


def get_total_scrobbles(cfg):
    data = lastfm_call(cfg, "user.getinfo")
    return int(data["user"]["playcount"])


def get_total_unique(cfg, method_name, root_key):
    data = lastfm_call(cfg, method_name, {"period": "overall", "limit": 1})
    return int(data[root_key]["@attr"]["total"])


def get_top_item(cfg, method_name, root_key, item_key):
    data = lastfm_call(cfg, method_name, {"period": "overall", "limit": 1})
    items = data[root_key][item_key]
    item = items[0] if isinstance(items, list) else items
    return {
        "name": item["name"],
        "artist": item["artist"]["name"] if isinstance(item.get("artist"), dict) else item.get("artist", ""),
        "playcount": int(item["playcount"]),
    }


def fetch_lastfm_stats(cfg):
    top_track = get_top_item(cfg, "user.gettoptracks", "toptracks", "track")
    top_album = get_top_item(cfg, "user.gettopalbums", "topalbums", "album")

    return {
        "scrobbles": get_total_scrobbles(cfg),
        "artists": get_total_unique(cfg, "user.gettopartists", "topartists"),
        "albums": get_total_unique(cfg, "user.gettopalbums", "topalbums"),
        "tracks": get_total_unique(cfg, "user.gettoptracks", "toptracks"),
        "top_track": f"{top_track['artist']} - {top_track['name']}",
        "top_album": f"{top_album['artist']} - {top_album['name']}",
    }


def format_compact(number):
    number = int(number)
    if number < 1000:
        return str(number)
    for unit, suffix in ((1_000_000_000, "B"), (1_000_000, "M"), (1_000, "k")):
        if number >= unit:
            value = number / unit
            formatted = f"{value:.1f}".rstrip("0").rstrip(".")
            return f"{formatted}{suffix}"
    return str(number)



def build_payload(stats):
    return {
        "data": {
            "dynamic": [
                {"type": 1, "name": "num of scrobbles", "value": format_compact(stats["scrobbles"])},
                {"type": 1, "name": "num of artists", "value": format_compact(stats["artists"])},
                {"type": 1, "name": "num of tracks", "value": format_compact(stats["tracks"])},
                {"type": 1, "name": "num of albums", "value": format_compact(stats["albums"])},
                {"type": 1, "name": "name of song", "value": stats["top_track"]},
                {"type": 1, "name": "name of album", "value": stats["top_album"]},
            ]
        }
    }


def update_discord_widget(cfg, payload):
    url = DISCORD_API_URL.format(
        app_id=cfg["discord_application_id"], user_id=cfg["discord_user_id"]
    )
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bot {cfg['discord_bot_token']}",
        "User-Agent": "DiscordBot (https://github.com/discord/discord-api-docs, 1.0.0)",
    }

    resp = requests.patch(url, headers=headers, json=payload, timeout=10)

    if resp.status_code == 429:
        retry_after = resp.json().get("retry_after", 5)
        time.sleep(retry_after)
        resp = requests.patch(url, headers=headers, json=payload, timeout=10)

    resp.raise_for_status()
    return resp


def config_is_complete(cfg):
    required = [
        "lastfm_api_key",
        "lastfm_username",
        "discord_application_id",
        "discord_user_id",
        "discord_bot_token",
    ]
    return all(cfg.get(key) for key in required)


class Worker:
    def __init__(self, on_update=None):
        self.last_status = "Waiting for the first update..."
        self.last_error = None
        self.on_update = on_update  # callback(text) -> update the icon tooltip
        self._stop_event = threading.Event()
        self._force_update_event = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        self._force_update_event.set()

    def force_update(self):
        self._force_update_event.set()

    def _run(self):
        while not self._stop_event.is_set():
            cfg = load_config()

            if cfg["enabled"] and config_is_complete(cfg):
                try:
                    stats = fetch_lastfm_stats(cfg)
                    payload = build_payload(stats)
                    update_discord_widget(cfg, payload)
                    self.last_error = None
                    self.last_status = (
                        f"Updated: {stats['scrobbles']:,} scrobbles | "
                        f"{stats['top_track']}"
                    )
                    if self.on_update:
                        self.on_update(f"Scrobbles: {stats['scrobbles']:,}")
                except Exception as e:
                    self.last_error = str(e)
                    self.last_status = f"Error: {e}"
                    log_error(format_exception_details(e))
                    if self.on_update:
                        self.on_update("Discord Last.fm Widget — update error")
            elif not cfg["enabled"]:
                self.last_status = "Auto-update disabled"
                if self.on_update:
                    self.on_update("Discord Last.fm Widget — disabled")
            else:
                self.last_status = "Fill in config.json (keys/tokens)"
                if self.on_update:
                    self.on_update("Discord Last.fm Widget — not configured")

            interval_seconds = max(1, cfg["update_interval_minutes"]) * 60
            self._force_update_event.wait(timeout=interval_seconds)
            self._force_update_event.clear()


def make_icon_image(active=True):
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    color = (88, 101, 242, 255) if active else (128, 128, 128, 255) 
    draw.ellipse((4, 4, size - 4, size - 4), fill=color)

    draw.ellipse((22, 34, 32, 44), fill="white")
    draw.rectangle((30, 16, 33, 39), fill="white")
    draw.ellipse((32, 12, 46, 24), fill="white")

    return img


def build_menu(worker: Worker, icon: pystray.Icon):
    cfg = load_config()

    def on_toggle_enabled(icon_, item):
        cfg_ = load_config()
        cfg_["enabled"] = not cfg_["enabled"]
        save_config(cfg_)
        icon.icon = make_icon_image(active=cfg_["enabled"])
        icon.menu = build_menu(worker, icon)

    def make_interval_handler(minutes):
        def handler(icon_, item):
            cfg_ = load_config()
            cfg_["update_interval_minutes"] = minutes
            save_config(cfg_)
            worker.force_update()
            icon.menu = build_menu(worker, icon)
        return handler

    def on_force_update(icon_, item):
        worker.force_update()

    def on_open_config(icon_, item):
        open_config_in_editor()

    def on_open_log(icon_, item):
        open_log_in_editor()

    def on_quit(icon_, item):
        worker.stop()
        icon.stop()

    interval_items = [
        pystray.MenuItem(
            f"{m} min",
            make_interval_handler(m),
            checked=lambda item, m=m: load_config()["update_interval_minutes"] == m,
            radio=True,
        )
        for m in AVAILABLE_INTERVALS
    ]

    return pystray.Menu(
        pystray.MenuItem(lambda item: worker.last_status, None, enabled=False),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(
            "Auto-update enabled",
            on_toggle_enabled,
            checked=lambda item: load_config()["enabled"],
        ),
        pystray.MenuItem("Update interval", pystray.Menu(*interval_items)),
        pystray.MenuItem("Update now", on_force_update),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Open settings (config.json)", on_open_config),
        pystray.MenuItem("Open error log (error.log)", on_open_log),
        pystray.MenuItem("Exit", on_quit),
    )


def main():
    cfg = load_config()

    if not config_is_complete(cfg):
        open_config_in_editor()

    icon = pystray.Icon(
        "discord_lastfm_widget",
        make_icon_image(active=cfg["enabled"]),
        "Discord Last.fm Widget",
    )

    def update_tooltip(text):
        icon.title = text

    worker = Worker(on_update=update_tooltip)
    worker.start()

    icon.menu = build_menu(worker, icon)
    icon.run()


if __name__ == "__main__":
    main()
