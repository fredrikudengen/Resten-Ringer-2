"""Volumet spilleren velger, skal faktisk bli brukt på lydene."""
from types import SimpleNamespace

import pytest

from src.core.constants import MENU_MUSIC
from src.view.sound_manager import SoundManager


@pytest.fixture
def manager():
    manager = SoundManager()
    yield manager
    manager.stop_music(fade_ms=0)


def _sfx_gain(manager, **kwargs):
    gains = []
    fake = SimpleNamespace(set_volume=gains.append, play=lambda: None)
    manager._variants["test"] = [fake]
    manager._last_played.clear()
    manager.play("test", **kwargs)
    return gains[0]


def test_sfx_volume_is_used_on_the_next_sound(manager):
    manager.set_sfx_volume(1.0)
    assert _sfx_gain(manager) == pytest.approx(SoundManager.SFX_MAX_GAIN)
    manager.set_sfx_volume(0.5)
    assert _sfx_gain(manager) == pytest.approx(SoundManager.SFX_MAX_GAIN / 2)
    assert _sfx_gain(manager, volume=0.5) == pytest.approx(SoundManager.SFX_MAX_GAIN / 4)
    manager.set_sfx_volume(0.0)
    assert _sfx_gain(manager, volume=0.5) == 0


def test_music_volume_changes_the_playing_song_even_during_a_fade(manager):
    manager.play_music_with_intro(MENU_MUSIC, fade_ms=1000)
    song = manager._music_channel.get_sound()
    assert song.get_volume() == pytest.approx(0.5, abs=0.01)
    manager.set_music_volume(0.0)
    assert song.get_volume() == 0
    manager.set_music_volume(1.0)
    assert song.get_volume() == pytest.approx(1.0)


def test_music_and_sfx_are_independent(manager):
    manager.set_music_volume(0.0)
    assert manager.sfx_volume == 0.5
    manager.set_sfx_volume(1.0)
    assert manager.music_volume == 0.0


def test_song_loaded_later_gets_the_chosen_volume(manager):
    manager.set_music_volume(0.25)
    manager.play_music_with_intro(MENU_MUSIC)
    assert manager._music_channel.get_sound().get_volume() == pytest.approx(0.25, abs=0.01)
