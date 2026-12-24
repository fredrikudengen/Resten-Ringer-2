import pygame

from entities.enemies.boss_enemies import WardenBoss
from fakes import set_ticks, FakePlayer

DT = 16


def _make(monkeypatch, now=1000):
    set_ticks(monkeypatch, now)
    boss = WardenBoss(2000, 2000)
    boss._next_spawn_at = 10**9  # ingen minions i testene
    return boss


def test_lunge_cooldown_after_daze_is_relative_to_now_in_both_phases(monkeypatch):
    for phase, cooldown in ((1, WardenBoss._PHASE1_LUNGE_COOLDOWN), (2, WardenBoss._PHASE2_LUNGE_COOLDOWN)):
        boss = _make(monkeypatch, now=50_000)
        boss._phase = phase
        boss.state = "dazed"
        boss._daze_until = 49_000
        player = FakePlayer((boss.rect.centerx + 500, boss.rect.centery), health=10_000)

        boss.move(player, [], None, DT)

        assert boss.state == "chase"
        assert boss._lunge_cooldown_until == 50_000 + cooldown, f"fase {phase}"


def test_lunge_damages_player_only_once(monkeypatch):
    boss = _make(monkeypatch)
    player = FakePlayer(boss.rect.center, health=10_000)
    boss.state = "lunge"
    boss._lunge_direction = pygame.Vector2(1, 0)
    boss._lunge_start = pygame.Vector2(boss.pos)
    start_health = player.health

    t = 1000
    for _ in range(10):
        t += DT
        set_ticks(monkeypatch, t)
        player.rect.center = boss.rect.center  # spilleren blir stående inni bossen
        boss.move(player, [], None, DT)

    assert start_health - player.health == int(boss.damage * 1.5)


def test_lunge_starts_safely_when_standing_on_player(monkeypatch):
    boss = _make(monkeypatch)
    player = FakePlayer(boss.rect.center, health=10_000)
    boss.state = "lunge_windup"
    boss._lunge_windup_until = 0
    boss._lunge_hit = True

    boss.move(player, [], None, DT)  # krasjet tidligere med ValueError fra normalize()

    assert boss.state == "lunge"
    assert boss._lunge_direction.length() == 1
    assert boss._lunge_hit is False


def test_hud_fonts_are_created_once(monkeypatch):
    from src.view import fonts  # samme modul som koden bruker (ikke view.fonts)
    calls = []
    real_sysfont = pygame.font.SysFont
    monkeypatch.setattr(pygame.font, "SysFont", lambda *a, **k: calls.append(a) or real_sysfont(*a, **k))
    fonts.font.cache_clear()

    boss = _make(monkeypatch)
    screen = pygame.Surface((800, 600))
    for _ in range(3):
        boss._draw_boss_hud(screen)

    assert len(calls) == 2


# ---- hjelpere (minions): grensen eies av bossen og teller bare hjelperne ----

import pytest

from fakes import OpenRoom


class _KillingPlayer(FakePlayer):
    """FakePlayer + det World trenger når en fiende dør (XP og drapsteller)."""
    total_kills = 0

    def gain_xp(self, amount):
        pass


def _world_with_boss(monkeypatch, phase):
    """Ekte World med bossen. Bruker src.-importene, så World og bossen er samme klasser."""
    from src.core.world import World
    from src.entities import WardenBoss as SrcWarden
    set_ticks(monkeypatch, 1000)
    world = World()
    world.current_room = OpenRoom()
    boss = world.add_enemy(2000, 2000, enemy_type=SrcWarden)
    if phase == 2:
        boss.health = boss._initial_health * 0.4
    return world, boss


def _run(monkeypatch, world, ms, start=1000):
    player = _KillingPlayer((5000, 5000), invincible=True)
    for t in range(start, start + ms, DT):
        set_ticks(monkeypatch, t)
        world.update(DT, player, world.obstacles)
    return start + ms


@pytest.mark.parametrize("phase", [1, 2])
def test_boss_never_exceeds_minion_cap(monkeypatch, phase):
    world, boss = _world_with_boss(monkeypatch, phase)
    cap = boss._MINION_CAP_PHASE2 if phase == 2 else boss._MINION_CAP_PHASE1

    player = FakePlayer((5000, 5000), invincible=True)
    for t in range(1000, 1000 + 45_000, DT):  # nok spawn-runder til å fylle opp i begge faser
        set_ticks(monkeypatch, t)
        world.update(DT, player, world.obstacles)
        minions = [e for e in world.enemies if e is not boss]
        assert len(minions) <= cap

    assert boss.minion_cap() == cap
    assert len([e for e in world.enemies if e is not boss]) == cap  # fyller opp, men ikke mer


def test_killed_minions_free_up_room_for_new_ones(monkeypatch):
    world, boss = _world_with_boss(monkeypatch, phase=1)
    t = _run(monkeypatch, world, 30_000)
    assert boss.live_minions() == boss._MINION_CAP_PHASE1

    for m in boss.minions[:2]:
        m.health = 0  # dør ved neste move(), World fjerner dem
    t = _run(monkeypatch, world, 2 * DT, start=t)
    assert boss.live_minions() == boss._MINION_CAP_PHASE1 - 2

    _run(monkeypatch, world, 10_000, start=t)
    assert boss.live_minions() == boss._MINION_CAP_PHASE1


def test_phase_two_raises_the_cap(monkeypatch):
    boss = _make(monkeypatch)
    assert boss.minion_cap() == WardenBoss._MINION_CAP_PHASE1
    boss.health = boss._initial_health * 0.4
    boss._update_phase()
    assert boss.minion_cap() == WardenBoss._MINION_CAP_PHASE2
