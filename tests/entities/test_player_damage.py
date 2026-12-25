"""Player.take_damage: skjold før helse, riktig lyd, og samme regler for kuler og nærkamp."""
import pygame
import pytest

import src.view.sound_manager as sound_manager
from core import constants
from entities.player import Player
from entities.enemies.elite_enemies import TankEnemy
from fakes import set_ticks

SOURCE = pygame.Rect(0, 0, 10, 10)


@pytest.fixture
def played(monkeypatch):
    calls = []
    monkeypatch.setattr(sound_manager.sound, "play", lambda name, volume=None: calls.append(name))
    return calls


def _player(monkeypatch, shield=0):
    set_ticks(monkeypatch, 1000)
    player = Player()
    player.shield = shield
    return player


def test_shield_takes_all_damage_and_plays_shield_sound(monkeypatch, played):
    player = _player(monkeypatch, shield=20)
    health = player.health
    player.take_damage(8, SOURCE, 0)
    assert (player.shield, player.health) == (12, health)
    assert played == ["player/shield_hit"]


def test_damage_past_the_shield_hurts_and_plays_hurt_sound(monkeypatch, played):
    player = _player(monkeypatch, shield=5)
    health = player.health
    player.take_damage(8, SOURCE, 0)
    assert (player.shield, player.health) == (0, health - 3)
    assert played == ["player/hurt"]


def test_no_damage_or_sound_while_invincible(monkeypatch, played):
    player = _player(monkeypatch, shield=5)
    player.hurt_invincible_until = 5000
    health = player.health
    player.take_damage(8, SOURCE, 0)
    assert (player.shield, player.health) == (5, health)
    assert played == []


def test_melee_damage_also_uses_the_shield(monkeypatch, played):
    player = _player(monkeypatch, shield=50)
    health = player.health
    TankEnemy(0, 0)._damage_player(player, 10)
    assert (player.shield, player.health) == (40, health)


def test_player_dies_at_zero_health(monkeypatch, played):
    player = _player(monkeypatch)
    player.take_damage(player.health, SOURCE, 0)
    assert not player.alive


# ---- kamerarist ----

@pytest.mark.parametrize("shield, expected", [
    (0, constants.PLAYER_HURT_SHAKE),
    (5, constants.PLAYER_HURT_SHAKE),     # skjoldet brast: helsen tok resten
    (20, constants.PLAYER_SHIELD_SHAKE),  # skjoldet tok alt
])
def test_damage_requests_camera_shake(monkeypatch, played, shield, expected):
    player = _player(monkeypatch, shield=shield)
    player.take_damage(8, SOURCE, 0)
    assert player.pending_shake == expected


def test_no_shake_when_the_hit_is_blocked_or_harmless(monkeypatch, played):
    player = _player(monkeypatch)
    player.take_damage(0, SOURCE, 0)
    assert player.pending_shake is None

    player.hurt_invincible_until = 5000
    player.take_damage(8, SOURCE, 0)
    assert player.pending_shake is None


def test_shield_shake_is_weaker_than_hurt_shake():
    assert constants.PLAYER_SHIELD_SHAKE[0] < constants.PLAYER_HURT_SHAKE[0]
