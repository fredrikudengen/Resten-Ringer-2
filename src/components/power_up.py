import pygame
from src.core import constants
from src.view.sprite import Sprite

ICON_SIZE = 64


class BasePowerup:
    icon_frame = None
    color = constants.WHITE
    sound_name = "ui/powerup"  # spilles når den plukkes opp

    def __init__(self, x, y):
        self.size = constants.TILE_SIZE
        self.rect = pygame.Rect(x, y, self.size, self.size)
        self.sprite = Sprite(
            frames={"idle": self.icon_frame} if self.icon_frame else {},
            base_size=(ICON_SIZE, ICON_SIZE),
            fallback_color=self.color
        )

    def apply(self, player):
        pass

    def draw(self, screen, camera):
        draw_rect = camera.apply(self.rect)

        icon_rect = pygame.Rect(0, 0, ICON_SIZE, ICON_SIZE)
        icon_rect.center = draw_rect.center
        self.sprite.draw(screen, icon_rect)

class HealthPowerup(BasePowerup):
    icon_frame = "ui/health"
    sound_name = "ui/powerup_health"
    color = constants.RED

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = 'HealthPowerup'
    def apply(self, player):
        player.apply_powerup(self.name)

class SpeedPowerup(BasePowerup):
    icon_frame = "ui/speed"
    sound_name = "ui/powerup_speed"
    color = constants.YELLOW

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = 'SpeedPowerup'
    def apply(self, player):
        player.apply_powerup(self.name)

class AttackPowerup(BasePowerup):
    icon_frame = "ui/attack"
    sound_name = "ui/powerup_attack"
    color = constants.GREEN

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = 'AttackPowerup'
    def apply(self, player):
        player.apply_powerup(self.name)

class ShieldPowerup(BasePowerup):
    icon_frame = "ui/shield"
    sound_name = "ui/powerup_shield"
    color = constants.BLUE

    def __init__(self, x, y):
        super().__init__(x, y)
        self.name = 'ShieldPowerup'
    def apply(self, player):
        player.apply_powerup(self.name)

POWERUP_TYPES = {
    "Powerup": BasePowerup,
    "ShieldPowerup": ShieldPowerup,
    "SpeedPowerup": SpeedPowerup,
    "HealthPowerup": HealthPowerup,
    "AttackPowerup": AttackPowerup,
}
