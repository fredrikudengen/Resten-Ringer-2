"""Spillerens kropp og arm velges ut fra figur og våpen."""
import os

import pygame
import pytest

import src.view.player_art as player_art
from character_data import CHARACTERS
from components.gun import MachineGun, MachinePistol, Pistol, Shotgun, SniperRifle
from entities.player import Player

SPRITES = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "sprites")
INDEX = {c["name"]: i for i, c in enumerate(CHARACTERS)}


def _image(path):
    return pygame.image.load(os.path.join(SPRITES, path + ".png"))


def _write(root, *paths):
    for path in paths:
        full = root / f"{path}.png"
        full.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(pygame.Surface((32, 32), pygame.SRCALPHA), str(full))


@pytest.fixture
def sprites(monkeypatch, tmp_path):
    """Tom sprite-mappe, så testene ikke avhenger av hva som er tegnet."""
    monkeypatch.setattr(player_art.assets, "SPRITES_DIR", str(tmp_path))
    monkeypatch.setattr(player_art.assets, "_animations", {})
    return tmp_path


def _art(arms):
    char = {"name": "Test", "shoulder": (20, 16), "arms": {a: {"pivot": (0, 5), "muzzle": (9, 1)} for a in arms}}
    return player_art.PlayerArt(char, (96, 96), (0, 0, 0))


# ---- det som er tegnet ----

@pytest.mark.parametrize("char", [c for c in CHARACTERS if "arms" in c], ids=lambda c: c["name"])
def test_every_listed_arm_exists_and_its_points_are_inside_the_image(char):
    assert "pistol" in char["arms"]  # reserven for våpen uten egen arm
    for weapon, points in char["arms"].items():
        size = _image(f"player/{char['name'].lower()}/arm/{weapon}").get_size()
        for x, y in (p[:2] for p in points.values()):
            assert 0 <= x < size[0] and 0 <= y < size[1], weapon


@pytest.mark.parametrize("name", list(INDEX))
def test_every_character_has_a_body_and_an_arm_for_every_gun(name):
    player = Player(INDEX[name])
    for gun in (Pistol, Shotgun, MachineGun, MachinePistol, SniperRifle):
        player.gun = gun()
        _image(player._arm.path)
        for frame in ("side", "up", "down", "idle_side", "idle_up", "idle_down", "walk_side", "walk_up", "walk_down"):
            for path in player.sprite._animations[frame]:
                _image(path)


def test_characters_use_their_own_art_or_borrow_fredriks():
    assert Player(INDEX["Leila"])._arm.path == "player/leila/arm/sniper"
    assert Player(INDEX["Leila"]).sprite._animations["side"] == ["player/leila/tohand/side"]
    assert Player(INDEX["Jonathan"])._arm.path == "player/fredrik/arm/pistol"


def test_shoulder_is_per_character():
    fredrik, leila = Player(INDEX["Fredrik"]), Player(INDEX["Leila"])
    assert fredrik._art.shoulder_offset == (21 * 3 - 48, 17 * 3 - 48)
    scale = leila.width / 32
    assert leila._art.shoulder_offset == (int(23 * scale) - leila.width // 2, int(19 * scale) - leila.height // 2)


# ---- valg av frames ----

def test_all_frames_on_disk_are_used(sprites):
    _write(sprites, "p/side", "p/up", "p/down", *(f"p/idle/side/{i}" for i in range(11)), "p/walk/up/0")
    frames = player_art.body_frames("p")
    assert frames["idle_side"] == [f"p/idle/side/{i}" for i in range(11)]
    assert frames["walk_up"] == ["p/walk/up/0"]


def test_missing_frames_fall_back_to_the_characters_own_still_images(sprites):
    _write(sprites, "p/side", "p/down")
    frames = player_art.body_frames("p")
    assert frames["up"] == frames["idle_up"] == frames["walk_up"] == ["p/side"]
    assert frames["idle_down"] == frames["walk_down"] == ["p/down"]


def test_new_gun_switches_arm_and_two_handed_body(sprites):
    _write(sprites, "player/test/side", "player/test/tohand/side")
    art = _art(["pistol", "sniper"])

    assert art.arm(Pistol()).path == "player/test/arm/pistol"
    assert art.body(Pistol())._animations["side"] == ["player/test/side"]
    assert art.arm(SniperRifle()).path == "player/test/arm/sniper"
    assert art.body(SniperRifle())._animations["side"] == ["player/test/tohand/side"]


def test_borrowed_pistol_arm_keeps_the_body_with_its_other_arm(sprites):
    _write(sprites, "player/test/side", "player/test/tohand/side")
    art = _art(["pistol"])
    assert art.arm(Shotgun()).path == "player/test/arm/pistol"
    assert art.body(Shotgun())._animations["side"] == ["player/test/side"]


def test_two_handed_gun_uses_the_normal_body_until_tohand_is_drawn(sprites):
    _write(sprites, "player/test/side")
    assert _art(["pistol", "sniper"]).body(SniperRifle())._animations["side"] == ["player/test/side"]


def test_two_handed_guns():
    assert not Pistol.two_handed
    assert Shotgun.two_handed and MachineGun.two_handed and SniperRifle.two_handed


@pytest.mark.parametrize("char", CHARACTERS, ids=lambda c: c["name"])
def test_sprites_are_drawn_at_exactly_three_times_their_size(char):
    assert char["size"] == (3 * player_art.SOURCE_SIZE, 3 * player_art.SOURCE_SIZE)
