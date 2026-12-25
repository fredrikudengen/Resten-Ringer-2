import os
import random

import pygame

class SoundManager:

    _PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    SFX_DIR            = os.path.join(_PROJECT_ROOT, "assets", "sfx")
    MUSIC_DIR          = os.path.join(_PROJECT_ROOT, "assets", "music")
    DEFAULT_THROTTLE_MS = 60
    # Lyder som trenger lengre pause enn standard: ser et helt rom deg samtidig, skal det bare komme ett varsel.
    THROTTLE_MS = {"enemy/alert": 500}
    # Lyder som bare spilles av og til (0–1), så de ikke blir repetitive. Trekningen gjelder hele
    # pausen over: seks fiender som ser deg samtidig, gir én sjanse og ikke seks.
    CHANCE = {"enemy/alert": 0.25}

    # Volumet spilleren velger går fra 0 til 1. Her står hvor høyt 1 faktisk er: lydeffektene er
    # mye kraftigere enn musikken, så de får et lavere tak. Standardvolumet er midt på skalaen.
    SFX_MAX_GAIN   = 0.3
    MUSIC_MAX_GAIN = 1.0

    def __init__(self):
        self._sounds:      dict[str, pygame.mixer.Sound] = {}
        self._variants:    dict[str, list[pygame.mixer.Sound]] = {}
        self._last_variant: dict[str, int] = {}
        self._last_played: dict[str, int] = {}
        self._missing:     set[str] = set()
        self._initialized  = False

        self._throttle_ms  = self.DEFAULT_THROTTLE_MS
        self._sfx_volume   = 0.5
        self._music_volume = 0.5

        # Music plays on a channel reserved at init so the SFX system
        # (which calls snd.play() without picking a channel) can never
        # steal it out from under the currently playing track.
        self._music_channel: pygame.mixer.Channel | None = None
        self._loop_sound:    pygame.mixer.Sound | None = None
        self._looping        = False
        self.current_music:  str | None = None  # sangen som spilles nå

    # ------------------------------------------------------------------ #
    #  SFX
    # ------------------------------------------------------------------ #

    def play(self, name: str, volume: float = 1.0):
        """
        Play a view effect by name.

        Maps name → assets/sfx/{name}.ogg, or, if that file doesn't exist, to the
        variants {name}_0.ogg, {name}_1.ogg … – a random one is picked each time,
        never the same one twice in a row.
        `volume` scales this one sound relative to the player's SFX volume.
        Throttled: same name won't replay within throttle_ms (or its own entry in THROTTLE_MS).
        Missing files log a warning once, never crash.
        """
        self._ensure_init()

        now = pygame.time.get_ticks()
        if name in self._last_played:
            if now - self._last_played[name] < self.THROTTLE_MS.get(name, self._throttle_ms):
                return

        variants = self._load_variants(name)
        if not variants:
            return
        self._last_played[name] = now
        if random.random() >= self.CHANCE.get(name, 1.0):
            return
        snd = variants[self._pick_variant(name, len(variants))]

        snd.set_volume(volume * self._sfx_volume * self.SFX_MAX_GAIN)
        snd.play()

    # ------------------------------------------------------------------ #
    #  Music
    # ------------------------------------------------------------------ #

    def play_music_with_intro(self, name: str, fade_ms: int = 1000):
        """
        Start background music that plays a one-shot intro before looping.

        Maps name → assets/music/{name}-intro.* (played once) followed by
        assets/music/{name}.* (looped forever). If no intro track exists,
        falls back to looping the main track directly.
        If the main track is missing, the current music fades out instead.
        """
        self._ensure_init()

        loop = self._load_music(name)
        if loop is None:
            self.stop_music()  # stille er bedre enn at forrige sang fortsetter
            return

        self._looping = False
        self._music_channel.stop()
        self.current_music = name

        intro = self._load_music(f"{name}-intro")
        if intro is not None:
            self._loop_sound = loop
            self._looping = True
            self._music_channel.play(intro, fade_ms=fade_ms)
            self._music_channel.queue(loop)
        else:
            self._music_channel.play(loop, loops=-1, fade_ms=fade_ms)

    def update(self):
        """
        Call once per frame. Re-queues the looping track whenever the
        channel's queue empties, keeping it playing indefinitely.
        """
        if self._looping and self._music_channel.get_queue() is None:
            self._music_channel.queue(self._loop_sound)

    def stop_music(self, fade_ms: int = 500):
        """Stop current music with fade-out."""
        self._ensure_init()
        self._looping = False
        self.current_music = None
        self._music_channel.fadeout(fade_ms)

    # ------------------------------------------------------------------ #
    #  Volume
    # ------------------------------------------------------------------ #

    @property
    def sfx_volume(self) -> float:
        return self._sfx_volume

    @property
    def music_volume(self) -> float:
        return self._music_volume

    def set_sfx_volume(self, vol: float):
        self._sfx_volume = max(0.0, min(1.0, vol))

    def set_music_volume(self, vol: float):
        self._music_volume = max(0.0, min(1.0, vol))
        # Volumet settes på sangene og ikke på kanalen: en fade på kanalen overskriver
        # kanalvolumet, så en endring midt i en fade ville gått tapt.
        for key, snd in self._sounds.items():
            if key.startswith("music:"):
                snd.set_volume(self._music_volume * self.MUSIC_MAX_GAIN)

    # ------------------------------------------------------------------ #
    #  Internals
    # ------------------------------------------------------------------ #

    def _ensure_init(self):
        """Lazy-init mixer on first use."""
        if self._initialized:
            return
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.set_num_channels(16)
        # Reserve channel 0 for music so pygame's automatic channel
        # allocation (used by snd.play() for SFX) never grabs it.
        pygame.mixer.set_reserved(1)
        self._music_channel = pygame.mixer.Channel(0)
        self._initialized = True

    def _pick_variant(self, name: str, count: int) -> int:
        """Tilfeldig variant, men aldri den samme som sist (med mindre det bare finnes én)."""
        last = self._last_variant.get(name)
        choices = [i for i in range(count) if i != last] or [0]
        idx = random.choice(choices)
        self._last_variant[name] = idx
        return idx

    @classmethod
    def variant_paths(cls, name: str) -> list[str]:
        """Filene som hører til et lydnavn: {name}.ogg alene, ellers {name}_0.ogg, {name}_1.ogg … i rekkefølge."""
        single = os.path.join(cls.SFX_DIR, f"{name}.ogg")
        if os.path.isfile(single):
            return [single]
        paths = []
        while os.path.isfile(p := os.path.join(cls.SFX_DIR, f"{name}_{len(paths)}.ogg")):
            paths.append(p)
        return paths

    def _load_variants(self, name: str) -> list[pygame.mixer.Sound]:
        """Last og cache alle variantene av en lyd. Tom liste (med én advarsel) hvis ingen finnes."""
        if name in self._variants:
            return self._variants[name]
        if name in self._missing:
            return []

        paths = self.variant_paths(name)
        if not paths:
            print(f"[SoundManager] SFX not found: {os.path.join(self.SFX_DIR, name)}(.ogg|_0.ogg)")
            self._missing.add(name)
            return []

        sounds = []
        for path in paths:
            try:
                sounds.append(pygame.mixer.Sound(path))
            except pygame.error as e:
                print(f"[SoundManager] Failed to load {path}: {e}")
        if not sounds:
            self._missing.add(name)
        self._variants[name] = sounds
        return sounds

    def _load_music(self, name: str) -> pygame.mixer.Sound | None:
        """Load and cache a music track. Returns None if missing."""
        key = f"music:{name}"
        if key in self._sounds:
            return self._sounds[key]

        if key in self._missing:
            return None

        for ext in (".wav", ".ogg"):
            path = os.path.join(self.MUSIC_DIR, f"{name}{ext}")
            if os.path.isfile(path):
                try:
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(self._music_volume * self.MUSIC_MAX_GAIN)
                    self._sounds[key] = snd
                    return snd
                except pygame.error as e:
                    print(f"[SoundManager] Failed to load {path}: {e}")
                    self._missing.add(key)
                    return None

        print(f"[SoundManager] Music not found: {name}")
        self._missing.add(key)
        return None


sound = SoundManager()