import random

import pygame

from src.entities.enemies.enemy import Enemy
from src.entities.enemies.enemy_types import FastEnemy, SwarmEnemy
from src.entities.enemies.elite_enemies import LungeMixin
from src.view.asset_manager import assets
from src.view.effect import DeathScene, Effect
from src.view.fonts import font
from src.view.sprite import Sprite

# ===========================================================================
# BOSSER — boss_enemies.py
# ===========================================================================
#
# Bosser er sluttutfordringen på hver etasje. De har egne faser,
# spesialangrep og visuell feedback.
#
# WardenBoss — Grunnmuren
#   Fase 1 (100–50% HP): Går mot spilleren, gjør utfall og kaller på SwarmEnemies
#   Overgang (50% HP)  : Usårbar og står stille mens overgangen spilles
#   Fase 2 (< 50% HP)  : Raskere, kaller på FastEnemies, kortere spawn-intervall
#
# --- Verdier du kan justere for å endre følelsen ---
# health              : Total HP (2000 er mye, så senk for raskere kamper)
# contact_damage      : Skade når spilleren kommer borti ham (utfallet har egen skade)
# _LUNGE_WINDUP       : Varsel før utfallet (windup-animasjonen fordeles over dette)
# _LUNGE_SPEED        : Hastighet under utfallet
# _PHASE1_SPAWN_INTERVAL: Millisekunder mellom minion-spawns i fase 1
# _MINION_CAP_PHASE1/2: Maks antall levende hjelpere (bossen selv teller ikke)
# _DAZE_DURATION_WALL : Hvor lenge bossen er svimmel etter å treffe en vegg
# ===========================================================================

_FOLDER = "enemy/warden"
_CANVAS = 64   # kildepiksler
_SCALE  = 3

# ms per frame. Alt unntatt walk, lunge og dizzy spilles én gang
_FRAME_MS = {
    "walk": 300,
    "lunge": 140,
    "strike": 400,
    "smash_recover": 400,
    "wall_hit": 200,
    "dizzy": 260,
    "wall_recover": 400,
    "overgang": [250, 250, 200, 200, 300, 250, 120, 250, 250, 250],
}
_PLAY_ONCE = {"windup", "smash_recover", "wall_hit", "overgang"}

# Effektene: punktet på effektens lerret legges på punktet på bossens lerret (vendt mot høyre)
_SMASH_MS     = (90, 120, 120, 180)
_SMASH_POINT  = (24, 19)
_SMASH_AT     = (54, 62)
_WALL_MS      = (150, 150, 150, 100)
_WALL_POINT   = (20, 18)
_WALL_AT_Y    = 26
_BIRDS_MS     = 130
_BIRDS_SIZE   = (36, 16)
_BIRDS_POINT  = (18, 15)
_BIRDS_AT     = (33, 15)


