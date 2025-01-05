import pygame
import math
import random

class Dot:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 2
        self.is_active = True

    def draw(self, screen):
        if self.is_active:
            pygame.draw.circle(screen, (255, 255, 255), (self.x, self.y), self.radius)

class Wall:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
    
    def draw(self, screen):
        pygame.draw.rect(screen, (0, 0, 190), self.rect)

class Pacman:
    def __init__(self, start_pos):
        self.x = start_pos[0]
        self.y = start_pos[1]
        self.speed = 5
        self.radius = 12
        self.direction = 0
        self.mouth_angle = 30
        self.mouth_change = 3
        self.score = 0
        self.power_mode = False
        self.power_timer = 0
        self.power_duration = 300

    def draw(self, screen):
        angle_rad = math.radians(self.mouth_angle)
        
        if self.direction == 0:  # 向右
            start_angle = -angle_rad
            end_angle = angle_rad
        elif self.direction == 1:  # 向左
            start_angle = math.pi - angle_rad
            end_angle = math.pi + angle_rad
        elif self.direction == 2:  # 向上
            start_angle = -math.pi/2 - angle_rad
            end_angle = -math.pi/2 + angle_rad
        else:  # 向下
            start_angle = math.pi/2 - angle_rad
            end_angle = math.pi/2 + angle_rad

        pacman_surface = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pacman_surface.fill((0, 0, 0, 0))
        pygame.draw.circle(pacman_surface, (255, 255, 0), (self.radius, self.radius), self.radius)
        
        pygame.draw.arc(pacman_surface, (0, 0, 0), 
                       (0, 0, self.radius * 2, self.radius * 2),
                       start_angle, end_angle, 3)
        pygame.draw.line(pacman_surface, (0, 0, 0),
                        (self.radius, self.radius),
                        (self.radius + self.radius * math.cos(start_angle),
                         self.radius + self.radius * math.sin(start_angle)), 3)
        pygame.draw.line(pacman_surface, (0, 0, 0),
                        (self.radius, self.radius),
                        (self.radius + self.radius * math.cos(end_angle),
                         self.radius + self.radius * math.sin(end_angle)), 3)
        
        screen.blit(pacman_surface, (self.x - self.radius, self.y - self.radius))

    def check_wall_collision(self, walls, new_x, new_y):
        pacman_rect = pygame.Rect(new_x - self.radius, new_y - self.radius,
                                self.radius * 2, self.radius * 2)
        for wall in walls:
            if pacman_rect.colliderect(wall.rect):
                return True
        return False

    def move(self, walls):
        keys = pygame.key.get_pressed()
        moving = False
        new_x, new_y = self.x, self.y
        
        if keys[pygame.K_RIGHT]:
            new_x = self.x + self.speed
            self.direction = 0
            moving = True
        if keys[pygame.K_LEFT]:
            new_x = self.x - self.speed
            self.direction = 1
            moving = True
        if keys[pygame.K_UP]:
            new_y = self.y - self.speed
            self.direction = 2
            moving = True
        if keys[pygame.K_DOWN]:
            new_y = self.y + self.speed
            self.direction = 3
            moving = True

        if not self.check_wall_collision(walls, new_x, new_y):
            self.x, self.y = new_x, new_y

        if moving:
            self.mouth_angle += self.mouth_change
            if self.mouth_angle >= 45 or self.mouth_angle <= 15:
                self.mouth_change = -self.mouth_change
        else:
            self.mouth_angle = 30

    def check_dot_collision(self, dots, sounds):
        for dot in dots:
            if dot.is_active:
                distance = ((self.x - dot.x) ** 2 + (self.y - dot.y) ** 2) ** 0.5
                if distance < self.radius + dot.radius:
                    dot.is_active = False
                    self.score += 10
                    try:
                        if sounds:
                            sounds['eat'].play()
                    except:
                        pass

    def update(self):
        if self.power_mode:
            self.power_timer -= 1
            if self.power_timer <= 0:
                self.power_mode = False

    def check_power_dot_collision(self, power_dots, sounds):
        for dot in power_dots:
            if dot.is_active:
                distance = ((self.x - dot.x) ** 2 + (self.y - dot.y) ** 2) ** 0.5
                if distance < self.radius + dot.radius:
                    dot.is_active = False
                    self.power_mode = True
                    self.power_timer = self.power_duration
                    try:
                        if sounds:
                            sounds['eat'].play()
                    except:
                        pass

class Ghost:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 12
        self.speed = 0.67
        self.chase_time = 0
        self.random_direction = [0, 0]
        self.direction_change_timer = 0
        self.chase_threshold = 200
        
    def draw(self, screen):
        pygame.draw.circle(screen, (255, 0, 0), (self.x, self.y), self.radius)
        eye_radius = 3
        pygame.draw.circle(screen, (255, 255, 255), (self.x - 4, self.y - 2), eye_radius)
        pygame.draw.circle(screen, (255, 255, 255), (self.x + 4, self.y - 2), eye_radius)
        
    def move_towards_pacman(self, pacman, walls):
        dx = pacman.x - self.x
        dy = pacman.y - self.y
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
    
    def check_collision_with_pacman(self, pacman):
        distance = math.sqrt((self.x - pacman.x) ** 2 + (self.y - pacman.y) ** 2)
        return distance < (self.radius + pacman.radius)

class PowerDot:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 4
        self.is_active = True
        self.glow_value = 0
        self.glow_direction = 5

    def draw(self, screen):
        if self.is_active:
            self.glow_value += self.glow_direction
            if self.glow_value >= 255 or self.glow_value <= 0:
                self.glow_direction = -self.glow_direction
            
            glow_color = (255, self.glow_value//2, self.glow_value//2)
            pygame.draw.circle(screen, glow_color, (self.x, self.y), self.radius + 2)
            pygame.draw.circle(screen, (255, 50, 50), (self.x, self.y), self.radius)
