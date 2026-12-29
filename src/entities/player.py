import math

import pygame
from src.core import constants
from src.view.afterimage import AfterimageTrail
from src.view.player_art import PlayerArt
from src.entities.entity import Entity
from src.components.gun import Pistol, Shotgun, MachineGun, MachinePistol, SniperRifle
from src.character_data import CHARACTERS
from src.view.sound_manager import sound

_GUN_MAP = {
    'Pistol':      Pistol,
    'Shotgun':     Shotgun,
    'MachineGun':  MachineGun,
    'MachinePistol': MachinePistol,
    'SniperRifle': SniperRifle,
}

_IDLE_DELAY_MS = 3000  # tid i ro før hvileanimasjonen starter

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
        self.wall_box   = char.get('wall_box', constants.PLAYER_WALL_BOX)
        self.hurt_box   = char.get('hurt_box', constants.PLAYER_HURT_BOX)
        self.dash_cooldown = char.get('dash_cooldown')
        self.dash_speed = char.get('dash_speed')
        self.knockback_friction = 0.75
        self.color = char.get('color', constants.PLAYER_COLOR)
        self.aim_angle: float = 0.0
        self._shoulder_world: tuple[int, int] = (0, 0)
        self._last_mouse_pos: tuple[int, int] = (0, 0)
        self._idle_since: int = 0
        self._idle_played = False  # hvileanimasjonen spilles én gang per stopp

        super().__init__(x=0, y=0)

        self._art = PlayerArt(char, (self.width, self.height), self.color)
        self._dash_trail = AfterimageTrail()

        self.selected_character = selected_character
        self.char_name          = char['name']
        self.is_moving          = False
        self.total_kills       = 0

        # Varige oppgraderinger. Ligger på spilleren, ikke våpenet, så de overlever våpenbytte
        self.damage_mult: float = 1.0
        self._max_ammo_mult: float = 1.0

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
        self._hurt_face_until = 0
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
            self._hurt_face_until = pygame.time.get_ticks() + constants.PLAYER_HURT_FACE_MS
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
    def gun(self):
        return self._gun

    @gun.setter
    def gun(self, gun):
        """Nytt våpen bytter også armen, og kroppen for tohåndsvåpen."""
        self._gun   = gun
        was_full = gun.current_ammo >= gun.max_ammo
        self._apply_max_ammo()
        if was_full:
            gun.current_ammo = gun.max_ammo
        self._arm   = self._art.arm(gun)
        self._arm_offset = self._art.arm_offset(gun)
        self.sprite = self._art.body(gun)

    @property
    def shot_damage_mult(self) -> float:
        """Alt som ganges med våpenets skade: nivå, varige oppgraderinger og angrepsbuffen."""
        mult = self.level_damage_mult * self.damage_mult
        if 'AttackPowerup' in self.buff_timers:
            mult *= 1 + constants.BUFF_VALUES['AttackPowerup'][1]
        return mult

    def upgrade_max_ammo(self, factor: float):
        """Større magasin på dette våpenet og alle senere. Skuddene i magasinet endres ikke."""
        self._max_ammo_mult *= factor
        self._apply_max_ammo()

    def _apply_max_ammo(self):
        base = type(self.gun).max_ammo
        if base > 0:  # negativt betyr uendelig
            self.gun.max_ammo = round(base * self._max_ammo_mult)

    @property
    def is_invincible(self):
        now = pygame.time.get_ticks()
        return self.is_dashing or now < self.hurt_invincible_until

    @property
    def xp_to_next(self) -> int:
        """Skaleres: 100, 150, 225, ..."""
        return int(constants.XP_BASE * (constants.XP_SCALE ** (self.level - 1)))

    @property
    def level_damage_mult(self) -> float:
        """Skadebonus fra nivået. Ligger på spilleren, ikke våpenet, så den overlever våpenbytte."""
        return 1 + constants.XP_DAMAGE_BONUS_PER_LEVEL * (self.level - 1)

    @property
    def _mirrored(self) -> bool:
        return self.flip_x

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

        is_idle = self._update_idle(mouse_moved, now)

        if self.is_moving:
            prefix = "walk_"
        elif is_idle:
            prefix = "idle_"
        else:
            prefix = ""

        if 45 < aim_angle < 135:
            direction = "up"
        elif -135 < aim_angle < -45:
            direction = "down"
        else:
            direction = "side"
        frame = prefix + direction
        if is_idle and self.sprite.is_finished(frame):
            self._idle_since = 0
            frame = direction

        face = self._art.hurt_face(direction) if now < self._hurt_face_until else None
        if face is not None and is_idle:
            frame = direction  # hodet flytter seg i hvileanimasjonen; den starter på nytt etterpå

        shoulder_offset_x, shoulder_offset_y = self._arm_offset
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

        tint = self._hurt_blink(now) if face is None else None
        x_offset, y_offset = self.sprite.draw(screen, draw_rect, frame=frame, flip_x=self.flip_x, tint=tint,
                                             overlay=face)
        self._arm.draw(screen, (shoulder[0] + x_offset, shoulder[1] + y_offset), aim_angle, self.flip_x, tint=tint)

    def shoot(self, target_pos):
        direction = pygame.math.Vector2(
            target_pos[0] - self.muzzle_pos[0],
            target_pos[1] - self.muzzle_pos[1],
        )
        if direction.length_squared() == 0:
            return []
        bullets = self.gun.shoot(self.muzzle_pos, direction)
        for bullet in bullets:
            bullet.damage *= self.shot_damage_mult
        return bullets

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
            bonus = pct  # regnes inn i shot_damage_mult så lenge buffen er aktiv
        else:
            base = getattr(self, attr)
            bonus = int(base * pct)
            setattr(self, attr, base + bonus)

        self.buff_timers[powerup] = (pygame.time.get_ticks(), attr, bonus)

    def update_powerups(self):
        now = pygame.time.get_ticks()
        for name, (start, attr, bonus) in list(self.buff_timers.items()):
            if now - start >= constants.BUFF_DURATIONS.get(name, 0):
                if name == 'ShieldPowerup':
                    self.shield = 0
                elif name != 'AttackPowerup':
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
        if self.check_collision(obstacles):
            self.pos.x = old_x
            self._sync_rect_from_pos()
            self.is_dashing = False

        old_y = self.pos.y
        self.pos.y += dy
        self._sync_rect_from_pos()
        if self.check_collision(obstacles):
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

    def _hurt_blink(self, now: int) -> tuple[int, int, int] | None:
        """Lys tint av og på mens spilleren er usårbar etter et treff."""
        left = self.hurt_invincible_until - now
        if left <= 0:
            return None
        lit = int((constants.PLAYER_HIT_INVINCIBLE_MS - left) // constants.PLAYER_HURT_BLINK_MS) % 2 == 0
        return constants.PLAYER_HURT_TINT if lit else None

    def _update_idle(self, mouse_moved: bool, now: int) -> bool:
        """Om hvileanimasjonen skal vises. Den starter etter _IDLE_DELAY_MS i ro, og bare én gang
        per stopp: når den er ferdig eller avbrytes av musa, må spilleren gå før den kommer igjen."""
        if self.is_moving:
            self._idle_since = 0
            self._idle_played = False
            return False
        if mouse_moved:
            self._idle_since = 0
            return False
        if self._idle_since == 0:
            if self._idle_played:
                return False
            self._idle_since = now
        if now - self._idle_since <= _IDLE_DELAY_MS:
            return False
        self._idle_played = True
        return True

    def _level_up(self):
        sound.play("ui/level_up")
        self.level += 1

        self.health     += constants.XP_HP_BONUS_PER_LEVEL
        self.max_health += constants.XP_HP_BONUS_PER_LEVEL

        if self._hud is not None:
            self._hud.notify_levelup(self.level)