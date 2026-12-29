"""Egne bokser mot vegger (wall_rect) og mot kuler og slag (hurt_rect). rect er hele bildet."""
import pygame
import pytest

from src.character_data import CHARACTERS
from src.components.bullet import Bullet
from src.components.gun import EnemyCast, MachineGun, MachinePistol, Pistol, Shotgun, SniperRifle
from src.core import constants
from src.core.world import World
from src.entities import ENEMY_TYPES
from src.entities.player import Player
from src.entities.enemies.boss_enemies import WardenBoss
from src.entities.enemies.elite_enemies import CasterEnemy
from src.entities.enemies.enemy_types import MarksmanEnemy
from src.view.asset_manager import assets
from fakes import OpenRoom, set_ticks

T = constants.TILE_SIZE
DT = 16
ENEMIES = [c for c in dict.fromkeys(ENEMY_TYPES.values()) if hasattr(c, "width")]
SMALL = [c for c in ENEMIES if c is not WardenBoss]


class _Corridor(OpenRoom):
    """Alt er vegg unntatt rad 5 og kolonne 5."""
    def is_blocked(self, gx, gy):
        return gx != 5 and gy != 5


def _corridor_walls():
    room = _Corridor()
    return [pygame.Rect(x * T, y * T, T, T) for x in range(11) for y in range(11) if room.is_blocked(x, y)]


def _bullet(pos, team="enemy", direction=(1, 0)):
    return Bullet(pos, pygame.Vector2(direction), 1, 10, 5, (0, 0, 0), 900, team, 0)


@pytest.mark.parametrize("cls", SMALL, ids=lambda c: c.__name__)
def test_every_enemy_fits_in_a_corridor_one_tile_wide(cls):
    enemy, walls = cls(0, 0), _corridor_walls()
    for tile in ((5, 5), (5, 8), (8, 5)):
        enemy.place_in_tile(*tile)
        assert not enemy.check_collision(walls)
        assert enemy._grid_pos() == tile
    enemy.place_in_tile(5, 5)
    assert enemy._body_path_clear(_Corridor(), enemy.pos, enemy._center_of_tile(9, 5))
    assert enemy._body_path_clear(_Corridor(), enemy.pos, enemy._center_of_tile(5, 1))


@pytest.mark.parametrize("cls", ENEMIES, ids=lambda c: c.__name__)
def test_center_is_never_inside_the_wall_above_or_below(cls):
    """Ellers tror stifinningen og siktlinja at figuren står i en veggrute."""
    enemy = cls(0, 0)
    assert enemy.wall_rect.top < enemy.rect.centery < enemy.wall_rect.bottom
    assert enemy.wall_rect.bottom == enemy.rect.bottom


@pytest.mark.parametrize("index", range(len(CHARACTERS)), ids=[c["name"] for c in CHARACTERS])
def test_player_fits_through_doorways_and_can_shoot_along_the_wall_above(index):
    player = Player(index)
    assert player.wall_rect.width <= T - 40 and player.wall_rect.height <= T - 20
    assert player.hurt_rect.collidepoint(player.rect.center)  # det fiendene sikter på
    for gun in (Pistol, Shotgun, MachineGun, MachinePistol, SniperRifle):
        player.gun = gun()
        for flip in (False, True):
            x, y = player._arm_offset
            _, muzzle_y = player._arm.muzzle((-x if flip else x, y), 180 if flip else 0, flip)
            top = player.rect.centery + muzzle_y - player.gun.bullet_radius
            assert top >= player.wall_rect.top, gun.__name__


def test_bullets_only_hit_the_body(monkeypatch):
    set_ticks(monkeypatch, 5000)
    world, player = World(), Player(0)
    player.rect.center = (500, 500)
    player.sync_pos_from_rect()
    world.bullets = [_bullet((player.rect.left + 8, 500))]  # lufta rundt figuren
    world.update(1, player, [])
    assert player.health == player.max_health
    world.bullets = [_bullet((player.hurt_rect.left + 2, 500))]
    world.update(1, player, [])
    assert player.health < player.max_health


def test_hurt_box_is_mirrored_with_the_sprite():
    enemy = MarksmanEnemy(0, 0)  # står til siden i bildet
    enemy.facing_left = False
    right = enemy.hurt_rect.centerx - enemy.rect.centerx
    enemy.facing_left = True
    assert right != 0 and enemy.hurt_rect.centerx - enemy.rect.centerx == -right


@pytest.mark.parametrize("cls", ENEMIES, ids=lambda c: c.__name__)
def test_hurt_box_follows_the_drawn_body(cls):
    pygame.display.set_mode((1, 1))
    assets._missing.clear()
    enemy = cls(0, 0)
    canvas = enemy._sprite_rect()
    image = assets.get(enemy.sprite._animations["idle"][0])
    k = canvas.width / image.get_width()
    b = image.get_bounding_rect()
    body = pygame.Rect(canvas.x + b.x * k, canvas.y + b.y * k, b.w * k, b.h * k)
    overlap = enemy.hurt_rect.clip(body)
    area = lambda r: r.width * r.height
    assert area(overlap) >= 0.7 * area(enemy.hurt_rect)
    assert area(overlap) >= 0.55 * area(body)


def test_muzzle_inside_a_wall_moves_the_bullet_back_to_the_body(monkeypatch):
    set_ticks(monkeypatch, 5000)
    world, player = World(), Player(0)
    player.rect.center = (500, 500)
    player.sync_pos_from_rect()
    world.obstacles = [pygame.Rect(player.wall_rect.right, 0, T, 1000)]
    down = _bullet((player.wall_rect.right + 5, 540), "player", (0, 1))
    free = _bullet((480, 540), "player", (0, 1))
    world.add_bullets([down, free], player.rect.center)
    assert free.pos == (480, 540)
    world.update(DT, player, world.obstacles)
    assert down.alive and down in world.bullets


def test_sparks_survive_when_the_caster_hugs_a_wall():
    world = World()
    caster = CasterEnemy(500, 500)
    world.obstacles = [pygame.Rect(caster.wall_rect.right, 0, T, 1500)]
    sparks = EnemyCast()._fire(caster._shoulder_world(), pygame.Vector2(0, 1))
    world._pull_out_of_walls(sparks, caster.rect.center)
    assert all(s.rect.collidelist(world.obstacles) == -1 for s in sparks)


@pytest.mark.parametrize("cls", [c for c in SMALL if c.__name__ in
                                 ("SwarmEnemy", "FastEnemy", "ScoutEnemy", "SlowEnemy", "TankEnemy", "AssassinEnemy")],
                         ids=lambda c: c.__name__)
@pytest.mark.parametrize("start", [(300, 0), (-300, 0), (0, 300), (0, -300)])
def test_melee_enemies_still_reach_a_standing_player(cls, start, monkeypatch):
    """Dyttingen bort fra spilleren må ikke holde dem utenfor rekkevidde nå som boksene er mindre."""
    monkeypatch.setattr(cls, "stat_spread", 0)
    world, player = World(), Player(0)
    world.current_room = OpenRoom()
    player.rect.center = (2000, 2000)
    player.sync_pos_from_rect()
    enemy = world.add_enemy(0, 0, enemy_type=cls)
    enemy.pos.update(2000 + start[0], 2000 + start[1])
    enemy._sync_rect_from_pos()
    enemy.state = "chase"
    for i in range(400):
        set_ticks(monkeypatch, 5000 + i * DT)
        world.update(DT, player, [])
        if player.health < player.max_health:
            return
    pytest.fail("traff aldri")
