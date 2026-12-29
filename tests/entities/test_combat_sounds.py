"""Varsel før slag og omladingslyder spilles til riktig tid."""
import pytest

import src.view.sound_manager as sound_manager
from core import constants
from components.gun import Pistol, EnemyPistol
from entities.enemies.elite_enemies import TankEnemy, SlowEnemy
from fakes import set_ticks


@pytest.fixture
def played(monkeypatch):
    calls = []
    monkeypatch.setattr(sound_manager.sound, "play", lambda name, volume=None: calls.append(name))
    return calls


def test_windup_sound_starts_so_its_snap_lands_on_the_strike(monkeypatch, played):
    set_ticks(monkeypatch, 1000)
    enemy = TankEnemy(0, 0)
    enemy.state = "attack"
    enemy._telegraph(1000, 1000)  # f.eks. bossens slag; lengre enn lyden
    start = 1000 + 1000 - constants.WINDUP_SOUND_LEAD_MS

    enemy._play_pending_sound(start - 1)
    assert played == []
    enemy._play_pending_sound(start)
    assert played == ["enemy/windup"]


def test_short_windup_plays_the_sound_at_once(monkeypatch, played):
    set_ticks(monkeypatch, 1000)
    enemy = SlowEnemy(0, 0)
    assert enemy.attack_windup_ms < constants.WINDUP_SOUND_LEAD_MS
    enemy.state = "attack"
    enemy._telegraph(1000, enemy.attack_windup_ms)
    enemy._play_pending_sound(1000)
    assert played == ["enemy/windup"]


def test_interrupted_windup_plays_no_sound(monkeypatch, played):
    set_ticks(monkeypatch, 1000)
    enemy = TankEnemy(0, 0)
    enemy.state = "attack"
    enemy._telegraph(1000, 5000)
    enemy.state = "chase"
    enemy._play_pending_sound(99999)
    assert played == []


def test_player_reload_plays_out_then_in(monkeypatch, played):
    set_ticks(monkeypatch, 1000)
    gun = Pistol()
    gun.current_ammo = 0
    gun.start_reload()
    assert played == ["weapons/pistol/reload_out"]

    set_ticks(monkeypatch, 1000 + gun.reload_time_ms - 1)
    gun.update_reload()
    assert played == ["weapons/pistol/reload_out"]

    set_ticks(monkeypatch, 1000 + gun.reload_time_ms)
    gun.update_reload()
    assert played == ["weapons/pistol/reload_out", "weapons/pistol/reload_in"]


def test_enemy_reload_is_silent(monkeypatch, played):
    set_ticks(monkeypatch, 1000)
    gun = EnemyPistol()
    gun.current_ammo = 0
    gun.start_reload()
    set_ticks(monkeypatch, 1000 + gun.reload_time_ms)
    gun.update_reload()
    assert played == []


def test_every_enemy_type_has_a_voice():
    from entities.enemies.enemy_types import SwarmEnemy, FastEnemy, ShooterEnemy, MarksmanEnemy
    from entities.enemies.elite_enemies import ScoutEnemy, AssassinEnemy, CasterEnemy
    from entities.enemies.boss_enemies import WardenBoss
    for cls in (SwarmEnemy, FastEnemy, ShooterEnemy, MarksmanEnemy, ScoutEnemy, AssassinEnemy,
                SlowEnemy, CasterEnemy, TankEnemy, WardenBoss):
        assert cls.voice in ("light", "medium", "heavy"), cls.__name__


def test_dash_sound_is_shared_under_player(monkeypatch, played):
    import pygame
    from entities.player import Player
    set_ticks(monkeypatch, 1000)
    player = Player()
    player.start_dash(pygame.math.Vector2(1, 0))
    assert played == ["player/dash"]
