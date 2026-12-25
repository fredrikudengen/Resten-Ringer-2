import pytest

from src.core import save_data, settings
from src.view.sound_manager import SoundManager


@pytest.fixture(autouse=True)
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(save_data, "_base_data_dir", lambda: tmp_path)


def test_volume_survives_a_restart():
    before = SoundManager()
    before.set_music_volume(0.2)
    before.set_sfx_volume(0.8)
    settings.save_volume(before)

    after = SoundManager()
    settings.load_volume(after)
    assert (after.music_volume, after.sfx_volume) == (0.2, 0.8)


def test_first_start_keeps_the_defaults():
    manager = SoundManager()
    settings.load_volume(manager)
    assert (manager.music_volume, manager.sfx_volume) == (0.5, 0.5)


@pytest.mark.parametrize("data", [
    [], "loud", {"music_volume": "loud", "sfx_volume": None}, {"music_volume": True},
    {"music_volume": float("nan"), "sfx_volume": float("inf")},
])
def test_invalid_settings_are_ignored(data):
    save_data.save_json(settings.SETTINGS_FILE, data)
    manager = SoundManager()
    settings.load_volume(manager)
    assert (manager.music_volume, manager.sfx_volume) == (0.5, 0.5)


def test_out_of_range_volume_is_clamped():
    save_data.save_json(settings.SETTINGS_FILE, {"music_volume": 7, "sfx_volume": -1})
    manager = SoundManager()
    settings.load_volume(manager)
    assert (manager.music_volume, manager.sfx_volume) == (1.0, 0.0)


def test_saving_volume_keeps_other_settings():
    save_data.save_json(settings.SETTINGS_FILE, {"screen_shake": False})
    settings.save_volume(SoundManager())
    assert save_data.load_json(settings.SETTINGS_FILE)["screen_shake"] is False


def test_failed_save_does_not_crash(monkeypatch):
    def fail(*_):
        raise OSError("disk full")

    monkeypatch.setattr(save_data, "save_json", fail)
    settings.save_volume(SoundManager())
