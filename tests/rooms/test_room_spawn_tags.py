"""Bokstavene i romkartene blir til riktige fiender og powerups (#39)."""
from types import SimpleNamespace

import pytest

from core import constants
from rooms.room_manager import RoomManager, TAG_TO_ENEMY, TAG_TO_POWERUP

_GENERIC_TAGS = {"enemy", "powerup", "door"}


class _RecordingWorld:
    def __init__(self):
        self.enemies, self.powerups = [], []

    def add_enemy(self, x, y, enemy_type=None):
        self.enemies.append(enemy_type)
        return SimpleNamespace()

    def add_powerup(self, x, y, powerup_type=None):
        self.powerups.append(powerup_type)


def _place(tags, skip_enemies=False):
    rm = RoomManager.__new__(RoomManager)  # hopper over etasjegenereringen i __init__
    rm.world = _RecordingWorld()
    rm.progression_level = 1
    room = SimpleNamespace(rows=1, cols=len(tags), spawns=[list(tags)])
    rm._place_spawns(room, skip_enemies=skip_enemies)
    return rm.world


def test_every_spawn_letter_has_a_handler():
    for ch, tag in constants.CHAR_TO_SPAWN.items():
        assert tag in TAG_TO_ENEMY or tag in TAG_TO_POWERUP or tag in _GENERIC_TAGS, ch


@pytest.mark.parametrize("ch, cls_name", [("S", "SpeedPowerup"), ("C", "AttackPowerup"),
                                          ("H", "ShieldPowerup")])
def test_powerup_letters_spawn_their_powerup(ch, cls_name):
    world = _place([constants.CHAR_TO_SPAWN[ch]])
    assert [p.__name__ for p in world.powerups] == [cls_name]
    assert world.enemies == []


def test_cleared_room_does_not_respawn_named_enemies_or_powerups():
    tags = ["fast_enemy", "tank_enemy", "enemy", "speed_powerup", "powerup"]
    world = _place(tags, skip_enemies=True)
    assert world.enemies == []
    assert world.powerups == []
