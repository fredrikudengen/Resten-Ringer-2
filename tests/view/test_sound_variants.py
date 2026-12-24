"""Lydvarianter: {navn}_0.ogg, {navn}_1.ogg … velges tilfeldig, aldri den samme to ganger på rad."""
import os

import pytest

from src.view.sound_manager import SoundManager


def _touch(root, rel):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").close()


@pytest.fixture
def sfx_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(SoundManager, "SFX_DIR", str(tmp_path))
    return tmp_path


def test_single_file_wins_over_variants(sfx_dir):
    _touch(sfx_dir, "enemy/hit.ogg")
    _touch(sfx_dir, "enemy/hit_0.ogg")
    assert SoundManager.variant_paths("enemy/hit") == [os.path.join(sfx_dir, "enemy/hit.ogg")]


def test_variants_are_found_in_order_and_stop_at_a_gap(sfx_dir):
    for i in (0, 1, 2, 4):
        _touch(sfx_dir, f"enemy/hit_{i}.ogg")
    assert [os.path.basename(p) for p in SoundManager.variant_paths("enemy/hit")] == [
        "hit_0.ogg", "hit_1.ogg", "hit_2.ogg"]


def test_missing_sound_has_no_paths(sfx_dir):
    assert SoundManager.variant_paths("enemy/nope") == []


def test_never_the_same_variant_twice_in_a_row():
    manager = SoundManager()
    picks = [manager._pick_variant("enemy/hit", 3) for _ in range(200)]
    assert all(a != b for a, b in zip(picks, picks[1:]))
    assert set(picks) == {0, 1, 2}


def test_single_variant_is_always_chosen():
    manager = SoundManager()
    assert [manager._pick_variant("x", 1) for _ in range(3)] == [0, 0, 0]


@pytest.mark.parametrize("name", [
    "enemy/hit", "enemy/die", "enemy/windup",
    "enemy/voice_light", "enemy/voice_medium", "enemy/voice_heavy",
    "player/hurt", "player/shield_hit",
    "weapons/pistol/shoot", "weapons/pistol/reload_out", "weapons/pistol/reload_in",
    "weapons/enemy_pistol/shoot", "weapons/enemy_rifle/shoot",
    "weapons/sniper/shoot", "player/dash", "enemy/alert", "bullet/wall",
    "room/door_close", "room/chest_open", "ui/room_cleared", "ui/level_up", "ui/reward", "ui/floor_up",
    "ui/powerup_health", "ui/powerup_speed", "ui/powerup_attack", "ui/powerup_shield",
])
def test_sounds_the_game_plays_exist(name):
    assert SoundManager.variant_paths(name), name
