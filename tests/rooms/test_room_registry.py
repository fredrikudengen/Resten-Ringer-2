import pytest

from rooms.room_registry import RoomRegistry, RoomTemplate, _scan_potential_doors


def test_scan_potential_doors_detects_each_edge():
    lines = [
        "..D.",
        "...D",
        "D...",
        "....",
    ]
    assert _scan_potential_doors(lines) == {"N", "E", "W"}


def test_scan_potential_doors_returns_empty_set_when_no_doors():
    lines = [
        "###",
        "#.#",
        "###",
    ]
    assert _scan_potential_doors(lines) == set()


def test_find_compatible_returns_only_templates_covering_required_sides():
    registry = RoomRegistry.__new__(RoomRegistry)
    registry._templates = {
        "combat": [
            RoomTemplate(lines=["ns"], room_type="combat", potential_doors={"N", "S"}),
            RoomTemplate(lines=["nsew"], room_type="combat", potential_doors={"N", "S", "E", "W"}),
            RoomTemplate(lines=["e"], room_type="combat", potential_doors={"E"}),
        ],
        "boss": [
            RoomTemplate(lines=["boss_ns"], room_type="boss", potential_doors={"N", "S"}),
        ],
    }

    result = registry.find_compatible("combat", {"N", "S"})

    assert {t.lines[0] for t in result} == {"ns", "nsew"}


def test_find_compatible_returns_empty_list_for_unknown_room_type():
    registry = RoomRegistry.__new__(RoomRegistry)
    registry._templates = {}

    assert registry.find_compatible("combat", {"N"}) == []


# ---- de ekte kartene: et rom uten passende layout mister døra i stillhet ----

@pytest.mark.parametrize("room_type", ["start", "combat", "elite", "reward", "boss"])
@pytest.mark.parametrize("side", ["N", "S", "E", "W"])
def test_every_room_type_can_be_entered_from_every_side(room_type, side):
    assert RoomRegistry().find_compatible(room_type, {side})


@pytest.mark.parametrize("room_type", ["start", "combat"])
def test_rooms_with_several_exits_have_a_layout_with_all_four_doors(room_type):
    assert RoomRegistry().find_compatible(room_type, {"N", "S", "E", "W"})


@pytest.mark.parametrize("side", ["N", "S", "E", "W"])
def test_boss_room_gets_exactly_the_door_it_needs(side):
    registry = RoomRegistry()
    for template in registry.all_templates("boss"):
        room = registry.instantiate(template, {side})
        assert [room._tile_side(*pos) for pos in room.doors] == [side]
