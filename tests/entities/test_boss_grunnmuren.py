"""Grunnmuren: utfall og smell, veggtreff, berøring, overgang til fase 2 og effektene."""
import pygame
import pytest

from src.core.world import World
from src.entities import WardenBoss
from src.entities.player import Player
from src.view.asset_manager import assets
from fakes import FakePlayer, OpenRoom, set_ticks

DT = 16
START = 100_000


class _Fight:
    def __init__(self, monkeypatch):
        self.mp, self.now = monkeypatch, START
        set_ticks(monkeypatch, self.now)
        self.world = World()
        self.world.current_room = OpenRoom()
        self.boss = self.world.add_enemy(2000, 2000, WardenBoss)
        self.boss._next_spawn_at = 10**9
        self.boss._lunge_cooldown_until = 10**9
        self.boss.dir_noise_deg = 0
        self.player = FakePlayer((9000, 2070), health=10**6)
        self.player.total_kills = 0
        self.player.gain_xp = lambda *_: None

    def step(self, ms=DT):
        for _ in range(max(1, ms // DT)):
            self.now += DT
            set_ticks(self.mp, self.now)
            self.world.update(DT, self.player, self.world.obstacles)

    def frames(self, ms):
        """Framene som vises de neste ms millisekundene, uten gjentakelser."""
        seen = []
        for _ in range(ms // DT):
            self.step()
            frame = self.boss._visual_frame()
            if not seen or seen[-1] != frame:
                seen.append(frame)
        return seen

    def lunge(self, direction):
        self.boss.state = "lunge"
        self.boss._lunge_direction = pygame.Vector2(direction)
        self.boss._lunge_start = pygame.Vector2(self.boss.pos)
        self.boss.facing_left = direction[0] < 0

    def run_until(self, state, limit=5000):
        for _ in range(limit // DT):
            if self.boss.state == state:
                return
            self.step()
        raise AssertionError(f"kom aldri til {state}, står i {self.boss.state}")


@pytest.fixture(autouse=True)
def _display(monkeypatch):
    pygame.display.set_mode((1, 1))  # bildene kan ikke lastes uten
    monkeypatch.setattr(assets, "_missing", set())


@pytest.fixture
def fight(monkeypatch):
    return _Fight(monkeypatch)


# ---- sprites og treffboks ----

def test_both_phases_have_every_animation_the_code_asks_for():
    boss = WardenBoss(0, 0)
    for folder in ("enemy/warden", "enemy/warden/fase2"):
        sprite = boss._phase_sprite(folder)
        for frame in ("idle", "walk", "windup", "lunge", "strike", "smash_recover", "wall_hit", "dizzy", "wall_recover"):
            assert sprite.has_frame(frame), (folder, frame)
    assert len(boss.sprite._animations["overgang"]) == len(boss.sprite._frame_durations["overgang"]) == 10
    assert len(boss.sprite._animations["windup"]) * boss.sprite._frame_durations["windup"] == boss._LUNGE_WINDUP
    assert boss._TRANSITION_MS == 2320


def test_hitbox_follows_the_visible_body():
    boss = WardenBoss(300, 300)
    canvas = boss._sprite_rect()
    assert canvas.size == (192, 192)
    visible = assets.get("enemy/warden/idle").get_bounding_rect()
    drawn = pygame.Rect(canvas.x + visible.x * 3, canvas.y + visible.y * 3, visible.w * 3, visible.h * 3)
    assert boss.rect == drawn


# ---- utfall ----

def test_smash_plays_strike_and_recover_and_lasts_1200_ms(fight):
    fight.lunge((1, 0))
    fight.run_until("dazed")
    started = fight.now
    assert fight.boss._visual_frame() == "strike"
    assert fight.frames(1150) == ["strike", "smash_recover"]
    fight.run_until("chase")
    assert fight.now - started == pytest.approx(1200, abs=2 * DT)


@pytest.mark.parametrize("left", [False, True])
def test_smash_effect_lies_in_front_of_the_fists_and_starts_behind_him(fight, left):
    fight.lunge((-1 if left else 1, 0))
    fight.run_until("dazed")
    effect, = fight.world.effects
    canvas = fight.boss._sprite_rect()
    assert effect._pos.y == canvas.y + 62 * 3
    assert effect._pos.x == (canvas.right - 54 * 3 if left else canvas.x + 54 * 3)
    assert effect.is_behind
    fight.step(100)
    assert not effect.is_behind
    fight.step(500)
    assert fight.world.effects == []


# ---- vegg ----

WALLS = {
    (1, 0):  (lambda r: pygame.Rect(r.right + 100, r.top - 500, 96, 1200), False, 0),
    (-1, 0): (lambda r: pygame.Rect(r.left - 196, r.top - 500, 96, 1200), True, 0),
    (0, 1):  (lambda r: pygame.Rect(r.left - 500, r.bottom + 100, 1200, 96), False, -90),
    (0, -1): (lambda r: pygame.Rect(r.left - 500, r.top - 196, 1200, 96), False, 90),
}


@pytest.mark.parametrize("direction", list(WALLS))
def test_wall_hit_knocks_him_back_and_cracks_the_wall_he_hit(fight, direction):
    make, flip, angle = WALLS[direction]
    wall = make(fight.boss.rect)
    fight.world.obstacles.append(wall)
    fight.lunge(direction)
    fight.run_until("dazed")
    started, hit_at = fight.now, pygame.Vector2(fight.boss.pos)

    effect, = fight.world.effects
    assert (effect._flip_x, effect._angle) == (flip, angle)
    edge = {(1, 0): wall.left, (-1, 0): wall.right, (0, 1): wall.top, (0, -1): wall.bottom}[direction]
    assert effect._pos[0 if direction[0] else 1] == edge

    fight.step(500)
    moved = fight.boss.pos - hit_at
    assert moved.dot(direction) == pytest.approx(-60, abs=2)
    assert abs(moved.cross(direction)) < 1
    fight.run_until("chase")
    assert fight.now - started == pytest.approx(3000, abs=2 * DT)


def test_wall_hit_shows_wall_hit_then_dizzy_then_recover(fight):
    fight.world.obstacles.append(WALLS[(1, 0)][0](fight.boss.rect))
    fight.lunge((1, 0))
    fight.run_until("dazed")
    assert [fight.boss._visual_frame()] + fight.frames(2950)[1:] == ["wall_hit", "dizzy", "wall_recover"]


def test_wall_effect_art_ends_up_against_the_wall(fight):
    """Tegnet midtpunkt skal ligge på bossens side av veggen, for alle fire retninger."""
    from src.core.camera import Camera
    for direction, (make, _, _) in WALLS.items():
        boss = fight.boss
        boss._lunge_blocked_by = make(boss.rect)
        boss._lunge_direction = pygame.Vector2(direction)
        boss._lunge_blocked_axis = "x" if direction[0] else "y"
        effect = boss._wall_effect(boss._hit_wall_normal())
        effect.update(160)
        camera = Camera(1280, 720)
        camera.update(boss.rect)
        screen = pygame.Surface((1280, 720), pygame.SRCALPHA)
        effect.draw(screen, camera)
        drawn = pygame.Vector2(screen.get_bounding_rect().center)
        contact = camera.apply_point(effect._pos)
        assert (drawn - contact).dot(direction) < 0, direction


# ---- berøring ----

def test_touching_hurts_and_pushes_but_not_every_frame(fight):
    player = fight.player = Player()
    player.total_kills = 0
    player.rect.center = fight.boss.rect.center
    player.sync_pos_from_rect()
    fight.step()
    assert player.health == player.max_health - WardenBoss.contact_damage
    assert player.knockback_velocity.length() == pytest.approx(WardenBoss.contact_knockback)
    fight.step(500)
    assert player.health == player.max_health - WardenBoss.contact_damage


def test_no_contact_damage_right_after_the_lunge_hit(fight):
    fight.lunge((1, 0))
    fight.player.rect.center = fight.boss.rect.center
    before = fight.player.health
    fight.step()
    assert before - fight.player.health == int(WardenBoss.damage * WardenBoss._LUNGE_DAMAGE_MULT)
    before = fight.player.health
    fight.boss._end_lunge(fight.now)
    fight.step(600)
    assert fight.player.health == before


def test_there_is_no_standing_attack(fight):
    fight.player.rect.midleft = (fight.boss.rect.right + 5, fight.boss.rect.centery)
    for _ in range(100):
        fight.step()
        assert fight.boss.state == "chase"


def test_player_blinks_while_invulnerable_after_a_hit(monkeypatch):
    set_ticks(monkeypatch, START)
    player = Player()
    assert player._hurt_blink(START) is None
    player.take_damage(5, pygame.Rect(0, 0, 10, 10), 0)
    tints = [player._hurt_blink(START + t) for t in range(0, 600, 75)]
    assert all((t is None) == bool(i % 2) for i, t in enumerate(tints))
    assert player._hurt_blink(START + 600) is None


# ---- fase 2 ----

def test_transition_is_invulnerable_still_and_changes_clothes_at_the_end(fight):
    boss = fight.boss
    boss.health = boss._initial_health // 2
    fight.step()
    assert boss.state == "transition" and boss._visual_frame() == "overgang"
    where, health, started = pygame.Vector2(boss.pos), boss.health, fight.now

    from src.components.bullet import Bullet
    for _ in range(100):
        fight.world.bullets.append(Bullet(boss.rect.center, pygame.Vector2(1, 0), 1, 50, 5, (0, 0, 0), 500, "player", 1))
        fight.step()
    assert boss.health == health and boss.pos == where and fight.world.bullets == []
    assert boss.sprite._animations["idle"] == ["enemy/warden/idle"]

    fight.run_until("chase")
    assert fight.now - started == pytest.approx(2320, abs=2 * DT)
    assert boss.sprite._animations["idle"] == ["enemy/warden/fase2/idle"]
    assert not boss.is_invulnerable
    fight.step(3000)
    assert boss.state == "chase"  # bare én gang


def test_transition_waits_until_the_lunge_and_the_daze_are_over(fight):
    fight.lunge((1, 0))
    fight.boss.health = 900
    fight.step()
    assert fight.boss.state == "lunge"
    fight.run_until("dazed")
    fight.run_until("transition")


def test_overgang_frames_follow_their_own_durations(monkeypatch):
    set_ticks(monkeypatch, START)
    sprite = WardenBoss(0, 0).sprite
    shown = []
    for t in range(0, 2320, 10):
        set_ticks(monkeypatch, START + t)
        path = sprite._current_path("overgang")
        sprite._last_frame_name = "overgang"
        shown.append(int(path.rsplit("/", 1)[1]))
    assert [shown.count(i) * 10 for i in range(10)] == [250, 250, 200, 200, 300, 250, 120, 250, 250, 250]


def test_death_plays_once_then_fades_into_a_corpse_that_stays(fight):
    boss = fight.boss
    boss.facing_left = True
    canvas = boss._sprite_rect()
    boss.health = 0
    fight.step()
    scene = fight.world.death_scene
    assert fight.world.enemies == []
    assert scene._rect == canvas and scene._flip_x
    assert len(scene._frames) == 6 and scene._sprite._animations["dead"] == ["enemy/warden/fase2/dead"]

    drawn = []
    fight.mp.setattr(scene._sprite, "draw", lambda *a, frame, alpha=255, **k: drawn.append((frame, alpha)))
    shown = []
    while fight.world.boss_is_dying:
        fight.step()
        drawn.clear()
        scene.draw(None, _NoCamera)
        shown.append(list(drawn))
    assert len(shown) * DT == pytest.approx(6 * 250 + 300, abs=2 * DT)
    order = [s[0][0] for s in shown]
    assert sorted(set(order), key=order.index) == ["0", "1", "2", "3", "4", "5", "dead"]
    fade = [s[1][1] for s in shown if len(s) == 2]
    assert fade == sorted(fade) and fade[0] < 40 and fade[-1] > 220

    fight.step(5000)
    drawn.clear()
    scene.draw(None, _NoCamera)
    assert drawn == [("dead", 255)] and fight.world.death_scene is scene
    fight.world.clear()
    assert fight.world.death_scene is None


class _NoCamera:
    @staticmethod
    def apply(rect):
        return rect


# ---- hjelpere ----

def test_minions_appear_from_the_second_smoke_frame_and_stand_on_the_tile(fight):
    fight.boss._next_spawn_at = 0
    fight.step()
    minions = fight.boss.minions
    assert minions and len(fight.world.effects) == len(minions)
    for m, smoke in zip(minions, fight.world.effects):
        assert m.appear_in_ms > 0
        assert smoke._pos == m.rect.midbottom
        assert m.rect.centerx % 96 == m.rect.centery % 96 == 48  # midt på ruten, ikke halvveis inn i neste
    assert fight.world.effects[0].index < 2
    fight.step(192)
    assert all(m.appear_in_ms <= 0 for m in minions)
    assert fight.world.effects[0].index == 2
    fight.step(600)
    assert fight.world.effects == []
