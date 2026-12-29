import pygame

from components.gun import EnemyCast, MachineGun, MachinePistol, Pistol, Shotgun, SniperRifle
from fakes import set_ticks

# Guns compare pygame.time.get_ticks() against an internal "last event"
# timestamp that starts at 0, so tests start the clock well past 0 to
# mirror how the game actually runs (ticks are already large by the time
# gameplay starts).
BASE_TICK = 100_000


def test_can_shoot_true_initially_then_false_until_fire_rate_elapses(monkeypatch):
    set_ticks(monkeypatch, BASE_TICK)
    gun = Pistol()

    assert gun.can_shoot() is True

    bullets = gun.shoot((0, 0), pygame.math.Vector2(1, 0))
    assert len(bullets) == 1
    assert gun.can_shoot() is False

    set_ticks(monkeypatch, BASE_TICK + gun.fire_rate_ms - 1)
    assert gun.can_shoot() is False

    set_ticks(monkeypatch, BASE_TICK + gun.fire_rate_ms)
    assert gun.can_shoot() is True


def test_shooting_depletes_ammo_and_auto_starts_reload_at_zero(monkeypatch):
    set_ticks(monkeypatch, BASE_TICK)
    gun = Pistol()
    assert gun.current_ammo == gun.max_ammo

    for i in range(gun.max_ammo):
        set_ticks(monkeypatch, BASE_TICK + i * gun.fire_rate_ms)
        gun.shoot((0, 0), pygame.math.Vector2(1, 0))

    assert gun.current_ammo == 0
    assert gun.is_reloading is True


def test_update_reload_restores_ammo_only_after_reload_time_elapses(monkeypatch):
    set_ticks(monkeypatch, BASE_TICK)
    gun = Pistol()
    gun.current_ammo = 0
    gun.start_reload()
    assert gun.is_reloading is True

    set_ticks(monkeypatch, BASE_TICK + gun.reload_time_ms - 1)
    gun.update_reload()
    assert gun.is_reloading is True
    assert gun.current_ammo == 0

    set_ticks(monkeypatch, BASE_TICK + gun.reload_time_ms)
    gun.update_reload()
    assert gun.is_reloading is False
    assert gun.current_ammo == gun.max_ammo


def test_reload_progress_reports_full_when_idle_and_clamped_while_reloading(monkeypatch):
    set_ticks(monkeypatch, BASE_TICK)
    gun = Pistol()
    assert gun.reload_progress() == 1.0

    gun.current_ammo = 0
    gun.start_reload()
    assert gun.reload_progress() == 0.0

    set_ticks(monkeypatch, BASE_TICK + gun.reload_time_ms // 2)
    mid = gun.reload_progress()
    assert 0.0 < mid < 1.0

    set_ticks(monkeypatch, BASE_TICK + gun.reload_time_ms * 10)
    assert gun.reload_progress() == 1.0


def test_shotgun_fires_multiple_pellets_per_shot(monkeypatch):
    set_ticks(monkeypatch, BASE_TICK)
    gun = Shotgun()

    bullets = gun.shoot((0, 0), pygame.math.Vector2(1, 0))

    assert len(bullets) == gun.pellets


def test_sniper_rifle_shot_is_piercing(monkeypatch):
    set_ticks(monkeypatch, BASE_TICK)
    gun = SniperRifle()

    bullets = gun.shoot((0, 0), pygame.math.Vector2(1, 0))

    assert len(bullets) == 1
    assert bullets[0].piercing is True


def test_knockback_scales_with_weapon_type(monkeypatch):
    set_ticks(monkeypatch, BASE_TICK)

    assert MachineGun.knockback_strength < Pistol.knockback_strength < SniperRifle.knockback_strength

    bullet = SniperRifle().shoot((0, 0), pygame.math.Vector2(1, 0))[0]
    assert bullet.knockback_strength == SniperRifle.knockback_strength


def test_long_bullet_sprite_keeps_its_shape_without_changing_the_hitbox(monkeypatch):
    set_ticks(monkeypatch, BASE_TICK)

    class LongBullet(Pistol):
        bullet_size = (36, 9)

    bullet = LongBullet().shoot((0, 0), pygame.math.Vector2(1, 0))[0]
    assert bullet.sprite._base_size == (36, 9)
    assert bullet.rect.size == (Pistol.bullet_radius * 2, Pistol.bullet_radius * 2)


def test_bullet_sprite_defaults_to_the_radius():
    r = Pistol.bullet_radius
    assert Pistol()._bullet_sprite._base_size == (r * 2, r * 2)


def test_machine_pistol_is_faster_but_wilder_and_shorter_than_the_machine_gun():
    assert MachinePistol.fire_rate_ms < MachineGun.fire_rate_ms
    assert MachinePistol.spread > MachineGun.spread
    assert MachinePistol.max_range < MachineGun.max_range
    # Ikke bare bedre: maskingeværet gir mer skade både i magasinet og over tid
    def dps(gun):
        burst = gun.damage / gun.fire_rate_ms
        cycle = (gun.max_ammo - 1) * gun.fire_rate_ms + gun.reload_time_ms
        return burst, gun.damage * gun.max_ammo / cycle
    assert all(p < m for p, m in zip(dps(MachinePistol), dps(MachineGun)))


def test_bullet_folder_is_played_in_a_loop(monkeypatch):
    set_ticks(monkeypatch, BASE_TICK)
    gun = EnemyCast()
    bullet = gun.shoot((0, 0), pygame.math.Vector2(1, 0))[0]
    shown = []
    for i in range(4):
        set_ticks(monkeypatch, BASE_TICK + i * gun.bullet_frame_ms)
        shown.append(bullet.sprite._current_path("default"))
        bullet.sprite._last_frame_name = "default"
    assert shown == [f"bullet/caster/{i}" for i in (0, 1, 2, 0)]
    assert bullet.rect.size == (2 * gun.bullet_radius, 2 * gun.bullet_radius)


def test_single_bullet_image_still_works():
    assert Pistol()._bullet_sprite._animations["default"] == ["bullet/fredrik-pistol"]


def test_enemy_cast_is_an_even_fan_with_the_middle_spark_on_target(monkeypatch):
    set_ticks(monkeypatch, BASE_TICK)
    aim = pygame.math.Vector2(1, 0)
    bullets = EnemyCast().shoot((0, 0), aim)
    assert [round(aim.angle_to(b.direction), 3) for b in bullets] == [-20, -10, 0, 10, 20]
