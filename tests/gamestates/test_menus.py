"""Startmenyen, figurvalget og Settings, styrt med tastatur og mus."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

import src.view.sound_manager as sound_manager
from src.core import save_data, settings
from src.gamestates.basestate import State
from src.gamestates.state_machine import StateMachine

pygame.init()


@pytest.fixture
def played(monkeypatch):
    calls = []
    monkeypatch.setattr(sound_manager.sound, "play", lambda name, volume=1.0: calls.append(name))
    return calls


@pytest.fixture
def sm(tmp_path, monkeypatch, played):
    monkeypatch.setattr(save_data, "_base_data_dir", lambda: tmp_path)
    monkeypatch.setattr(sound_manager.sound, "play_music_with_intro", lambda *a, **k: None)
    monkeypatch.setattr(sound_manager.sound, "_music_volume", 0.5)
    monkeypatch.setattr(sound_manager.sound, "_sfx_volume", 0.5)
    return StateMachine(pygame.Surface((1280, 720)))


def _press(sm, *keys):
    for key in keys:
        sm.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))


def _mouse(sm, kind, pos):
    sm.handle_event(pygame.event.Event(kind, pos=pos, button=1))


def _saved():
    return save_data.load_json(settings.SETTINGS_FILE)


def test_start_goes_to_character_select(sm):
    _press(sm, pygame.K_RETURN)
    assert sm._current == State.CHARACTER_SELECT
    assert sm.world is None


def test_menu_wraps_and_quits(sm):
    _press(sm, pygame.K_w, pygame.K_RETURN)
    assert not sm.running


def test_menu_works_with_the_mouse(sm):
    button = sm._states[State.MAIN_MENU]._menu.buttons[1]
    _mouse(sm, pygame.MOUSEBUTTONDOWN, button.rect.center)
    assert sm._current == State.SETTINGS


def test_character_select_with_keyboard(sm, monkeypatch):
    started = []
    monkeypatch.setattr(sm, "start_game", lambda: started.append(sm.selected_character))
    _press(sm, pygame.K_RETURN, pygame.K_d, pygame.K_d, pygame.K_a, pygame.K_RETURN)
    assert started == [1]
    _press(sm, pygame.K_ESCAPE)
    assert sm._current == State.MAIN_MENU


def test_keys_change_and_save_each_volume(sm, played):
    sm.transition(State.SETTINGS)
    _press(sm, pygame.K_a, pygame.K_a)
    assert played == []
    _press(sm, pygame.K_s, pygame.K_d)
    assert (sound_manager.sound.music_volume, sound_manager.sound.sfx_volume) == (0.3, 0.6)
    assert _saved() == {"music_volume": 0.3, "sfx_volume": 0.6}
    assert played == ["ui/powerup"]


def test_volume_stops_at_the_ends(sm):
    sm.transition(State.SETTINGS)
    _press(sm, *[pygame.K_d] * 12)
    assert sound_manager.sound.music_volume == 1.0
    _press(sm, *[pygame.K_a] * 12)
    assert sound_manager.sound.music_volume == 0.0


def test_dragging_applies_at_once_and_saves_on_release(sm):
    sm.transition(State.SETTINGS)
    bar = sm._states[State.SETTINGS]._sliders[0].bar
    _mouse(sm, pygame.MOUSEBUTTONDOWN, bar.center)
    _mouse(sm, pygame.MOUSEMOTION, (bar.right + 200, 0))  # utenfor stolpen, men fortsatt i draget
    assert sound_manager.sound.music_volume == 1.0
    assert _saved() is None
    _mouse(sm, pygame.MOUSEBUTTONUP, (bar.right + 200, 0))
    assert _saved()["music_volume"] == 1.0
    _mouse(sm, pygame.MOUSEMOTION, bar.midleft)  # sluppet: musa skal ikke dra lenger
    assert sound_manager.sound.music_volume == 1.0


def test_leaving_mid_drag_saves(sm):
    sm.transition(State.SETTINGS)
    bar = sm._states[State.SETTINGS]._sliders[0].bar
    _mouse(sm, pygame.MOUSEBUTTONDOWN, bar.midleft)
    _press(sm, pygame.K_ESCAPE)
    assert sm._current == State.MAIN_MENU
    assert _saved()["music_volume"] == 0.0


@pytest.mark.parametrize("keys", [(pygame.K_ESCAPE,), (pygame.K_w, pygame.K_RETURN)])
def test_back_to_main_menu(sm, keys):
    sm.transition(State.SETTINGS)
    _press(sm, *keys)
    assert sm._current == State.MAIN_MENU


def test_settings_from_pause_returns_to_the_same_run(sm):
    sm.start_game()
    player = sm.player
    _press(sm, pygame.K_ESCAPE, pygame.K_s, pygame.K_RETURN)
    assert sm._current == State.SETTINGS
    _press(sm, pygame.K_d, pygame.K_ESCAPE)
    assert sm._current == State.PAUSED
    assert _saved()["music_volume"] == 0.6
    _press(sm, pygame.K_ESCAPE)
    assert sm._current == State.PLAYING
    assert sm.player is player


def test_pause_menu_choices(sm):
    sm.start_game()
    _press(sm, pygame.K_ESCAPE, pygame.K_RETURN)
    assert sm._current == State.PLAYING
    _press(sm, pygame.K_ESCAPE, pygame.K_w, pygame.K_RETURN)
    assert sm._current == State.MAIN_MENU
    _press(sm, pygame.K_s, pygame.K_RETURN, pygame.K_ESCAPE)  # Settings herfra går til startmenyen igjen
    assert sm._current == State.MAIN_MENU
