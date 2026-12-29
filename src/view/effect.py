"""Effekt i verden som spilles én gang og forsvinner (smell, sprukken vegg, røyk).

World eier listen, og fiender ber om effekter ved å legge dem i pending_effects.
"""
import pygame

from src.view.asset_manager import assets
from src.view.sprite import Sprite

SCALE = 3


class Effect:

    def __init__(self, folder: str, durations, pos, anchor, flip_x=False, angle=0, behind=()):
        """
        folder    : mappe med 0.png, 1.png … under assets/sprites
        durations : ms per frame
        pos       : punktet i verden der anchor skal ligge
        anchor    : punkt på effektens lerret (kildepiksler, før speiling og rotasjon)
        flip_x    : speil; deretter roteres den angle grader mot klokka
        behind    : frames som tegnes bak fiendene
        """
        parent, name = folder.rsplit("/", 1)
        self._paths = assets.animations(parent).get(name, [])
        self._durations = durations
        self._pos = pygame.Vector2(pos)
        self._anchor = anchor
        self._flip_x = flip_x
        self._angle = angle
        self._behind = behind
        self._age = 0

    @property
    def index(self) -> int:
        """Hvilken frame som vises nå; antall frames når den er ferdig."""
        end = 0
        for i, ms in enumerate(self._durations):
            end += ms
            if self._age < end:
                return i
        return len(self._durations)

    @property
    def done(self) -> bool:
        return self.index >= min(len(self._durations), len(self._paths))

    @property
    def is_behind(self) -> bool:
        return self.index in self._behind

    def update(self, dt_ms):
        self._age += dt_ms

    def draw(self, screen, camera):
        if self.done:
            return
        image = assets.get(self._paths[self.index])
        if image is None:
            return
        offset = (pygame.Vector2(image.get_size()) / 2 - self._anchor) * SCALE  # fra anchor til midten
        image = pygame.transform.scale_by(image, SCALE)
        if self._flip_x:
            image = pygame.transform.flip(image, True, False)
            offset.x *= -1
        if self._angle:
            image = pygame.transform.rotate(image, self._angle)
            offset.rotate_ip(-self._angle)  # skjerm-y peker ned
        screen.blit(image, image.get_rect(center=camera.apply_point(self._pos + offset)))


class DeathScene:
    """Dødsanimasjon som spilles én gang og tones over i et lik som blir liggende. Tegnes under alt annet."""

    FRAME_MS = 250
    FADE_MS  = 300

    def __init__(self, folder: str, rect: pygame.Rect, flip_x: bool):
        """folder har doed/0…n og dead.png, på samme lerret som figuren. rect er der figuren ble tegnet."""
        found = assets.animations(folder)
        self._frames = found.get("doed", [])
        self._sprite = Sprite(frames={"dead": found.get("dead", self._frames[-1:]),
                                      **{str(i): path for i, path in enumerate(self._frames)}},
                              base_size=rect.size)
        self._rect = rect
        self._flip_x = flip_x
        self._age = 0

    @property
    def finished(self) -> bool:
        return self._age >= len(self._frames) * self.FRAME_MS + self.FADE_MS

    def update(self, dt_ms):
        self._age += dt_ms

    def draw(self, screen, camera):
        rect = camera.apply(self._rect)
        if self.finished:
            self._sprite.draw(screen, rect, frame="dead", flip_x=self._flip_x)
            return
        index = min(self._age // self.FRAME_MS, len(self._frames) - 1)
        self._sprite.draw(screen, rect, frame=str(int(index)), flip_x=self._flip_x)
        faded = self._age - len(self._frames) * self.FRAME_MS
        if faded > 0:
            self._sprite.draw(screen, rect, frame="dead", flip_x=self._flip_x, alpha=int(255 * faded / self.FADE_MS))
