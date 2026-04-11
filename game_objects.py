"""游戏实体类"""
import math
import random
import pygame
from settings import (
    WINDOW_WIDTH, WINDOW_HEIGHT, MAZE_ROWS, MAZE_COLS,
    PACMAN_SPEED, PACMAN_RADIUS, GHOST_RADIUS, GHOST_SPEED, CHASE_THRESHOLD,
    DOT_RADIUS, POWER_DOT_RADIUS, GOLDEN_DOT_RADIUS, POWER_MODE_DURATION,
    P1_KEYS, P2_KEYS, PLAYER_COLORS, YELLOW, CYAN, WHITE, RED, GOLD, BLACK,
    MECHANIC_BUSH, MECHANIC_ICE, MECHANIC_GRAVITY,
)


class Dot:
    """普通豆子"""
    def __init__(self, x, y, color=None):
        self.x = x
        self.y = y
        self.radius = DOT_RADIUS
        self.is_active = True
        self.color = color or WHITE

    def draw(self, screen):
        if self.is_active:
            pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)


class GoldenDot:
    """金豆子（隐藏收集品，+50分）"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = GOLDEN_DOT_RADIUS
        self.is_active = True
        self.shimmer = 0

    def draw(self, screen):
        if self.is_active:
            self.shimmer = (self.shimmer + 3) % 360
            glow = abs(math.sin(math.radians(self.shimmer)))
            r = int(255 * glow)
            color = (255, r, 0)
            pygame.draw.circle(screen, color, (self.x, self.y), self.radius + 1)
            pygame.draw.circle(screen, GOLD, (self.x, self.y), self.radius)
            pygame.draw.circle(screen, WHITE, (self.x, self.y), self.radius - 2)


class PowerDot:
    """动力豆"""
    def __init__(self, x, y, palette=None):
        self.x = x
        self.y = y
        self.radius = POWER_DOT_RADIUS
        self.is_active = True
        self.glow_value = 0
        self.glow_direction = 5
        self.outer_color = (255, 0, 0)
        self.inner_color = (255, 50, 50)
        if palette:
            self.outer_color = palette.get('power_dot_outer', self.outer_color)
            self.inner_color = palette.get('power_dot_inner', self.inner_color)

    def draw(self, screen):
        if self.is_active:
            self.glow_value += self.glow_direction
            if self.glow_value >= 255 or self.glow_value <= 0:
                self.glow_direction = -self.glow_direction
            glow_mod = self.glow_value // 2
            outer = (
                min(255, self.outer_color[0]),
                min(255, self.outer_color[1] + glow_mod // 4),
                min(255, self.outer_color[2] + glow_mod // 4),
            )
            pygame.draw.circle(screen, outer, (self.x, self.y), self.radius + 2)
            pygame.draw.circle(screen, self.inner_color, (self.x, self.y), self.radius)


class Wall:
    """墙壁"""
    def __init__(self, x, y, width, height, color=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color or (0, 0, 190)

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)


class Pacman:
    """吃豆人玩家"""
    def __init__(self, player_num, start_pos, palette=None):
        self.player_num = player_num
        self.x = start_pos[0]
        self.y = start_pos[1]
        self.spawn_x = start_pos[0]
        self.spawn_y = start_pos[1]
        self.speed = PACMAN_SPEED
        self.radius = PACMAN_RADIUS
        self.direction = 0  # 0=右,1=左,2=上,3=下
        self.mouth_angle = 30
        self.mouth_change = 3
        self.score = 0
        self.power_mode = False
        self.power_timer = 0
        self.power_duration = POWER_MODE_DURATION
        self.alive = True
        self.is_eaten = False  # 被幽灵吃掉后等待救援
        self.color = PLAYER_COLORS.get(player_num, YELLOW)
        # 读取按键配置
        self.keys = P1_KEYS if player_num == 1 else P2_KEYS
        # 冰面滑行状态
        self.slide_dx = 0
        self.slide_dy = 0
        # 传送门冷却（防止反复传送）
        self.teleport_cooldown = 0

    def draw(self, screen):
        if not self.alive or self.is_eaten:
            # 被吃掉时在重生点显示半透明
            if self.is_eaten:
                ghost_surface = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
                ghost_surface.fill((0, 0, 0, 0))
                color_with_alpha = (*self.color, 80)
                pygame.draw.circle(ghost_surface, color_with_alpha,
                                   (self.radius, self.radius), self.radius)
                screen.blit(ghost_surface, (self.spawn_x - self.radius, self.spawn_y - self.radius))
            return

        angle_rad = math.radians(self.mouth_angle)
        if self.direction == 0:
            start_angle, end_angle = -angle_rad, angle_rad
        elif self.direction == 1:
            start_angle, end_angle = math.pi - angle_rad, math.pi + angle_rad
        elif self.direction == 2:
            start_angle, end_angle = -math.pi/2 - angle_rad, -math.pi/2 + angle_rad
        else:
            start_angle, end_angle = math.pi/2 - angle_rad, math.pi/2 + angle_rad

        surf = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 0))
        pygame.draw.circle(surf, self.color, (self.radius, self.radius), self.radius)
        pygame.draw.arc(surf, BLACK,
                        (0, 0, self.radius * 2, self.radius * 2),
                        start_angle, end_angle, 3)
        pygame.draw.line(surf, BLACK,
                         (self.radius, self.radius),
                         (self.radius + self.radius * math.cos(start_angle),
                          self.radius + self.radius * math.sin(start_angle)), 3)
        pygame.draw.line(surf, BLACK,
                         (self.radius, self.radius),
                         (self.radius + self.radius * math.cos(end_angle),
                          self.radius + self.radius * math.sin(end_angle)), 3)
        # 眼睛区分：玩家1单眼，玩家2双眼
        eye_x = self.radius + self.radius * 0.3 * (1 if self.direction == 0 else -1 if self.direction == 1 else 0)
        eye_y = self.radius + self.radius * 0.3 * (-1 if self.direction == 2 else 1 if self.direction == 3 else 0)
        if self.player_num == 1:
            pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 2)
        else:
            pygame.draw.circle(surf, BLACK, (int(eye_x - 2), int(eye_y)), 2)
            pygame.draw.circle(surf, BLACK, (int(eye_x + 2), int(eye_y)), 2)

        screen.blit(surf, (self.x - self.radius, self.y - self.radius))

    def check_wall_collision(self, walls, new_x, new_y):
        rect = pygame.Rect(new_x - self.radius, new_y - self.radius,
                           self.radius * 2, self.radius * 2)
        for wall in walls:
            if rect.colliderect(wall.rect):
                return True
        return False

    def move(self, walls, special_cells=None, mechanic=None,
             bush_slowdown=1.0):
        """移动玩家，考虑特殊格子机制"""
        if self.is_eaten:
            return

        if mechanic is None:
            mechanic = 'none'

        keys = pygame.key.get_pressed()
        moving = False
        dx, dy = 0, 0

        # 读取输入方向
        if keys[self.keys['right']]:
            dx = self.speed
            self.direction = 0
            moving = True
        if keys[self.keys['left']]:
            dx = -self.speed
            self.direction = 1
            moving = True
        if keys[self.keys['up']]:
            dy = -self.speed
            self.direction = 2
            moving = True
        if keys[self.keys['down']]:
            dy = self.speed
            self.direction = 3
            moving = True

        # 检查当前位置的特殊格子
        cell_w = WINDOW_WIDTH // MAZE_COLS
        cell_h = WINDOW_HEIGHT // MAZE_ROWS
        current_cell_col = int(self.x // cell_w)
        current_cell_row = int(self.y // cell_h)

        # 冰面滑行
        if mechanic == MECHANIC_ICE and special_cells:
            cell_type = special_cells.get((current_cell_row, current_cell_col), 0)
            if cell_type == 3:  # ICE
                if moving:
                    self.slide_dx = dx
                    self.slide_dy = dy
                dx, dy = self.slide_dx, self.slide_dy
                moving = True
            else:
                self.slide_dx = 0
                self.slide_dy = 0

        # 树丛减速
        speed_multiplier = 1.0
        if mechanic == MECHANIC_BUSH and special_cells:
            cell_type = special_cells.get((current_cell_row, current_cell_col), 0)
            if cell_type == 2:  # BUSH constant value
                speed_multiplier = bush_slowdown

        # 重力反转
        if mechanic == MECHANIC_GRAVITY and special_cells:
            cell_type = special_cells.get((current_cell_row, current_cell_col), 0)
            if cell_type == 6:  # GRAVITY constant value
                dx, dy = -dx, -dy

        final_dx = dx * speed_multiplier
        final_dy = dy * speed_multiplier
        new_x = self.x + final_dx
        new_y = self.y + final_dy

        if not self.check_wall_collision(walls, new_x, new_y):
            self.x, self.y = new_x, new_y

        if moving:
            self.mouth_angle += self.mouth_change
            if self.mouth_angle >= 45 or self.mouth_angle <= 15:
                self.mouth_change = -self.mouth_change
        else:
            self.mouth_angle = 30

    def check_dot_collision(self, dots, sounds, particles=None, palette=None):
        """检查吃豆子碰撞，返回被吃掉的豆子列表"""
        eaten = []
        for dot in dots:
            if dot.is_active:
                dist = math.sqrt((self.x - dot.x) ** 2 + (self.y - dot.y) ** 2)
                if dist < self.radius + dot.radius:
                    dot.is_active = False
                    self.score += 10
                    eaten.append(dot)
                    if particles:
                        color = dot.color if hasattr(dot, 'color') else WHITE
                        particles.burst(dot.x, dot.y, color, count=5, lifetime=20)
                    try:
                        if sounds:
                            sounds['eat'].play()
                    except:
                        pass
        return eaten

    def check_golden_dot_collision(self, golden_dot, sounds, particles=None):
        """检查金豆子碰撞"""
        if golden_dot and golden_dot.is_active:
            dist = math.sqrt((self.x - golden_dot.x) ** 2 + (self.y - golden_dot.y) ** 2)
            if dist < self.radius + golden_dot.radius:
                golden_dot.is_active = False
                self.score += 50
                if particles:
                    particles.burst(golden_dot.x, golden_dot.y, GOLD, count=15,
                                    speed=3.0, lifetime=30, radius=3)
                try:
                    if sounds and 'eat_fruit' in sounds:
                        sounds['eat_fruit'].play()
                except:
                    pass
                return True
        return False

    def check_power_dot_collision(self, power_dots, sounds, particles=None):
        """检查动力豆碰撞"""
        for dot in power_dots:
            if dot.is_active:
                dist = math.sqrt((self.x - dot.x) ** 2 + (self.y - dot.y) ** 2)
                if dist < self.radius + dot.radius:
                    dot.is_active = False
                    self.power_mode = True
                    self.power_timer = self.power_duration
                    if particles:
                        particles.burst(dot.x, dot.y, RED, count=12,
                                        speed=3.0, lifetime=30, radius=3)
                    try:
                        if sounds:
                            sounds['eat'].play()
                    except:
                        pass
                    return True
        return False

    def update(self):
        if self.power_mode:
            self.power_timer -= 1
            if self.power_timer <= 0:
                self.power_mode = False
        if self.teleport_cooldown > 0:
            self.teleport_cooldown -= 1

    def kill(self):
        """被幽灵吃掉"""
        self.is_eaten = True
        self.x = self.spawn_x
        self.y = self.spawn_y

    def revive(self):
        """被队友救活"""
        self.is_eaten = False

    def get_grid_pos(self):
        """获取当前所在的网格坐标 (row, col)"""
        cell_w = WINDOW_WIDTH // MAZE_COLS
        cell_h = WINDOW_HEIGHT // MAZE_ROWS
        return int(self.y // cell_h), int(self.x // cell_w)


class Ghost:
    """幽灵"""
    def __init__(self, x, y, speed=None, color=None):
        self.x = x
        self.y = y
        self.radius = GHOST_RADIUS
        self.speed = speed or GHOST_SPEED
        self.chase_time = 0
        self.random_direction = [0, 0]
        self.direction_change_timer = 0
        self.chase_threshold = CHASE_THRESHOLD
        self.color = color or RED

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)
        eye_r = 3
        pygame.draw.circle(screen, WHITE, (self.x - 4, self.y - 2), eye_r)
        pygame.draw.circle(screen, WHITE, (self.x + 4, self.y - 2), eye_r)
        # 瞳孔
        pygame.draw.circle(screen, BLACK, (self.x - 4, self.y - 2), 1)
        pygame.draw.circle(screen, BLACK, (self.x + 4, self.y - 2), 1)

    def move_towards_players(self, players, walls):
        """追踪最近的存活玩家"""
        # 找最近的非无敌、存活玩家
        closest = None
        min_dist = float('inf')
        for p in players:
            if p.alive and not p.is_eaten and not p.power_mode:
                dist = math.sqrt((self.x - p.x) ** 2 + (self.y - p.y) ** 2)
                if dist < min_dist:
                    min_dist = dist
                    closest = p

        if closest is None:
            return

        dx = closest.x - self.x
        dy = closest.y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance < self.chase_threshold:
            self.chase_time = 0
            if distance != 0:
                dx = dx / distance * self.speed
                dy = dy / distance * self.speed
        else:
            self.chase_time += 1
            if self.chase_time > 60 or self.direction_change_timer <= 0:
                angle = random.uniform(0, 2 * math.pi)
                self.random_direction = [
                    math.cos(angle) * self.speed,
                    math.sin(angle) * self.speed
                ]
                self.direction_change_timer = random.randint(60, 180)
            dx, dy = self.random_direction
            self.direction_change_timer -= 1

        new_x = self.x + dx
        new_y = self.y + dy

        ghost_rect = pygame.Rect(new_x - self.radius, new_y - self.radius,
                                 self.radius * 2, self.radius * 2)
        can_move = True
        for wall in walls:
            if ghost_rect.colliderect(wall.rect):
                can_move = False
                if self.chase_time > 60:
                    self.direction_change_timer = 0
                break

        if can_move:
            self.x = new_x
            self.y = new_y
        else:
            ghost_rect_h = pygame.Rect(self.x + dx - self.radius, self.y - self.radius,
                                       self.radius * 2, self.radius * 2)
            can_move_h = True
            for wall in walls:
                if ghost_rect_h.colliderect(wall.rect):
                    can_move_h = False
                    break
            if can_move_h:
                self.x += dx

            ghost_rect_v = pygame.Rect(self.x - self.radius, self.y + dy - self.radius,
                                       self.radius * 2, self.radius * 2)
            can_move_v = True
            for wall in walls:
                if ghost_rect_v.colliderect(wall.rect):
                    can_move_v = False
                    break
            if can_move_v:
                self.y += dy

    def check_collision_with_player(self, player):
        if not player.alive or player.is_eaten:
            return False
        dist = math.sqrt((self.x - player.x) ** 2 + (self.y - player.y) ** 2)
        return dist < (self.radius + player.radius)
