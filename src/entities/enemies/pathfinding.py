import itertools
import math
from heapq import heappush, heappop
from collections import deque

from src.core import constants

class PathfindingMixin:

    def _has_los(self, room, enemy_x, enemy_y, player_x, player_y):
        dx = abs(player_x - enemy_x)
        dy = -abs(player_y - enemy_y)
        x_steps = 1 if enemy_x < player_x else -1
        y_steps = 1 if enemy_y < player_y else -1
        err = dx + dy

        x, y = enemy_x, enemy_y
        while True:
            if (x, y) != (enemy_x, enemy_y) and room.is_blocked(x, y):
                return False
            if x == player_x and y == player_y:
                return True

            e2 = 2 * err
            step_x = e2 >= dy
            step_y = e2 <= dx

            if step_x and step_y:
                if room.is_blocked(x + x_steps, y):
                    return False
                if room.is_blocked(x, y + y_steps):
                    return False

            if step_x:
                err += dy
                x += x_steps
            if step_y:
                err += dx
                y += y_steps

    def _micro_wander(self, room, goal_g, max_depth):
        """Neste waypoint mot goal_g for korte vandreturer (BFS + string-pulling)."""
        return self._farthest_visible(room, self._bfs_path(room, goal_g, max_depth))

    def _bfs_path(self, room, goal_g, max_depth):
        """BFS: liste med tiles fra første steg til goal_g, tom hvis ikke nåbar innen max_depth."""
        start = self._grid_pos()
        if start == goal_g:
            return []

        q = deque([start])
        came_from = {start: None}
        depth = {start: 0}
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1)]

        while q:
            x, y = q.popleft()
            if (x, y) == goal_g:
                return self._reconstruct_path(came_from, (x, y), start)

            if depth[(x, y)] >= max_depth:
                continue

            for dx, dy in dirs:
                nx, ny = x + dx, y + dy
                if (nx, ny) in came_from:
                    continue
                if room.is_blocked(nx, ny):
                    continue
                came_from[(nx, ny)] = (x, y)
                depth[(nx, ny)] = depth[(x, y)] + 1
                q.append((nx, ny))

        return []

    def _smoothed_next_waypoint(self, room, goal_g, max_expansions):
        """Neste waypoint mot goal_g (A* + string-pulling)."""
        return self._farthest_visible(room, self._astar_path(room, goal_g, max_expansions))

    def _farthest_visible(self, room, path):
        """Fjerneste tile på stien som er i siktlinje (string-pulling), eller None.

        Grid-søk med 4 retninger gir L-formede stier (først horisontalt, så
        vertikalt). Ved å gå mot det fjerneste synlige punktet på stien blir
        bevegelsen rett/diagonal i åpne rom, men følger fortsatt stien rundt vegger.
        """
        if not path:
            return None
        sx, sy = self._grid_pos()
        for node in reversed(path):
            if not self._has_los(room, sx, sy, *node):
                continue
            # Tynn siktlinje er ikke nok – hele kroppen må komme forbi hjørnene
            if self._body_path_clear(room, self.pos, self._center_of_tile(*node)):
                return node
        return path[0]

    def _body_path_clear(self, room, start_px, end_px, margin=4, step=8):
        """True hvis fiendens wall_rect (+ margin) kan feies fra start_px til end_px uten å treffe blokkerte tiles."""
        T = constants.TILE_SIZE
        feet = self.wall_rect
        half_w = feet.width / 2 + margin
        half_h = feet.height / 2 + margin
        feet_y = feet.centery - self.rect.centery
        x0, y0 = start_px
        x1, y1 = end_px
        dist = math.hypot(x1 - x0, y1 - y0)
        n = max(1, math.ceil(dist / step))

        for i in range(n + 1):
            t = i / n
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t + feet_y
            gx_min = int((cx - half_w) // T)
            gx_max = int((cx + half_w - 1e-6) // T)
            gy_min = int((cy - half_h) // T)
            gy_max = int((cy + half_h - 1e-6) // T)
            for gx in range(gx_min, gx_max + 1):
                for gy in range(gy_min, gy_max + 1):
                    if room.is_blocked(gx, gy):
                        return False
        return True

    def _astar_path(self, room, goal_g, max_expansions):
        """Liste med tiles fra første steg til goal_g (eller nærmeste nådde tile).

        Tom liste hvis start == mål, start/mål er blokkert, eller ingen fremgang.
        """
        start = self._grid_pos()

        if start == goal_g:
            return []
        if room.is_blocked(*goal_g) or room.is_blocked(*start):
            return []
        
        def h(a, b):
            return abs(a[0] - b[0]) + abs(a[1] - b[1])
        
        openh = []
        counter = itertools.count()
        g_score = {start: 0}
        came_from = {start: None}
        
        f0 = h(start, goal_g)
        heappush(openh, (f0, 0, next(counter), start))
        
        closed = set()
        expansions = 0
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        
        best_node = start
        best_h = h(start, goal_g)
        
        while openh and expansions < max_expansions:
            _, _, _, current = heappop(openh)
            
            if current in closed:
                continue
            
            closed.add(current)
            expansions += 1
            
            if current == goal_g:
                return self._reconstruct_path(came_from, current, start)
            
            h_current = h(current, goal_g)
            if h_current < best_h:
                best_h = h_current
                best_node = current
            
            cx, cy = current
            for dx, dy in directions:
                neighbor = (cx + dx, cy + dy)
                
                if room.is_blocked(*neighbor):
                    continue
                
                tentative_g = g_score[current] + 1
                
                if tentative_g < g_score.get(neighbor, math.inf):
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g
                    h_val = h(neighbor, goal_g)
                    f_score = tentative_g + h_val
                    
                    heappush(openh, (f_score, h_val, next(counter), neighbor))
        
        if best_node != start:
            return self._reconstruct_path(came_from, best_node, start)

        return []

    def _reconstruct_path(self, came_from, node, start):
        path = []
        while node != start:
            path.append(node)
            node = came_from[node]
        path.reverse()
        return path