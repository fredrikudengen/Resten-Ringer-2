"""Tohåndsvåpen: roterer rundt et punkt på brystet, og ermene tegnes fra skuldrene til hendene."""
import pygame

from src.view.aim_arm import AimArm

_SLEEVE_PX = 3  # tykkelsen på ermet i kildepiksler


def _middle(point: tuple[float, float]) -> tuple[float, float]:
    """Midten av kildepikselen. Punktene i character_data er hele piksler."""
    return (point[0] + 0.5, point[1] + 0.5)


class TwoHandedArm:
    """Brukes som AimArm (path, muzzle, draw), men festepunktet er aksen på brystet, ikke en skulder.

    PNG-en har bare våpenet og begge hendene. Alle punkter er i kildepiksler, vendt mot høyre:
      axis, shoulders            : på kroppen; skuldrene er (venstre, høyre)
      pivot, muzzle              : i PNG-en, pivot festes i aksen
      trigger, fore              : holdepunktene i PNG-en for venstre og høyre erme
      trigger_hand               : (x, y, bredde, høyde) rundt avtrekkerhånda, som tegnes øverst
      sleeve                     : (farge, stripe, hvor mange kildepiksler stripen er flyttet ned; -1 = øverst)
    """

    def __init__(self, path: str, scale: float, axis, shoulders, sleeve,
                 pivot, muzzle, trigger, fore, trigger_hand):
        self.path = path
        self.scale = scale
        self._pivot = _middle(pivot)
        self._gun  = AimArm(path, scale, pivot=self._pivot, muzzle=_middle(muzzle))
        self._hand = AimArm(path, scale, pivot=self._pivot, muzzle=(0, 0), crop=trigger_hand)
        self._grips = (_middle(trigger), _middle(fore))
        self._shoulders = [((x - axis[0]) * scale, (y - axis[1]) * scale) for x, y in shoulders]
        self._sleeve = sleeve

    def muzzle(self, axis_pos, angle: float, flip_x: bool) -> tuple[int, int]:
        return self._gun.muzzle(axis_pos, angle, flip_x)

    def draw(self, screen, axis_pos, angle: float, flip_x: bool, tint: tuple[int, int, int] | None = None):
        """Tegnes foran kroppen: høyre erme, våpenet, venstre erme (foran kolben) og avtrekkerhånda."""
        left, right = self.sleeves(axis_pos, angle, flip_x)
        self._draw_sleeve(screen, *right, tint)
        self._gun.draw(screen, axis_pos, angle, flip_x, tint=tint)
        self._draw_sleeve(screen, *left, tint)
        self._hand.draw(screen, axis_pos, angle, flip_x, tint=tint)

    def sleeves(self, axis_pos, angle: float, flip_x: bool):
        """(skulder, hånd) på skjermen for venstre og høyre erme."""
        result = []
        for (sx, sy), grip in zip(self._shoulders, self._grips):
            shoulder = pygame.Vector2(axis_pos) + (-sx if flip_x else sx, sy)
            result.append((shoulder, self._gun.point(grip, axis_pos, angle, flip_x)))
        return result

    def _draw_sleeve(self, screen, start, end, tint):
        *colors, stripe_dy = self._sleeve
        color, stripe = (pygame.Color(c) for c in colors)
        if tint is not None:
            color, stripe = color + pygame.Color(*tint), stripe + pygame.Color(*tint)
        along = end - start
        if along.length_squared() == 0:
            return
        across = along.normalize().rotate(90)
        stripe_shift = pygame.Vector2(0, stripe_dy * self.scale)
        for c, width, shift in ((color, _SLEEVE_PX, (0, 0)), (stripe, 1, stripe_shift)):
            half = across * width * self.scale / 2
            pygame.draw.polygon(screen, c, [start + half + shift, end + half + shift,
                                            end - half + shift, start - half + shift])
