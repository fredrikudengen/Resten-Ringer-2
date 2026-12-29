from __future__ import annotations

import math
import random
import pygame
from pygame.math import Vector2

from src.components.bullet import Bullet
from src.view.sound_manager import sound
from src.view.asset_manager import assets
from src.view.sprite import Sprite

class Gun:

    damage:        float = 20.0
    fire_rate_ms:  int   = 400
    bullet_speed:  float = 600.0
    bullet_radius: int   = 5
    bullet_color:  tuple = (220, 220, 50)
    bullet_sprite: str | None = None   # sti under assets/sprites, None = tegnet sirkel. bullet/<navn>.png, eller mappen bullet/<navn>/ som spilles i loop
    bullet_frame_ms: int = 80          # ms per frame når kula er animert
    bullet_size:   tuple | None = None  # (bredde, høyde) på bildet, vendt mot høyre; None = bullet_radius * 2. Treffboksen følger alltid radius
    two_handed:    bool  = False       # kroppen tegnes uten arm, siden arm-PNG-en har begge (se PlayerArt)
    max_range:     float = 800.0
    name:          str   = "Gun"
    team:          str   = "player"

    max_ammo:        int = -1
    reload_time_ms:  int = 2000
    spread:          float = 0.0
    knockback_strength: float = 1.0   # knockback på målet som treffes; på fiender ganges den med knockback_taken_mult

    def __init__(self):
        self._last_shot_at: int        = 0
        self._reload_start: int | None = None
        self.current_ammo: int = self.max_ammo

        # Én delt Sprite per våpen, slik at skalert bilde caches på tvers av skudd
        self._bullet_sprite: Sprite | None = None
        if self.bullet_sprite is not None:
            size = self.bullet_size or (self.bullet_radius * 2, self.bullet_radius * 2)
            self._bullet_sprite = Sprite(
                frames={"default": self._bullet_frames()},
                base_size=size,
                default_duration=self.bullet_frame_ms,
                fallback_color=self.bullet_color,
            )

    def _bullet_frames(self) -> str | list[str]:
        if not assets.has_folder(self.bullet_sprite):
            return self.bullet_sprite
        folder, name = self.bullet_sprite.rsplit("/", 1)
        return assets.animations(folder)[name]

    @property
    def is_reloading(self) -> bool:
        return self._reload_start is not None

    @property
    def ammo_infinite(self) -> bool:
        return self.max_ammo < 0

    def start_reload(self):
        if self.ammo_infinite:
            return
        if self._reload_start is None and self.current_ammo < self.max_ammo:
            self._reload_start = pygame.time.get_ticks()
            if self.team == "player":
                sound.play(f"weapons/{self.sound_name}/reload_out")

    def update_reload(self):
        if self._reload_start is not None:
            if pygame.time.get_ticks() - self._reload_start >= self.reload_time_ms:
                self.current_ammo  = self.max_ammo
                self._reload_start = None
                if self.team == "player":
                    sound.play(f"weapons/{self.sound_name}/reload_in")

    @property
    def sound_name(self) -> str:
        """Mappen under assets/sfx/weapons/ med våpenets lyder (shoot, reload_out, reload_in)."""
        return self.name.lower().replace(" ", "_")

    def reload_progress(self) -> float:
        if self._reload_start is None:
            return 1.0
        elapsed = pygame.time.get_ticks() - self._reload_start
        return min(elapsed / self.reload_time_ms, 1.0)

    def can_shoot(self) -> bool:
        if self.is_reloading:
            return False
        if not self.ammo_infinite and self.current_ammo <= 0:
            return False
        return pygame.time.get_ticks() - self._last_shot_at >= self.fire_rate_ms

    def shoot(self, origin: tuple[float, float], direction: Vector2) -> list[Bullet]:
        if not self.can_shoot() or direction.length_squared() == 0:
            return []

        self._last_shot_at = pygame.time.get_ticks()
        self._consume_ammo(1)
        sound.play(f"weapons/{self.sound_name}/shoot")
        return self._fire(origin, direction)

    # ---------- Helpers ----------

    def _fire(self, origin, direction):
        return [self._make_bullet(origin, direction)]

    def _consume_ammo(self, n: int = 1):
        if self.ammo_infinite:
            return
        self.current_ammo = max(0, self.current_ammo - n)
        if self.current_ammo == 0:
            self.start_reload()

    def _make_bullet(
        self,
        origin:    tuple[float, float],
        direction: Vector2,
        angle_deg: float | None = None,
    ) -> Bullet:
        """angle_deg: avvik fra direction. None = tilfeldig innenfor spread."""
        if angle_deg is None:
            angle_deg = random.uniform(-self.spread / 2, self.spread / 2)
        angle = math.radians(angle_deg)
        direction = Vector2(
                direction.x * math.cos(angle) - direction.y * math.sin(angle),
                direction.x * math.sin(angle) + direction.y * math.cos(angle),
            )

        return Bullet(
            pos       = origin,
            direction = direction,
            speed     = self.bullet_speed,
            damage    = self.damage,
            radius    = self.bullet_radius,
            color     = self.bullet_color,
            max_range = self.max_range,
            team      = self.team,
            knockback_strength = self.knockback_strength,
            sprite    = self._bullet_sprite,
        )


