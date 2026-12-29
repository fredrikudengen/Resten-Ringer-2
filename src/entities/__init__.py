from src.entities.player import Player
from src.entities.entity import Entity
from src.entities.enemies import (Enemy, FastEnemy, SlowEnemy, TankEnemy, ScoutEnemy, AssassinEnemy, CasterEnemy,
                      SwarmEnemy, ShooterEnemy, MarksmanEnemy, WardenBoss)

__all__ = [
    'Entity',
    'Player',
]

ENEMY_TYPES = {
    "Enemy":         Enemy,
    "FastEnemy":     FastEnemy,
    "SlowEnemy":     SlowEnemy,
    "TankEnemy":     TankEnemy,
    "ScoutEnemy":    ScoutEnemy,
    "AssassinEnemy": AssassinEnemy,
    "CasterEnemy":   CasterEnemy,
    "SwarmEnemy":    SwarmEnemy,
    "ShooterEnemy":  ShooterEnemy,
    "MarksmanEnemy": MarksmanEnemy,
    "WardenBoss":    WardenBoss
}