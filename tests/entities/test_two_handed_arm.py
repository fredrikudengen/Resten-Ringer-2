"""Tohåndsvåpen: aksen midt på brystet, og ermene følger hendene på våpenet."""
import pygame
import pytest

from components.gun import Pistol, SniperRifle
from character_data import CHARACTERS
from entities.player import Player
from src.view.asset_manager import assets

LEILA = next(i for i, c in enumerate(CHARACTERS) if c["name"] == "Leila")
S = 3
CENTER = (200, 200)


@pytest.fixture(autouse=True)
def _display(monkeypatch):
    pygame.display.set_mode((1, 1))  # bildene kan ikke lastes uten
    monkeypatch.setattr(assets, "_missing", set())


@pytest.fixture
def leila():
    player = Player(LEILA)
    player.rect.center = CENTER
    return player


def _axis(player, flip=False):
    x, y = player._arm_offset
    return (CENTER[0] + (-x if flip else x), CENTER[1] + y)


def test_sniper_turns_around_the_chest_and_pistol_around_the_shoulder(leila):
    assert leila._arm_offset == (int(17.5 * S) - 48, int(21.5 * S) - 48)
    leila.gun = Pistol()
    assert leila._arm_offset == leila._art.shoulder_offset
    leila.gun = SniperRifle()
    assert leila._arm_offset != leila._art.shoulder_offset


def test_barrel_passes_beside_the_axis_when_aiming_up_and_down(leila):
    ax, ay = _axis(leila)
    assert leila._arm.muzzle((ax, ay), 0, False) == (ax + 19 * S, ay - 3 * S)
    assert leila._arm.muzzle((ax, ay), 90, False) == (ax - 3 * S, ay - 19 * S)
    assert leila._arm.muzzle((ax, ay), -90, False) == (ax + 3 * S, ay + 19 * S)


def test_sleeves_go_from_the_shoulders_to_the_hands(leila):
    ax, ay = _axis(leila)
    (left, trigger), (right, fore) = leila._arm.sleeves((ax, ay), 0, False)
    assert left == (ax - 5 * S, ay - 2 * S) and right == (ax + 5 * S, ay - 2 * S)
    assert trigger == (ax + 1 * S, ay - 1 * S) and fore == (ax + 9 * S, ay - 1 * S)

    (left_up, _), (_, fore_up) = leila._arm.sleeves((ax, ay), 90, False)
    assert left_up == left  # skulderen sitter fast på kroppen
    assert fore_up.distance_to((ax - 1 * S, ay - 9 * S)) < 1e-6


@pytest.mark.parametrize("angle", [-80, -30, 0, 45, 80])
def test_everything_is_mirrored_when_she_faces_left(leila, angle):
    right = leila._arm.sleeves(_axis(leila), angle, False)
    left = leila._arm.sleeves(_axis(leila, True), 180 - angle, True)
    for a, b in zip(right, left):
        for p, q in zip(a, b):
            assert q.distance_to((2 * CENTER[0] - p.x, p.y)) < 1e-6
    mr = leila._arm.muzzle(_axis(leila), angle, False)
    ml = leila._arm.muzzle(_axis(leila, True), 180 - angle, True)
    assert abs(ml[0] - (2 * CENTER[0] - mr[0])) <= 1 and abs(ml[1] - mr[1]) <= 1


@pytest.mark.parametrize("angle", [0, 45, 90, -60])
def test_trigger_hand_is_on_top_of_the_sleeve(leila, angle):
    screen = pygame.Surface((400, 400), pygame.SRCALPHA)
    axis = _axis(leila)
    leila._arm.draw(screen, axis, angle, False)
    hand = leila._arm._gun.point((7, 6), axis, angle, False)
    assert tuple(screen.get_at((round(hand.x), round(hand.y))))[:3] in {(0xff, 0xf2, 0x31), (0xde, 0xd2, 0x31)}


def test_hit_blink_tints_the_sleeves_too(leila):
    screen = pygame.Surface((400, 400), pygame.SRCALPHA)
    axis = pygame.Vector2(_axis(leila))
    leila._arm.draw(screen, axis, 0, False, tint=(130, 130, 130))
    colors = {tuple(screen.get_at((x, y)))[:3] for x in range(150, 260) for y in range(150, 260)}
    assert (255, 0x3c + 130, 0x08 + 130) in colors
    assert (0x8b, 0x3c, 0x08) not in colors


@pytest.mark.parametrize("name", ["Fredrik", "Leila", "Jonathan"])
def test_everyone_holds_the_sniper_with_both_hands(name):
    """Figurer uten egne tegninger låner Fredriks."""
    index = next(i for i, c in enumerate(CHARACTERS) if c["name"] == name)
    player = Player(index)
    player.gun = SniperRifle()
    folder = "player/leila" if name == "Leila" else "player/fredrik"
    assert player._arm.path == f"{folder}/arm/sniper"
    assert player.sprite._animations["side"] == [f"{folder}/tohand/side"]
    player.gun = Pistol()
    assert player.sprite._animations["side"] == [f"{folder}/side"]


@pytest.mark.parametrize("name, stripe_below", [("Fredrik", True), ("Leila", False)])
def test_sleeve_has_the_characters_colors_and_stripe_side(name, stripe_below):
    index = next(i for i, c in enumerate(CHARACTERS) if c["name"] == name)
    player = Player(index)
    player.gun = SniperRifle()
    color, stripe, _ = CHARACTERS[index]["two_handed"]["sleeve"]
    screen = pygame.Surface((200, 200))
    player._arm._draw_sleeve(screen, pygame.Vector2(50, 100), pygame.Vector2(150, 100), None)
    assert screen.get_at((100, 100)) == pygame.Color(color)
    assert screen.get_at((100, 103 if stripe_below else 97)) == pygame.Color(stripe)
    assert screen.get_at((100, 97 if stripe_below else 103)) == pygame.Color(color)
