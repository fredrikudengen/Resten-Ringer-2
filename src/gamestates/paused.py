from __future__ import annotations

import pygame

from src.gamestates.basestate import BaseState, State
from src.gamestates.ui_helpers import C, TextMenu, draw_overlay, draw_panel
from src.view.fonts import font


class PausedState(BaseState):

    def __init__(self, sm, playing_state):
        self._sm      = sm
        self._playing = playing_state
        sw, sh = sm.screen.get_size()
        font_title = font(36, bold=True)
        font_btn   = font(24, bold=True)

        self._title = font_title.render('PAUSED', True, C['title'])

        self._menu = TextMenu(['RESUME', 'SETTINGS', 'MAIN MENU'], sw // 2, sh // 2 + 16, 48, font_btn)

    def on_enter(self):
        if self._sm.previous != State.SETTINGS:  # tilbake fra innstillingene: behold markeringen
            self._menu.selected = 0

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._sm.transition(State.PLAYING)
            return
        choice = self._menu.handle_event(event)
        if choice == 'RESUME':
            self._sm.transition(State.PLAYING)
        elif choice == 'SETTINGS':
            self._sm.transition(State.SETTINGS)
        elif choice == 'MAIN MENU':
            self._sm.transition(State.MAIN_MENU)

    def draw(self, surface: pygame.Surface):
        self._playing.draw(surface)
        draw_overlay(surface)

        sw, sh = surface.get_size()
        panel = pygame.Rect(sw // 2 - 130, sh // 2 - 72, 260, 220)
        draw_panel(surface, panel)

        surface.blit(self._title, (sw // 2 - self._title.get_width() // 2, sh // 2 - 48))
        self._menu.draw(surface)
