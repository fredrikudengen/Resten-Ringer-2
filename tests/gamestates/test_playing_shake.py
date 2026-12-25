"""PlayingState gir ristingen fra spilleren og bossen videre til kameraet, én gang."""
from types import SimpleNamespace

from gamestates.playing import PlayingState


def _state(pending_shake=None, enemies=()):
    shakes = []
    sm = SimpleNamespace(
        camera=SimpleNamespace(shake=lambda *args: shakes.append(args)),
        player=SimpleNamespace(pending_shake=pending_shake),
        world=SimpleNamespace(enemies=list(enemies)),
    )
    return PlayingState(sm), shakes


def test_player_shake_reaches_the_camera_once():
    state, shakes = _state(pending_shake=(6, 180))
    state._apply_camera_shakes()
    state._apply_camera_shakes()
    assert shakes == [(6, 180)]


def test_slam_still_shakes_once():
    state, shakes = _state(enemies=[SimpleNamespace(did_slam=True), SimpleNamespace()])
    state._apply_camera_shakes()
    state._apply_camera_shakes()
    assert shakes == [(8, 400)]
