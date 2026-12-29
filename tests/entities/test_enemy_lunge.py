import pygame

from entities.enemies.elite_enemies import AssassinEnemy
from fakes import set_ticks, OpenRoom, FakePlayer

DT = 16


def _make(cls, monkeypatch, now=1000):
    set_ticks(monkeypatch, now)
    monkeypatch.setattr(cls, "stat_spread", 0)
    enemy = cls(2000, 2000)
    enemy.state = "chase"
    enemy.dir_noise_deg = 0
    return enemy


def _player_at(enemy, dx):
    return FakePlayer((enemy.rect.centerx + dx, enemy.rect.centery))


def _run_lunge(enemy, player, monkeypatch, start=1000, frames=200):
    """Kjør move() til lungen er ferdig. Returnerer tiden da den sluttet."""
    room = OpenRoom()
    t = start
    started = False
    for _ in range(frames):
        set_ticks(monkeypatch, t)
        enemy.move(player, [], room, DT)
        if enemy.state == "lunge":
            started = True
        elif started:
            return t
        t += DT
    raise AssertionError("lungen ble aldri ferdig")


def test_lunge_starts_with_windup_when_player_in_range(monkeypatch):
    enemy = _make(AssassinEnemy, monkeypatch)
    player = _player_at(enemy, 250)

    enemy.move(player, [], OpenRoom(), DT)

    assert enemy.state == "lunge_windup"
    assert enemy._lunge_windup_until == 1000 + AssassinEnemy._LUNGE_WINDUP


def test_no_lunge_when_player_out_of_range(monkeypatch):
    enemy = _make(AssassinEnemy, monkeypatch)
    enemy.detection_radius = 10_000
    player = _player_at(enemy, 600)  # > ~575 px

    enemy.move(player, [], OpenRoom(), DT)
    assert enemy.state == "chase"


def test_enemy_stands_still_during_windup(monkeypatch):
    enemy = _make(AssassinEnemy, monkeypatch)
    player = _player_at(enemy, 250)
    enemy.move(player, [], OpenRoom(), DT)
    start = enemy.pos.copy()

    set_ticks(monkeypatch, 1000 + AssassinEnemy._LUNGE_WINDUP - 1)
    enemy.move(player, [], OpenRoom(), DT)

    assert enemy.state == "lunge_windup"
    assert enemy.pos == start


def test_lunge_damages_player_in_path_once(monkeypatch):
    enemy = _make(AssassinEnemy, monkeypatch)
    player = _player_at(enemy, 250)

    _run_lunge(enemy, player, monkeypatch)

    assert player.health == 1000 - int(enemy.damage)


def test_lunge_stops_after_max_dist_and_starts_cooldown(monkeypatch):
    enemy = _make(AssassinEnemy, monkeypatch)
    player = _player_at(enemy, 250)
    start = enemy.pos.copy()

    end_t = _run_lunge(enemy, player, monkeypatch)

    travelled = (enemy.pos - start).length()
    assert AssassinEnemy._LUNGE_MAX_DIST <= travelled <= AssassinEnemy._LUNGE_MAX_DIST + AssassinEnemy._LUNGE_SPEED * DT / 1000 + 1
    assert enemy.state == "chase"
    assert enemy._lunge_cooldown_until == end_t + AssassinEnemy._LUNGE_COOLDOWN
    assert enemy._lunge_hit is False


def test_lunge_stops_at_wall(monkeypatch):
    enemy = _make(AssassinEnemy, monkeypatch)
    player = _player_at(enemy, 250)
    wall = pygame.Rect(enemy.wall_rect.right + 100, enemy.rect.top - 200, 50, 400)
    room = OpenRoom()

    enemy.move(player, [wall], room, DT)
    set_ticks(monkeypatch, 1000 + AssassinEnemy._LUNGE_WINDUP + 1)
    enemy.move(player, [wall], room, DT)  # windup ferdig → lunge
    assert enemy.state == "lunge"

    for i in range(60):
        enemy.move(player, [wall], room, DT)
        if enemy.state != "lunge":
            break

    assert enemy.state == "chase"
    assert enemy.wall_rect.right <= wall.left


def test_no_new_lunge_during_cooldown(monkeypatch):
    enemy = _make(AssassinEnemy, monkeypatch)
    player = _player_at(enemy, 250)
    end_t = _run_lunge(enemy, player, monkeypatch)

    player.rect.center = (enemy.rect.centerx + 250, enemy.rect.centery)
    enemy.attack_cooldown_until = 10**9
    set_ticks(monkeypatch, end_t + 1)
    enemy.move(player, [], OpenRoom(), DT)
    assert enemy.state == "chase"


def test_lunge_faces_lunge_direction(monkeypatch):
    enemy = _make(AssassinEnemy, monkeypatch)
    enemy.facing_left = False
    player = _player_at(enemy, -250)

    enemy.move(player, [], OpenRoom(), DT)
    set_ticks(monkeypatch, 1000 + AssassinEnemy._LUNGE_WINDUP + 1)
    enemy.move(player, [], OpenRoom(), DT)

    assert enemy.state == "lunge"
    assert enemy.facing_left is True
