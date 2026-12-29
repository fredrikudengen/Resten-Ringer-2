"""«Rom ryddet»-lyden spilles bare når et kamprom faktisk blir ryddet."""
from types import SimpleNamespace

import pygame
import pytest

import src.view.sound_manager as sound_manager
from rooms.room_manager import RoomManager


@pytest.fixture
def played(monkeypatch):
    calls = []
    monkeypatch.setattr(sound_manager.sound, "play", lambda name, volume=None: calls.append(name))
    return calls


def _manager(room_type, enemies=()):
    rm = RoomManager.__new__(RoomManager)  # hopper over etasjegenereringen i __init__
    rm.world = SimpleNamespace(enemies=list(enemies), obstacles=[], boss_is_dying=False)
    rm.player = SimpleNamespace(rect=pygame.Rect(0, 0, 10, 10), is_moving=False)
    rm.current_room_type = room_type
    rm.current_node = None
    rm.doors = []
    rm.chest = None
    rm._room_cleared = False
    rm.pending_boss_reward = False
    rm.pending_room_reward = False
    return rm


@pytest.mark.parametrize("room_type", ["start", "reward"])
def test_no_room_cleared_sound_in_rooms_without_a_fight(played, room_type):
    rm = _manager(room_type)
    rm.update(rm.player)
    assert rm._room_cleared
    assert "ui/room_cleared" not in played


@pytest.mark.parametrize("room_type", ["combat", "elite", "boss"])
def test_room_cleared_sound_when_last_enemy_dies(played, room_type):
    rm = _manager(room_type, enemies=[object()])
    rm.update(rm.player)
    assert played == []

    rm.world.enemies.clear()
    rm.update(rm.player)
    rm.update(rm.player)  # bare én gang
    assert played == ["ui/room_cleared"]


def test_boss_reward_waits_for_the_death_animation(played):
    rm = _manager("boss")
    rm.world.boss_is_dying = True
    rm.update(rm.player)
    assert not rm._room_cleared and not rm.pending_boss_reward and played == []

    rm.world.boss_is_dying = False
    rm.update(rm.player)
    assert rm.pending_boss_reward
