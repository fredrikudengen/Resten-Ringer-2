# colors
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (255, 0, 255)
ORANGE = (255, 128, 0)
WHITE = (255, 255, 255)

PLAYER_COLOR = (255, 255, 255)

# gameplay – player
DASH_DURATION = 230
PLAYER_HIT_INVINCIBLE_MS = 600
# Figurene er 96 px (se Entity for hva boksene betyr). Kan settes per figur i character_data.py
PLAYER_HURT_BOX = (40, 70, 0, 0)   # litt mindre enn kroppen, så nesten-treff ikke teller
PLAYER_WALL_BOX = (48, 68)
PLAYER_HURT_BLINK_MS = 75           # spilleren blinker av/på i dette tempoet mens den er usårbar
PLAYER_HURT_FACE_MS = 150           # hurt-ansiktet vises så lenge når helsen tar skade, og så starter blinkingen
PLAYER_HURT_TINT = (130, 130, 130)  # legges til fargene i blinket (additiv)
BUFF_VALUES = {
    'SpeedPowerup':  ('speed',  0.30),
    'AttackPowerup': ('damage', 0.30),
    'ShieldPowerup': ('health', 0.30),
    'HealthPowerup': ('health', 0.30),
}
BUFF_DURATIONS = {
    'SpeedPowerup': 5000,
    'AttackPowerup': 7000,
    'ShieldPowerup': 10000,
}
BUFF_SPEED_MULTIPLIER = 1.5
BUFF_ATTACK_MULTIPLIER = 1.75

# gameplay – enemy
LOSE_SIGHT_TIME = 2400
ENEMY_WANDER_INTERVAL_MS = (1200, 2500)  # (min, max) pause
ENEMY_ACCEL_TIME_MS = 250  # tid fra stillstand til full fart; 0 = ingen inerti (overstyr med accel_time_ms per fiende)
ENEMY_DIR_NOISE_DEG = 15   # maks vinkelavvik fra målretningen; 0 = av (overstyr med dir_noise_deg per fiende)
ENEMY_DIR_NOISE_HZ = 0.35  # hvor raskt avviket driver (overstyr med dir_noise_hz per fiende)
ENEMY_FLINCH_MS = 120            # hvor lenge fienden stopper opp når den treffes; 0 = ingen stopp (overstyr med flinch_ms)
ENEMY_FLINCH_COOLDOWN_MS = 300   # min. tid mellom stopp, så raske våpen ikke stunlocker fiender
ENEMY_HURT_FLASH_MS = 100        # hvor lenge tinten vises for fiender uten flinch (flinch_ms = 0), f.eks. boss
ENEMY_HURT_FRAME_MS = 150        # hvor lenge "hurt"-framen vises; nye treff forlenger den ikke
ENEMY_HURT_FRAME_COOLDOWN_MS = 400  # min. tid fra den starter til den kan vises igjen, så fienden ikke står fast i den under kontinuerlig skyting
ENEMY_HURT_TINT = (70, 70, 70)   # additiv blink på spriten når fienden treffes (sammen med "hurt"-frame)
ENEMY_HIT_FLASH_MS = 30          # helt hvitt blink rett før hurt-visuellen (1-2 skjermbilder ved 60 fps); 0 = av
ENEMY_HIT_FLASH_COOLDOWN_MS = 340  # min. tid mellom blink på samme fiende: under 3 i sekundet, så maskingeværet ikke gir stroboskop
ENEMY_VOICE_CHANCE = 0.3         # sjanse for at fienden sier noe når den treffes (enemy/voice_<vekt>)
WINDUP_SOUND_LEAD_MS = 450       # tid fra enemy/windup starter til smellet i den; lyden startes så smellet treffer slaget
ENEMY_REACTION_MS = 250          # tid fra idle-fienden ser spilleren til den går i chase (overstyr med reaction_ms)
ENEMY_STAT_SPREAD = 0.15         # ±andel tilfeldig variasjon per fiende ved spawn: fart, reaksjonstid, aggressivitet. 0 = av

# XP og level
XP_BASE = 100  # XP til level 2
XP_SCALE = 1.5  # Skalering per level (100 → 150 → 225 …)
XP_HP_BONUS_PER_LEVEL = 10
XP_DAMAGE_BONUS_PER_LEVEL = 0.20  # andel av våpenets skade per nivå over 1 (nivå 6 = 2x), lik for alle våpen

# gameplay - door
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}

# Tile-teksturene er 32x32 og tegnes 3x, samme pikselskala som spillerspritene.
TILE_SIZE = 96

# terrain tiles
TILE_FLOOR = 0
# Fallback hvis en gulvtekstur mangler. Samme som gulvfargen i tilene (palett A2 «Betong»).
TILE_FLOOR_COLOR = (47, 50, 47)

TILE_WALL = 1
TILE_WALL_COLOR = (66, 71, 68)

TILE_VOID = 2  # ',' i kartfilene: utenfor rommet, tegnes ikke

