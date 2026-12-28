"""Følgesvenn til en fiende, f.eks. duen til konspirasjonsteoretikeren. Bare pynt: ingen
hitboks, og den ligger aldri i World.enemies, så kuler går rett gjennom.

Bruk i fiendens __init__:

    self.companion = Companion(self, "enemy/<navn>/due")

Mappen har sitt/0–1, fly/0–3 og skremt.png (valgfri), alle vendt mot høyre. World oppdaterer
og tegner den, og lar den fly bort når eieren dør.
"""
import math

import pygame

from src.view.asset_manager import assets
from src.view.sprite import Sprite

# Kildepiksler fra øverste venstre hjørne, vendt mot høyre
_CANVAS       = 16
_OWNER_CANVAS = 32
_FEET         = (9, 15)   # føttene på duens lerret
_HAND         = (25, 19)  # toppen av hånda på eierens lerret; føttene står i raden rett over

_ORBIT        = (54, 14)  # halve bredden og høyden på sirkelen (px)
_ORBIT_HEIGHT = 90        # midten av sirkelen over eierens midtpunkt (px)
_ORBIT_MS     = 1400      # én runde
_FLY_SPEED    = 420       # px/s når den letter, sirkler og lander
_LEAVE_SPEED  = 650       # px/s når den flyr bort
_LEAVE_DIR    = (0.8, -0.6)
_SCARED_MS    = 300
_FRAME_MS     = {"sitt": 500, "fly": 80}


class Companion:

    def __init__(self, owner, folder: str):
        self.owner = owner
        self.scale = owner.width / _OWNER_CANVAS
        size = round(_CANVAS * self.scale)
        self.sprite = Sprite(frames=dict(assets.animations(folder)), base_size=(size, size),
                             frame_durations=_FRAME_MS, fallback_color=(125, 112, 138))
        self.rect = pygame.Rect(0, 0, size, size)  # bare til tegning

        self.state      = "perched"  # perched → flying → landing → perched, og leaving når eieren er død
        self.gone       = False      # har fløyet ut av skjermen
        self.flip_x     = False
        self._offset    = self._perch()  # midten av duen, regnet fra midten av eieren
        self._pos       = pygame.Vector2(0, 0)  # i verden, brukes bare i leaving
        self._orbit_t   = 0.0
        self._side      = 1
        self._scared_until = 0

    # ---------- kalles av fienden og World ----------

    def scare(self):
        """Eieren ble truffet."""
        self._scared_until = pygame.time.get_ticks() + _SCARED_MS

    def leave(self):
        """Eieren er død: fly bort fra der duen er nå."""
        self._pos  = pygame.Vector2(self.owner.rect.center) + self._offset
        self.state = "leaving"

    def update(self, dt_ms):
        if self.state == "leaving":
            direction = pygame.Vector2(_LEAVE_DIR)
            if self.flip_x:
                direction.x *= -1
            self._pos += direction * _LEAVE_SPEED * dt_ms / 1000
            return

        if self.owner.companion_airborne():
            if self.state != "flying":
                self._orbit_t = 0.0
                self._side = -1 if self.owner.facing_left else 1  # start på siden der hånda er
            self.state = "flying"
            self._orbit_t += dt_ms / _ORBIT_MS
            angle = 2 * math.pi * self._orbit_t
            self._fly_towards(pygame.Vector2(self._side * _ORBIT[0] * math.cos(angle),
                                             -_ORBIT_HEIGHT - _ORBIT[1] * math.sin(angle)), dt_ms)
        elif self.state != "perched":
            self.state = "landing"
            if self._fly_towards(self._perch(), dt_ms):
                self.state = "perched"

        if self.state == "perched":
            self._offset = self._perch()
            self.flip_x  = self.owner.facing_left

    def draw(self, screen, camera):
        if self.state == "leaving":
            center = self._pos
        else:
            center = pygame.Vector2(self.owner.rect.center) + self._offset
            if self.state == "perched":
                center += self.owner.sprite.last_offset  # følger hånda når eieren vugger i gangen
        self.rect.center = (round(center.x), round(center.y))

        draw_rect = camera.apply(self.rect)
        if self.state == "leaving" and not draw_rect.colliderect(screen.get_rect()):
            self.gone = True
            return
        self.sprite.draw(screen, draw_rect, frame=self.frame(), flip_x=self.flip_x)

    def frame(self) -> str:
        if self.state != "perched":
            return "fly"
        if pygame.time.get_ticks() < self._scared_until and self.sprite.has_frame("skremt"):
            return "skremt"
        return "sitt"

    # ---------- HELPERS ----------

    def _perch(self) -> pygame.Vector2:
        """Der midten av duen er når føttene står på hånda, regnet fra midten av eieren."""
        x = (_HAND[0] - _FEET[0]) - (_OWNER_CANVAS - _CANVAS) / 2
        y = (_HAND[1] - 1 - _FEET[1]) - (_OWNER_CANVAS - _CANVAS) / 2
        side = -1 if self.owner.facing_left else 1
        return pygame.Vector2(side * x, y) * self.scale

    def _fly_towards(self, target, dt_ms) -> bool:
        """Flytt mot target (regnet fra eieren) og snu etter retningen. True når den er framme."""
        before = self._offset.x
        self._offset = self._offset.move_towards(target, _FLY_SPEED * dt_ms / 1000)
        if abs(self._offset.x - before) > 0.5:
            self.flip_x = self._offset.x < before
        return self._offset == target