class WardenBoss(LungeMixin, Enemy):
    """
    Grunnmuren. Vet alltid hvor spilleren er, gjør utfall på cooldown uansett avstand og blir
    stående ("dazed") etterpå: kort etter et smell i gulvet, lenge etter en vegg.
    Skader også ved berøring. Går gjennom "transition" på vei til fase 2.

    Treffboksen (width/height) følger den synlige kroppen; spriten er 192x192 med føttene på bunnen.
    """
    name = "warden_boss"
    voice = "heavy"
    speed = 100
    accel_time_ms = 500
    flinch_ms     = 0
    knockback_taken_mult = 0
    stat_spread = 0  # bossen skal være forutsigbar
    health = 2000
    damage = 55
    knockback_strength = 50
    contact_damage = 20
    contact_knockback = 16
    attack_cooldown = 800  # mellom hver gang berøring skader
    color = (255, 180, 20)  # deep gold
    xp_reward = 300
    width = 52 * _SCALE
    height = 47 * _SCALE
    wall_box = (width, height)  # rect er alt tilpasset kroppen (tegnes med _sprite_rect)
    is_boss = True
    _HURT_REPLACES = ()  # ingen egen hurt-tegning ennå, og idle ville stoppet gangen ved hvert treff

    _PHASE1_SPAWN_INTERVAL = 6000
    _PHASE2_SPAWN_INTERVAL = 5000
    _MINION_CAP_PHASE1 = 6  # levende hjelpere samtidig; bossen telles ikke
    _MINION_CAP_PHASE2 = 9
    _SPAWN_RETRY_MS = 1000  # ny sjekk når grensen er nådd
    _LUNGE_WINDUP = 1500
    _LUNGE_SPEED = 700
    _LUNGE_MAX_DIST = 1200
    _LUNGE_DAMAGE_MULT = 1.5
    _PHASE1_LUNGE_COOLDOWN = 8000
    _PHASE2_LUNGE_COOLDOWN = 6000
    _DAZE_DURATION_WALL = 3000
    _DAZE_DURATION = 1200  # strike + smash_recover/0–1
    _WALL_KNOCKBACK_PX = 60
    _WALL_KNOCKBACK_MS = 400  # wall_hit/0–1
    _TRANSITION_MS = sum(_FRAME_MS["overgang"])

    def __init__(self, x, y):
        super().__init__(x, y)
        self.state = "chase"
        self.did_slam = False
        self._phase = 1
        self._next_spawn_at = pygame.time.get_ticks() + self._PHASE1_SPAWN_INTERVAL
        self._initial_health = self.health
        self.pending_spawns: list = []  # (klasse, x, y); World henter dem og kaller adopt_minion
        self.minions: list = []         # hjelperne World har lagt inn for bossen
        self._daze_started = 0
        self._daze_until = 0
        self._wall_normal: pygame.Vector2 | None = None  # bort fra veggen han traff; None = smell i gulvet
        self._wall_pushed = 0.0
        self._transition_until = 0
        self.sprite = self._phase_sprite(_FOLDER)
        birds = assets.animations(f"{_FOLDER}/fx").get("svimmel", [])
        self._birds = Sprite(frames={"svimmel": birds} if birds else {}, default_duration=_BIRDS_MS,
                             base_size=(_BIRDS_SIZE[0] * _SCALE, _BIRDS_SIZE[1] * _SCALE))

    def _phase_sprite(self, folder):
        windup_frames = len(assets.animations(folder).get("windup", [None]))
        return self._load_sprite(folder, size=(_CANVAS * _SCALE, _CANVAS * _SCALE), play_once=_PLAY_ONCE,
                                 frame_durations={**_FRAME_MS, "windup": self._LUNGE_WINDUP // windup_frames})

    @property
    def is_invulnerable(self) -> bool:
        return self.state == "transition"

    def move(self, player, obstacles, room, dt_ms):
        now = pygame.time.get_ticks()
        self._update_phase()
        if self.state != "transition":
            self._try_spawn(room, now)
        super().move(player, obstacles, room, dt_ms)
        self._touch(player, now)

    def _touch(self, player, now):
        """Skad spilleren ved berøring. Under utfallet gjelder utfallets egen skade."""
        if not self.alive or self.state == "lunge" or now < self.attack_cooldown_until:
            return
        if self.hurt_rect.colliderect(player.hurt_rect):
            player.take_damage(self.contact_damage, self.rect, self.contact_knockback)
            self.attack_cooldown_until = now + self.attack_cooldown

    def _damage_player(self, player, amount):
        """Utfallet traff. Berøring skader ikke igjen før attack_cooldown er over."""
        super()._damage_player(player, amount)
        self.attack_cooldown_until = pygame.time.get_ticks() + self.attack_cooldown

    def apply_separation(self, others, obstacles):
        if self.state == "chase":  # hjelperne skal ikke dytte ham mens han står stille
            super().apply_separation(others, obstacles)

    # ---- tilstandsmaskin (hooks fra Enemy / LungeMixin) ----

    def _react_to_hit(self, player, now):
        pass  # bossen lar seg ikke avbryte av treff

    def _sense(self, player, room) -> bool:
        return True  # vet alltid hvor spilleren er

    def _chase(self, player, obstacles, room, dt_ms, now):
        self._move_towards(player.rect.center, obstacles, dt_ms)

    def _try_start_lunge(self, player, room, now):
        """Gjør utfall så snart cooldownen er over, uansett avstand og siktlinje."""
        if self.state == "chase" and now > self._lunge_cooldown_until:
            self.state = "lunge_windup"
            self.facing_left = player.rect.centerx < self.rect.centerx
            self._lunge_windup_until = now + self._LUNGE_WINDUP
            self._telegraph(now, self._LUNGE_WINDUP)

    def _end_lunge(self, now, hit_wall=False):
        """Svimmel etter utfallet, lengst etter en vegg. Cooldownen starter når han er klar igjen."""
        self.did_slam = True
        self._daze_started = now
        self._daze_until = now + (self._DAZE_DURATION_WALL if hit_wall else self._DAZE_DURATION)
        self._lunge_hit = False
        self.state = "dazed"
        self._wall_pushed = 0.0
        if hit_wall:
            self._wall_normal = self._hit_wall_normal()
            self.pending_effects.append(self._wall_effect(self._wall_normal))
        else:
            self._wall_normal = None
            self.pending_effects.append(Effect(f"{_FOLDER}/fx/smell", _SMASH_MS, pos=self._canvas_point(*_SMASH_AT),
                                               anchor=_SMASH_POINT, flip_x=self.facing_left, behind=(0,)))

    def _update_special_state(self, player, obstacles, room, dt_ms, now, see_player):
        if self.state == "dazed":
            if self._wall_normal is not None:
                self._bounce_off_wall(obstacles, dt_ms, now)
            if self._daze_until < now:
                cooldown = self._PHASE1_LUNGE_COOLDOWN if self._phase == 1 else self._PHASE2_LUNGE_COOLDOWN
                self._lunge_cooldown_until = now + cooldown
                self.state = "chase"
        elif self.state == "transition" and now >= self._transition_until:
            self.sprite = self._phase_sprite(f"{_FOLDER}/fase2")
            self.state = "chase"

    def death_scene(self) -> DeathScene:
        """World spiller den når han er død. Tegnet bare i fase 2-klærne."""
        return DeathScene(f"{_FOLDER}/fase2", self._sprite_rect(), self.facing_left)

    # ---- veggtreff ----

    def _hit_wall_normal(self) -> pygame.Vector2:
        """Enhetsvektor bort fra veggen utfallet stoppet mot."""
        if self._lunge_blocked_axis == "x":
            return pygame.Vector2(-1 if self._lunge_direction.x > 0 else 1, 0)
        return pygame.Vector2(0, -1 if self._lunge_direction.y > 0 else 1)

    def _wall_effect(self, normal) -> Effect:
        """Sprekken er tegnet for en vegg til høyre: speiles til venstre, roteres for vegg over/under."""
        flip, angle = False, 0
        wall = self._lunge_blocked_by  # utfallet stopper noen piksler før, så bruk veggens egen kant
        if normal.x:
            flip = normal.x > 0
            pos = (wall.right if flip else wall.left, self._canvas_point(0, _WALL_AT_Y)[1])
        else:
            angle = -90 if normal.y < 0 else 90
            pos = (self.rect.centerx, wall.top if normal.y < 0 else wall.bottom)
        return Effect(f"{_FOLDER}/fx/veggtreff", _WALL_MS, pos=pos, anchor=_WALL_POINT, flip_x=flip, angle=angle)

    def _bounce_off_wall(self, obstacles, dt_ms, now):
        """Slås _WALL_KNOCKBACK_PX bakover: raskt først, så bremser han."""
        progress = min(1.0, (now - self._daze_started) / self._WALL_KNOCKBACK_MS)
        target = self._WALL_KNOCKBACK_PX * (1 - (1 - progress) ** 2)
        step = target - self._wall_pushed
        if step <= 0 or dt_ms <= 0:
            return
        self._wall_pushed = target
        velocity = self._wall_normal * step * 1000 / dt_ms
        self._slide_move(velocity.x, velocity.y, dt_ms, obstacles)

    # ---- tegning ----

    def _sprite_rect(self) -> pygame.Rect:
        rect = pygame.Rect(0, 0, _CANVAS * _SCALE, _CANVAS * _SCALE)
        rect.midbottom = self.rect.midbottom
        return rect

    def _canvas_point(self, x, y) -> tuple[int, int]:
        """Punkt på bossens lerret (kildepiksler, vendt mot høyre) → verden."""
        rect = self._sprite_rect()
        if self.facing_left:
            x = _CANVAS - x
        return rect.x + x * _SCALE, rect.y + y * _SCALE

    def _sprite_frame(self) -> str:
        if self.state == "lunge_windup":
            return "windup"
        if self.state == "lunge":
            return "lunge"
        if self.state == "transition":
            return "overgang"
        if self.state == "dazed":
            now = pygame.time.get_ticks()
            if self._wall_normal is None:
                return "strike" if now - self._daze_started < _FRAME_MS["strike"] else "smash_recover"
            if now - self._daze_started < self._WALL_KNOCKBACK_MS:
                return "wall_hit"
            return "dizzy" if self._daze_until - now > _FRAME_MS["wall_recover"] else "wall_recover"
        return super()._sprite_frame()

    def draw(self, screen, camera):
        self._draw_lunge_trail(screen, camera)
        frame, tint = self._hurt_visual(self._visual_frame())
        self.sprite.draw(screen, camera.apply(self._sprite_rect()), frame=frame, tint=tint, flip_x=self.facing_left)
        if frame == "dizzy":
            self._draw_birds(screen, camera)
        self._draw_healthbar(screen, camera)
        self._draw_boss_hud(screen)

    def _draw_birds(self, screen, camera):
        if not self._birds.has_frame("svimmel"):
            return
        x, y = self._canvas_point(*_BIRDS_AT)
        rect = pygame.Rect(0, 0, _BIRDS_SIZE[0] * _SCALE, _BIRDS_SIZE[1] * _SCALE)
        rect.topleft = (x - _BIRDS_POINT[0] * _SCALE, y - _BIRDS_POINT[1] * _SCALE)  # punktet er midt på, så speiling endrer ikke dette
        self._birds.draw(screen, camera.apply(rect), frame="svimmel", flip_x=self.facing_left)

    def _draw_boss_hud(self, screen):
        sw, sh = screen.get_size()

        bar_w = int(sw * 0.6)
        bar_h = 28
        bar_x = (sw - bar_w) // 2
        bar_y = sh - 60

        ratio = max(0.0, self.health / max(1, self._initial_health))
        fill_w = int(bar_w * ratio)
        hp_color = (220, 60, 60) if self._phase == 2 else (255, 180, 20)

        panel_padding = 18
        panel = pygame.Rect(
            bar_x - panel_padding,
            bar_y - 40,
            bar_w + panel_padding * 2,
            bar_h + 56
        )
        panel_surf = pygame.Surface((panel.width, panel.height), pygame.SRCALPHA)
        panel_surf.fill((10, 10, 15, 200))
        screen.blit(panel_surf, panel.topleft)
        pygame.draw.rect(screen, (80, 70, 30), panel, 1)

        label = font(20, bold=True, name="Arial").render("GRUNNMUREN", True, (255, 220, 80))
        screen.blit(label, (bar_x, bar_y - 30))

        pygame.draw.rect(screen, (30, 30, 35), (bar_x, bar_y, bar_w, bar_h))

        if fill_w > 0:
            pygame.draw.rect(screen, hp_color, (bar_x, bar_y, fill_w, bar_h))
            highlight = pygame.Surface((fill_w, bar_h // 2), pygame.SRCALPHA)
            highlight.fill((255, 255, 255, 35))
            screen.blit(highlight, (bar_x, bar_y))

        pygame.draw.rect(screen, (180, 150, 40), (bar_x, bar_y, bar_w, bar_h), 2)

        hp_text = font(15, bold=True, name="Arial").render(f"{max(0, int(self.health))} / {self._initial_health}", True, (220, 220, 220))
        tx = bar_x + (bar_w - hp_text.get_width()) // 2
        ty = bar_y + (bar_h - hp_text.get_height()) // 2
        screen.blit(hp_text, (tx, ty))

    # ---- HELPERS ----

    def _update_phase(self):
        """Start overgangen under halv helse. Et utfall og svimmelheten etterpå får gjøre seg ferdig først."""
        if self._phase == 1 and 0 < self.health <= self._initial_health * 0.5 and self.state in ("chase", "lunge_windup"):
            self._phase = 2
            self.speed = 130
            self.velocity.update(0, 0)
            self.state = "transition"
            self._transition_until = pygame.time.get_ticks() + self._TRANSITION_MS

    def minion_cap(self) -> int:
        return self._MINION_CAP_PHASE2 if self._phase == 2 else self._MINION_CAP_PHASE1

    def adopt_minion(self, minion):
        """Kalles av World når en hjelper fra pending_spawns er lagt inn i rommet."""
        self.minions.append(minion)

    def live_minions(self) -> int:
        self.minions = [m for m in self.minions if m.alive]
        return len(self.minions)

    def _try_spawn(self, room, now):
        if now < self._next_spawn_at:
            return

        # Plass igjen under grensen: levende hjelpere + de som venter i køen.
        free = self.minion_cap() - self.live_minions() - len(self.pending_spawns)
        if free <= 0:
            self._next_spawn_at = now + self._SPAWN_RETRY_MS
            return

        count = min(random.randint(2, 3), free)
        minion_cls = FastEnemy if self._phase == 2 else SwarmEnemy
        for _ in range(count):
            spawn_tile = self._pick_random_free_tile(room, self._grid_pos(), 2)
            if spawn_tile is None:
                continue
            x, y = self._center_of_tile(*spawn_tile)  # World vil ha øverste venstre hjørne
            self.pending_spawns.append((minion_cls, x - minion_cls.width // 2, y - minion_cls.height // 2))

        interval = self._PHASE2_SPAWN_INTERVAL if self._phase == 2 else self._PHASE1_SPAWN_INTERVAL
        self._next_spawn_at = now + interval