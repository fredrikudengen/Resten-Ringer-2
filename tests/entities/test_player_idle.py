"""Hvileanimasjonen til Fredrik: starter etter tre sekunder i ro og spilles én gang per stopp."""
import pygame
import pytest

from entities.player import Player
from fakes import set_ticks

FRAME_MS = 16


class _Camera:
    @staticmethod
    def apply(rect):
        return rect


class _Scene:
    def __init__(self, monkeypatch):
        self.mp = monkeypatch
        self.now = 10_000
        self.mouse = (400, 0)
        self.screen = pygame.Surface((200, 200))
        self.player = Player()
        self.shown = []
        draw = self.player.sprite.draw

        def spy(*args, **kwargs):
            self.shown.append(kwargs["frame"])
            return draw(*args, **kwargs)

        monkeypatch.setattr(self.player.sprite, "draw", spy)
        monkeypatch.setattr(pygame.mouse, "get_pos", lambda: self.mouse)
        self.run(FRAME_MS)  # første frame registrerer musa

    def run(self, ms, moving=False):
        """Tegner i ms millisekunder og gir tilbake hvor lenge hvileanimasjonen var synlig."""
        self.shown.clear()
        self.player.is_moving = moving
        for _ in range(ms // FRAME_MS):
            self.now += FRAME_MS
            set_ticks(self.mp, self.now)
            self.player.draw(self.screen, _Camera)
        return sum(f.startswith("idle_") for f in self.shown) * FRAME_MS


@pytest.fixture
def scene(monkeypatch):
    return _Scene(monkeypatch)


def test_idle_plays_once_at_100_ms_per_frame_then_returns_to_the_still(scene):
    frames = len(scene.player.sprite._animations["idle_side"])
    assert scene.run(2900) == 0
    assert scene.run(10_000) == pytest.approx(frames * 100, abs=frames * FRAME_MS)
    assert scene.shown[-1] == "side"


def test_idle_plays_again_after_walking(scene):
    scene.run(6000)
    assert scene.run(6000) == 0
    scene.run(100, moving=True)
    assert scene.run(6000) > 0


def test_moving_the_mouse_stops_idle_until_the_next_stop(scene):
    assert scene.run(3400) > 0
    scene.mouse = (400, 10)
    assert scene.run(6000) == 0


def test_moving_the_mouse_before_idle_starts_only_delays_it(scene):
    scene.run(2000)
    scene.mouse = (400, 10)
    assert scene.run(2900) == 0
    assert scene.run(1000) > 0
