import random

import pygame

from src.components.power_up import BasePowerup, POWERUP_TYPES

from src.core import constants, debug
from src.view.sound_manager import sound
from src.view.effect import DeathScene, Effect
from src.view.tileset import tileset
from src.entities import WardenBoss
from src.entities import Enemy
from src.components import Particle
from src.components.bullet import Bullet
from src.entities import ENEMY_TYPES

# Røyken når en hjelper spawner (32x32). Hjelperen vises når skyen er størst, fra frame 2.
_SMOKE_MS     = (90, 90, 140, 120, 120)
_SMOKE_FEET   = (16, 28)
_SMOKE_HIDES  = sum(_SMOKE_MS[:2])


class World:

    def __init__(self):
        self.obstacles:   list[pygame.Rect] = []
        self.enemies:     list              = []
        self.powerups:    list              = []
        self.particles:   list              = []
        self.bullets:     list[Bullet]      = []
        self.effects:     list[Effect]      = []
        self.death_scene: DeathScene | None = None  # bossens død, og liket som blir liggende
        self.leaving_companions: list     = []  # følgesvenner som flyr bort etter at eieren døde
        self.current_room = None

    # =========== PUBLIC API ===========

    @property
    def boss_is_dying(self) -> bool:
        """Dødsanimasjonen spilles: rommet regnes ikke som ryddet, og belønningen venter."""
        return self.death_scene is not None and not self.death_scene.finished

    def update(self, dt_ms, player, obstacles):

        # -- Enemies --
        for enemy in self.enemies[:]:
            if enemy.appear_in_ms > 0:
                enemy.appear_in_ms -= dt_ms
                continue

            enemy.move(player, self.obstacles, self.current_room, dt_ms)
            enemy.coast(self.obstacles, dt_ms)
            enemy.apply_separation(self.enemies, obstacles)
            enemy.apply_player_separation(player, obstacles)

            pending = getattr(enemy, 'pending_bullets', None)
            if pending:
                self._pull_out_of_walls(pending, enemy.rect.center)
                self.bullets.extend(pending)
                pending.clear()

            # Grensen for antall hjelpere eies av fienden som spawner (WardenBoss._try_spawn).
            spawns = getattr(enemy, 'pending_spawns', None)
            if spawns:
                for cls, sx, sy in spawns:
                    minion = self.add_enemy(sx, sy, enemy_type=cls)
                    minion.appear_in_ms = _SMOKE_HIDES
                    self.effects.append(Effect("effects/spawn_roeyk", _SMOKE_MS,
                                               pos=minion.rect.midbottom, anchor=_SMOKE_FEET))
                    enemy.adopt_minion(minion)
                spawns.clear()

            self.effects.extend(enemy.pending_effects)
            enemy.pending_effects.clear()

            if enemy.hit:
                sound.play("enemy/hit")
                if enemy.voice and random.random() < constants.ENEMY_VOICE_CHANCE:
                    sound.play(f"enemy/voice_{enemy.voice}")

            if enemy.companion is not None:
                enemy.companion.update(dt_ms)

            if isinstance(enemy, WardenBoss) and not enemy.alive:
                self.death_scene = enemy.death_scene()
                sound.play("enemy/die")
                for other in self.enemies:
                    self._release_companion(other)
                self.enemies.clear()
            elif not enemy.alive:
                self._spawn_hit_particles(enemy.rect.centerx, enemy.rect.centery, n=10)
                player.gain_xp(enemy.xp_reward)
                player.total_kills += 1
                for relic in player.relics:
                    relic.on_kill(player)

                sound.play("enemy/die")
                self._release_companion(enemy)
                self.enemies.remove(enemy)

            enemy.hit = False

        # -- Effekter --
        if self.death_scene is not None:
            self.death_scene.update(dt_ms)
        for effect in self.effects:
            effect.update(dt_ms)
        self.effects = [e for e in self.effects if not e.done]

        # -- Følgesvenner som flyr bort --
        self.leaving_companions = [c for c in self.leaving_companions if not c.gone]
        for companion in self.leaving_companions:
            companion.update(dt_ms)

        # -- Bullets --
        for bullet in self.bullets[:]:
            bullet.update(dt_ms, self.obstacles)

            if not bullet.alive:
                if bullet.hit_wall:
                    sound.play("bullet/wall")
                self.bullets.remove(bullet)
                continue

            for enemy in self.enemies:
                if enemy.appear_in_ms > 0:
                    continue
                if bullet.team == "player" and bullet.rect.colliderect(enemy.hurt_rect):
                    bullet.damage_enemy(enemy)
                    break

            if (bullet.team == "enemy" and
                    not player.is_invincible
                    and bullet.rect.colliderect(player.hurt_rect)):
                bullet.damage_player(player)

            if not bullet.alive and bullet in self.bullets:
                self.bullets.remove(bullet)

        # -- Powerups --
        for pu in self.powerups[:]:
            if player.rect.colliderect(pu.rect):
                pu.apply(player)
                sound.play(pu.sound_name)
                self.powerups.remove(pu)

        # -- Particles --
        for p in self.particles[:]:
            p.update(dt_ms)
            if p.timer <= 0:
                self.particles.remove(p)

        player.hit = False

    def draw(self, screen: pygame.Surface, camera):
        self.draw_terrain(screen, camera)
        self.draw_entities(screen, camera)

    def draw_terrain(self, screen: pygame.Surface, camera):
        """Tegner gulv og vegg-tiles, kun de som er innenfor kameraet."""
        if self.current_room is None:
            return

        room = self.current_room
        size = constants.TILE_SIZE
        view = camera.visible_rect()

        x0 = max(0, view.left // size)
        y0 = max(0, view.top // size)
        x1 = min(room.cols, view.right // size + 1)
        y1 = min(room.rows, view.bottom // size + 1)

        for gy in range(y0, y1):
            for gx in range(x0, x1):
                tile = room.terrain[gy][gx]
                if tile == constants.TILE_VOID:
                    continue

                dr = camera.apply(pygame.Rect(gx * size, gy * size, size, size))

                texture = tileset.get(room.tile_art[gy][gx])
                if texture is not None:
                    screen.blit(texture, dr)
                else:
                    fallback = constants.TILE_WALL_COLOR if tile == constants.TILE_WALL else constants.TILE_FLOOR_COLOR
                    pygame.draw.rect(screen, fallback, dr)

                if tile == constants.TILE_FLOOR and room.has_wall_above(gx, gy):
                    shadow = tileset.get(constants.TILE_ART_FLOOR_SHADOW)
                    if shadow is not None:
                        screen.blit(shadow, dr)

    def draw_entities(self, screen: pygame.Surface, camera):
        if self.death_scene is not None:
            self.death_scene.draw(screen, camera)

        for pu in self.powerups:
            pu.draw(screen, camera)
            debug.draw_hitbox(screen, camera, pu.rect)

        for effect in self.effects:
            if effect.is_behind:
                effect.draw(screen, camera)

        for enemy in self.enemies:
            if enemy.appear_in_ms > 0:
                continue
            enemy.draw(screen, camera)
            debug.draw_body(screen, camera, enemy)
            if enemy.companion is not None:
                enemy.companion.draw(screen, camera)

        for effect in self.effects:
            if not effect.is_behind:
                effect.draw(screen, camera)

        for bullet in self.bullets:
            bullet.draw(screen, camera)
            debug.draw_hitbox(screen, camera, bullet.rect)

        for p in self.particles:
            p.draw(screen, camera)

        for companion in self.leaving_companions:
            companion.draw(screen, camera)

    def add_bullets(self, bullets: list[Bullet], shooter_center: tuple[int, int]):
        self._pull_out_of_walls(bullets, shooter_center)
        for b in bullets:
            b.source = 'player'
        self.bullets.extend(bullets)

    def clear(self):
        self.obstacles.clear()
        self.enemies.clear()
        self.powerups.clear()
        self.particles.clear()
        self.bullets.clear()
        self.effects.clear()
        self.death_scene = None
        self.leaving_companions.clear()

    def add_obstacle(self, rect: pygame.Rect):
        self.obstacles.append(rect)

    def add_enemy(self, x, y, enemy_type=None):
        if enemy_type is None:
            enemy = Enemy(x, y)
        elif isinstance(enemy_type, str):
            enemy = self._resolve_enemy_type(enemy_type)(x, y)
        else:
            enemy = enemy_type(x, y)
        self.enemies.append(enemy)
        return enemy

    def add_powerup(self, powerup_or_x, y=None, powerup_type=None):
        if isinstance(powerup_or_x, BasePowerup):
            self.powerups.append(powerup_or_x)
            return powerup_or_x
        x = powerup_or_x
        if powerup_type is None:
            powerup = BasePowerup(x, y)
        elif isinstance(powerup_type, str):
            powerup = self._resolve_powerup_type(powerup_type)(x, y)
        else:
            powerup = powerup_type(x, y)
        self.powerups.append(powerup)
        return powerup

    # ---------- HELPERS ----------

    def _pull_out_of_walls(self, bullets: list[Bullet], shooter_center):
        """Munningen kan stikke inn i veggen skytteren står inntil. Da starter kula nærmere kroppen."""
        for bullet in bullets:
            start = bullet.pos.copy()
            for step in range(1, 9):
                if bullet.rect.collidelist(self.obstacles) == -1:
                    break
                bullet.pos = start.lerp(shooter_center, step / 8)
                bullet.rect.center = (int(bullet.pos.x), int(bullet.pos.y))

    def _release_companion(self, enemy):
        if enemy.companion is not None:
            enemy.companion.leave()
            self.leaving_companions.append(enemy.companion)
            enemy.companion = None

    def _spawn_hit_particles(self, x, y, n=5, color=constants.YELLOW):
        for _ in range(n):
            self.particles.append(Particle(x, y, color))

    def _resolve_enemy_type(self, type_name: str):
        if type_name in ENEMY_TYPES:
            return ENEMY_TYPES[type_name]
        print(f"Warning: unknown enemy type '{type_name}', falling back to Enemy")
        return ENEMY_TYPES["Enemy"]

    def _resolve_powerup_type(self, type_name: str):
        if type_name in POWERUP_TYPES:
            return POWERUP_TYPES[type_name]
        print(f"Warning: unknown powerup type '{type_name}', falling back to Powerup")
        return POWERUP_TYPES["Powerup"]
