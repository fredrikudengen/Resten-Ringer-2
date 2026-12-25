"""Kameraet følger spilleren og ser litt mot pekeren (#44)."""
import pygame
import pytest

import src.core.camera as camera_module
from src.core.camera import Camera
from fakes import set_ticks

C = camera_module.constants  # samme modul som Camera leser fra
SW, SH = 1280, 720
CENTER = (SW // 2, SH // 2)


@pytest.fixture
def cam(monkeypatch):
    set_ticks(monkeypatch, 1000)
    return Camera(SW, SH)


def _player(x=5000, y=3000):
    r = pygame.Rect(0, 0, 32, 32)
    r.center = (x, y)
    return r


def _settle(cam, rect, mouse, ms=5000, dt=16):
    for _ in range(ms // dt):
        cam.update(rect, mouse, dt)


def test_pointer_at_screen_center_keeps_player_centered(cam):
    p = _player()
    _settle(cam, p, CENTER)
    assert cam.apply(p).center == CENTER


def test_camera_settles_a_fraction_toward_the_pointer(cam):
    p = _player()
    mouse = (CENTER[0] + 200, CENTER[1] - 100)
    _settle(cam, p, mouse)
    expected = pygame.Vector2(200, -100) * C.CAMERA_LOOK_FRACTION
    assert cam.look.distance_to(expected) < 0.5
    # spilleren er flyttet motsatt vei på skjermen
    assert cam.apply(p).center == (round(CENTER[0] - expected.x), round(CENTER[1] - expected.y))


def test_look_is_capped(cam):
    _settle(cam, _player(), (SW * 10, CENTER[1]))
    assert cam.look.length() == pytest.approx(C.CAMERA_LOOK_MAX, abs=0.5)


def test_look_is_smoothed_not_instant(cam):
    mouse = (CENTER[0] + 400, CENTER[1])
    cam.update(_player(), mouse, 16)
    target = 400 * C.CAMERA_LOOK_FRACTION
    assert 0 < cam.look.x < target


def test_smoothing_does_not_depend_on_frame_rate(monkeypatch):
    set_ticks(monkeypatch, 1000)
    a, b = Camera(SW, SH), Camera(SW, SH)
    mouse = (CENTER[0] + 400, CENTER[1])
    for _ in range(10):
        a.update(_player(), mouse, 10)
    b.update(_player(), mouse, 100)
    assert a.look.x == pytest.approx(b.look.x)


def test_zero_dt_does_not_move_the_look(cam):
    cam.update(_player(), (SW, SH), 0)
    assert cam.look == pygame.Vector2(0, 0)


def test_no_feedback_loop_when_pointer_is_still(cam):
    """Pekeren står stille på skjermen: kameraet finner ro, det løper ikke av gårde."""
    p = _player()
    mouse = (CENTER[0] + 300, CENTER[1] + 200)
    _settle(cam, p, mouse, ms=3000)
    first = pygame.Vector2(cam.offset)
    _settle(cam, p, mouse, ms=3000)
    assert cam.offset == first


def test_room_change_follows_player_instantly(cam):
    mouse = (CENTER[0] + 300, CENTER[1])
    _settle(cam, _player(1000, 1000), mouse)
    look = pygame.Vector2(cam.look)

    far = _player(9000, 200)
    cam.update(far, mouse, 16)
    assert cam.look.distance_to(look) < 0.01  # forskyvningen påvirkes ikke av teleporten
    assert cam.apply(far).centerx == pytest.approx(CENTER[0] - look.x, abs=1)


@pytest.mark.parametrize("shaking", [False, True])
def test_screen_to_world_hits_what_is_drawn_under_the_pointer(cam, monkeypatch, shaking):
    if shaking:
        cam.shake(8, 400)
    mouse = (CENTER[0] + 250, CENTER[1] - 120)
    _settle(cam, _player(), mouse, ms=500)
    world = cam.screen_to_world(*mouse)
    assert cam.apply_point(world) == pygame.Vector2(mouse)


def test_offset_is_whole_pixels(cam):
    _settle(cam, _player(), (CENTER[0] + 123, CENTER[1] + 77), ms=200)
    assert cam.offset.x == int(cam.offset.x) and cam.offset.y == int(cam.offset.y)


def _shake_strength(cam):
    return cam._shake_intensity if pygame.time.get_ticks() < cam._shake_until else 0


def test_weaker_shake_does_not_cut_off_a_stronger_one(cam, monkeypatch):
    cam.shake(8, 400)
    cam.shake(3, 100)
    set_ticks(monkeypatch, 1399)
    assert _shake_strength(cam) == 8

    set_ticks(monkeypatch, 1400)  # den sterke er ferdig
    cam.shake(3, 100)
    assert _shake_strength(cam) == 3


def test_stronger_shake_takes_over(cam):
    cam.shake(3, 100)
    cam.shake(8, 400)
    assert _shake_strength(cam) == 8