# bakgrunn utenfor rommet
COLOR_BACKDROP = (10, 11, 11)

CHAR_TO_TILE: dict[str, int] = {
    '.': TILE_FLOOR,
    '#': TILE_WALL,
    ',': TILE_VOID,
}

# Tile-navn i assets/tiles/. Flere navn = varianter, valgt deterministisk ut
# fra tile-posisjon slik at de ikke flimrer. Gjentatte navn = høyere vekt.
TILE_ART_FLOOR = ("floor_1",) * 6 + ("floor_2",) * 3 + ("floor_3", "floor_4")
TILE_ART_FLOOR_SHADOW = "floor_shadow"  # legges på gulv rett under en vegg

# En vegg fyller alltid hele tilen, akkurat som kollisjonen:
#   - gulv rett sør for veggen → toppvegg med front (murblokker og rør)
#   - ellers                    → veggtopp, med kantlag på sidene som grenser mot gulv
TILE_ART_HORIZONTAL = ("wall_horizontal_1", "wall_horizontal_2")
TILE_ART_SOLID      = ("wall_solid_1", "wall_solid_2")
# Kantlag som legges oppå veggtoppen. Tile-navn med "+" settes sammen av TileSet.
TILE_ART_EDGE: dict[str, str] = {
    "n":      "wall_edge_n",       # gulv mot nord (bunnvegg)
    "e":      "wall_edge_e",       # gulv mot øst (vestvegg)
    "w":      "wall_edge_w",       # gulv mot vest (østvegg)
    "ne":     "wall_edge_ne",      # bare diagonalen mot nordøst er gulv (nedre venstre hjørne)
    "nw":     "wall_edge_nw",
    "e_face": "wall_edge_e_face",  # naboen i øst er en toppvegg med front (øvre venstre hjørne)
    "w_face": "wall_edge_w_face",
}
TILE_LAYER_SEP = "+"

# door
DOOR_WIDTH = TILE_SIZE
DOOR_HEIGHT = TILE_SIZE

COLOR_DOOR_CLOSED = (150, 50, 50)
COLOR_DOOR_OPEN = (50, 150, 50)
COLOR_DOOR_OUTLINE = (0, 0, 0)

# door-tiles per side. N sitter i toppveggens front, de andre i veggtoppen.
DOOR_ART: dict[str, str] = {
    "N": "door_top",
    "S": "door_horizontal",
    "W": "door_vertical_left",
    "E": "door_vertical_right",
}

# grid room
CHAR_TO_SPAWN: dict[str, str] = {
    'E': 'enemy',
    'P': 'powerup',
    'W': 'swarm_enemy',
    'F': 'fast_enemy',
    'L': 'slow_enemy',
    'T': 'tank_enemy',
    'K': 'scout_enemy',
    'A': 'assassin_enemy',
    'R': 'caster_enemy',
    'B': 'warden_boss',
    'G': 'shooter_enemy',
    'M': 'marksman_enemy',
    'S': 'speed_powerup',
    'C': 'attack_powerup',
    'H': 'shield_powerup',
    'D': 'door'
}

# kamera: ser litt mot pekeren (Camera.update)
CAMERA_LOOK_FRACTION  = 0.2   # andel av avstanden fra skjermsenter til pekeren kameraet flytter seg
CAMERA_LOOK_MAX       = 160   # px; øvre grense for forskyvningen
CAMERA_LOOK_SMOOTH_MS = 120   # tidskonstant for glattingen; lavere = raskere

# kamerarist når spilleren tar skade: (styrke i px, varighet i ms). Bossens slam er (8, 400).
PLAYER_HURT_SHAKE   = (6, 180)  # helsen tok skade
PLAYER_SHIELD_SHAKE = (3, 100)  # skjoldet tok alt

# musikk (filer i assets/music/)
MENU_MUSIC = "meny"
FLOOR_MUSIC: dict[int, str] = {
    1: "kjeller",
}

# hud
HUD_COLORS: dict[str, tuple] = {
    'panel': (15, 15, 20, 200),
    'bar_bg': (40, 40, 50, 220),

    'hp_full': (220, 55, 55),
    'hp_low': (220, 100, 30),
    'hp_crit': (255, 40, 40),
    'hp_border': (180, 40, 40),

    'xp_fill': (80, 200, 120),
    'xp_border': (50, 140, 80),

    'dash_ready': (100, 180, 255),
    'dash_charge': (50, 80, 130),
    'dash_border': (60, 120, 200),

    'buff_speed': (255, 220, 60),
    'buff_shield': (80, 160, 255),
    'buff_attack': (255, 80, 80),
    'buff_border': (200, 200, 200, 180),
    'buff_timer': (220, 220, 220),

    'text_main': (240, 240, 240),
    'text_dim': (140, 140, 160),
    'text_level': (255, 210, 60),

    'levelup': (255, 230, 80, 180),
}