"""Konspirasjonsteoretikeren: varsler, kaster en vifte med trege gnister og har en due på hånda."""
import math

import pygame
import pytest

import src.entities.enemies.elite_enemies as elite
from src.components.gun import EnemyCast, EnemyPistol
from src.entities.companion import Companion
from src.entities.enemies.elite_enemies import CasterEnemy
from fakes import FakePlayer, OpenRoom, set_ticks

DT = 16
START = 10_000


class _Walls(OpenRoom):
    """Alt er vegg, så ingen har sikt."""
    def is_blocked(self, gx, gy):
        return True


@pytest.fixture
def caster(monkeypatch):
    set_ticks(monkeypatch, START)
    monkeypatch.setattr(CasterEnemy, "stat_spread", 0)
    enemy = CasterEnemy(2000, 2000)
    enemy.state = "chase"
    return enemy


def _player(enemy, dx, dy=0):
    return FakePlayer((enemy.rect.centerx + dx, enemy.rect.centery + dy))


def _step(enemy, player, monkeypatch, now, room=None):
    set_ticks(monkeypatch, now)
    enemy.move(player, [], room or OpenRoom(), DT)


def _to_windup(enemy, player, monkeypatch):
    _step(enemy, player, monkeypatch, START)
    _step(enemy, player, monkeypatch, START)
    assert enemy.state == "windup"


def test_raises_his_hands_and_stands_still_before_the_throw(caster, monkeypatch):
    player = _player(caster, 250)
    _to_windup(caster, player, monkeypatch)
    where = caster.pos.copy()

    _step(caster, player, monkeypatch, START + CasterEnemy.cast_windup_ms - 1)
    assert caster._sprite_frame() == "windup"
    assert caster.pending_bullets == [] and caster.pos == where

    _step(caster, player, monkeypatch, START + CasterEnemy.cast_windup_ms)
    assert len(caster.pending_bullets) == EnemyCast.pellets
    assert caster._sprite_frame() == "strike"


def test_sparks_spread_around_the_player_and_are_slower_than_bullets(caster, monkeypatch):
    player = _player(caster, 0, 250)
    _to_windup(caster, player, monkeypatch)
    _step(caster, player, monkeypatch, START + CasterEnemy.cast_windup_ms)
    angles = [math.degrees(math.atan2(b.direction.y, b.direction.x)) for b in caster.pending_bullets]
    assert all(abs(a - 90) <= EnemyCast.spread / 2 + 0.01 for a in angles)
    assert len(set(angles)) == EnemyCast.pellets
    assert all(b.team == "enemy" for b in caster.pending_bullets)
    assert EnemyCast.bullet_speed < EnemyPistol.bullet_speed


def test_waits_between_throws_and_never_reloads(caster, monkeypatch):
    player = _player(caster, 250)
    throws, now = [], START
    while now < START + 10_000:
        _step(caster, player, monkeypatch, now)
        assert caster.state != "reload"
        if caster.pending_bullets:
            throws.append(now)
            caster.pending_bullets.clear()
        player.rect.center = (caster.rect.centerx + 250, caster.rect.centery)
        now += DT
    assert len(throws) >= 3
    gaps = [b - a for a, b in zip(throws, throws[1:])]
    assert min(gaps) >= EnemyCast.fire_rate_ms


def test_throws_at_the_last_seen_spot_when_the_player_hides(caster, monkeypatch):
    player = _player(caster, 250)
    _to_windup(caster, player, monkeypatch)
    player.rect.center = (caster.rect.centerx, caster.rect.centery - 250)
    _step(caster, player, monkeypatch, START + CasterEnemy.cast_windup_ms, room=_Walls())
    assert len(caster.pending_bullets) == EnemyCast.pellets
    assert all(b.direction.x > 0.9 for b in caster.pending_bullets)


def test_moves_closer_instead_of_throwing_when_the_sparks_cannot_reach(caster, monkeypatch):
    caster.state = "shoot"
    _step(caster, _player(caster, int(EnemyCast.max_range) + 50), monkeypatch, START)
    assert caster.state == "chase"


def test_every_throw_fires_from_within_reach():
    assert CasterEnemy.preferred_range_px * 1.6 <= EnemyCast.max_range


def test_uses_his_own_art_and_gets_the_pigeon_when_the_files_exist(monkeypatch, tmp_path):
    for path in ("idle", "windup", "due/sitt/0", "due/fly/0"):
        full = tmp_path / "enemy" / "caster" / f"{path}.png"
        full.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(pygame.Surface((32, 32), pygame.SRCALPHA), str(full))
    monkeypatch.setattr(elite.assets, "SPRITES_DIR", str(tmp_path))
    monkeypatch.setattr(elite.assets, "_animations", {})
    enemy = CasterEnemy(0, 0)
    assert enemy.sprite._animations["idle"] == ["enemy/caster/idle"]
    assert isinstance(enemy.companion, Companion)
    assert not enemy.companion_airborne()
    enemy.state = "windup"
    assert enemy.companion_airborne()


def test_replaces_brute_in_the_pools_and_on_the_maps():
    from src.core import constants
    from src.rooms.progression import ENEMY_POOL
    from src.rooms.room_manager import TAG_TO_ENEMY
    assert TAG_TO_ENEMY[constants.CHAR_TO_SPAWN["R"]] is CasterEnemy
    assert all(CasterEnemy in ENEMY_POOL[level] for level in (7, 8, 9, 10))
