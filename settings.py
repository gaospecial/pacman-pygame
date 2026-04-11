"""全局配置 - 吃豆人双人合作版 v2.0"""
import os
os.environ['SDL_AUDIODRIVER'] = 'coreaudio'

import pygame

VERSION = "2.0.0"

# 窗口（1.5倍放大，保护视力）
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 900
FPS = 60

# 迷宫网格
MAZE_ROWS = 17
MAZE_COLS = 23
CELL_SIZE = 60
WALL_MARGIN = 3

# 玩家
PACMAN_SPEED = 7
PACMAN_RADIUS = 18
POWER_MODE_DURATION = 300  # 帧数

# 幽灵
GHOST_RADIUS = 18
GHOST_SPEED = 1.0
CHASE_THRESHOLD = 300

# 豆子
DOT_RADIUS = 3
POWER_DOT_RADIUS = 6
POWER_DOTS_COUNT = 5
GOLDEN_DOT_RADIUS = 9

# 粒子
MAX_PARTICLES = 200

# 生命
MAX_LIVES = 3

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
RED = (255, 0, 0)
GOLD = (255, 215, 0)
GRAY = (128, 128, 128)
HEART_COLOR = (255, 50, 80)

# 玩家1按键
P1_KEYS = {
    'up': pygame.K_UP,
    'down': pygame.K_DOWN,
    'left': pygame.K_LEFT,
    'right': pygame.K_RIGHT,
}

# 玩家2按键
P2_KEYS = {
    'up': pygame.K_w,
    'down': pygame.K_s,
    'left': pygame.K_a,
    'right': pygame.K_d,
}

# 玩家颜色
PLAYER_COLORS = {
    1: YELLOW,
    2: CYAN,
}

# 各关配色方案
LEVEL_PALETTES = {
    1: {
        'name': '经典',
        'background': BLACK,
        'wall': (0, 0, 190),
        'dot': WHITE,
        'power_dot_outer': RED,
        'power_dot_inner': (255, 50, 50),
        'accent': GOLD,
    },
    2: {
        'name': '森林',
        'background': (0, 30, 0),
        'wall': (0, 100, 0),
        'dot': (144, 238, 144),
        'power_dot_outer': (0, 255, 0),
        'power_dot_inner': (50, 200, 50),
        'accent': (100, 200, 100),
    },
    3: {
        'name': '糖果',
        'background': (40, 0, 40),
        'wall': (180, 0, 180),
        'dot': None,  # 彩虹 - 在渲染时随机
        'power_dot_outer': (255, 105, 180),
        'power_dot_inner': (255, 20, 147),
        'accent': (255, 105, 180),
    },
    4: {
        'name': '冰霜',
        'background': (0, 0, 40),
        'wall': (100, 180, 255),
        'dot': WHITE,
        'power_dot_outer': (173, 216, 230),
        'power_dot_inner': (135, 206, 250),
        'accent': (0, 255, 255),
    },
    5: {
        'name': '太空',
        'background': (5, 0, 20),
        'wall': (80, 0, 120),
        'dot': WHITE,
        'power_dot_outer': (138, 43, 226),
        'power_dot_inner': (148, 0, 211),
        'accent': (200, 100, 255),
    },
}

# 关卡机制类型
MECHANIC_NONE = 'none'
MECHANIC_BUSH = 'bush'
MECHANIC_TELEPORT = 'teleport'
MECHANIC_ICE = 'ice'
MECHANIC_GRAVITY = 'gravity'
