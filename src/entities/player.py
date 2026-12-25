import math

import pygame
from src.core import constants
from src.view.sprite import Sprite
from src.view.afterimage import AfterimageTrail
from src.view.aim_arm import AimArm
from src.entities.entity import Entity
from src.components.gun import Pistol, Shotgun, MachineGun, SniperRifle
from src.character_data import CHARACTERS
from src.view.sound_manager import sound

_GUN_MAP = {
    'Pistol':      Pistol,
    'Shotgun':     Shotgun,
    'MachineGun':  MachineGun,
    'SniperRifle': SniperRifle,
}

class Player(Entity):

    def __init__(self, selected_character: int = 0, hud=None):

        self.flip_x = False
        self.hit = False
        self.hit_timer = None
        char = CHARACTERS[selected_character]

        self.velocity = pygame.math.Vector2(0, 0)

        self.max_health = char.get('max_health')
        self.health     = self.max_health
        self.alive      = True
        self.speed      = char.get('speed')
        self.width      = char.get('size')[0]
        self.height     = char.get('size')[1]
        self.dash_cooldown = char.get('dash_cooldown')
        self.dash_speed = char.get('dash_speed')
        self.knockback_friction = 0.75
        self.color = char.get('color', constants.PLAYER_COLOR)
        self.aim_angle: float = 0.0
        self._shoulder_world: tuple[int, int] = (0, 0)
        self._last_mouse_pos: tuple[int, int] = (0, 0)
        self._idle_since: int = 0

        super().__init__(x=0, y=0)

        self.sprite = Sprite(
            frames={
                "side": "player/fredrik/side",
                "up": "player/fredrik/up",
                "down": "player/fredrik/down",
                "idle_side": [f"player/fredrik/idle/side/{i}" for i in range(6)],
                "idle_up": [f"player/fredrik/idle/up/{i}" for i in range(6)],
                "idle_down": [f"player/fredrik/idle/down/{i}" for i in range(6)],
                "walk_side": [f"player/fredrik/walk/side/{i}" for i in range(2)],
                "walk_up": [f"player/fredrik/walk/up/{i}" for i in range(2)],
                "walk_down": [f"player/fredrik/walk/down/{i}" for i in range(2)],
            },
            base_size=(self.width, self.height),
            frame_durations={"idle_side": 400, "idle_up": 400, "idle_down": 400},
            fallback_color=self.color,
            gait={
                "walk_side": {"cycle_ms": 480, "bounce": 6, "sway": -4, "lean": 3},
                "walk_up":   {"cycle_ms": 480, "bounce": 6, "sway": -4, "lean": 3},
                "walk_down": {"cycle_ms": 480, "bounce": 6, "sway": -4, "lean": 3},
            },
        )

        # Pivot (0,5) og munning (14,1) i arm-spritens kildepiksler
        self._arm = AimArm("player/fredrik/arm", scale=self.width / 32, pivot=(0, 5), muzzle=(14, 1))
        self._dash_trail = AfterimageTrail()

        self.selected_character = selected_character
        self.char_name          = char['name']
        self.is_moving          = False
        self.total_kills       = 0

        # Gun resolved from string name via _GUN_MAP
        gun_key    = char.get('gun', 'Shotgun')
        gun_class  = _GUN_MAP.get(gun_key, Shotgun)
        self.gun   = gun_class()

        # Per-character dash timings
        self._dash_duration = constants.DASH_DURATION
        self.dash_cooldown = char.get('dash_cooldown')

        # Attack / debug
        self.debug_attack_rect  = None
        self.debug_attack_until = 0

        # Buffs
        self.buff_timers: dict[str, int] = {}
        self.shield: int = 0
        self.relics: list = []
        self.adrenaline_until: int = 0

        # Dash
        self.is_dashing        = False
        self.dash_direction    = pygame.math.Vector2(0, 0)
        self.dash_end_time     = 0
        self.dash_cooldown_end = 0

        # Damage / knockback
        self.hurt_invincible_until = 0
        self.pending_shake: tuple[int, int] | None = None  # (styrke, ms); PlayingState henter den

        # XP and level
        self.xp    = 0
        self.level = 1

        # HUD reference — passed in by StateMachine, not set externally
        self._hud = hud

    def take_damage(self, amount, source_rect, knockback_strength):
        """All skade fra fiender, både kuler og nærkamp: skjoldet tar skaden først, så helsen.

        Spiller player/hurt når helsen tar skade, og player/shield_hit når skjoldet tok alt.
        Begge gir kamerarist (svakere for skjoldet) via pending_shake.
        Gir knockback bort fra source_rect og korte iframes. Gjør ingenting mens spilleren er usårbar.
        """
        if self.is_invincible:
            return

        self.hit = True
        dmg = int(amount)
        absorbed = min(self.shield, dmg) if self.shield > 0 else 0
        self.shield -= absorbed
        dmg -= absorbed

        if dmg > 0:
            self.health -= dmg
            sound.play("player/hurt")
            self.pending_shake = constants.PLAYER_HURT_SHAKE
        elif absorbed > 0:
            sound.play("player/shield_hit")
            self.pending_shake = constants.PLAYER_SHIELD_SHAKE

        for relic in self.relics:
            relic.on_hit(self)

        self.apply_knockback(source_rect, knockback_strength)
        self.hurt_invincible_until = pygame.time.get_ticks() + constants.PLAYER_HIT_INVINCIBLE_MS

        if self.health <= 0:
            self.alive = False

    @property
    def is_invincible(self):
        now = pygame.time.get_ticks()
        return self.is_dashing or now < self.hurt_invincible_until

    @property
    def xp_to_next(self) -> int:
        """Skaleres: 100, 150, 225, ..."""
        return int(constants.XP_BASE * (constants.XP_SCALE ** (self.level - 1)))

    @property
    def muzzle_pos(self) -> tuple[int, int]:
        return self._arm.muzzle(self._shoulder_world, self.aim_angle, self.flip_x)

    # ========== PUBLIC API ==========

    def draw(self, screen, camera):
        draw_rect = camera.apply(self.rect)
        mouse_pos = pygame.mouse.get_pos()

        dx = mouse_pos[0] - draw_rect.centerx
        dy = mouse_pos[1] - draw_rect.centery
        aim_angle = math.degrees(math.atan2(-dy, dx))  # CCW fra høyre, standard math

        self.flip_x = dx < 0

        mouse_moved = (
                abs(mouse_pos[0] - self._last_mouse_pos[0]) > 2 or
                abs(mouse_pos[1] - self._last_mouse_pos[1]) > 2
        )
        self._last_mouse_pos = mouse_pos

        now = pygame.time.get_ticks()

        if not self.is_moving and not mouse_moved:
            if self._idle_since == 0:
                self._idle_since = now
            is_idle = (now - self._idle_since) > 1000
        else:
            self._idle_since = 0
            is_idle = False

        if self.is_moving:
            prefix = "walk_"
        elif is_idle:
            prefix = "idle_"
        else:
            prefix = ""

        if 45 < aim_angle < 135:
            frame = prefix + "up"
        elif -135 < aim_angle < -45:
            frame = prefix + "down"
        else:
            frame = prefix + "side"

        scale = self.width / 32
        shoulder_offset_x = int(21 * scale) - self.width // 2
        shoulder_offset_y = (int(17 * scale) - self.height // 2)
        if self.flip_x:
            shoulder_offset_x = -shoulder_offset_x

        self.aim_angle = aim_angle
        self._shoulder_world = (
            self.rect.centerx + shoulder_offset_x,
            self.rect.centery + shoulder_offset_y,
        )
        shoulder = (
            draw_rect.centerx + shoulder_offset_x,
            draw_rect.centery + shoulder_offset_y,
        )

        self._dash_trail.update(self.is_dashing, self.rect.center, frame, self.flip_x, now)
        self._dash_trail.draw(screen, camera, self.sprite, (self.width, self.height), now)

        x_offset, y_offset = self.sprite.draw(screen, draw_rect, frame=frame, flip_x=self.flip_x)
        self._arm.draw(screen, (shoulder[0] + x_offset, shoulder[1] + y_offset), aim_angle, self.flip_x)

    def shoot(self, target_pos):
        direction = pygame.math.Vector2(
            target_pos[0] - self.muzzle_pos[0],
            target_pos[1] - self.muzzle_pos[1],
        )
        if direction.length_squared() == 0:
            return []
        return self.gun.shoot(self.muzzle_pos, direction)

    def gain_xp(self, amount: int):
        if amount <= 0:
            return
        self.xp += amount
        while self.xp >= self.xp_to_next:
            self.xp -= self.xp_to_next
            self._level_up()

    def apply_powerup(self, powerup):
        attr, pct = constants.BUFF_VALUES[powerup]

        if powerup == 'HealthPowerup':
            heal = int(self.max_health * pct)
            self.health = min(self.health + heal, self.max_health)
            return

        if powerup == 'ShieldPowerup':
            grant = int(self.max_health * pct)
            self.shield = max(self.shield, grant) if powerup in self.buff_timers else grant
            self.buff_timers[powerup] = (pygame.time.get_ticks(), 'shield', grant)
            return

        if powerup in self.buff_timers:
            _, attr, bonus = self.buff_timers[powerup]
            self.buff_timers[powerup] = (pygame.time.get_ticks(), attr, bonus)
            return

        if powerup == 'AttackPowerup':
            bonus = int(self.gun.damage * pct)
            self.gun.damage += bonus
        else:
            base = getattr(self, attr)
            bonus = int(base * pct)
            setattr(self, attr, base + bonus)

        self.buff_timers[powerup] = (pygame.time.get_ticks(), attr, bonus)

    def update_powerups(self):
        now = pygame.time.get_ticks()
        for name, (start, attr, bonus) in list(self.buff_timers.items()):
            if now - start >= constants.BUFF_DURATIONS.get(name, 0):
                if name == 'AttackPowerup':
                    self.gun.damage -= bonus
                elif name == 'ShieldPowerup':
                    self.shield = 0
                else:
                    setattr(self, attr, getattr(self, attr) - bonus)
                del self.buff_timers[name]

    def start_dash(self, direction: pygame.math.Vector2):
        now = pygame.time.get_ticks()
        if self.is_dashing or now < self.dash_cooldown_end:
            return
        if direction.length_squared() == 0:
            return

        for relic in self.relics:
            relic.on_dash(self)

        self.is_dashing        = True
        self.dash_direction    = direction.normalize()
        self.dash_end_time     = now + self._dash_duration
        self.dash_cooldown_end = now + self.dash_cooldown

        sound.play("player/dash")

    def update_dash(self, obstacles, dt_ms=1000.0 / 60.0):
        now = pygame.time.get_ticks()
        if not self.is_dashing:
            return
        if now >= self.dash_end_time:
            self.is_dashing = False
            return

        scale = dt_ms / (1000.0 / 60.0)
        dx = self.dash_direction.x * self.dash_speed * scale
        dy = self.dash_direction.y * self.dash_speed * scale

        old_x = self.pos.x
        self.pos.x += dx
        self._sync_rect_from_pos()
        if any(self.rect.colliderect(obs) for obs in obstacles):
            self.pos.x = old_x
            self._sync_rect_from_pos()
            self.is_dashing = False

        old_y = self.pos.y
        self.pos.y += dy
        self._sync_rect_from_pos()
        if any(self.rect.colliderect(obs) for obs in obstacles):
            self.pos.y = old_y
            self._sync_rect_from_pos()
            self.is_dashing = False

    def add_relic(self, relic_class):
        relic = relic_class()
        self.relics.append(relic)
        relic.on_equip(self)

    def update_relics(self):
        now = pygame.time.get_ticks()
        if self.adrenaline_until and now >= self.adrenaline_until:
            self.speed -= 3
            self.adrenaline_until = 0

    # ---------- HELPERS ----------

    def _level_up(self):
        sound.play("ui/level_up")
        self.level += 1

        self.health     += constants.XP_HP_BONUS_PER_LEVEL
        self.max_health += constants.XP_HP_BONUS_PER_LEVEL
        self.gun.damage += constants.XP_DPS_BONUS_PER_LEVEL

        if self._hud is not None:
            self._hud.notify_levelup(self.level)