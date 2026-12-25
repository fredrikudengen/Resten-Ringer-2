from __future__ import annotations

import pygame


# Colour palette for menus and overlays (HUD has its own in constants.HUD_COLORS)
C: dict[str, tuple] = {
    'bg':           (12,  12,  18),
    'panel':        (20,  20,  30,  210),
    'title':        (255, 210, 60),
    'text':         (230, 230, 230),
    'text_dim':     (130, 130, 150),
    'btn':          (35,  35,  50),
    'btn_hover':    (60,  60,  90),
    'btn_border':   (80,  80,  120),
    'btn_selected': (80,  140, 255),
    'danger':       (220, 55,  55),
    'overlay':      (0,   0,   0,   160),
    'stat_label':   (160, 160, 180),
    'stat_value':   (255, 210, 60),
}


class Button:

    def __init__(self, rect: pygame.Rect, label: str, font: pygame.font.Font):
        self.rect    = rect
        self.label   = label
        self._font   = font
        self.hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, surface: pygame.Surface, selected: bool = False):
        color = (
            C['btn_selected'] if selected
            else C['btn_hover'] if self.hovered
            else C['btn']
        )
        pygame.draw.rect(surface, color,          self.rect, border_radius=8)
        pygame.draw.rect(surface, C['btn_border'], self.rect, 2, border_radius=8)
        text = self._font.render(self.label, True, C['text'])
        surface.blit(text, (
            self.rect.centerx - text.get_width()  // 2,
            self.rect.centery - text.get_height() // 2,
        ))


UP_KEYS      = (pygame.K_w, pygame.K_UP)
DOWN_KEYS    = (pygame.K_s, pygame.K_DOWN)
LEFT_KEYS    = (pygame.K_a, pygame.K_LEFT)
RIGHT_KEYS   = (pygame.K_d, pygame.K_RIGHT)
CONFIRM_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)


def key_step(event: pygame.event.Event, back: tuple, forward: tuple) -> int:
    """-1 eller 1 hvis eventet er et trykk på en av tastene i `back`/`forward`, ellers 0."""
    if event.type != pygame.KEYDOWN:
        return 0
    return (event.key in forward) - (event.key in back)


def is_confirm(event: pygame.event.Event) -> bool:
    return event.type == pygame.KEYDOWN and event.key in CONFIRM_KEYS


def draw_marker(surface: pygame.Surface, right: int, centery: int, size: int = 8):
    """Trekanten som peker på det valgte menypunktet. `right` er spissen."""
    pygame.draw.polygon(surface, C['title'], [
        (right - size * 3 // 2, centery - size), (right, centery), (right - size * 3 // 2, centery + size),
    ])


class TextButton:
    """Menypunkt som ren tekst, sentrert på `center`. Det valgte er lyst og har en markør."""

    def __init__(self, center: tuple[int, int], label: str, font: pygame.font.Font):
        self.label   = label
        self._normal = font.render(label, True, C['text_dim'])
        self._bright = font.render(label, True, C['text'])
        self._text   = self._normal.get_rect(center=center)
        self.rect    = self._text.inflate(48, 16)  # litt større enn teksten, så den er lett å treffe

    def draw(self, surface: pygame.Surface, selected: bool = False):
        surface.blit(self._bright if selected else self._normal, self._text)
        if selected:
            draw_marker(surface, self._text.left - 12, self._text.centery)


class TextMenu:
    """Loddrett liste med TextButton, styrt med W/S (eller pilene) + Enter og med musa."""

    def __init__(self, labels: list[str], centerx: int, top: int, step: int, font: pygame.font.Font):
        self.buttons  = [TextButton((centerx, top + i * step), label, font) for i, label in enumerate(labels)]
        self.selected = 0

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """Returnerer teksten på punktet som ble valgt, ellers None."""
        self.selected = (self.selected + key_step(event, UP_KEYS, DOWN_KEYS)) % len(self.buttons)
        if is_confirm(event):
            return self.buttons[self.selected].label

        clicked = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
        if clicked or event.type == pygame.MOUSEMOTION:
            for i, button in enumerate(self.buttons):
                if button.rect.collidepoint(event.pos):
                    self.selected = i
                    return button.label if clicked else None
        return None

    def draw(self, surface: pygame.Surface):
        for i, button in enumerate(self.buttons):
            button.draw(surface, selected=i == self.selected)


def draw_overlay(surface: pygame.Surface):
    overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    overlay.fill(C['overlay'])
    surface.blit(overlay, (0, 0))


def draw_panel(surface: pygame.Surface, rect: pygame.Rect, radius: int = 12):
    panel = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    panel.fill(C['panel'])
    surface.blit(panel, rect.topleft)
    pygame.draw.rect(surface, C['btn_border'], rect, 2, border_radius=radius)