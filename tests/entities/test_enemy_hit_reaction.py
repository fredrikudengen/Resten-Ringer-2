import pygame
from pygame.math import Vector2

from core import constants
from components.bullet import Bullet
from entities.enemies.boss_enemies import WardenBoss
from entities.enemies.elite_enemies import AssassinEnemy, CasterEnemy, ScoutEnemy, SlowEnemy, TankEnemy
from entities.enemies.enemy import Enemy
from entities.enemies.enemy_types import FastEnemy, MarksmanEnemy, ShooterEnemy, SwarmEnemy
from view.sprite import Sprite
from fakes import set_ticks, OpenRoom, FakePlayer

DT = 16


class _TestEnemy(Enemy):
    name              = "test_enemy"
    speed             = 300
    health            = 100
    damage            = 5
    attack_cooldown   = 500
    knockback_strength= 6
    color             = (255, 0, 255)
    width             = 32
    height            = 32
    accel_time_ms     = 0
    dir_noise_deg     = 0
    flinch_ms         = 120


def _make(monkeypatch, now=1000):
    set_ticks(monkeypatch, now)
    return _TestEnemy(500, 500)


def _after_flash(monkeypatch, start=1000):
    """Hopp forbi det hvite blinket, til hurt-visuellen."""
    set_ticks(monkeypatch, start + constants.ENEMY_HIT_FLASH_MS)


def _hit_from_left(enemy, strength=4):
    source = pygame.Rect(0, 0, 8, 8)
    source.center = (enemy.rect.centerx - 20, enemy.rect.centery)
    enemy.on_hit(source, strength)


def test_on_hit_sets_hit_and_applies_knockback_away_from_source(monkeypatch):
    enemy = _make(monkeypatch)
    _hit_from_left(enemy, strength=4)

    assert enemy.hit
    assert enemy.knockback_velocity.x > 0
    assert enemy.knockback_velocity.length() == 4


