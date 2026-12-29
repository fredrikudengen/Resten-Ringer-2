"""Alle fiendetyper finner sprite-filene sine, så ingen tegnes som en farget firkant."""
import os

from entities.enemies.enemy_types import SwarmEnemy, FastEnemy, ShooterEnemy, MarksmanEnemy
from entities.enemies.elite_enemies import ScoutEnemy, AssassinEnemy, SlowEnemy, CasterEnemy, TankEnemy
from entities.enemies.boss_enemies import WardenBoss

ASSETS = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "sprites")


def _enemy_classes():
    return [SwarmEnemy, FastEnemy, ShooterEnemy, MarksmanEnemy, ScoutEnemy,
            AssassinEnemy, SlowEnemy, CasterEnemy, TankEnemy, WardenBoss]


def test_every_enemy_has_an_idle_sprite_on_disk():
    for cls in _enemy_classes():
        enemy = cls(0, 0)
        assert enemy.sprite.has_frame("idle"), cls.__name__
        for frames in enemy.sprite._animations.values():
            for path in frames:
                assert os.path.isfile(os.path.join(ASSETS, path + ".png")), (cls.__name__, path)


def test_walking_enemies_use_their_walk_frames():
    for cls in _enemy_classes():
        enemy = cls(0, 0)
        if enemy.sprite.has_frame("walk"):
            enemy.velocity.x = enemy.speed
            enemy._is_moving = lambda: True
            assert enemy._visual_frame() == "walk", cls.__name__