# ========== Concrete gun types ==========

class Pistol(Gun):
    name           = "Pistol"
    damage         = 20.0
    fire_rate_ms   = 350
    bullet_speed   = 650.0
    bullet_radius  = 10
    bullet_color   = (220, 220, 50)
    bullet_sprite  = "bullet/fredrik-pistol"
    spread         = 4
    max_range      = 800.0
    max_ammo       = 12
    reload_time_ms = 1400
    team = "player"
    knockback_strength = 1


class Shotgun(Gun):
    name           = "Shotgun"
    two_handed     = True
    damage         = 12.0     # per skudd, 5 skudd totalt
    fire_rate_ms   = 750
    bullet_speed   = 500.0
    bullet_radius  = 7
    bullet_color   = (255, 140, 40)
    max_range      = 350.0
    pellets        = 5
    spread         = 20.0
    max_ammo       = 6
    reload_time_ms = 2000
    team = "player"
    knockback_strength = 3

    def _fire(self, origin, direction) -> list[Bullet]:
        return [self._make_bullet(origin, direction)
                for _ in range(self.pellets)]


class MachineGun(Gun):
    name           = "Machine Gun"
    two_handed     = True
    damage         = 10.0
    fire_rate_ms   = 100
    bullet_speed   = 700.0
    bullet_radius  = 6
    bullet_color   = (100, 220, 255)
    max_range      = 750.0
    spread         = 8.0
    max_ammo       = 30
    reload_time_ms = 2500
    team = "player"
    knockback_strength = 0.6


class MachinePistol(Gun):
    """Liten og kjapp, men treffer dårlig: må brukes på kort hold. Johannes startvåpen."""
    name           = "Machine Pistol"
    damage         = 6.0
    fire_rate_ms   = 65
    bullet_speed   = 650.0
    bullet_radius  = 5
    bullet_color   = (255, 120, 200)
    max_range      = 500.0
    spread         = 18.0
    max_ammo       = 24
    reload_time_ms = 1300
    team = "player"
    knockback_strength = 0.4

class SniperRifle(Gun):
    name           = "Sniper"
    two_handed     = True
    damage         = 30.0
    fire_rate_ms   = 1200
    bullet_speed   = 1200.0
    bullet_radius  = 8
    bullet_color   = (180, 80, 255)
    max_range      = 1200.0
    max_ammo       = 5
    reload_time_ms = 2800
    team = "player"
    knockback_strength = 5

    def _fire(self, origin, direction) -> list[Bullet]:
        b = self._make_bullet(origin, direction)
        b.piercing = True
        return [b]

class EnemyPistol(Gun):
    name           = "Enemy Pistol"
    damage         = 10.0
    fire_rate_ms   = 800
    bullet_speed   = 380.0
    bullet_radius  = 10
    bullet_color   = (200, 80, 80)
    spread         = 4
    max_range      = 700.0
    max_ammo       = 8
    reload_time_ms = 2200
    team = "enemy"
    knockback_strength = 2

class EnemyCast(Shotgun):
    """Gnistene CasterEnemy kaster: en jevn vifte, tregere enn hagla så spilleren rekker å gå unna.

    Ett treff gir usårbarhet (PLAYER_HIT_INVINCIBLE_MS), så damage er i praksis skaden for hele kastet.
    """
    name           = "Enemy Cast"
    two_handed     = False
    damage         = 20.0
    fire_rate_ms   = 2200    # fra kast til kast, varselet inkludert
    bullet_speed   = 300.0
    bullet_radius  = 9
    bullet_color   = (255, 240, 90)
    bullet_sprite  = "bullet/caster"
    bullet_size    = (24, 24)  # da er den gule kjernen like stor som treffboksen, og bare gnistene stikker utenfor
    max_range      = 450.0
    pellets        = 5
    spread         = 40.0
    max_ammo       = -1      # uendelig: han lader aldri om
    team = "enemy"
    knockback_strength = 3

    def _fire(self, origin, direction) -> list[Bullet]:
        step = self.spread / (self.pellets - 1)
        return [self._make_bullet(origin, direction, i * step - self.spread / 2)
                for i in range(self.pellets)]


class EnemyRifle(Gun):
    name           = "Enemy Rifle"
    damage         = 22.0
    fire_rate_ms   = 1400
    bullet_speed   = 1000.0
    bullet_radius  = 8
    bullet_color   = (255, 60, 60)
    max_range      = 1000.0
    max_ammo       = 5
    reload_time_ms = 3000
    team = "enemy"
    knockback_strength = 3