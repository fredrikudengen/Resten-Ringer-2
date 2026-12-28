"""Duen til konspirasjonsteoretikeren: sitter på hånda, sirkler under angrep og flyr bort."""
import pygame
import pytest

import src.entities.companion as companion_module
from src.components.bullet import Bullet
from src.core.camera import Camera
from src.core.world import World
from src.entities.companion import Companion
from src.entities.enemies.elite_enemies import SlowEnemy
from fakes import FakePlayer, OpenRoom, set_ticks

DT = 16


@pytest.fixture
def scene(monkeypatch, tmp_path):
    for path in ("sitt/0", "sitt/1", "fly/0", "fly/1", "skremt"):
        full = tmp_path / "due" / f"{path}.png"
        full.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(pygame.Surface((16, 16), pygame.SRCALPHA), str(full))
    monkeypatch.setattr(companion_module.assets, "SPRITES_DIR", str(tmp_path))
    monkeypatch.setattr(companion_module.assets, "_animations", {})
    return _Scene(monkeypatch)


class _Scene:
    def __init__(self, monkeypatch):
        self.mp, self.now = monkeypatch, 10_000
        set_ticks(monkeypatch, self.now)
        self.world = World()
        self.world.current_room = OpenRoom()
        self.owner = self.world.add_enemy(500, 500, SlowEnemy)  # 96 px, som den nye fienden
        self.owner.next_wander_at = 10**9
        self.bird = self.owner.companion = Companion(self.owner, "due")
        self.player = FakePlayer((5000, 5000), invincible=True)
        self.player.apply_powerup = self.player.gain_xp = lambda *_: None
        self.player.total_kills = 0
        self.screen = pygame.Surface((1280, 720))
        self.camera = Camera(1280, 720)
        self.camera.update(self.owner.rect)

    def run(self, ms):
        for _ in range(ms // DT):
            self.now += DT
            set_ticks(self.mp, self.now)
            self.world.update(DT, self.player, [])
            self.world.draw_entities(self.screen, self.camera)

    def attack(self, on):
        self.mp.setattr(self.owner, "_sprite_frame", lambda: "windup" if on else "idle")

    def offset(self):
        return pygame.Vector2(self.bird.rect.center) - self.owner.rect.center


@pytest.mark.parametrize("facing_left", [False, True])
def test_sits_with_its_feet_on_the_hand_and_is_mirrored_with_the_owner(scene, facing_left):
    scene.owner.facing_left = facing_left
    scene.run(DT)
    assert scene.bird.frame() == "sitt"
    assert scene.bird.flip_x == facing_left
    # Føttene (9, 15) står i raden rett over hånda (25, 19), regnet i skjermpiksler med 3x
    feet_x = 9 if not facing_left else 15 - 9
    hand_x = 25 if not facing_left else 31 - 25
    assert scene.bird.rect.x + feet_x * 3 == scene.owner.rect.x + hand_x * 3
    assert scene.bird.rect.y + (15 + 1) * 3 == scene.owner.rect.y + 19 * 3


def test_circles_above_the_owner_during_the_attack_and_lands_afterwards(scene):
    scene.run(DT)
    perch = scene.offset()
    scene.attack(True)
    scene.run(400)
    xs, flips = [], set()
    for _ in range(90):
        scene.run(DT)
        assert scene.bird.frame() == "fly"
        assert scene.bird.rect.centery < scene.owner.rect.top
        xs.append(scene.offset().x)
        flips.add(scene.bird.flip_x)
    assert min(xs) < -40 and max(xs) > 40
    assert flips == {True, False}

    scene.attack(False)
    scene.run(1000)
    assert scene.bird.frame() == "sitt"
    assert scene.offset() == perch


def test_faces_the_way_it_flies(scene):
    scene.attack(True)
    scene.run(400)
    for _ in range(90):
        before = scene.bird._offset.x
        scene.run(DT)
        moved = scene.bird._offset.x - before
        if abs(moved) > 0.5:
            assert scene.bird.flip_x == (moved < 0)


def test_looks_scared_for_a_moment_when_the_owner_is_hit(scene):
    scene.owner.on_hit(scene.player.rect, 0)
    assert scene.bird.frame() == "skremt"
    scene.run(400)
    assert scene.bird.frame() == "sitt"


def test_bullets_pass_through_it(scene):
    scene.attack(True)
    scene.run(400)
    bullet = Bullet(pos=scene.bird.rect.center, direction=pygame.Vector2(0, -1), speed=1, damage=10,
                    radius=3, color=(0, 0, 0), max_range=500, team="player", knockback_strength=0)
    assert not bullet.rect.colliderect(scene.owner.rect)
    scene.world.bullets.append(bullet)
    health = scene.owner.health
    scene.run(DT)
    assert bullet in scene.world.bullets and scene.owner.health == health


def test_flies_off_the_screen_when_the_owner_dies(scene):
    scene.run(DT)
    start = pygame.Vector2(scene.bird.rect.center)
    scene.owner.health = 0
    scene.run(DT * 2)
    assert scene.world.enemies == []
    assert scene.world.leaving_companions == [scene.bird]
    assert start.distance_to(scene.bird.rect.center) < 40  # starter der den satt
    scene.run(3000)
    assert scene.bird.gone and scene.world.leaving_companions == []


def test_a_new_room_removes_birds_that_are_flying_away(scene):
    scene.owner.health = 0
    scene.run(DT * 2)
    scene.world.clear()
    assert scene.world.leaving_companions == []


def test_missing_scared_frame_falls_back_to_sitting(scene):
    del scene.bird.sprite._animations["skremt"]
    scene.owner.on_hit(scene.player.rect, 0)
    assert scene.bird.frame() == "sitt"
