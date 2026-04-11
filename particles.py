"""粒子效果系统"""
import math
import random
import pygame
from settings import MAX_PARTICLES


class Particle:
    """单个粒子"""

    def __init__(self, x, y, vx, vy, color, lifetime, radius=2):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.radius = radius

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
        # 速度衰减
        self.vx *= 0.96
        self.vy *= 0.96

    def draw(self, screen):
        if self.lifetime <= 0:
            return
        alpha = self.lifetime / self.max_lifetime
        r = max(1, int(self.radius * alpha))
        color = (
            min(255, int(self.color[0] * alpha)),
            min(255, int(self.color[1] * alpha)),
            min(255, int(self.color[2] * alpha)),
        )
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), r)

    @property
    def is_alive(self):
        return self.lifetime > 0


class ParticleManager:
    """管理所有活跃粒子"""

    def __init__(self):
        self.particles = []

    def update(self):
        self.particles = [p for p in self.particles if p.is_alive]
        for p in self.particles:
            p.update()
        # 限制上限
        if len(self.particles) > MAX_PARTICLES:
            self.particles = self.particles[-MAX_PARTICLES:]

    def draw(self, screen):
        for p in self.particles:
            p.draw(screen)

    def burst(self, x, y, color, count=6, speed=2.0, lifetime=20, radius=2):
        """爆炸效果：从中心向外散射"""
        if len(self.particles) >= MAX_PARTICLES:
            return
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            spd = random.uniform(speed * 0.5, speed * 1.5)
            vx = math.cos(angle) * spd
            vy = math.sin(angle) * spd
            lt = random.randint(int(lifetime * 0.7), int(lifetime * 1.3))
            self.particles.append(Particle(x, y, vx, vy, color, lt, radius))

    def trail(self, x, y, color, lifetime=15):
        """尾迹效果：在玩家位置产生一个缓慢散开的粒子"""
        if len(self.particles) >= MAX_PARTICLES:
            return
        vx = random.uniform(-0.3, 0.3)
        vy = random.uniform(-0.3, 0.3)
        self.particles.append(Particle(x, y, vx, vy, color, lifetime, radius=2))

    def ring(self, x, y, color, count=12, speed=3.0, lifetime=25):
        """环形扩散效果"""
        if len(self.particles) >= MAX_PARTICLES:
            return
        for i in range(count):
            angle = 2 * math.pi * i / count
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.particles.append(Particle(x, y, vx, vy, color, lifetime, radius=3))

    def clear(self):
        self.particles.clear()
