"""Kropp og arm til spilleren, valgt ut fra figur og våpen.

Tegningene ligger i assets/sprites/player/<figur>/:
    side.png, up.png, down.png          stillestående
    idle/<retning>/0.png …              hvileanimasjon
    walk/<retning>/0.png …              gange
    arm/<våpen>.png                     arm med våpen, roteres rundt skulderen
    tohand/                             samme oppsett som kroppen, men uten arm (til tohåndsvåpen)
"""
from src.character_data import CHARACTERS
from src.view.aim_arm import AimArm
from src.view.asset_manager import assets
from src.view.sprite import Sprite

SOURCE_SIZE = 32  # kroppsspritene er 32x32 kildepiksler
_FALLBACK_ARM = "pistol"
_DIRECTIONS = ("side", "up", "down")
_IDLE_FRAME_MS = 100
_WALK_GAIT = {"cycle_ms": 480, "bounce": 6, "sway": -4, "lean": 3}


def body_frames(folder: str) -> dict[str, list[str]]:
    """Alle kroppsframes i mappen. Mangler en retning, brukes side; mangler idle/walk, brukes stillbildet."""
    still = assets.animations(folder)
    if "side" not in still:
        return {}
    moving = {
        kind: assets.animations(f"{folder}/{kind}") if assets.has_folder(f"{folder}/{kind}") else {}
        for kind in ("idle", "walk")
    }
    frames = {}
    for direction in _DIRECTIONS:
        frames[direction] = still.get(direction, still["side"])
        for kind, found in moving.items():
            frames[f"{kind}_{direction}"] = found.get(direction, frames[direction])
    return frames


class PlayerArt:

    def __init__(self, char: dict, size: tuple[int, int], fallback_color):
        # Figurer uten egne tegninger låner alt (kropp, skulder og arm) fra den første, Fredrik
        self._source = char if "arms" in char else CHARACTERS[0]
        self._folder = f"player/{self._source['name'].lower()}"
        self._size = size
        self._fallback_color = fallback_color
        self._scale = size[0] / SOURCE_SIZE

        self._arms: dict[str, AimArm] = {}
        self._body = self._make_body(self._folder)
        self._two_handed_body: Sprite | None = None
        if assets.has_folder(f"{self._folder}/tohand"):
            self._two_handed_body = self._make_body(f"{self._folder}/tohand")

    @property
    def shoulder_offset(self) -> tuple[int, int]:
        """Skulderen i skjermpiksler fra midten av figuren, vendt mot høyre."""
        x, y = self._source["shoulder"]
        return int(x * self._scale) - self._size[0] // 2, int(y * self._scale) - self._size[1] // 2

    def arm(self, gun) -> AimArm:
        name = gun.sound_name if self._has_own_arm(gun) else _FALLBACK_ARM
        if name not in self._arms:
            self._arms[name] = AimArm(f"{self._folder}/arm/{name}", scale=self._scale,
                                      **self._source["arms"][name])
        return self._arms[name]

    def body(self, gun) -> Sprite:
        """Kroppen uten arm til tohåndsvåpen, men bare når våpenets egen arm-PNG har begge armene.

        Med reservearmen (pistol) ville figuren ellers stått igjen med én arm.
        """
        if gun.two_handed and self._two_handed_body is not None and self._has_own_arm(gun):
            return self._two_handed_body
        return self._body

    def _has_own_arm(self, gun) -> bool:
        return gun.sound_name in self._source["arms"]

    def _make_body(self, folder: str) -> Sprite:
        return Sprite(
            frames=body_frames(folder),
            base_size=self._size,
            frame_durations={f"idle_{d}": _IDLE_FRAME_MS for d in _DIRECTIONS},
            fallback_color=self._fallback_color,
            play_once={f"idle_{d}" for d in _DIRECTIONS},
            gait={f"walk_{d}": _WALK_GAIT for d in _DIRECTIONS},
        )
