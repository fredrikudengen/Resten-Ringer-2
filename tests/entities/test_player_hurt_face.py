"""Hurt-ansiktet: et overlegg på kroppen når helsen tar skade."""
import pygame
import pytest

import src.view.player_art as player_art
from src.character_data import CHARACTERS
from src.components.gun import Pistol, SniperRifle
from src.core import constants
from src.entities.player import Player
from src.view.asset_manager import assets
from fakes import set_ticks

START = 10_000
INDEX = {c["name"]: i for i, c in enumerate(CHARACTERS)}
HIT = pygame.Rect(0, 0, 10, 10)
AIM = {"side": (400, 200), "up": (200, 0), "down": (200, 400)}


class _Cam:
    @staticmethod
    def apply(rect):
        return rect


@pytest.fixture
def draw(monkeypatch):
    pygame.display.set_mode((1, 1))
    monkeypatch.setattr(assets, "_missing", set())

    def _draw(player, now, aim="side"):
        """(bildet, argumentene kroppen ble tegnet med)"""
        set_ticks(monkeypatch, now)
        monkeypatch.setattr(pygame.mouse, "get_pos", lambda: aim if isinstance(aim, tuple) else AIM[aim])
        seen = {}
        real = player.sprite.draw
        with monkeypatch.context() as m:
            m.setattr(player.sprite, "draw", lambda *a, **k: (seen.update(k), real(*a, **k))[1])
            screen = pygame.Surface((400, 400), pygame.SRCALPHA)
            player.draw(screen, _Cam)
        return screen, seen
    return _draw


def _player(name="Fredrik"):
    player = Player(INDEX[name])
    player.rect.center = (200, 200)
    player.sync_pos_from_rect()
    return player


@pytest.mark.parametrize("direction", ["side", "up", "down"])
def test_face_shows_first_and_then_the_blinking_takes_over(draw, monkeypatch, direction):
    player = _player()
    set_ticks(monkeypatch, START)
    player.take_damage(5, HIT, 0)
    for ms in (0, constants.PLAYER_HURT_FACE_MS - 1):
        _, seen = draw(player, START + ms, direction)
        assert seen["overlay"] == f"player/fredrik/hurt/{direction}" and seen["tint"] is None
    _, seen = draw(player, START + constants.PLAYER_HURT_FACE_MS, direction)
    assert seen["overlay"] is None and seen["tint"] == constants.PLAYER_HURT_TINT


def test_shield_hits_only_blink(draw, monkeypatch):
    player = _player()
    player.shield = 50
    set_ticks(monkeypatch, START)
    player.take_damage(5, HIT, 0)
    _, seen = draw(player, START)
    assert seen["overlay"] is None and seen["tint"] is not None


@pytest.mark.parametrize("name, gun", [("Fredrik", Pistol), ("Leila", Pistol), ("Leila", SniperRifle)])
@pytest.mark.parametrize("aim", [(400, 200), (0, 200)])
def test_only_the_face_changes_also_when_mirrored(draw, name, gun, aim):
    player = _player(name)
    player.gun = gun()
    normal, _ = draw(player, START, aim)
    player._hurt_face_until = START + 100
    hurt, _ = draw(player, START, aim)
    diff = pygame.mask.from_threshold(hurt, (0, 0, 0), (1, 1, 1, 255), normal)
    diff.invert()
    face = assets.get(player._art.hurt_face("side")).get_bounding_rect()
    x = player.rect.x + (32 - face.right if aim[0] < 200 else face.x) * 3
    allowed = pygame.Rect(x, player.rect.y + face.y * 3, face.w * 3, face.h * 3)
    assert diff.count() > 0
    assert all(allowed.contains(r) for r in diff.get_bounding_rects())


def test_idle_animation_stands_still_under_the_face_and_starts_over(draw):
    player = _player()
    draw(player, START - 16)  # musa flyttes hit
    draw(player, START)       # i ro fra nå
    now = START + 3001
    for _ in range(6):  # midt i hvileanimasjonen, der hodet er flyttet
        _, seen = draw(player, now)
        now += 100
    assert seen["frame"] == "idle_side" and player.sprite.current_frame_index("idle_side") > 0
    player.take_damage(5, HIT, 0)
    _, seen = draw(player, now)
    assert seen["frame"] == "side" and seen["overlay"]
    _, seen = draw(player, now + constants.PLAYER_HURT_FACE_MS)
    assert seen["frame"] == "idle_side" and player.sprite.current_frame_index("idle_side") == 0


def test_missing_direction_uses_side_and_missing_folder_gives_no_face(monkeypatch, tmp_path):
    art = _player()._art
    monkeypatch.setattr(player_art.assets, "SPRITES_DIR", str(tmp_path))
    monkeypatch.setattr(player_art.assets, "_animations", {})
    assert art.hurt_face("up") is None
    full = tmp_path / "player" / "fredrik" / "hurt" / "side.png"
    full.parent.mkdir(parents=True)
    pygame.image.save(pygame.Surface((32, 32), pygame.SRCALPHA), str(full))
    assert art.hurt_face("up") == "player/fredrik/hurt/side"
