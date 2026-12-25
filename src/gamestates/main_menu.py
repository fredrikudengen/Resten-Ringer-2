from __future__ import annotations

import math
import pygame

from src.core.constants import MENU_MUSIC
from src.gamestates.basestate import BaseState, State
from src.gamestates.ui_helpers import C, TextMenu
from src.view.fonts import font
from src.view.sound_manager import sound


class MainMenuState(BaseState):

    def __init__(self, sm):
        self._sm = sm
        sw, sh   = sm.screen.get_size()
        font_title = font(52, bold=True)
        font_btn   = font(28, bold=True)
        font_sub   = font(16)

        self._title    = font_title.render('Resten Ringer 2', True, C['title'])
        self._subtitle = font_sub.render('Klar for en runde til?', True, C['text_dim'])

        self._menu = TextMenu(['START', 'SETTINGS', 'QUIT'], sw // 2, sh // 2 + 6, 60, font_btn)

        self._t = 0.0

    def on_enter(self):
        # Fra figurvalget og innstillingene spilles menysangen allerede, og da skal den ikke starte på nytt
        if sound.current_music != MENU_MUSIC:
            sound.play_music_with_intro(MENU_MUSIC)

    def handle_event(self, event: pygame.event.Event):
        choice = self._menu.handle_event(event)
        if choice == 'START':
            self._sm.transition(State.CHARACTER_SELECT)
        elif choice == 'SETTINGS':
            self._sm.transition(State.SETTINGS)
        elif choice == 'QUIT':
            self._sm.running = False

    def update(self, dt: int):
        self._t += dt * 0.001

    def draw(self, surface: pygame.Surface):
        surface.fill(C['bg'])
        sw, sh = surface.get_size()

        # Pulsing title alpha
        title_copy = self._title.copy()
        title_copy.set_alpha(int(220 + 35 * math.sin(self._t * 1.5)))

        surface.blit(title_copy,    (sw // 2 - self._title.get_width()    // 2, sh // 2 - 140))
        surface.blit(self._subtitle,(sw // 2 - self._subtitle.get_width() // 2, sh // 2 - 88))

        self._menu.draw(surface)
