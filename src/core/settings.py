"""Spillerens innstillinger, lagret i settings.json i brukerens datamappe (via save_data)."""
import math

from src.core import save_data

SETTINGS_FILE = "settings.json"


def _load() -> dict:
    data = save_data.load_json(SETTINGS_FILE, default={})
    return data if isinstance(data, dict) else {}


def _is_level(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def load_volume(sound):
    """Sett lagret volum på `sound`. Manglende eller ugyldige verdier beholder standardvolumet."""
    data = _load()
    if _is_level(data.get("music_volume")):
        sound.set_music_volume(data["music_volume"])
    if _is_level(data.get("sfx_volume")):
        sound.set_sfx_volume(data["sfx_volume"])


def save_volume(sound):
    """Lagre volumet fra `sound`. Andre innstillinger i filen beholdes."""
    data = _load()
    data["music_volume"] = sound.music_volume
    data["sfx_volume"] = sound.sfx_volume
    try:
        save_data.save_json(SETTINGS_FILE, data)
    except OSError as e:  # full disk o.l. skal ikke krasje spillet
        print(f"[Settings] Could not save {SETTINGS_FILE}: {e}")
