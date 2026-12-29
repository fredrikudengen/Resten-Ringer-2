from __future__ import annotations

import math

import pygame

from src.view.asset_manager import assets


class Sprite:

    def __init__(
        self,
        frames: dict[str, str | list[str]],
        base_size: tuple[int, int],
        frame_durations: dict[str, int | list[int]] | None = None,
        default_duration: int = 150,
        fallback_color: tuple[int, int, int] = (255, 0, 255),
        gait: dict[str, dict] | None = None,
        play_once: set[str] | None = None,
    ):
        """frame_durations: ms per frame for en animasjon, eller en liste med ms for hver frame.
        play_once: animasjoner som spilles én gang og blir stående på siste frame
        (f.eks. windup), i stedet for å gå i loop. Alle animasjoner med flere frames
        starter på frame 0 hver gang de vises etter en annen frame."""
        # Normaliser: str → [str] slik at alt er en liste internt
        self._animations: dict[str, list[str]] = {
            k: ([v] if isinstance(v, str) else v)
            for k, v in frames.items()
        }
        self._frame_durations: dict[str, int | list[int]] = frame_durations or {}
        self._default_duration = default_duration
        self._base_size = base_size
        self._fallback_color = fallback_color
        self._gait: dict[str, dict] = gait or {}
        self._play_once: set[str] = play_once or set()

        # Animasjons-state
        self._anim_index: dict[str, int] = {}
        self._anim_timer: dict[str, int] = {}

        # Gait-state (bounce + sway) — kun for states i self._gait
        self._last_frame_name: str | None = None
        self.last_offset: tuple[int, int] = (0, 0)  # hopp og vugging ved siste draw()
        self._gait_phase_start: dict[str, int] = {}

        # Cache — nøkkel er path, ikke state-navn
        self._scaled:  dict[str, pygame.Surface] = {}
        self._flipped: dict[str, pygame.Surface] = {}
        self._overlaid: dict[tuple[str, str, bool], pygame.Surface] = {}

    def draw(
        self,
        screen: pygame.Surface,
        draw_rect: pygame.Rect,
        frame: str = "idle",
        flip_x: bool = False,
        tint: tuple[int, int, int] | None = None,
        scale: float = 1.0,
        angle: float = 0.0,
        alpha: int = 255,
        y_offset: int = 0,
        moving: bool = True,
        gait_phase: float | None = None,
        overlay: str | None = None,
    ) -> tuple[int, int]:
        """overlay: sti til et bilde på samme lerret som legges oppå framen og følger den
        (speiling, hopp, tint), f.eks. et ansikt.
        gait_phase: valgfri posisjon i gait-syklusen (0..1). Hvis satt, brukes den
        i stedet for klokka – lar eieren synke animasjonen med egen bevegelse (f.eks. burst-hopp).
        """
        path, x_offset, y_offset, angle = self._resolve_frame(
            frame, flip_x, y_offset, angle, moving, gait_phase
        )

        self.last_offset = (x_offset, y_offset)

        base = self._get_surface(path, flip_x) if path else None

        if base is None:
            self._draw_fallback(screen, draw_rect, alpha, x_offset, y_offset)
            self._last_frame_name = frame
            return x_offset, y_offset

        if overlay is not None:
            base = self._with_overlay(path, overlay, flip_x, base)

        surface = self._apply_transforms(base, scale, angle, tint, alpha)

        blit_rect = surface.get_rect(
            center=(draw_rect.centerx + x_offset, draw_rect.centery + y_offset)
        )
        screen.blit(surface, blit_rect)
        self._last_frame_name = frame
        return x_offset, y_offset

    def _resolve_frame(
        self, frame: str, flip_x: bool, y_offset: int, angle: float, moving: bool = True,
        gait_phase: float | None = None,
    ) -> tuple[str | None, int, int, float]:
        if moving and frame in self._gait:
            path, sway_x, bounce_y, lean_angle = self._gait_frame(frame, gait_phase)
            if flip_x:
                sway_x = -sway_x
                lean_angle = -lean_angle
            return path, sway_x, bounce_y, lean_angle

        # Stillestående: neste bevegelse starter gait-syklusen fra 0 (bounce = 0, ingen hopp i bildet)
        self._gait_phase_start.pop(frame, None)
        return self._current_path(frame), 0, y_offset, angle

    @staticmethod
    def _apply_transforms(base, scale, angle, tint, alpha) -> pygame.Surface:
        surface = base
        owned = False

        if scale != 1.0:
            new_w = int(surface.get_width() * scale)
            new_h = int(surface.get_height() * scale)
            if new_w > 0 and new_h > 0:
                surface = pygame.transform.scale(surface, (new_w, new_h))
                owned = True

        if angle != 0.0:
            surface = pygame.transform.rotate(surface, angle)
            owned = True

        if tint is not None:
            if not owned:
                surface = surface.copy()
                owned = True
            surface.fill(tint, special_flags=pygame.BLEND_RGB_ADD)

        if alpha < 255:
            if not owned:
                surface = surface.copy()
                owned = True
            surface.set_alpha(alpha)

        return surface

    # ------------------------------------------------------------------ #
    #  Animasjonslogikk
    # ------------------------------------------------------------------ #

    def _current_path(self, state: str) -> str | None:
        frames = self._animations.get(state)
        if not frames:
            return None
        if len(frames) == 1:
            return frames[0]  # statisk frame, hopp over timer-logikk

        now = pygame.time.get_ticks()

        # Start fra begynnelsen når animasjonen vises på nytt (f.eks. hver windup)
        if state not in self._anim_timer or self._last_frame_name != state:
            self._anim_index[state] = 0
            self._anim_timer[state] = now

        if now - self._anim_timer[state] >= self._duration(state):
            if state in self._play_once:
                self._anim_index[state] = min(self._anim_index[state] + 1, len(frames) - 1)
            else:
                self._anim_index[state] = (self._anim_index[state] + 1) % len(frames)
            self._anim_timer[state] = now

        return frames[self._anim_index[state]]

    def _duration(self, state: str) -> int:
        """ms for framen som vises nå."""
        duration = self._frame_durations.get(state, self._default_duration)
        return duration if isinstance(duration, int) else duration[self._anim_index[state]]

    def has_frame(self, state: str) -> bool:
        return state in self._animations

    def is_finished(self, state: str) -> bool:
        """Om en play_once-animasjon som vises nå, har vist siste frame ferdig."""
        frames = self._animations.get(state, [])
        if len(frames) <= 1:
            return True
        if self._last_frame_name != state:
            return False
        return (self._anim_index.get(state, 0) == len(frames) - 1
                and pygame.time.get_ticks() - self._anim_timer[state] >= self._duration(state))

    def current_frame_index(self, state: str) -> int:
        return self._anim_index.get(state, 0)

    def _gait_frame(self, state: str, phase: float | None = None) -> tuple[str | None, int, int, float]:
        cfg = self._gait[state]
        frames = self._animations[state]  # 2 frames veksler med steget; 1 frame hopper bare

        if phase is None:
            now = pygame.time.get_ticks()
            if self._last_frame_name != state or state not in self._gait_phase_start:
                self._gait_phase_start[state] = now

            cycle_ms = cfg["cycle_ms"]
            elapsed = now - self._gait_phase_start[state]
            phase = (elapsed % cycle_ms) / cycle_ms

        theta = 2 * math.pi * phase

        bounce_y = -cfg["bounce"] * abs(math.sin(theta))
        sway_x = cfg["sway"] * math.cos(theta)
        lean_angle = cfg.get("lean", 0) * math.cos(theta)

        idx = 0 if math.cos(theta) >= 0 else 1
        self._anim_index[state] = idx

        return frames[idx % len(frames)], round(sway_x), round(bounce_y), lean_angle

    # ------------------------------------------------------------------ #
    #  Surface-håndtering
    # ------------------------------------------------------------------ #

    def _get_surface(self, path: str, flip_x: bool) -> pygame.Surface | None:
        cache = self._flipped if flip_x else self._scaled

        if path in cache:
            return cache[path]

        if path not in self._scaled:
            self._load_path(path)

        base = self._scaled.get(path)
        if base is None:
            return None

        if flip_x:
            flipped = pygame.transform.flip(base, True, False)
            self._flipped[path] = flipped
            return flipped

        return base

    def _with_overlay(self, path: str, overlay: str, flip_x: bool, base: pygame.Surface) -> pygame.Surface:
        key = (path, overlay, flip_x)
        if key not in self._overlaid:
            top = self._get_surface(overlay, flip_x)
            if top is None:
                return base
            combined = base.copy()
            combined.blit(top, (0, 0))
            self._overlaid[key] = combined
        return self._overlaid[key]

    def _load_path(self, path: str):
        raw = assets.get(path)
        if raw is None:
            return
        scaled = pygame.transform.scale(raw, self._base_size)
        self._scaled[path] = scaled

    # ------------------------------------------------------------------ #
    #  Fallback
    # ------------------------------------------------------------------ #

    def _draw_fallback(self, screen, draw_rect, alpha, x_offset, y_offset):
        fb = pygame.Surface(
            (draw_rect.width, draw_rect.height), pygame.SRCALPHA
        )
        fb.fill((*self._fallback_color, alpha))
        screen.blit(fb, (draw_rect.x + x_offset, draw_rect.y + y_offset))