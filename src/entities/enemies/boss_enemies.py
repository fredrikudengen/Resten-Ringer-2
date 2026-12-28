import random

import pygame

from src.entities.enemies.enemy import Enemy
from src.entities.enemies.enemy_types import FastEnemy, SwarmEnemy
from src.entities.enemies.elite_enemies import LungeMixin, WindupMeleeMixin
from src.view.fonts import font

# ===========================================================================
# BOSSER — boss_enemies.py
# ===========================================================================
#
# Bosser er sluttutfordringen på hver etasje. De har egne faser,
# spesialangrep og visuell feedback.
#
# WardenBoss — "Vokteren"
#   Fase 1 (100–50% HP): Sakte melee med lang windup + spawner SwarmEnemies
#   Fase 2 (< 50% HP):   Raskere, spawner FastEnemies, kortere spawn-intervall
#
# --- Verdier du kan justere for å endre følelsen ---
# health              : Total HP (2000 er mye, så senk for raskere kamper)
# attack_windup_ms    : Telegraph-tid i ms (lengre = lettere å dodge)
# _LUNGE_SPEED        : Hastighet under lunge-angrep
# _PHASE1_SPAWN_INTERVAL: Sekunder mellom minion-spawns i fase 1
# _MINION_CAP_PHASE1/2: Maks antall levende hjelpere (bossen selv teller ikke)
# _DAZE_DURATION_WALL : Hvor lenge bossen er svimmel etter å treffe en vegg
# ===========================================================================

class WardenBoss(LungeMixin, WindupMeleeMixin, Enemy):
    """
    Vokteren. Bruker samme lunge som Assassin og windup-slag som Tank (LungeMixin + WindupMeleeMixin),
    men vet alltid hvor spilleren er, lunger på cooldown uansett avstand og blir svimmel
    ("dazed") etter hver lunge i stedet for å jage videre med en gang.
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
    attack_range = 12100  # 110 px
    attack_cooldown = 2000
    attack_windup_ms = 1800
    knockback_strength = 50
    color = (255, 180, 20)  # deep gold
    xp_reward = 300
    width = 144
    height = 144
    is_boss = True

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
    _DAZE_DURATION = 1500

    def __init__(self, x, y):
        super().__init__(x, y)
        self.state = "chase"
        self.did_slam = False
        self._phase = 1
        self._next_spawn_at = pygame.time.get_ticks() + self._PHASE1_SPAWN_INTERVAL
        self._initial_health = self.health
        self.pending_spawns: list = []  # (klasse, x, y); World henter dem og kaller adopt_minion
        self.minions: list = []         # hjelperne World har lagt inn for bossen
        self._daze_until = 0
        self.sprite = self._load_sprite("enemy/warden")

    def move(self, player, obstacles, room, dt_ms):
        self._update_phase()
        self._try_spawn(room, pygame.time.get_ticks())
        super().move(player, obstacles, room, dt_ms)

    # ---- tilstandsmaskin (hooks fra Enemy / LungeMixin) ----

    def _react_to_hit(self, player, now):
        pass  # bossen lar seg ikke avbryte av treff

    def _sense(self, player, room) -> bool:
        return True  # vet alltid hvor spilleren er

    def _try_start_lunge(self, player, room, now):
        """Lunger så snart cooldownen er over, uansett avstand og siktlinje."""
        if self.state == "chase" and now > self._lunge_cooldown_until:
            self.state = "lunge_windup"
            self._lunge_windup_until = now + self._LUNGE_WINDUP
            self._telegraph(now, self._LUNGE_WINDUP)

    def _end_lunge(self, now, hit_wall=False):
        """Svimmel etter lungen, lengst etter en vegg. Lunge-cooldownen starter når dazen er over."""
        self.did_slam = True
        self._daze_until = now + (self._DAZE_DURATION_WALL if hit_wall else self._DAZE_DURATION)
        self._lunge_hit = False
        self.state = "dazed"

    def _update_special_state(self, player, obstacles, room, dt_ms, now, see_player):
        if self.state == "dazed":
            if self._daze_until < now:
                cooldown = self._PHASE1_LUNGE_COOLDOWN if self._phase == 1 else self._PHASE2_LUNGE_COOLDOWN
                self._lunge_cooldown_until = now + cooldown
                self.state = "chase"
        else:
            super()._update_special_state(player, obstacles, room, dt_ms, now, see_player)

    def draw(self, screen, camera):
        draw_rect = camera.apply(self.rect)
        self._draw_lunge_trail(screen, camera)
        frame, tint = self._hurt_visual(self._visual_frame())
        self.sprite.draw(screen, draw_rect, frame=frame, tint=tint)
        self._draw_healthbar(screen, camera)
        self._draw_boss_hud(screen)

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

        label = font(20, bold=True, name="Arial").render("VOKTEREN", True, (255, 220, 80))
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
        if self._phase == 1 and self.health <= self._initial_health * 0.5:
            self._phase = 2
            self.speed = 130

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
            self.pending_spawns.append(
                (minion_cls, *self._center_of_tile(*spawn_tile))
            )

        interval = self._PHASE2_SPAWN_INTERVAL if self._phase == 2 else self._PHASE1_SPAWN_INTERVAL
        self._next_spawn_at = now + interval