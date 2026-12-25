import math
import random

import pygame

from src.core import constants


class Camera:
    def __init__(self, screen_width, screen_height):
        self.sw, self.sh = screen_width, screen_height
        self.offset = pygame.Vector2(0, 0)
        self.look = pygame.Vector2(0, 0)  # glattet forskyvning mot pekeren (verdens-px)
        self._shake_intensity = 0
        self._shake_until = 0
        self._shake_offset = pygame.Vector2(0, 0)

    def update(self, target_rect, mouse_screen=None, dt_ms=0):
        """Følg target_rect, forskjøvet litt mot pekeren.

        Forskyvningen regnes fra pekerens *skjerm*posisjon (relativt til skjermsenteret),
        ikke verdensposisjonen, så kameraet ikke mater seg selv. Spilleren følges
        umiddelbart; bare forskyvningen glattes, så rombytter ikke gir drift.
        Uten mouse_screen glir forskyvningen tilbake mot null.
        """
        if pygame.time.get_ticks() < self._shake_until:
            self._shake_offset.x = random.randint(-self._shake_intensity, self._shake_intensity)
            self._shake_offset.y = random.randint(-self._shake_intensity, self._shake_intensity)
        else:
            self._shake_offset.x = 0
            self._shake_offset.y = 0

        self._update_look(self._look_target(mouse_screen), dt_ms)
        # Hele piksler, så tiles og sprites ikke skimrer mot hverandre.
        self.offset.x = round(target_rect.centerx - self.sw // 2 + self.look.x)
        self.offset.y = round(target_rect.centery - self.sh // 2 + self.look.y)

    def _look_target(self, mouse_screen) -> pygame.Vector2:
        if mouse_screen is None:
            return pygame.Vector2(0, 0)
        target = (pygame.Vector2(mouse_screen) - (self.sw / 2, self.sh / 2)) * constants.CAMERA_LOOK_FRACTION
        if target.length() > constants.CAMERA_LOOK_MAX:
            target.scale_to_length(constants.CAMERA_LOOK_MAX)
        return target

    def _update_look(self, target, dt_ms):
        # Eksponentiell glatting: samme følelse uansett bildefrekvens.
        t = 1.0 - math.exp(-max(dt_ms, 0) / constants.CAMERA_LOOK_SMOOTH_MS)
        self.look += (target - self.look) * t

    def apply(self, rect):
        return rect.move(-(self.offset + self._shake_offset))

    def apply_point(self, pos):
        return pygame.Vector2(pos) - self.offset - self._shake_offset

    def visible_rect(self) -> pygame.Rect:
        """Synlig del av verden i verdenskoordinater – brukes til tile-culling."""
        total = self.offset + self._shake_offset
        return pygame.Rect(int(total.x), int(total.y), self.sw, self.sh)

    def screen_to_world(self, x, y):
        """Motsatt av apply_point: også under kamerarist treffer pekeren det som tegnes under den."""
        return pygame.Vector2(x, y) + self.offset + self._shake_offset

    def shake(self, intensity, duration_ms):
        """Start kamerarist. En svakere rist avbryter ikke en sterkere som pågår."""
        now = pygame.time.get_ticks()
        if now < self._shake_until and intensity < self._shake_intensity:
            return
        self._shake_intensity = intensity
        self._shake_until = now + duration_ms
