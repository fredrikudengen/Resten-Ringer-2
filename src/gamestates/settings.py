from __future__ import annotations

import pygame

from src.core import settings
from src.gamestates.basestate import BaseState, State
from src.gamestates.ui_helpers import (
    C, DOWN_KEYS, LEFT_KEYS, RIGHT_KEYS, UP_KEYS, TextButton, draw_marker, is_confirm, key_step,
)
from src.view.fonts import font
from src.view.sound_manager import sound

_KEY_STEP    = 10   # prosent per tastetrykk
_MOUSE_STEP  = 5    # musa runder av til nærmeste 5 %
_BAR_W       = 320
_BAR_H       = 14
_PREVIEW_SFX = "ui/powerup"


class VolumeSlider:
    """Én volumlinje: navn til venstre, stolpe i midten, prosent til høyre."""

    def __init__(self, label: str, centerx: int, y: int, text_font: pygame.font.Font, get, set_, preview=None):
        self._label    = label
        self._font     = text_font
        self._get      = get
        self._set      = set_
        self._preview  = preview  # spilles når volumet er endret, så man hører det nye nivået
        self.bar       = pygame.Rect(0, 0, _BAR_W, _BAR_H)
        self.bar.center = (centerx, y)
        self.rect      = self.bar.inflate(24, 32)  # treffområdet er større enn stolpen
        self.dragging  = False

    @property
    def percent(self) -> int:
        return round(self._get() * 100)

    def step(self, direction: int):
        self._set((self.percent + direction * _KEY_STEP) / 100)
        self.finish()

    def drag_to(self, x: int):
        ratio = max(0.0, min(1.0, (x - self.bar.left) / self.bar.w))
        self._set(round(ratio * 100 / _MOUSE_STEP) * _MOUSE_STEP / 100)

    def finish(self):
        """Endringen er ferdig: lagre den og la spilleren høre den."""
        self.dragging = False
        settings.save_volume(sound)
        if self._preview:
            sound.play(self._preview)

    def draw(self, surface: pygame.Surface, selected: bool):
        color = C['text'] if selected else C['text_dim']
        label = self._font.render(self._label, True, color)
        label_rect = label.get_rect(midright=(self.bar.left - 28, self.bar.centery))
        surface.blit(label, label_rect)
        if selected:
            draw_marker(surface, label_rect.left - 12, self.bar.centery)

        pygame.draw.rect(surface, C['btn'], self.bar)
        fill = pygame.Rect(self.bar.topleft, (self.bar.w * self.percent // 100, self.bar.h))
        pygame.draw.rect(surface, C['title'] if selected else C['text_dim'], fill)
        pygame.draw.rect(surface, C['btn_border'], self.bar, 2)
        handle = pygame.Rect(0, 0, 10, self.bar.h + 12)
        handle.center = (fill.right, self.bar.centery)
        pygame.draw.rect(surface, color, handle)

        value = self._font.render(f"{self.percent}%", True, color)
        surface.blit(value, value.get_rect(midleft=(self.bar.right + 28, self.bar.centery)))


class SettingsState(BaseState):

    def __init__(self, sm):
        self._sm = sm
        sw, sh   = sm.screen.get_size()
        font_row = font(28, bold=True)

        self._title    = font(52, bold=True).render('SETTINGS', True, C['title'])
        self._sliders  = [
            VolumeSlider('MUSIC', sw // 2, sh // 2 - 20, font_row,
                         lambda: sound.music_volume, sound.set_music_volume),
            VolumeSlider('SFX', sw // 2, sh // 2 + 40, font_row,
                         lambda: sound.sfx_volume, sound.set_sfx_volume, preview=_PREVIEW_SFX),
        ]
        self._back     = TextButton((sw // 2, sh // 2 + 130), 'BACK', font_row)
        self._rows     = [*self._sliders, self._back]
        self._selected = 0
        self._return_to = State.MAIN_MENU

    def on_enter(self):
        self._selected  = 0
        self._return_to = self._sm.previous  # startmenyen eller pausemenyen

    def _leave(self):
        for slider in self._sliders:
            if slider.dragging:
                slider.finish()
        self._sm.transition(self._return_to)

    def handle_event(self, event: pygame.event.Event):
        dragged = next((s for s in self._sliders if s.dragging), None)
        if dragged and event.type == pygame.MOUSEMOTION:
            dragged.drag_to(event.pos[0])
            return
        if dragged and event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            dragged.finish()
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._leave()
            return

        self._selected = (self._selected + key_step(event, UP_KEYS, DOWN_KEYS)) % len(self._rows)
        row = self._rows[self._selected]
        if row is self._back:
            if is_confirm(event):
                self._leave()
                return
        elif direction := key_step(event, LEFT_KEYS, RIGHT_KEYS):
            row.step(direction)

        clicked = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        if clicked or event.type == pygame.MOUSEMOTION:
            for i, row in enumerate(self._rows):
                if not row.rect.collidepoint(event.pos):
                    continue
                self._selected = i
                if clicked and row is self._back:
                    self._leave()
                elif clicked:
                    row.dragging = True
                    row.drag_to(event.pos[0])

    def draw(self, surface: pygame.Surface):
        surface.fill(C['bg'])
        sw, sh = surface.get_size()
        surface.blit(self._title, (sw // 2 - self._title.get_width() // 2, sh // 2 - 140))
        for i, row in enumerate(self._rows):
            row.draw(surface, i == self._selected)
