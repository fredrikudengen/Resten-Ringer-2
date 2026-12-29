import pygame
from pygame.math import Vector2
from src.core import constants
from src.view.sprite import Sprite


class Entity:
    """rect er hele bildet, og styrer tegning, sikting og plukking av powerups.

    To mindre bokser følger rect, begge i px og målt fra bunnen av bildet (se dem med P i spillet):
      wall_box : (bredde, høyde) ved føttene, mot vegger og dører. None = 50 % × 70 % av bildet.
                 Toppen må ligge over midten av bildet, ellers kan pos havne inne i en veggrute
      hurt_box : (bredde, høyde, x, bunn) mot kuler og slag. x er fra midten når figuren ser mot
                 høyre (speiles), bunn er lufta under. None = hele bildet
    """
    wall_box: tuple[int, int] | None = None
    hurt_box: tuple[int, int, int, int] | None = None

    def __init__(self, x, y):
        """
        Initialiser entity.
        
        Args:
            x, y: Startposisjon (top-left)
            width, height: Størrelse
            """
        self.knockback_friction = 0.85
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.pos  = Vector2(self.rect.center)
        self.knockback_velocity    = pygame.math.Vector2(0, 0)
        self.sprite = Sprite(frames={},
                             base_size=(self.width, self.height),
                             fallback_color=self.color)

    def draw(self, screen, camera):
        """
        Tegn entity. Override for custom tegning.

        Args:
            screen: pygame Surface
            camera: Camera objekt med .apply(rect) metode
        """
        draw_rect = camera.apply(self.rect)
        self.sprite.draw(screen, draw_rect)


    @property
    def _mirrored(self) -> bool:
        """Om figuren ser mot venstre."""
        return False

    @property
    def wall_rect(self) -> pygame.Rect:
        w, h = self.wall_box or (int(self.width * 0.5), int(self.height * 0.7))
        return pygame.Rect(self.rect.centerx - w // 2, self.rect.bottom - h, w, h)

    @property
    def hurt_rect(self) -> pygame.Rect:
        if self.hurt_box is None:
            return self.rect
        w, h, x, bottom = self.hurt_box
        return pygame.Rect(self.rect.centerx + (-x if self._mirrored else x) - w // 2,
                           self.rect.bottom - bottom - h, w, h)

    def check_collision(self, obstacles):
        """
        Sjekk kollisjon med obstacles.
        
        Args:
            obstacles: Liste av pygame.Rect objekter
            
        Returns:
            bool: True hvis kollisjon, False ellers
        """
        return self.wall_rect.collidelist(obstacles) != -1
    
    def _grid_pos(self):
        """
        Returner grid-koordinat (gx, gy) basert på TILE_SIZE.
        
        Returns:
            tuple: (grid_x, grid_y)
        """
        T = constants.TILE_SIZE
        return (int(self.pos.x) // T, int(self.pos.y) // T)
    
    def _sync_rect_from_pos(self):
        """
        Synkroniser heltalls-rect fra float-posisjon (senter).
        Viktig for smooth subpixel bevegelse!
        """
        self.rect.centerx = int(round(self.pos.x))
        self.rect.centery = int(round(self.pos.y))
    
    def sync_pos_from_rect(self):
        """Synkroniser pos fra rect etter bevegelse."""
        self.pos.x = self.rect.centerx
        self.pos.y = self.rect.centery
    
    def _center_of_tile(self, gx, gy):
        """
        Der pos må være for at føttene (wall_rect) skal stå midt i grid-ruten (gx, gy).
        
        Args:
            gx, gy: Grid koordinater
            
        Returns:
            tuple: (pixel_x, pixel_y)
        """
        T = constants.TILE_SIZE
        feet_y = self.wall_rect.centery - self.rect.centery
        return (gx * T + T // 2, gy * T + T // 2 - feet_y)
    
    def place_in_tile(self, gx, gy):
        """Still føttene midt i ruten, så også store figurer spawner klar av veggene."""
        self.pos.update(self._center_of_tile(gx, gy))
        self._sync_rect_from_pos()

    def _dist2(self, a1, a2, b1, b2):
        """
        Kvadrert euklidisk distanse (unngår sqrt for performance).
        
        Args:
            a1, a2: Første punkt (x, y)
            b1, b2: Andre punkt (x, y)
            
        Returns:
            int: Kvadrert distanse
        """
        dx, dy = a1 - b1, a2 - b2
        return dx * dx + dy * dy

    def update_knockback(self, obstacles, dt_ms=1000.0 / 60.0):
        """Apply knockback velocity with friction. Call every frame."""
        if self.knockback_velocity.length_squared() < 0.5:
            self.knockback_velocity.update(0, 0)
            return

        scale = dt_ms / (1000.0 / 60.0)

        old_x = self.pos.x
        self.pos.x += self.knockback_velocity.x * scale
        self._sync_rect_from_pos()
        if self.check_collision(obstacles):
            self.pos.x = old_x
            self._sync_rect_from_pos()
            self.knockback_velocity.x = 0

        old_y = self.pos.y
        self.pos.y += self.knockback_velocity.y * scale
        self._sync_rect_from_pos()
        if self.check_collision(obstacles):
            self.pos.y = old_y
            self._sync_rect_from_pos()
            self.knockback_velocity.y = 0

        self.knockback_velocity *= self.knockback_friction ** scale

    def apply_knockback(self, source_rect, strength):
        direction = pygame.math.Vector2(
                self.rect.centerx - source_rect.centerx,
                self.rect.centery - source_rect.centery
        )
        if direction.length_squared() > 0:
            direction = direction.normalize()
        else:
            direction = pygame.math.Vector2(1, 0)
        self.knockback_velocity = direction * strength