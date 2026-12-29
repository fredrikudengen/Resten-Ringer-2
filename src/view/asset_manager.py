import os

import pygame


def _frame_sort_key(name: str) -> tuple:
    """Tall først i tallrekkefølge (0, 1, 2, 10), deretter andre navn alfabetisk."""
    return (0, int(name), "") if name.isdigit() else (1, 0, name)


class AssetManager:

    _ASSETS_DIR = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..", "assets")
    )

    SPRITES_DIR = os.path.join(_ASSETS_DIR, "sprites")
    TILES_DIR   = os.path.join(_ASSETS_DIR, "tiles")

    def __init__(self):
        self._cache:   dict[str, pygame.Surface] = {}
        self._missing: set[str] = set()
        self._animations: dict[str, dict[str, list[str]]] = {}

    def get(self, name: str) -> pygame.Surface | None:
        """
        Load and cache an image by name.

        Maps name → assets/sprites/{name}.png
        Returns None (with one-time warning) if file is missing.
        """
        return self._load(self.SPRITES_DIR, name, f"sprite:{name}")

    def animations(self, folder: str) -> dict[str, list[str]]:
        """
        Finn alle animasjonene i en sprite-mappe, så koden slipper å liste filene.

        Navnet på filen eller undermappen blir navnet på animasjonen:
            enemy/slow/idle.png             → "idle":   ["enemy/slow/idle"]
            enemy/slow/walk/0.png … 4.png   → "walk":   ["enemy/slow/walk/0", …]
        En undermappe sorteres etter tallet i filnavnet (2 før 10).
        Finnes både idle.png og idle/, brukes mappen.
        """
        if folder in self._animations:
            return self._animations[folder]

        root = os.path.join(self.SPRITES_DIR, folder)
        found: dict[str, list[str]] = {}
        if not os.path.isdir(root):
            print(f"[AssetManager] Sprite folder not found: {root}")
        else:
            for entry in sorted(os.listdir(root)):
                full = os.path.join(root, entry)
                if os.path.isdir(full):
                    frames = sorted((f[:-4] for f in os.listdir(full) if f.endswith(".png")),
                                    key=_frame_sort_key)
                    if frames:
                        if entry in found:
                            print(f"[AssetManager] Both {entry}.png and {entry}/ in {root}, using the folder")
                        found[entry] = [f"{folder}/{entry}/{f}" for f in frames]
                elif entry.endswith(".png"):
                    name = entry[:-4]
                    if name in found:
                        print(f"[AssetManager] Both {name}.png and {name}/ in {root}, using the folder")
                    else:
                        found[name] = [f"{folder}/{name}"]

        self._animations[folder] = found
        return found

    def has_folder(self, folder: str) -> bool:
        """Om sprite-mappen finnes. Spør først når mappen er valgfri; animations() advarer om den mangler."""
        return os.path.isdir(os.path.join(self.SPRITES_DIR, folder))

    def get_tile(self, name: str) -> pygame.Surface | None:
        """
        Load and cache a tile texture by name.

        Maps name → assets/tiles/{name}.png
        Returns None (with one-time warning) if file is missing.
        """
        return self._load(self.TILES_DIR, name, f"tile:{name}")

    # ------------------------------------------------------------------ #
    #  Internals
    # ------------------------------------------------------------------ #

    def _load(self, directory: str, name: str, key: str) -> pygame.Surface | None:
        if key in self._cache:
            return self._cache[key]

        if key in self._missing:
            return None

        path = os.path.join(directory, f"{name}.png")
        if not os.path.isfile(path):
            print(f"[AssetManager] Image not found: {path}")
            self._missing.add(key)
            return None

        try:
            image = pygame.image.load(path).convert_alpha()
            self._cache[key] = image
            return image
        except pygame.error as e:
            print(f"[AssetManager] Failed to load {path}: {e}")
            self._missing.add(key)
            return None


assets = AssetManager()
