import pytest


from core import constants
from components.gun import MachineGun, MachinePistol, Pistol, Shotgun, SniperRifle
from entities.player import Player
from fakes import set_ticks


def test_xp_to_next_follows_the_xp_scale_formula():
    player = Player()

    for level, expected in (
        (1, constants.XP_BASE),
        (2, int(constants.XP_BASE * constants.XP_SCALE)),
        (3, int(constants.XP_BASE * constants.XP_SCALE ** 2)),
    ):
        player.level = level
        assert player.xp_to_next == expected


def test_gain_xp_levels_up_and_keeps_leftover_xp():
    player = Player()
    to_next = player.xp_to_next

    player.gain_xp(to_next + 10)

    assert player.level == 2
    assert player.xp == 10


def test_gain_xp_can_trigger_multiple_level_ups_in_one_call():
    player = Player()
    total = player.xp_to_next  # to reach level 2
    total += int(constants.XP_BASE * constants.XP_SCALE)  # to reach level 3

    player.gain_xp(total)

    assert player.level == 3
    assert player.xp == 0


def test_level_up_grants_health():
    player = Player()
    start_health = player.health
    start_max_health = player.max_health

    player._level_up()

    assert player.level == 2
    assert player.health == start_health + constants.XP_HP_BONUS_PER_LEVEL
    assert player.max_health == start_max_health + constants.XP_HP_BONUS_PER_LEVEL


def _bullet_damage(player, gun):
    player.gun = gun
    return player.shoot((10_000, 0))[0].damage


def test_level_damage_grows_by_the_same_share_for_every_gun(monkeypatch):
    set_ticks(monkeypatch, 100_000)
    player = Player()
    for gun_cls in (Pistol, Shotgun, MachineGun, MachinePistol, SniperRifle):
        player.level = 1
        assert _bullet_damage(player, gun_cls()) == gun_cls.damage
        player.level = 6
        expected = gun_cls.damage * (1 + 5 * constants.XP_DAMAGE_BONUS_PER_LEVEL)
        assert abs(_bullet_damage(player, gun_cls()) - expected) < 1e-9, gun_cls.__name__


def test_level_damage_survives_a_gun_swap_and_never_changes_the_gun(monkeypatch):
    set_ticks(monkeypatch, 100_000)
    player = Player()
    player._level_up()
    first = _bullet_damage(player, Pistol())
    assert first > Pistol.damage
    assert player.gun.damage == Pistol.damage
    set_ticks(monkeypatch, 101_000)
    assert player.shoot((10_000, 0))[0].damage == first  # bygger seg ikke opp for hvert skudd
    assert _bullet_damage(player, SniperRifle()) > SniperRifle.damage


def test_attack_powerup_increases_damage_and_reverts_after_duration(monkeypatch):
    set_ticks(monkeypatch, 100_000)
    player = Player()
    pct = constants.BUFF_VALUES["AttackPowerup"][1]

    player.apply_powerup("AttackPowerup")
    # Hele prosenten, også på svake våpen (før: rundet ned til hele tall)
    assert _bullet_damage(player, MachinePistol()) == pytest.approx(MachinePistol.damage * (1 + pct))

    set_ticks(monkeypatch, 100_000 + constants.BUFF_DURATIONS["AttackPowerup"])
    player.update_powerups()
    assert _bullet_damage(player, MachinePistol()) == MachinePistol.damage


def test_attack_powerup_twice_refreshes_the_timer_without_stacking(monkeypatch):
    set_ticks(monkeypatch, 100_000)
    player = Player()
    player.apply_powerup("AttackPowerup")
    once = player.shot_damage_mult

    set_ticks(monkeypatch, 103_000)
    player.apply_powerup("AttackPowerup")
    assert player.shot_damage_mult == once > 1
    assert player.buff_timers["AttackPowerup"][0] == 103_000


def test_swapping_gun_during_the_attack_buff_does_not_weaken_the_new_gun(monkeypatch):
    set_ticks(monkeypatch, 100_000)
    player = Player()
    player.gun = SniperRifle()
    player.apply_powerup("AttackPowerup")
    player.gun = MachineGun()

    set_ticks(monkeypatch, 100_000 + constants.BUFF_DURATIONS["AttackPowerup"])
    player.update_powerups()
    assert player.shoot((10_000, 0))[0].damage == MachineGun.damage


def test_glass_cannon_survives_a_gun_swap(monkeypatch):
    from components.relics import GlassCannon
    set_ticks(monkeypatch, 100_000)
    player = Player()
    player.add_relic(GlassCannon)
    assert _bullet_damage(player, Pistol()) == pytest.approx(Pistol.damage * 1.4)
    assert _bullet_damage(player, Shotgun()) == pytest.approx(Shotgun.damage * 1.4)


def test_max_ammo_upgrade_follows_to_the_next_gun_which_starts_full():
    player = Player()
    ammo_before = player.gun.current_ammo
    player.upgrade_max_ammo(1.3)
    assert player.gun.max_ammo == round(Pistol.max_ammo * 1.3)
    assert player.gun.current_ammo == ammo_before

    player.gun = MachineGun()
    assert player.gun.max_ammo == player.gun.current_ammo == round(MachineGun.max_ammo * 1.3)
    assert MachineGun.max_ammo == 30  # klassen er urørt


def test_apply_health_powerup_heals_but_caps_at_max_health_and_has_no_timer():
    player = Player()
    player.health = player.max_health - 5

    player.apply_powerup("HealthPowerup")

    assert player.health == player.max_health
    assert "HealthPowerup" not in player.buff_timers


def test_apply_shield_powerup_grants_shield_and_expiry_leaves_health_untouched(monkeypatch):
    set_ticks(monkeypatch, 0)
    player = Player()
    start_health = player.health

    player.apply_powerup("ShieldPowerup")
    _, pct = constants.BUFF_VALUES["ShieldPowerup"]
    grant = int(player.max_health * pct)
    assert player.shield == grant
    assert player.health == start_health

    duration = constants.BUFF_DURATIONS["ShieldPowerup"]
    set_ticks(monkeypatch, duration)
    player.update_powerups()

    assert player.shield == 0
    assert player.health == start_health
    assert "ShieldPowerup" not in player.buff_timers


def test_apply_shield_powerup_twice_while_active_refreshes_without_stacking(monkeypatch):
    set_ticks(monkeypatch, 0)
    player = Player()

    player.apply_powerup("ShieldPowerup")
    once_shield = player.shield

    set_ticks(monkeypatch, 5000)
    player.apply_powerup("ShieldPowerup")

    assert player.shield == once_shield
    start, _, _ = player.buff_timers["ShieldPowerup"]
    assert start == 5000


def test_health_powerup_while_shielded_does_not_cause_health_loss_after_shield_expires(monkeypatch):
    set_ticks(monkeypatch, 0)
    player = Player()
    player.health = player.max_health - 5

    player.apply_powerup("ShieldPowerup")
    player.apply_powerup("HealthPowerup")
    assert player.health == player.max_health

    duration = constants.BUFF_DURATIONS["ShieldPowerup"]
    set_ticks(monkeypatch, duration)
    player.update_powerups()

    assert player.health == player.max_health
    assert player.shield == 0


def test_every_character_starts_with_the_gun_in_character_data():
    from character_data import CHARACTERS
    for i, char in enumerate(CHARACTERS):  # ukjent navn gir hagla i stillhet
        assert type(Player(i).gun).__name__ == char["gun"], char["name"]
