"""Blokk-utkast av startmenyen i 640×360 (se seksjon 3 i docs/notes.md).

Grå/fargede blokker viser hvor logo, knapper, figurer, fiender og bygning skal stå.
Dette er bare layout: ingen ferdig grafikk, og spillkoden røres ikke.

    python tools/menu_mockup.py          # vis i fullskjerm (W/S + Enter, mus, ESC avslutter, G = hjelpelinjer)
    python tools/menu_mockup.py --png    # skriv PNG-ene til docs/design/

PNG-ene:
    startmeny_mockup.png        640×360, slik menyen ser ut
    startmeny_mockup_3x.png     1920×1080, samme bilde skalert 3× (ser ut som på en 1080p-skjerm)
    startmeny_guides_3x.png     1920×1080 med soner og tekst, til å legge som eget lag i Krita
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

W, H = 640, 360          # lerretet menyen tegnes i
SCALE_PREVIEW = 3        # 1920×1080
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "design"

# Et utvalg fra Resurrect 64 (lospec.com/palette-list/resurrect-64)
P = {
    "night_dark":  (0x2e, 0x22, 0x2f),
    "night":       (0x32, 0x33, 0x53),
    "night_light": (0x48, 0x4a, 0x77),
    "dusk":        (0x6b, 0x3e, 0x75),
    "purple":      (0xa8, 0x84, 0xf3),
    "grey_dark":   (0x3e, 0x35, 0x46),
    "grey":        (0x62, 0x55, 0x65),
    "grey_light":  (0x7f, 0x70, 0x8a),
    "pale":        (0xc7, 0xdc, 0xd0),
    "white":       (0xff, 0xff, 0xff),
    "yellow":      (0xf9, 0xc2, 0x2b),
    "orange":      (0xfb, 0x6b, 0x1d),
    "red":         (0xe8, 0x3b, 0x3b),
    "blue":        (0x4d, 0x9b, 0xe6),
    "cyan":        (0x8f, 0xd3, 0xff),
    "green":       (0x1e, 0xbc, 0x73),
    "skin":        (0xfd, 0xcb, 0xb0),
}

BUTTONS = ["Start", "Controls", "Settings", "Quit"]
VERSION = "v0.1.0"

# Soner (x, y, b, h) i 640×360
LOGO = (170, 22, 300, 96)
BUTTON_TOP, BUTTON_STEP = 172, 30
BUTTON_ZONE = (250, 160, 140, 4 * BUTTON_STEP + 4)
BUILDING = (470, 70, 120, 250)
# Figurene: høyder i forhold til hverandre som i spillet (Fredrik 96, Jonathan 80, Johanne 56, Leila 48)
HEROES = [
    ("Fredrik",  "pistol",      (42, 0, 50, 92),  "blue"),
    ("Jonathan", "hagle",       (98, 0, 48, 82),  "orange"),
    ("Johanne",  "maskingevær", (152, 0, 38, 66), "purple"),
    ("Leila",    "snikskytter", (6, 0, 32, 58),   "green"),
]
GROUND_Y = 330  # der føttene står
DRESSMANN = (604, 168, 36, 84)            # kikker inn fra høyre kant
RATS = [(410, 318, 22, 12), (438, 322, 18, 10), (232, 334, 16, 9)]
SPIDER = (590, 40, 26, 18)                # henger ned fra toppen


def _font(size: int, bold: bool = False):
    import pygame
    f = pygame.font.Font(None, size)
    f.set_bold(bold)
    return f


def _rect(r):
    import pygame
    return pygame.Rect(r)


def draw_scene(surf, selected: int) -> None:
    """Tegner selve menyen (det spilleren ser) i 640×360."""
    import pygame

    # Himmel: tre bånd, mørkest øverst
    surf.fill(P["night_dark"])
    pygame.draw.rect(surf, P["night"], (0, 90, W, 140))
    pygame.draw.rect(surf, P["night_light"], (0, 200, W, 60))
    pygame.draw.circle(surf, P["pale"], (96, 52), 18)            # måne
    for sx, sy in [(30, 20), (250, 12), (400, 30), (520, 18), (600, 60), (140, 100), (330, 140)]:
        surf.set_at((sx, sy), P["white"])

    # Bygningen: fire etasjer, ett lys per etasje (kjeller, NAV, datasenter, ovalt kontor)
    bx, by, bw, bh = BUILDING
    pygame.draw.rect(surf, P["grey_dark"], (bx, by, bw, bh))
    floors = [("yellow", 1), ("pale", 2), ("cyan", 3), ("red", 4)]  # nederst og opp
    fh = (bh - 20) // 4
    for color, n in floors:
        fy = by + bh - n * fh - 10
        for i in range(4):
            pygame.draw.rect(surf, P[color], (bx + 12 + i * 26, fy + 14, 14, 18))
    pygame.draw.rect(surf, P["grey_dark"], (bx + 40, by - 24, 40, 24))   # takoppbygg

    # Bakken og forgrunn
    pygame.draw.rect(surf, P["grey_dark"], (0, GROUND_Y, W, H - GROUND_Y))
    pygame.draw.polygon(surf, P["night_dark"],
                        [(0, H), (0, 300), (60, 312), (140, 336), (260, 352), (260, H)])
    pygame.draw.polygon(surf, P["night_dark"],
                        [(W, H), (W, 320), (560, 340), (470, 354), (470, H)])

    # Heltene (silhuetter med hode), føttene på GROUND_Y
    for _, _, (x, _, w, h), color in HEROES:
        top = GROUND_Y - h
        head = max(10, w // 2)
        pygame.draw.rect(surf, P[color], (x, top + head, w, h - head), border_radius=4)
        pygame.draw.circle(surf, P["skin"], (x + w // 2, top + head // 2 + 2), head // 2 + 2)
        pygame.draw.rect(surf, P["night_dark"], (x, top + head, w, h - head), 1, border_radius=4)

    # Fiender
    dx, dy, dw, dh = DRESSMANN
    pygame.draw.rect(surf, P["night_dark"], (dx, dy + 18, dw, dh - 18))
    pygame.draw.circle(surf, P["skin"], (dx + 12, dy + 10), 11)
    pygame.draw.rect(surf, P["night_dark"], (dx + 2, dy + 6, 18, 5))          # solbriller
    for r in RATS:
        pygame.draw.ellipse(surf, P["grey_light"], r)
    sx, sy, sw, sh = SPIDER
    pygame.draw.line(surf, P["grey_light"], (sx + sw // 2, 0), (sx + sw // 2, sy))
    pygame.draw.ellipse(surf, P["night_dark"], (sx, sy, sw, sh))

    # Mørk «vignett» bak knappene, så teksten leses godt
    shade = pygame.Surface((BUTTON_ZONE[2] + 40, BUTTON_ZONE[3] + 20), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 90))
    surf.blit(shade, (BUTTON_ZONE[0] - 20, BUTTON_ZONE[1] - 10))

    # Logo (plassholder)
    lx, ly, lw, lh = LOGO
    pygame.draw.rect(surf, P["night_dark"], LOGO)
    pygame.draw.rect(surf, P["orange"], LOGO, 3)
    t = _font(44, bold=True).render("RESTEN RINGER", False, P["white"])
    surf.blit(t, (lx + (lw - t.get_width()) // 2, ly + 14))
    t2 = _font(56, bold=True).render("2", False, P["orange"])
    surf.blit(t2, (lx + (lw - t2.get_width()) // 2, ly + 46))

    # Knappene: ren tekst, markert = hvit med markør, umarkert = grå
    f = _font(26)
    for i, label in enumerate(BUTTONS):
        col = P["white"] if i == selected else P["grey_light"]
        t = f.render(label.upper(), False, col)
        x = W // 2 - t.get_width() // 2
        y = BUTTON_TOP + i * BUTTON_STEP
        surf.blit(t, (x, y))
        if i == selected:
            pygame.draw.polygon(surf, P["yellow"], [(x - 14, y + 3), (x - 6, y + 8), (x - 14, y + 13)])

    # Versjon nede til høyre
    v = _font(18).render(VERSION, False, P["grey_light"])
    surf.blit(v, (W - v.get_width() - 8, H - v.get_height() - 6))


def button_rects() -> list:
    import pygame
    return [pygame.Rect(BUTTON_ZONE[0], BUTTON_TOP + i * BUTTON_STEP - 4, BUTTON_ZONE[2], BUTTON_STEP - 2)
            for i in range(len(BUTTONS))]


def draw_guides(surf, scale: int) -> None:
    """Soner og forklaringer, tegnet i full oppløsning (scale × 640×360)."""
    import pygame

    f = _font(14 * scale // 2 + 6)

    def zone(r, color, label):
        x, y, w, h = (v * scale for v in r)
        pygame.draw.rect(surf, P[color], (x, y, w, h), 2)
        surf.blit(f.render(label, True, P[color]), (x + 4, y - f.get_height() - 2 if y > 40 else y + h + 4))

    zone(LOGO, "yellow", "LOGO (egen PNG, gjennomsiktig)")
    zone(BUTTON_ZONE, "white", "KNAPPER (tekst fra koden)")
    zone(BUILDING, "cyan", "BYGNINGEN – ett lys per etasje")
    for name, gun, (x, _, w, h), color in HEROES:
        zone((x, GROUND_Y - h, w, h), color, "")
        surf.blit(f.render(name, True, P[color]), (x * scale, (GROUND_Y - h) * scale - 22))
    zone(DRESSMANN, "red", "")
    t = f.render("Dressmannen", True, P["red"])
    surf.blit(t, (DRESSMANN[0] * scale - t.get_width() - 6, DRESSMANN[1] * scale))
    zone((400, 312, 70, 24), "grey_light", "rotter")
    zone(SPIDER, "grey_light", "edderkopp")
    # Rolig midtsone
    zone((196, 128, 248, 200), "grey", "")
    surf.blit(f.render("hold midten rolig og mørk", True, P["grey"]), (202 * scale, 300 * scale))
    # Bakkelinje
    pygame.draw.line(surf, P["orange"], (0, GROUND_Y * scale), (W * scale, GROUND_Y * scale), 1)
    surf.blit(f.render(f"bakkelinje y={GROUND_Y}", True, P["orange"]), (8, GROUND_Y * scale + 4))
    # 16:10 (640×400): 20 px ekstra over og under blir synlig. Hold viktige ting innenfor 640×360.
    surf.blit(f.render("640×360 · 3× = 1920×1080 · på 16:10 vises 20 px mer himmel/bakke, ingenting viktig helt i kanten",
                       True, P["pale"]), (8, 8))


def write_pngs() -> None:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    import pygame
    pygame.init()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = pygame.Surface((W, H))
    draw_scene(base, selected=0)
    pygame.image.save(base, OUT_DIR / "startmeny_mockup.png")
    big = pygame.transform.scale(base, (W * SCALE_PREVIEW, H * SCALE_PREVIEW))
    pygame.image.save(big, OUT_DIR / "startmeny_mockup_3x.png")
    guides = pygame.Surface(big.get_size(), pygame.SRCALPHA)
    draw_guides(guides, SCALE_PREVIEW)
    pygame.image.save(guides, OUT_DIR / "startmeny_guides_3x.png")
    preview = big.copy()
    preview.blit(guides, (0, 0))
    pygame.image.save(preview, OUT_DIR / "startmeny_mockup_guides_3x.png")
    print(f"Skrev PNG-er til {OUT_DIR}")


def run_window() -> None:
    import pygame
    pygame.init()
    screen = pygame.display.set_mode((W, H), pygame.FULLSCREEN | pygame.SCALED)
    canvas = pygame.Surface((W, H))
    guides = pygame.Surface((W * SCALE_PREVIEW, H * SCALE_PREVIEW), pygame.SRCALPHA)
    draw_guides(guides, SCALE_PREVIEW)
    guides = pygame.transform.smoothscale(guides, (W, H))
    selected, show_guides = 0, False
    rects = button_rects()
    clock = pygame.time.Clock()
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_w, pygame.K_UP):
                    selected = (selected - 1) % len(BUTTONS)
                elif e.key in (pygame.K_s, pygame.K_DOWN):
                    selected = (selected + 1) % len(BUTTONS)
                elif e.key == pygame.K_g:
                    show_guides = not show_guides
                elif e.key == pygame.K_RETURN:
                    print(f"Valgt: {BUTTONS[selected]}")
            if e.type == pygame.MOUSEMOTION:
                for i, r in enumerate(rects):
                    if r.collidepoint(e.pos):
                        selected = i
        draw_scene(canvas, selected)
        if show_guides:
            canvas.blit(guides, (0, 0))
        screen.blit(canvas, (0, 0))
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    if "--png" in sys.argv:
        write_pngs()
    else:
        run_window()
