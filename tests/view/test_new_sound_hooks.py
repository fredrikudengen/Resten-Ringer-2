"""Lydene for dører, kiste, powerups, belønning, etasjebytte, varsel og veggtreff, og menysangen."""
import random
from types import SimpleNamespace

import pygame
import pytest

import src.view.sound_manager as sound_manager
from src.components.bullet import Bullet
from src.components.power_up import AttackPowerup, HealthPowerup, ShieldPowerup, SpeedPowerup
from src.core import constants
from src.core.world import World
from src.entities import FastEnemy, Player
from src.gamestates.basestate import State
from src.gamestates.main_menu import MainMenuState
from src.gamestates.state_machine import StateMachine
from src.rooms.room_manager import RoomManager
from src.view.sound_manager import SoundManager
from fakes import OpenRoom, set_ticks


@pytest.fixture
def played(monkeypatch):
    calls = []
    monkeypatch.setattr(sound_manager.sound, "play", lambda name, volume=None: calls.append(name))
    return calls


@pytest.fixture
def music(monkeypatch):
    calls = []

    def play(name, fade_ms=1000):
        calls.append(name)
        sound_manager.sound.current_music = name

    monkeypatch.setattr(sound_manager.sound, "play_music_with_intro", play)
    monkeypatch.setattr(sound_manager.sound, "current_music", None)
    return calls


@pytest.fixture
def manager(played):
    for seed in range(100):  # ikke alle etasjer har et belønningsrom
        random.seed(seed)
        rm = RoomManager(World(), Player(), camera=None)
        if any(n.room_type == "reward" for n in rm.floor_map.nodes.values()):
            break
    random.seed()
    played.clear()
    return rm


def _node(rm, room_type):
    return next(n for n in rm.floor_map.nodes.values() if n.room_type == room_type)


def _bullet(pos, max_range=1000):
    return Bullet(pos=pos, direction=pygame.math.Vector2(1, 0), speed=1000, damage=1, radius=4,
                  color=(255, 255, 255), max_range=max_range, team="player", knockback_strength=0)


def test_doors_slam_only_when_there_are_enemies_left(manager, played):
    node = _node(manager, "combat")
    manager._visit_node(node, entry_side=None)
    assert manager.world.enemies
    assert played == ["room/door_close"]

    played.clear()
    node.cleared = True
    manager._visit_node(node, entry_side=None)
    assert played == []


def test_chest_sound_plays_once(manager, played):
    manager._visit_node(_node(manager, "reward"), entry_side=None)
    manager.player.rect.center = manager.chest.rect.center
    manager.player.is_moving = False
    for _ in range(3):
        manager.update(manager.player)
    assert played == ["room/chest_open"]


@pytest.mark.parametrize("cls, name", [
    (HealthPowerup, "health"), (SpeedPowerup, "speed"), (AttackPowerup, "attack"), (ShieldPowerup, "shield"),
])
def test_each_powerup_has_its_own_sound(played, cls, name):
    world, player = World(), Player()
    world.powerups.append(cls(*player.rect.topleft))
    world.update(16, player, [])
    assert played == [f"ui/powerup_{name}"]


def test_bullet_sound_on_walls_but_not_at_max_range(played):
    world, player = World(), Player()
    player.rect.topleft = (5000, 5000)
    world.obstacles.append(pygame.Rect(100, 0, 50, 50))
    world.bullets += [_bullet((95, 25)), _bullet((95, 500), max_range=1)]
    world.update(16, player, world.obstacles)
    assert world.bullets == []
    assert played == ["bullet/wall"]


def test_enemy_alerts_when_it_first_spots_the_player(monkeypatch, played):
    set_ticks(monkeypatch, 1000)
    enemy, player = FastEnemy(0, 0), Player()
    enemy._update_state(player, [], OpenRoom(), 16, 1000, True)
    assert played == []  # reaksjonstiden er ikke ute
    enemy._update_state(player, [], OpenRoom(), 16, 1001 + enemy.reaction_ms, True)
    assert enemy.state == "chase"
    assert played == ["enemy/alert"]

    enemy.state = "search"  # mistet deg og fant deg igjen: ikke nytt varsel
    enemy._update_state(player, [], OpenRoom(), 16, 5000, True)
    assert played == ["enemy/alert"]


def test_menu_music_does_not_restart_from_character_select(music):
    menu = MainMenuState(SimpleNamespace(screen=pygame.Surface((1280, 720))))
    menu.on_enter()
    menu.on_enter()
    assert music == [constants.MENU_MUSIC]


def test_floor_music_replaces_menu_music_and_back(music, played):
    sm = StateMachine(pygame.Surface((1280, 720)))
    sm.transition(State.MAIN_MENU)
    sm.start_game()
    sm.transition(State.MAIN_MENU)
    assert music == [constants.MENU_MUSIC, constants.FLOOR_MUSIC[1], constants.MENU_MUSIC]


def test_floor_change_plays_the_lift(music, played):
    sm = StateMachine(pygame.Surface((1280, 720)))
    sm.start_game()
    played.clear()
    sm.transition(State.FLOOR_TRANSITION)
    assert played == ["ui/floor_up"]


def test_a_whole_room_spotting_you_gives_one_chance_of_an_alert(monkeypatch):
    plays = []
    manager = SoundManager()
    fake = SimpleNamespace(set_volume=lambda v: None, play=lambda: plays.append(1))
    monkeypatch.setattr(manager, "_ensure_init", lambda: None)
    monkeypatch.setattr(manager, "_load_variants", lambda name: [fake])
    chance = manager.CHANCE["enemy/alert"]
    rolls = iter([chance, 0.0])  # første trekning bommer, andre treffer
    monkeypatch.setattr(random, "random", lambda: next(rolls))
    for ms in (1000, 1100, 1400):  # én trekning for hele gruppen, og den bommet
        set_ticks(monkeypatch, ms)
        manager.play("enemy/alert")
    assert plays == []
    set_ticks(monkeypatch, 1600)
    manager.play("enemy/alert")
    assert len(plays) == 1


def test_menu_music_file_exists():
    assert SoundManager()._load_music(constants.MENU_MUSIC) is not None


def test_missing_track_silences_the_previous_song():
    manager = SoundManager()
    manager.play_music_with_intro(constants.MENU_MUSIC, fade_ms=0)
    assert manager._music_channel.get_busy()
    manager.play_music_with_intro("finnes_ikke")
    assert manager.current_music is None
    pygame.time.wait(700)  # uttoningen er 500 ms
    manager.update()
    assert not manager._music_channel.get_busy()
