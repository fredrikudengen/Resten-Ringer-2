"""AssetManager.animations: animasjoner leses fra mappestrukturen, ikke fra lister i koden."""
import os

import pytest

from view.asset_manager import AssetManager
from view.sprite import Sprite

GAIT = {"idle": {"cycle_ms": 400, "bounce": 14, "sway": 2, "lean": 3}}


def _touch(root, *parts):
    path = os.path.join(root, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "wb").close()


@pytest.fixture
def manager(tmp_path, monkeypatch):
    monkeypatch.setattr(AssetManager, "SPRITES_DIR", str(tmp_path))
    return AssetManager()


def test_single_file_is_a_static_animation(manager, tmp_path):
    _touch(tmp_path, "enemy", "rat", "idle.png")
    assert manager.animations("enemy/rat") == {"idle": ["enemy/rat/idle"]}


def test_folder_is_an_animation_sorted_by_frame_number(manager, tmp_path):
    for i in (0, 1, 2, 10):
        _touch(tmp_path, "enemy", "rat", "walk", f"{i}.png")
    assert manager.animations("enemy/rat")["walk"] == [
        "enemy/rat/walk/0", "enemy/rat/walk/1", "enemy/rat/walk/2", "enemy/rat/walk/10"]


def test_folder_wins_over_file_with_same_name(manager, tmp_path):
    _touch(tmp_path, "enemy", "rat", "idle.png")
    _touch(tmp_path, "enemy", "rat", "idle", "0.png")
    _touch(tmp_path, "enemy", "rat", "idle", "1.png")
    assert manager.animations("enemy/rat")["idle"] == ["enemy/rat/idle/0", "enemy/rat/idle/1"]


def test_non_png_files_and_empty_folders_are_ignored(manager, tmp_path):
    _touch(tmp_path, "enemy", "rat", "idle.png")
    _touch(tmp_path, "enemy", "rat", "notes.txt")
    os.makedirs(tmp_path / "enemy" / "rat" / "walk")
    assert manager.animations("enemy/rat") == {"idle": ["enemy/rat/idle"]}


def test_missing_folder_gives_no_animations(manager):
    assert manager.animations("enemy/nope") == {}


def test_gait_works_with_a_single_frame():
    sprite = Sprite(frames={"idle": ["a"]}, base_size=(32, 32), gait=GAIT)
    assert sprite._gait_frame("idle", phase=0.1)[0] == "a"
    assert sprite._gait_frame("idle", phase=0.4)[0] == "a"