def test_knockback_taken_mult_scales_weapon_knockback(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.knockback_taken_mult = 0.5
    _hit_from_left(enemy, strength=4)

    assert enemy.knockback_velocity.length() == 2


def test_on_hit_stops_enemy_and_flinches(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.velocity.update(enemy.speed, 0)

    _hit_from_left(enemy)

    assert enemy.velocity.length() == 0
    assert enemy._flinching()
    assert enemy._hurt()


def test_flinching_enemy_does_not_steer_towards_target(monkeypatch):
    enemy = _make(monkeypatch)
    _hit_from_left(enemy)

    set_ticks(monkeypatch, 1000 + 50)
    enemy._move_towards((enemy.pos.x + 1000, enemy.pos.y), [], DT)

    assert enemy.velocity.length() == 0


def test_flinch_ends_after_flinch_ms(monkeypatch):
    enemy = _make(monkeypatch)
    _hit_from_left(enemy)

    set_ticks(monkeypatch, 1000 + enemy.flinch_ms)
    assert not enemy._flinching()

    enemy._move_towards((enemy.pos.x + 1000, enemy.pos.y), [], DT)
    assert enemy.velocity.x > 0


def test_flinch_has_cooldown_against_stunlock(monkeypatch):
    enemy = _make(monkeypatch)
    _hit_from_left(enemy)

    # Nytt treff rett etter at stoppet er over, men innenfor cooldown
    t = 1000 + enemy.flinch_ms + 10
    set_ticks(monkeypatch, t)
    enemy.velocity.update(enemy.speed, 0)
    _hit_from_left(enemy)

    assert not enemy._flinching()
    assert enemy.velocity.x == enemy.speed  # ikke stoppet
    assert enemy._hurt()                    # men viser fortsatt treff
    assert enemy.knockback_velocity.length() > 0

    # Etter cooldown kan den flinche igjen
    set_ticks(monkeypatch, 1000 + enemy.flinch_ms + constants.ENEMY_FLINCH_COOLDOWN_MS)
    _hit_from_left(enemy)
    assert enemy._flinching()


def test_zero_flinch_ms_only_shows_hurt(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.flinch_ms = 0
    enemy.velocity.update(enemy.speed, 0)

    _hit_from_left(enemy)

    assert not enemy._flinching()
    assert enemy.velocity.x == enemy.speed
    assert enemy._hurt()


def test_is_moving_false_while_flinching(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.state = "chase"
    assert enemy._is_moving()

    _hit_from_left(enemy)
    assert not enemy._is_moving()


def test_hurt_visual_uses_tint_without_hurt_frame(monkeypatch):
    enemy = _make(monkeypatch)
    assert enemy._hurt_visual("idle") == ("idle", None)

    _hit_from_left(enemy)
    _after_flash(monkeypatch)
    assert enemy._hurt_visual("idle") == ("idle", constants.ENEMY_HURT_TINT)


def test_hurt_visual_uses_hurt_frame_and_tint_together(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.sprite = Sprite(frames={"idle": "x", "hurt": "y"}, base_size=(32, 32))

    _hit_from_left(enemy)
    _after_flash(monkeypatch)
    assert enemy._hurt_visual("idle") == ("hurt", constants.ENEMY_HURT_TINT)


def test_tint_lasts_flinch_ms_and_hurt_frame_its_own_time(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.sprite = Sprite(frames={"idle": "x", "hurt": "y"}, base_size=(32, 32))
    _hit_from_left(enemy)

    set_ticks(monkeypatch, 1000 + enemy.flinch_ms - 1)
    assert enemy._hurt_visual("idle") == ("hurt", constants.ENEMY_HURT_TINT)
    set_ticks(monkeypatch, 1000 + constants.ENEMY_HURT_FRAME_MS - 1)
    assert enemy._hurt_visual("idle") == ("hurt", None)
    set_ticks(monkeypatch, 1000 + constants.ENEMY_HURT_FRAME_MS)
    assert enemy._hurt_visual("idle") == ("idle", None)


def test_hurt_visual_shown_on_every_hit_even_during_flinch_cooldown(monkeypatch):
    enemy = _make(monkeypatch)
    _hit_from_left(enemy)

    t = 1000 + enemy.flinch_ms + 10  # stoppet er over, men cooldown gjelder
    set_ticks(monkeypatch, t)
    _hit_from_left(enemy)

    assert not enemy._flinching()
    set_ticks(monkeypatch, t + enemy.flinch_ms - 1)
    assert enemy._hurt()


def test_hurt_visual_without_flinch_uses_flash_duration(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.flinch_ms = 0
    _hit_from_left(enemy)

    set_ticks(monkeypatch, 1000 + constants.ENEMY_HURT_FLASH_MS - 1)
    assert enemy._hurt()
    set_ticks(monkeypatch, 1000 + constants.ENEMY_HURT_FLASH_MS)
    assert not enemy._hurt()


def test_all_enemy_types_have_hurt_frame(monkeypatch):
    set_ticks(monkeypatch, 1000)

    for cls in (FastEnemy, SwarmEnemy, ShooterEnemy, MarksmanEnemy, ScoutEnemy,
                AssassinEnemy, SlowEnemy, CasterEnemy, TankEnemy, WardenBoss):
        assert cls(500, 500).sprite.has_frame("hurt"), cls.__name__


def test_enemy_does_not_turn_around_when_knocked_back(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.detection_radius = 10_000
    enemy.state = "chase"
    enemy.accel_time_ms = 250
    player = FakePlayer((enemy.rect.centerx + 400, enemy.rect.centery), invincible=True)
    room = OpenRoom()

    # Gå mot spilleren (til høyre) en stund
    for _ in range(20):
        enemy.move(player, [], room, DT)
    assert enemy.facing_left is False

    # Treff forfra med kraftig knockback mot venstre
    source = pygame.Rect(0, 0, 8, 8)
    source.center = (enemy.rect.centerx + 20, enemy.rect.centery)
    enemy.on_hit(source, 20)

    for i in range(10):
        set_ticks(monkeypatch, 1000 + i * DT)
        start_x = enemy.pos.x
        enemy.move(player, [], room, DT)
        assert enemy.facing_left is False, f"snudde seg i frame {i}"
    assert enemy.pos.x < start_x + 1  # ble faktisk dyttet bakover / sto i ro


def test_elite_melee_enemies_turn_towards_movement(monkeypatch):
    set_ticks(monkeypatch, 1000)
    room = OpenRoom()

    for cls in (AssassinEnemy, SlowEnemy, TankEnemy):
        enemy = cls(2000, 500)
        enemy.state = "chase"
        enemy.detection_radius = 10_000
        enemy.dir_noise_deg = 0
        player = FakePlayer((enemy.rect.centerx - 600, enemy.rect.centery), invincible=True)  # til venstre

        for _ in range(20):
            enemy.move(player, [], room, DT)

        assert enemy.facing_left is True, cls.__name__


def test_update_facing_follows_own_velocity_with_deadzone(monkeypatch):
    enemy = _make(monkeypatch)

    enemy.velocity.update(-100, 0)
    enemy._update_facing()
    assert enemy.facing_left is True

    enemy.velocity.update(2, 0)  # innenfor dødsonen – beholder retning
    enemy._update_facing()
    assert enemy.facing_left is True

    enemy.velocity.update(100, 0)
    enemy._update_facing()
    assert enemy.facing_left is False


def test_bullet_damage_enemy_triggers_hit_reaction(monkeypatch):
    enemy = _make(monkeypatch)
    bullet = Bullet(
        pos=(enemy.rect.centerx - 20, enemy.rect.centery),
        direction=Vector2(1, 0),
        speed=500, damage=10, radius=4, color=(255, 255, 255),
        max_range=1000, team="player", knockback_strength=3,
    )

    bullet.damage_enemy(enemy)

    assert enemy.health == 90
    assert enemy.hit
    assert enemy._flinching()
    assert enemy.knockback_velocity.x > 0
    assert not bullet.alive


def test_hurt_frame_does_not_hide_windup_but_tint_still_shows(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.sprite = Sprite(frames={"idle": "x", "windup": "w", "strike": "s", "hurt": "y"},
                          base_size=(32, 32))
    _hit_from_left(enemy)
    _after_flash(monkeypatch)

    assert enemy._hurt_visual("windup") == ("windup", constants.ENEMY_HURT_TINT)
    assert enemy._hurt_visual("strike") == ("strike", constants.ENEMY_HURT_TINT)


def test_hurt_frame_replaces_walk(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.sprite = Sprite(frames={"idle": "x", "walk": ["a", "b"], "hurt": "y"},
                          base_size=(32, 32))
    _hit_from_left(enemy)
    _after_flash(monkeypatch)

    assert enemy._hurt_visual("walk") == ("hurt", constants.ENEMY_HURT_TINT)


def test_boss_windup_survives_a_hit(monkeypatch):
    set_ticks(monkeypatch, 1000)
    boss = WardenBoss(500, 500)
    boss.sprite = Sprite(frames={"idle": "x", "windup": "w", "strike": "s", "hurt": "y"},
                         base_size=(32, 32))
    boss.state = "lunge_windup"
    _hit_from_left(boss)
    _after_flash(monkeypatch)

    assert boss._hurt_visual(boss._visual_frame())[0] == "windup"


# ---- hvitt blink ----

def test_hit_flashes_white_before_the_hurt_frame(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.sprite = Sprite(frames={"idle": "x", "hurt": "y"}, base_size=(32, 32))
    _hit_from_left(enemy)

    assert enemy._hurt_visual("idle") == ("idle", constants.WHITE)
    set_ticks(monkeypatch, 1000 + constants.ENEMY_HIT_FLASH_MS - 1)
    assert enemy._hurt_visual("idle") == ("idle", constants.WHITE)
    set_ticks(monkeypatch, 1000 + constants.ENEMY_HIT_FLASH_MS)
    assert enemy._hurt_visual("idle") == ("hurt", constants.ENEMY_HURT_TINT)


def test_flash_is_shorter_than_the_hurt_visual_for_every_enemy():
    for cls in (FastEnemy, SwarmEnemy, ShooterEnemy, MarksmanEnemy, ScoutEnemy,
                AssassinEnemy, SlowEnemy, CasterEnemy, TankEnemy, WardenBoss):
        hurt_ms = cls.flinch_ms or constants.ENEMY_HURT_FLASH_MS
        assert constants.ENEMY_HIT_FLASH_MS < hurt_ms, cls.__name__


def test_rapid_hits_do_not_strobe_but_still_tint(monkeypatch):
    enemy = _make(monkeypatch)
    flashes = 0
    for t in range(1000, 2000, 100):  # maskingevær: et treff hvert 100. ms i ett sekund
        set_ticks(monkeypatch, t)
        _hit_from_left(enemy)
        tint = enemy._hurt_visual("idle")[1]
        assert tint in (constants.WHITE, constants.ENEMY_HURT_TINT)
        flashes += tint == constants.WHITE
    assert 1 <= flashes <= 3


def test_flash_draws_a_fully_white_silhouette_for_basic_ranged_and_boss(monkeypatch):
    from core.camera import Camera
    set_ticks(monkeypatch, 1000)
    pygame.display.set_mode((1, 1))
    for cls in (TankEnemy, ShooterEnemy, WardenBoss):
        enemy = cls(300, 300)
        enemy._draw_healthbar = lambda *a: None
        enemy._draw_boss_hud = lambda *a: None
        _hit_from_left(enemy)

        screen = pygame.Surface((800, 800), pygame.SRCALPHA)
        enemy.draw(screen, Camera(800, 800))
        colors = {tuple(screen.get_at((x, y)))[:3] for x in range(0, 800, 4) for y in range(0, 800, 4)
                  if screen.get_at((x, y)).a == 255}
        assert colors == {(255, 255, 255)}, cls.__name__


def test_hurt_frame_has_cooldown_under_continuous_fire(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.sprite = Sprite(frames={"idle": "x", "hurt": "y"}, base_size=(32, 32))
    hurt_at, tinted = [], 0
    for ms in range(0, 1200, 10):
        set_ticks(monkeypatch, 1000 + ms)
        if ms % 50 == 0:  # raskere enn alle våpnene
            _hit_from_left(enemy)
        frame, tint = enemy._hurt_visual("idle")
        tinted += tint is not None
        if frame == "hurt":
            hurt_at.append(ms)
    assert tinted == 120  # blink eller tint hele veien
    # Vises i starten av hver cooldown-periode (etter det hvite blinket), og aldri lenger enn 150 ms
    assert {ms // constants.ENEMY_HURT_FRAME_COOLDOWN_MS for ms in hurt_at} == {0, 1, 2}
    assert all(ms % constants.ENEMY_HURT_FRAME_COOLDOWN_MS < constants.ENEMY_HURT_FRAME_MS for ms in hurt_at)


def test_hurt_frame_can_show_again_after_the_cooldown(monkeypatch):
    enemy = _make(monkeypatch)
    enemy.sprite = Sprite(frames={"idle": "x", "hurt": "y"}, base_size=(32, 32))
    _hit_from_left(enemy)
    again = 1000 + constants.ENEMY_HURT_FRAME_COOLDOWN_MS
    for hit_at, expected in ((again - 1, "idle"), (again, "hurt")):
        set_ticks(monkeypatch, hit_at)
        _hit_from_left(enemy)
        enemy._flash_until = 0
        assert enemy._hurt_visual("idle")[0] == expected
