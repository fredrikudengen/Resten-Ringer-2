from __future__ import annotations

import pygame

from src.gamestates.basestate import BaseState, State
from src.core import constants, debug
from src.controller import player_input
from src.rooms.minimap import Minimap


class PlayingState(BaseState):
    """
    Delegates update/draw to the existing game objects.
    Requires sm.world, sm.player, sm.room_manager, sm.hud, sm.camera
    to be set up by StateMachine.start_game() before entering this state.
    """

    def __init__(self, sm):
        self._sm = sm
        self._shoot_requested = False
        self._reload_requested = False
        self._mouse_held = False
        self._minimap = Minimap()
        self._last_dt = 0

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._sm.transition(State.PAUSED)
            if event.key == pygame.K_r:
                self._reload_requested = True
            if event.key == pygame.K_p:
                debug.toggle()
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                self._mouse_held = True
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self._mouse_held = False

    def update(self, dt: int):
        sm = self._sm
        self._last_dt = dt

        player_input(sm.player, sm.world.obstacles, sm.camera, dt)
        sm.camera.update(sm.player.rect, pygame.mouse.get_pos(), dt)
        sm.world.update(dt, sm.player, sm.world.obstacles)
        sm.room_manager.update(sm.player)

        if self._mouse_held or self._shoot_requested:
            mx, my = pygame.mouse.get_pos()
            world_mouse = sm.camera.screen_to_world(mx, my)
            bullets = sm.player.shoot(world_mouse)
            sm.world.add_bullets(bullets, sm.player.rect.center)
            self._shoot_requested = False

        if self._reload_requested:
            sm.player.gun.start_reload()
            self._reload_requested = False

        sm.player.gun.update_reload()

        self._apply_camera_shakes()

        if sm.room_manager.pending_boss_reward:
            sm.room_manager.pending_boss_reward = False
            sm.transition(State.BOSS_REWARD)
            return

        if sm.room_manager.pending_room_reward:
            sm.room_manager.pending_room_reward = False
            sm.transition(State.ROOM_REWARD)
            return

        if not sm.player.alive:
            self._sm.transition(State.GAME_OVER)

    def _apply_camera_shakes(self):
        """Entitetene kjenner ikke kameraet: de melder fra, og ristingen startes her."""
        sm = self._sm
        for enemy in sm.world.enemies:
            if getattr(enemy, 'did_slam', False):
                sm.camera.shake(8, 400)
                enemy.did_slam = False

        if sm.player.pending_shake is not None:
            sm.camera.shake(*sm.player.pending_shake)
            sm.player.pending_shake = None

    def draw(self, surface: pygame.Surface):
        sm = self._sm
        surface.fill(constants.COLOR_BACKDROP)
        sm.world.draw_terrain(surface, sm.camera)
        sm.room_manager.draw_doors(surface)
        sm.world.draw_entities(surface, sm.camera)
        sm.room_manager.draw_chest(surface)
        sm.player.draw(surface, sm.camera)
        debug.draw_body(surface, sm.camera, sm.player)
        fps = 1000 / self._last_dt if self._last_dt else 0
        debug.draw_overlay(surface, [
            f"FPS: {fps:.0f}",
            f"pos: {int(sm.player.pos.x)}, {int(sm.player.pos.y)}",
            f"grid: {sm.player._grid_pos()}",
        ])
        sm.hud.draw(surface, sm.player)
        self._minimap.draw(
            surface, sm.room_manager.floor_map, sm.room_manager.current_node
        )