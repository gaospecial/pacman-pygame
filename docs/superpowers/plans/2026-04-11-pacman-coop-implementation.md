# 吃豆人双人合作版 v2.0 实现计划

> **给智能体工作者：** 推荐使用 superpowers:subagent-driven-development 或 superpowers:executing-plans 按任务逐个实现。步骤使用 `- [ ]` 复选框追踪进度。

**目标：** 将现有单人吃豆人游戏升级为本地双人合作主题关卡制吃豆人

**架构：** 模块化重构为7个文件（settings.py, game_objects.py, maze.py, levels.py, ui.py, particles.py, main.py），5个主题关卡各有独特机制，纯 pygame 绘图实现

**技术栈：** Python 3, pygame, numpy（音效备用）

---

## 文件映射

| 文件 | 职责 | 状态 |
|------|------|------|
| `settings.py` | 全局常量、窗口、颜色、字体 | 新建 |
| `game_objects.py` | Pacman, Ghost, Dot, PowerDot, Wall, GoldenDot | 重写 |
| `maze.py` | 固定迷宫地图数据 + 迷宫→墙壁转换 | 新建 |
| `levels.py` | 5关主题定义、机制参数、特殊格子 | 新建 |
| `particles.py` | 粒子系统（Particle + ParticleManager） | 新建 |
| `ui.py` | HUD、菜单、关卡介绍、结算画面 | 新建 |
| `main.py` | 入口、场景管理器、游戏主循环 | 重写 |
| `pacman.py` | 保留作为旧版入口（不修改） | 不动 |

---

## 任务 1：创建 settings.py 全局配置

**文件：**
- 新建: `settings.py`

- [ ] **步骤 1：编写 settings.py**

```python
"""全局配置 - 吃豆人双人合作版 v2.0"""
import os
os.environ['SDL_AUDIODRIVER'] = 'coreaudio'

import pygame

VERSION = "2.0.0"

# 窗口
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60

# 迷宫网格
MAZE_ROWS = 17
MAZE_COLS = 23
CELL_SIZE = 40
WALL_MARGIN = 2

# 玩家
PACMAN_SPEED = 5
PACMAN_RADIUS = 12
POWER_MODE_DURATION = 300  # 帧数

# 幽灵
GHOST_RADIUS = 12
GHOST_SPEED = 0.67
CHASE_THRESHOLD = 200

# 豆子
DOT_RADIUS = 2
POWER_DOT_RADIUS = 4
POWER_DOTS_COUNT = 5
GOLDEN_DOT_RADIUS = 6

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
```

- [ ] **步骤 2：验证导入**

运行: `python -c "from settings import *; print('OK')"`
预期: 输出 `OK`

- [ ] **步骤 3：提交**

```bash
git add settings.py
git commit -m "创建 settings.py 全局配置模块"
```

---

## 任务 2：创建 particles.py 粒子系统

**文件：**
- 新建: `particles.py`

- [ ] **步骤 1：编写 particles.py**

```python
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
        for i in range(count):
            angle = 2 * math.pi * i / count
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            self.particles.append(Particle(x, y, vx, vy, color, lifetime, radius=3))

    def clear(self):
        self.particles.clear()
```

- [ ] **步骤 2：验证导入**

运行: `python -c "from particles import Particle, ParticleManager; print('OK')"`
预期: 输出 `OK`

- [ ] **步骤 3：提交**

```bash
git add particles.py
git commit -m "创建 particles.py 粒子效果系统"
```

---

## 任务 3：创建 maze.py 固定迷宫地图

**文件：**
- 新建: `maze.py`

- [ ] **步骤 1：编写 maze.py**

迷宫使用 17×23 的二维数组（1=墙，0=路），每关一个固定布局。特殊格子用额外字符标记。

```python
"""固定迷宫地图数据"""
from game_objects import Wall
from settings import MAZE_ROWS, MAZE_COLS, WINDOW_WIDTH, WINDOW_HEIGHT, WALL_MARGIN

CELL_W = WINDOW_WIDTH // MAZE_COLS
CELL_H = WINDOW_HEIGHT // MAZE_ROWS

# 特殊格子标记
EMPTY = 0
WALL_CELL = 1
BUSH = 2
ICE = 3
TELEPORT_A = 4
TELEPORT_B = 5
GRAVITY = 6
COOP_TRIGGER = 7


def _base_walls():
    """通用的迷宫外框和基本通道"""
    # 所有关卡共享相同的基础迷宫结构
    m = [[WALL_CELL] * MAZE_COLS for _ in range(MAZE_ROWS)]
    # 打开所有奇数行列的通道（经典迷宫骨架）
    for r in range(1, MAZE_ROWS - 1, 2):
        for c in range(1, MAZE_COLS - 1, 2):
            m[r][c] = EMPTY
    # 横向连接
    for r in range(1, MAZE_ROWS - 1, 2):
        for c in range(1, MAZE_COLS - 2, 2):
            m[r][c + 1] = EMPTY
    # 纵向连接
    for r in range(1, MAZE_ROWS - 2, 2):
        for c in range(1, MAZE_COLS - 1, 2):
            m[r + 1][c] = EMPTY
    return m


def _open_room(m, cx, cy, size=2):
    """在中心打开一个房间"""
    for r in range(cy - size, cy + size + 1):
        for c in range(cx - size, cx + size + 1):
            if 0 < r < MAZE_ROWS - 1 and 0 < c < MAZE_COLS - 1:
                m[r][c] = EMPTY


def _spawn_areas(m):
    """确保左上角和右上角有足够空间作为重生点"""
    m[1][1] = EMPTY
    m[1][2] = EMPTY
    m[2][1] = EMPTY
    m[1][MAZE_COLS - 2] = EMPTY
    m[1][MAZE_COLS - 3] = EMPTY
    m[2][MAZE_COLS - 2] = EMPTY


# ===== 关卡 1：经典 =====
LEVEL_1_MAP = None  # 运行时生成

# ===== 关卡 2：森林 =====
LEVEL_2_MAP = None  # 运行时生成，加入树丛标记

# ===== 关卡 3：糖果 =====
LEVEL_3_MAP = None  # 运行时生成，加入传送门标记

# ===== 关卡 4：冰霜 =====
LEVEL_4_MAP = None  # 运行时生成，加入冰面标记

# ===== 关卡 5：太空 =====
LEVEL_5_MAP = None  # 运行时生成，加入重力区标记


def generate_level_maze(level_num):
    """为指定关卡生成迷宫布局（含特殊格子标记）"""
    m = _base_walls()
    _open_room(m, MAZE_COLS // 2, MAZE_ROWS // 2, size=2)
    _spawn_areas(m)

    if level_num == 1:
        pass  # 纯经典，无特殊格子

    elif level_num == 2:
        # 森林：在随机位置标记树丛格子
        import random
        random.seed(42)  # 固定种子保证每次相同
        bush_count = 0
        for r in range(2, MAZE_ROWS - 2):
            for c in range(2, MAZE_COLS - 2):
                if m[r][c] == EMPTY and random.random() < 0.08 and bush_count < 20:
                    m[r][c] = BUSH
                    bush_count += 1
        random.seed()

    elif level_num == 3:
        # 糖果：添加成对传送门
        # 4对传送门，放置在相对对称位置
        teleport_pairs = [
            (3, 3, 3, MAZE_COLS - 4),
            (5, 5, MAZE_ROWS - 6, MAZE_COLS - 6),
            (MAZE_ROWS - 4, 3, MAZE_ROWS - 4, MAZE_COLS - 4),
            (7, 7, MAZE_ROWS - 8, MAZE_COLS - 8),
        ]
        for r1, c1, r2, c2 in teleport_pairs:
            if m[r1][c1] in (EMPTY, WALL_CELL):
                m[r1][c1] = TELEPORT_A
            if m[r2][c2] in (EMPTY, WALL_CELL):
                m[r2][c2] = TELEPORT_B

    elif level_num == 4:
        # 冰霜：在部分通道标记冰面
        import random
        random.seed(99)
        ice_count = 0
        for r in range(2, MAZE_ROWS - 2):
            for c in range(2, MAZE_COLS - 2):
                if m[r][c] == EMPTY and random.random() < 0.12 and ice_count < 25:
                    m[r][c] = ICE
                    ice_count += 1
        random.seed()

    elif level_num == 5:
        # 太空：添加重力异常区
        import random
        random.seed(77)
        grav_count = 0
        for r in range(2, MAZE_ROWS - 2):
            for c in range(2, MAZE_COLS - 2):
                if m[r][c] == EMPTY and random.random() < 0.08 and grav_count < 15:
                    m[r][c] = GRAVITY
                    grav_count += 1
        random.seed()

    return m


def maze_to_walls(maze_data):
    """将迷宫数组转换为 Wall 对象列表"""
    walls = []
    for r in range(MAZE_ROWS):
        for c in range(MAZE_COLS):
            if maze_data[r][c] == WALL_CELL:
                wx = c * CELL_W + WALL_MARGIN
                wy = r * CELL_H + WALL_MARGIN
                ww = CELL_W - WALL_MARGIN * 2
                wh = CELL_H - WALL_MARGIN * 2
                walls.append(Wall(wx, wy, ww, wh))
    return walls


def get_spawn_positions(maze_data):
    """获取两个玩家的重生位置"""
    # 玩家1：左上角区域
    p1_x = CELL_W * 1.5
    p1_y = CELL_H * 1.5
    # 玩家2：右上角区域
    p2_x = (MAZE_COLS - 2) * CELL_W + CELL_W * 0.5
    p2_y = CELL_H * 1.5
    return (p1_x, p1_y), (p2_x, p2_y)


def get_ghost_spawn_positions(maze_data, count):
    """根据幽灵数量获取重生位置（中心房间和周围）"""
    cx = MAZE_COLS // 2
    cy = MAZE_ROWS // 2
    positions = []
    offsets = [
        (0, 0), (1, 0), (-1, 0), (0, 1), (0, -1),
    ]
    for i in range(min(count, len(offsets))):
        ox, oy = offsets[i]
        gx = (cx + ox) * CELL_W + CELL_W * 0.5
        gy = (cy + oy) * CELL_H + CELL_H * 0.5
        positions.append((gx, gy))
    return positions


def get_special_cells(maze_data):
    """获取特殊格子信息：{(row, col): type}"""
    special = {}
    for r in range(MAZE_ROWS):
        for c in range(MAZE_COLS):
            val = maze_data[r][c]
            if val not in (EMPTY, WALL_CELL):
                special[(r, c)] = val
    return special


def get_dot_positions(maze_data):
    """获取所有豆子位置（排除墙壁和重生区）"""
    positions = []
    for r in range(1, MAZE_ROWS - 1):
        for c in range(1, MAZE_COLS - 1):
            val = maze_data[r][c]
            if val != WALL_CELL:
                # 排除四个角的重生区域
                if (r <= 2 and c <= 2) or (r <= 2 and c >= MAZE_COLS - 3):
                    continue
                dx = c * CELL_W + CELL_W // 2
                dy = r * CELL_H + CELL_H // 2
                positions.append((dx, dy))
    return positions


def get_power_dot_positions(maze_data, count):
    """随机选择动力豆位置"""
    import random
    available = []
    for r in range(2, MAZE_ROWS - 2):
        for c in range(2, MAZE_COLS - 2):
            if maze_data[r][c] == EMPTY:
                available.append((
                    c * CELL_W + CELL_W // 2,
                    r * CELL_H + CELL_H // 2,
                ))
    return random.sample(available, min(count, len(available)))


def get_golden_dot_position(maze_data):
    """获取金豆子位置（远离重生点的远端位置）"""
    # 放在迷宫下半部分的中间偏右位置
    candidates = []
    for r in range(MAZE_ROWS // 2, MAZE_ROWS - 2):
        for c in range(MAZE_COLS // 2, MAZE_COLS - 2):
            if maze_data[r][c] == EMPTY:
                candidates.append((
                    c * CELL_W + CELL_W // 2,
                    r * CELL_H + CELL_H // 2,
                ))
    if candidates:
        import random
        random.seed(123)  # 固定种子
        pos = random.choice(candidates)
        random.seed()
        return pos
    return (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
```

- [ ] **步骤 2：验证导入**

运行: `python -c "from maze import generate_level_maze, maze_to_walls; print('OK')"`
预期: 输出 `OK`

- [ ] **步骤 3：提交**

```bash
git add maze.py
git commit -m "创建 maze.py 固定迷宫地图模块"
```

---

## 任务 4：创建 levels.py 关卡定义

**文件：**
- 新建: `levels.py`

- [ ] **步骤 1：编写 levels.py**

```python
"""关卡定义 - 主题、机制、参数"""
from settings import (
    GHOST_SPEED, POWER_DOTS_COUNT, MECHANIC_NONE, MECHANIC_BUSH,
    MECHANIC_TELEPORT, MECHANIC_ICE, MECHANIC_GRAVITY,
)
from maze import generate_level_maze


class LevelConfig:
    """单个关卡的完整配置"""

    def __init__(self, num, name, mechanic, ghost_count, ghost_speed,
                 power_dot_count, hint, bush_slowdown=1.0):
        self.num = num
        self.name = name
        self.mechanic = mechanic
        self.ghost_count = ghost_count
        self.ghost_speed = ghost_speed
        self.power_dot_count = power_dot_count
        self.hint = hint
        self.bush_slowdown = bush_slowdown
        self.maze_data = None

    def load(self):
        """加载迷宫数据"""
        if self.maze_data is None:
            self.maze_data = generate_level_maze(self.num)
        return self.maze_data


# 关卡列表
LEVELS = [
    LevelConfig(
        num=1,
        name='经典',
        mechanic=MECHANIC_NONE,
        ghost_count=2,
        ghost_speed=GHOST_SPEED,
        power_dot_count=5,
        hint='合作吃光所有豆子！',
    ),
    LevelConfig(
        num=2,
        name='森林',
        mechanic=MECHANIC_BUSH,
        ghost_count=3,
        ghost_speed=GHOST_SPEED,
        power_dot_count=5,
        hint='小心树丛会减速！',
        bush_slowdown=0.5,
    ),
    LevelConfig(
        num=3,
        name='糖果',
        mechanic=MECHANIC_TELEPORT,
        ghost_count=3,
        ghost_speed=GHOST_SPEED * 1.1,
        power_dot_count=4,
        hint='踩上传送门试试！',
    ),
    LevelConfig(
        num=4,
        name='冰霜',
        mechanic=MECHANIC_ICE,
        ghost_count=4,
        ghost_speed=GHOST_SPEED * 1.2,
        power_dot_count=4,
        hint='冰面会打滑哦！',
    ),
    LevelConfig(
        num=5,
        name='太空',
        mechanic=MECHANIC_GRAVITY,
        ghost_count=5,
        ghost_speed=GHOST_SPEED * 1.3,
        power_dot_count=3,
        hint='重力异常区会反转操作！',
    ),
]


def get_level(num):
    """获取指定关卡配置（1-based）"""
    if 1 <= num <= len(LEVELS):
        return LEVELS[num - 1]
    return None


def get_level_count():
    return len(LEVELS)
```

- [ ] **步骤 2：验证导入**

运行: `python -c "from levels import LEVELS, get_level; print(len(LEVELS), 'levels')"`
预期: 输出 `5 levels`

- [ ] **步骤 3：提交**

```bash
git add levels.py
git commit -m "创建 levels.py 关卡定义模块"
```

---

## 任务 5：重写 game_objects.py 实体类

**文件：**
- 重写: `game_objects.py`

- [ ] **步骤 1：重写 game_objects.py**

在现有基础上添加：玩家2支持、金豆子、机制感知移动、双人交互。

```python
"""游戏实体类"""
import math
import random
import pygame
from settings import (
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

    def move(self, walls, special_cells=None, mechanic=MECHANIC_BUSH,
             bush_slowdown=1.0):
        """移动玩家，考虑特殊格子机制"""
        if self.is_eaten:
            return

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
        current_cell_col = int(self.x // (800 // 23))
        current_cell_row = int(self.y // (600 // 17))

        # 冰面滑行
        if mechanic == MECHANIC_ICE and special_cells:
            from maze import ICE
            cell_type = special_cells.get((current_cell_row, current_cell_col), 0)
            if cell_type == ICE:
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
            from maze import BUSH
            cell_type = special_cells.get((current_cell_row, current_cell_col), 0)
            if cell_type == BUSH:
                speed_multiplier = bush_slowdown

        # 重力反转
        if mechanic == MECHANIC_GRAVITY and special_cells:
            from maze import GRAVITY
            cell_type = special_cells.get((current_cell_row, current_cell_col), 0)
            if cell_type == GRAVITY:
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
        cell_w = 800 // 23
        cell_h = 600 // 17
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
```

- [ ] **步骤 2：验证导入**

运行: `python -c "from game_objects import Pacman, Ghost, Dot, PowerDot, Wall, GoldenDot; print('OK')"`
预期: 输出 `OK`

- [ ] **步骤 3：提交**

```bash
git add game_objects.py
git commit -m "重写 game_objects.py 支持双人、金豆子、机制感知移动"
```

---

## 任务 6：创建 ui.py UI 组件

**文件：**
- 新建: `ui.py`

- [ ] **步骤 1：编写 ui.py**

```python
"""UI 组件 - HUD、菜单、关卡介绍、结算画面"""
import pygame
from settings import (
    WINDOW_WIDTH, WINDOW_HEIGHT, WHITE, BLACK, GRAY, GOLD,
    RED, YELLOW, CYAN, HEART_COLOR, MAX_LIVES, VERSION, LEVEL_PALETTES,
)

_font_cache = {}


def _get_font(size):
    if size not in _font_cache:
        _font_cache[size] = pygame.font.Font(None, size)
    return _font_cache[size]


def draw_hud(screen, players, level_config, lives, power_timer_pct, palette):
    """绘制游戏内 HUD（顶部栏 + 底部栏）"""
    font_sm = _get_font(24)
    font_md = _get_font(32)

    # 顶部栏
    team_score = sum(p.score for p in players)
    name_color = palette.get('accent', GOLD)

    name_surf = font_md.render(f'第{level_config.num}关 - {level_config.name}', True, name_color)
    p1_surf = font_sm.render(f'P1: {players[0].score}', True, YELLOW)
    p2_surf = font_sm.render(f'P2: {players[1].score}', True, CYAN)
    team_surf = font_sm.render(f'团队: {team_score}', True, WHITE)

    screen.blit(name_surf, (10, 8))
    screen.blit(p1_surf, (WINDOW_WIDTH // 2 - 100, 12))
    screen.blit(p2_surf, (WINDOW_WIDTH // 2, 12))
    screen.blit(team_surf, (WINDOW_WIDTH - 150, 12))

    # 分隔线
    pygame.draw.line(screen, GRAY, (0, 40), (WINDOW_WIDTH, 40), 1)

    # 底部栏 - 生命（心形）
    bottom_y = WINDOW_HEIGHT - 30
    for i in range(MAX_LIVES):
        hx = 15 + i * 25
        if i < lives:
            # 实心心形
            _draw_heart(screen, hx, bottom_y, 8, HEART_COLOR)
        else:
            # 空心心形
            _draw_heart(screen, hx, bottom_y, 8, GRAY)

    # 动力豆计时条
    if power_timer_pct > 0:
        bar_w = 150
        bar_h = 8
        bar_x = WINDOW_WIDTH - bar_w - 15
        bar_y = bottom_y - 4
        pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_w, bar_h), 1)
        fill_w = int(bar_w * power_timer_pct)
        pygame.draw.rect(screen, RED, (bar_x, bar_y, fill_w, bar_h))

    # 底部分隔线
    pygame.draw.line(screen, GRAY, (0, WINDOW_HEIGHT - 40), (WINDOW_WIDTH, WINDOW_HEIGHT - 40), 1)


def _draw_heart(screen, x, y, size, color):
    """绘制心形"""
    points = []
    for angle in range(0, 360, 10):
        rad = math.radians(angle)
        hx = size * 16 * math.sin(rad) ** 3 / 16
        hy = -(size * (13 * math.cos(rad) - 5 * math.cos(2 * rad) -
                        2 * math.cos(3 * rad) - math.cos(4 * rad)) / 16)
        points.append((x + hx, y + hy))
    if len(points) >= 3:
        pygame.draw.polygon(screen, color, points)


import math


def draw_menu(screen, unlocked_level):
    """绘制主菜单"""
    screen.fill(BLACK)
    font_title = _get_font(72)
    font_sub = _get_font(28)
    font_btn = _get_font(36)
    font_ver = _get_font(20)

    # 标题
    title = font_title.render('吃豆人双人版', True, YELLOW)
    screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 80))

    sub = font_sub.render('双人合作 · 主题关卡', True, CYAN)
    screen.blit(sub, (WINDOW_WIDTH // 2 - sub.get_width() // 2, 160))

    # 关卡选择按钮
    buttons = []
    btn_radius = 30
    start_x = WINDOW_WIDTH // 2 - 2 * 80
    btn_y = 280

    for i in range(5):
        bx = start_x + i * 80
        level_num = i + 1
        unlocked = level_num <= unlocked_level
        color = LEVEL_PALETTES[level_num]['accent'] if unlocked else GRAY
        btn_rect = pygame.Rect(bx - btn_radius, btn_y - btn_radius,
                               btn_radius * 2, btn_radius * 2)
        buttons.append((btn_rect, level_num, unlocked))
        pygame.draw.circle(screen, color, (bx, btn_y), btn_radius)
        num_text = font_btn.render(str(level_num), True, WHITE if unlocked else BLACK)
        screen.blit(num_text, (bx - num_text.get_width() // 2,
                                btn_y - num_text.get_height() // 2))
        # 关卡名
        name = LEVEL_PALETTES[level_num]['name']
        name_text = font_ver.render(name, True, color)
        screen.blit(name_text, (bx - name_text.get_width() // 2, btn_y + btn_radius + 5))

    # 操作提示
    hint = font_sub.render('点击关卡开始 | 方向键+WSAD双人操作', True, GRAY)
    screen.blit(hint, (WINDOW_WIDTH // 2 - hint.get_width() // 2, 430))

    # 版本
    ver = font_ver.render(f'v{VERSION} | by 高子琦 高子瑞', True, GRAY)
    screen.blit(ver, (WINDOW_WIDTH // 2 - ver.get_width() // 2, WINDOW_HEIGHT - 30))

    return buttons


def draw_level_intro(screen, level_config, palette, timer, duration):
    """绘制关卡介绍画面"""
    bg = palette.get('background', BLACK)
    screen.fill(bg)

    font_num = _get_font(96)
    font_name = _get_font(48)
    font_hint = _get_font(28)
    accent = palette.get('accent', GOLD)

    # 关卡编号
    num_text = font_num.render(str(level_config.num), True, accent)
    screen.blit(num_text, (WINDOW_WIDTH // 2 - num_text.get_width() // 2,
                            WINDOW_HEIGHT // 3 - num_text.get_height() // 2))

    # 关卡名称
    name_text = font_name.render(f'第{level_config.num}关 - {level_config.name}', True, WHITE)
    screen.blit(name_text, (WINDOW_WIDTH // 2 - name_text.get_width() // 2,
                             WINDOW_HEIGHT // 2))

    # 提示
    hint_text = font_hint.render(level_config.hint, True, accent)
    screen.blit(hint_text, (WINDOW_WIDTH // 2 - hint_text.get_width() // 2,
                             WINDOW_HEIGHT // 2 + 60))

    # 进度条
    bar_w = 300
    bar_h = 4
    bar_x = WINDOW_WIDTH // 2 - bar_w // 2
    bar_y = WINDOW_HEIGHT * 3 // 4
    pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_w, bar_h))
    fill_w = int(bar_w * (1 - timer / duration))
    pygame.draw.rect(screen, accent, (bar_x, bar_y, fill_w, bar_h))


def draw_level_complete(screen, players, level_config, is_final):
    """绘制关卡完成画面"""
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    font_big = _get_font(64)
    font_md = _get_font(36)
    font_sm = _get_font(28)

    if is_final:
        main_text = font_big.render('恭喜通关！', True, GOLD)
    else:
        main_text = font_big.render('关卡完成！', True, WHITE)
    screen.blit(main_text, (WINDOW_WIDTH // 2 - main_text.get_width() // 2,
                             WINDOW_HEIGHT // 3))

    team_score = sum(p.score for p in players)
    score_text = font_md.render(f'团队总分: {team_score}', True, WHITE)
    screen.blit(score_text, (WINDOW_WIDTH // 2 - score_text.get_width() // 2,
                              WINDOW_HEIGHT // 2))

    p1_text = font_sm.render(f'玩家1: {players[0].score}', True, YELLOW)
    p2_text = font_sm.render(f'玩家2: {players[1].score}', True, CYAN)
    screen.blit(p1_text, (WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT // 2 + 50))
    screen.blit(p2_text, (WINDOW_WIDTH // 2 + 20, WINDOW_HEIGHT // 2 + 50))

    if is_final:
        hint = font_sm.render('按 R 重新开始 | 按 M 返回菜单', True, GRAY)
    else:
        hint = font_sm.render('按 N 进入下一关', True, GRAY)
    screen.blit(hint, (WINDOW_WIDTH // 2 - hint.get_width() // 2,
                        WINDOW_HEIGHT * 2 // 3 + 30))


def draw_game_over(screen, players):
    """绘制游戏结束画面"""
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    font_big = _get_font(64)
    font_md = _get_font(36)
    font_sm = _get_font(28)

    main_text = font_big.render('游戏结束！', True, RED)
    screen.blit(main_text, (WINDOW_WIDTH // 2 - main_text.get_width() // 2,
                             WINDOW_HEIGHT // 3))

    team_score = sum(p.score for p in players)
    score_text = font_md.render(f'团队总分: {team_score}', True, WHITE)
    screen.blit(score_text, (WINDOW_WIDTH // 2 - score_text.get_width() // 2,
                              WINDOW_HEIGHT // 2))

    hint = font_sm.render('按 R 重试 | 按 M 返回菜单', True, GRAY)
    screen.blit(hint, (WINDOW_WIDTH // 2 - hint.get_width() // 2,
                        WINDOW_HEIGHT * 2 // 3))
```

- [ ] **步骤 2：验证导入**

运行: `python -c "from ui import draw_hud, draw_menu, draw_level_intro, draw_level_complete, draw_game_over; print('OK')"`
预期: 输出 `OK`

- [ ] **步骤 3：提交**

```bash
git add ui.py
git commit -m "创建 ui.py UI 组件（HUD、菜单、关卡介绍、结算画面）"
```

---

## 任务 7：创建 main.py 主游戏入口

**文件：**
- 新建: `main.py`

- [ ] **步骤 1：编写 main.py**

这是最核心的文件，实现场景管理器和游戏主循环。

```python
"""吃豆人双人合作版 v2.0 - 主入口"""
import os
os.environ['SDL_AUDIODRIVER'] = 'coreaudio'

import sys
import math
import random
import pygame
import pygame.mixer
import numpy as np

from settings import (
    VERSION, WINDOW_WIDTH, WINDOW_HEIGHT, FPS, BLACK, WHITE, RED, YELLOW,
    CYAN, LEVEL_PALETTES, MECHANIC_TELEPORT,
)
from game_objects import Pacman, Ghost, Dot, PowerDot, GoldenDot
from maze import (
    generate_level_maze, maze_to_walls, get_spawn_positions,
    get_ghost_spawn_positions, get_dot_positions, get_power_dot_positions,
    get_golden_dot_position, get_special_cells, TELEPORT_A, TELEPORT_B,
)
from levels import get_level, get_level_count
from particles import ParticleManager
from ui import (
    draw_hud, draw_menu, draw_level_intro, draw_level_complete, draw_game_over,
)


# 场景状态
STATE_MENU = 'menu'
STATE_LEVEL_INTRO = 'level_intro'
STATE_PLAYING = 'playing'
STATE_LEVEL_COMPLETE = 'level_complete'
STATE_GAME_OVER = 'game_over'


def load_sounds():
    """加载音效"""
    try:
        sounds = {
            'background': pygame.mixer.Sound('sounds/pacman_beginning.wav'),
            'death': pygame.mixer.Sound('sounds/pacman_death.wav'),
            'victory': pygame.mixer.Sound('sounds/pacman_intermission.wav'),
            'eat': pygame.mixer.Sound('sounds/pacman_chomp.wav'),
            'eat_ghost': pygame.mixer.Sound('sounds/pacman_eatghost.wav'),
            'eat_fruit': pygame.mixer.Sound('sounds/pacman_eatfruit.wav'),
        }
        return sounds
    except Exception:
        return _create_beep_sounds()


def _create_beep_sounds():
    """创建简单的蜂鸣音效作为备用"""
    try:
        sample_rate = 44100
        duration = 0.1
        t = np.linspace(0, duration, int(sample_rate * duration), False)

        background = (np.sin(2 * np.pi * 440 * t) * 0.1 * 32767).astype(np.int16)
        eat = (np.sin(2 * np.pi * 880 * t) * 0.2 * 32767).astype(np.int16)
        death = (np.sin(2 * np.pi * 220 * t) * 0.3 * 32767).astype(np.int16)
        victory = (np.sin(2 * np.pi * 660 * t) * 0.3 * 32767).astype(np.int16)

        return {
            'background': pygame.sndarray.make_sound(background),
            'death': pygame.sndarray.make_sound(death),
            'victory': pygame.sndarray.make_sound(victory),
            'eat': pygame.sndarray.make_sound(eat),
        }
    except Exception:
        return None


def main():
    pygame.init()
    pygame.mixer.init()

    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(f'吃豆人双人版 v{VERSION}')
    clock = pygame.time.Clock()

    sounds = load_sounds()
    particles = ParticleManager()

    # 游戏状态
    state = STATE_MENU
    current_level_num = 1
    unlocked_level = 1
    current_level = None
    maze_data = None
    walls = []
    players = []
    ghosts = []
    dots = []
    power_dots = []
    golden_dot = None
    special_cells = {}
    lives = 3
    intro_timer = 0
    INTRO_DURATION = 120  # 2秒 @ 60fps
    total_score = 0

    def start_level(level_num):
        """初始化指定关卡"""
        nonlocal current_level, maze_data, walls, players, ghosts
        nonlocal dots, power_dots, golden_dot, special_cells

        current_level = get_level(level_num)
        if current_level is None:
            return

        current_level.load()  # 生成迷宫
        maze_data = current_level.maze_data
        walls = maze_to_walls(maze_data)
        special_cells = get_special_cells(maze_data)

        palette = LEVEL_PALETTES.get(level_num, LEVEL_PALETTES[1])

        # 两个玩家
        p1_pos, p2_pos = get_spawn_positions(maze_data)
        players.clear()
        players.append(Pacman(1, p1_pos, palette))
        players.append(Pacman(2, p2_pos, palette))

        # 幽灵
        ghost_positions = get_ghost_spawn_positions(maze_data, current_level.ghost_count)
        ghosts.clear()
        ghost_colors = [RED, (255, 165, 0), (0, 255, 0), (128, 0, 128), (255, 192, 203)]
        for i, (gx, gy) in enumerate(ghost_positions):
            color = ghost_colors[i % len(ghost_colors)]
            ghosts.append(Ghost(gx, gy, speed=current_level.ghost_speed, color=color))

        # 豆子
        dot_positions = get_dot_positions(maze_data)
        dots.clear()
        dot_color = palette.get('dot', WHITE)
        # 糖果关彩虹豆子
        if dot_color is None:
            for dx, dy in dot_positions:
                rc = (random.randint(100, 255), random.randint(100, 255), random.randint(100, 255))
                dots.append(Dot(dx, dy, color=rc))
        else:
            for dx, dy in dot_positions:
                dots.append(Dot(dx, dy, color=dot_color))

        # 动力豆
        pd_positions = get_power_dot_positions(maze_data, current_level.power_dot_count)
        power_dots.clear()
        for px, py in pd_positions:
            power_dots.append(PowerDot(px, py, palette))

        # 金豆子
        gd_pos = get_golden_dot_position(maze_data)
        golden_dot = GoldenDot(gd_pos[0], gd_pos[1])

        particles.clear()

    def check_victory():
        """检查是否所有豆子都被吃光"""
        for dot in dots:
            if dot.is_active:
                return False
        return True

    def get_power_timer_pct():
        """获取动力豆剩余时间百分比"""
        max_timer = 0
        for p in players:
            if p.power_mode and p.power_timer > max_timer:
                max_timer = p.power_timer
        if max_timer > 0:
            return max_timer / 300
        return 0

    def handle_teleport(player):
        """处理传送门机制"""
        if not special_cells:
            return
        r, c = player.get_grid_pos()
        cell_type = special_cells.get((r, c), 0)

        # 找到配对的传送门
        if cell_type == TELEPORT_A:
            for (tr, tc), ttype in special_cells.items():
                if ttype == TELEPORT_B and (tr, tc) != (r, c):
                    cell_w = WINDOW_WIDTH // 23
                    cell_h = WINDOW_HEIGHT // 17
                    player.x = tc * cell_w + cell_w * 0.5
                    player.y = tr * cell_h + cell_h * 0.5
                    particles.ring(player.x, player.y, CYAN, count=10)
                    break
        elif cell_type == TELEPORT_B:
            for (tr, tc), ttype in special_cells.items():
                if ttype == TELEPORT_A and (tr, tc) != (r, c):
                    cell_w = WINDOW_WIDTH // 23
                    cell_h = WINDOW_HEIGHT // 17
                    player.x = tc * cell_w + cell_w * 0.5
                    player.y = tr * cell_h + cell_h * 0.5
                    particles.ring(player.x, player.y, CYAN, count=10)
                    break

    def handle_revive():
        """处理救援机制：检查存活玩家是否走到被吃掉队友的重生点"""
        for i, p in enumerate(players):
            if p.is_eaten:
                # 检查另一个玩家是否在重生点附近
                for j, other in enumerate(players):
                    if i != j and other.alive and not other.is_eaten:
                        dist = math.sqrt((other.x - p.spawn_x) ** 2 +
                                         (other.y - p.spawn_y) ** 2)
                        if dist < 20:
                            p.revive()
                            particles.ring(p.spawn_x, p.spawn_y,
                                           PLAYER_COLORS.get(p.player_num, YELLOW),
                                           count=15)
                            try:
                                if sounds and 'eat_ghost' in sounds:
                                    sounds['eat_ghost'].play()
                            except:
                                pass

    # 主循环
    running = True
    while running:
        dt = clock.tick(FPS)

        # ===== 事件处理 =====
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if state == STATE_PLAYING:
                    if event.key == pygame.K_r:
                        start_level(current_level_num)
                        lives = 3
                    elif event.key == pygame.K_m:
                        state = STATE_MENU

                elif state == STATE_GAME_OVER:
                    if event.key == pygame.K_r:
                        start_level(current_level_num)
                        lives = 3
                        state = STATE_PLAYING
                    elif event.key == pygame.K_m:
                        state = STATE_MENU

                elif state == STATE_LEVEL_COMPLETE:
                    if event.key == pygame.K_n:
                        if current_level_num < get_level_count():
                            current_level_num += 1
                            unlocked_level = max(unlocked_level, current_level_num)
                            start_level(current_level_num)
                            lives = 3
                            state = STATE_LEVEL_INTRO
                            intro_timer = 0
                        else:
                            state = STATE_MENU
                    elif event.key == pygame.K_m:
                        state = STATE_MENU

            elif event.type == pygame.MOUSEBUTTONDOWN and state == STATE_MENU:
                mx, my = event.pos
                # 检查关卡按钮点击
                btn_radius = 30
                start_x = WINDOW_WIDTH // 2 - 2 * 80
                btn_y = 280
                for i in range(5):
                    bx = start_x + i * 80
                    dist = math.sqrt((mx - bx) ** 2 + (my - btn_y) ** 2)
                    if dist <= btn_radius:
                        level_num = i + 1
                        if level_num <= unlocked_level:
                            current_level_num = level_num
                            start_level(current_level_num)
                            lives = 3
                            state = STATE_LEVEL_INTRO
                            intro_timer = 0
                        break

        # ===== 状态更新 =====
        if state == STATE_LEVEL_INTRO:
            intro_timer += 1
            palette = LEVEL_PALETTES.get(current_level_num, LEVEL_PALETTES[1])
            draw_level_intro(screen, current_level, palette, intro_timer, INTRO_DURATION)
            if intro_timer >= INTRO_DURATION:
                state = STATE_PLAYING
                try:
                    if sounds:
                        sounds['background'].play(-1)
                except:
                    pass

        elif state == STATE_PLAYING:
            palette = LEVEL_PALETTES.get(current_level_num, LEVEL_PALETTES[1])

            # 更新玩家
            for player in players:
                player.move(walls, special_cells,
                            mechanic=current_level.mechanic if current_level else 'none',
                            bush_slowdown=current_level.bush_slowdown if current_level else 1.0)
                player.update()

                # 吃豆子
                eaten = player.check_dot_collision(dots, sounds, particles, palette)
                player.check_power_dot_collision(power_dots, sounds, particles)
                player.check_golden_dot_collision(golden_dot, sounds, particles)

                # 如果吃了动力豆，另一个玩家也获得无敌
                if player.power_mode:
                    for other in players:
                        if other != player and other.alive:
                            other.power_mode = True
                            other.power_timer = player.power_timer

                # 传送门
                if current_level and current_level.mechanic == MECHANIC_TELEPORT:
                    handle_teleport(player)

                # 玩家尾迹粒子
                if not player.is_eaten:
                    particles.trail(player.x, player.y, player.color)

            # 救援检查
            handle_revive()

            # 更新幽灵
            alive_players = [p for p in players if p.alive and not p.is_eaten]
            for ghost in ghosts:
                ghost.move_towards_players(alive_players, walls)

                # 碰撞检测
                for player in players:
                    if ghost.check_collision_with_player(player):
                        if player.power_mode:
                            # 幽灵被消灭（暂时消失再重生）
                            ghost.x = WINDOW_WIDTH // 2
                            ghost.y = WINDOW_HEIGHT // 2
                            particles.burst(ghost.x, ghost.y, ghost.color,
                                            count=8, speed=2.5, lifetime=25)
                        else:
                            player.kill()
                            particles.burst(player.x, player.y, player.color,
                                            count=10, speed=2.0, lifetime=25)
                            try:
                                if sounds:
                                    sounds['death'].play()
                            except:
                                pass

            # 更新粒子
            particles.update()

            # 检查所有玩家是否都被吃掉
            all_eaten = all(p.is_eaten or not p.alive for p in players)
            if all_eaten:
                lives -= 1
                if lives <= 0:
                    state = STATE_GAME_OVER
                    try:
                        if sounds:
                            sounds['background'].stop()
                    except:
                        pass
                else:
                    # 还有命，所有人重生
                    for p in players:
                        p.revive()

            # 检查胜利
            if check_victory():
                state = STATE_LEVEL_COMPLETE
                try:
                    if sounds:
                        sounds['victory'].play()
                        sounds['background'].stop()
                except:
                    pass

        # ===== 渲染 =====
        if state == STATE_MENU:
            draw_menu(screen, unlocked_level)

        elif state == STATE_LEVEL_INTRO:
            pass  # 已在上面绘制

        elif state in (STATE_PLAYING, STATE_LEVEL_COMPLETE, STATE_GAME_OVER):
            palette = LEVEL_PALETTES.get(current_level_num, LEVEL_PALETTES[1])
            screen.fill(palette.get('background', BLACK))

            # 绘制特殊格子
            cell_w = WINDOW_WIDTH // 23
            cell_h = WINDOW_HEIGHT // 17
            for (r, c), cell_type in special_cells.items():
                from maze import BUSH, ICE, GRAVITY
                if cell_type == BUSH:
                    rect = pygame.Rect(c * cell_w, r * cell_h, cell_w, cell_h)
                    pygame.draw.rect(screen, (0, 80, 0), rect)
                    # 树丛纹理
                    cx, cy = c * cell_w + cell_w // 2, r * cell_h + cell_h // 2
                    pygame.draw.circle(screen, (0, 120, 0), (cx - 3, cy - 3), 5)
                    pygame.draw.circle(screen, (0, 100, 0), (cx + 4, cy + 2), 4)
                elif cell_type == ICE:
                    rect = pygame.Rect(c * cell_w + 1, r * cell_h + 1, cell_w - 2, cell_h - 2)
                    pygame.draw.rect(screen, (150, 220, 255), rect)
                    # 冰面光泽
                    pygame.draw.line(screen, WHITE,
                                     (c * cell_w + 3, r * cell_h + 3),
                                     (c * cell_w + cell_w - 6, r * cell_h + 3), 1)
                elif cell_type == GRAVITY:
                    rect = pygame.Rect(c * cell_w, r * cell_h, cell_w, cell_h)
                    pygame.draw.rect(screen, (40, 0, 60), rect)
                    # 箭头标记
                    cx, cy = c * cell_w + cell_w // 2, r * cell_h + cell_h // 2
                    pygame.draw.polygon(screen, (138, 43, 226), [
                        (cx, cy + 5), (cx - 5, cy - 5), (cx + 5, cy - 5)
                    ])
                elif cell_type in (TELEPORT_A, TELEPORT_B):
                    cx, cy = c * cell_w + cell_w // 2, r * cell_h + cell_h // 2
                    color = (0, 200, 255) if cell_type == TELEPORT_A else (255, 100, 0)
                    pygame.draw.circle(screen, color, (cx, cy), cell_w // 3)
                    pygame.draw.circle(screen, WHITE, (cx, cy), cell_w // 6)

            # 墙壁
            for wall in walls:
                wall.draw(screen)

            # 豆子
            for dot in dots:
                dot.draw(screen)

            # 动力豆
            for pd in power_dots:
                pd.draw(screen)

            # 金豆子
            if golden_dot:
                golden_dot.draw(screen)

            # 粒子（后层）
            particles.draw(screen)

            # 玩家
            for player in players:
                player.draw(screen)

            # 幽灵
            for ghost in ghosts:
                ghost.draw(screen)

            # HUD
            draw_hud(screen, players, current_level, lives,
                     get_power_timer_pct(), palette)

            # 无敌文字
            font_sm = pygame.font.Font(None, 24)
            for player in players:
                if player.power_mode and not player.is_eaten:
                    inv_text = font_sm.render('无敌!', True, RED)
                    screen.blit(inv_text, (player.x - 12, player.y - player.radius - 12))

            # 覆盖画面
            if state == STATE_LEVEL_COMPLETE:
                is_final = current_level_num >= get_level_count()
                draw_level_complete(screen, players, current_level, is_final)
            elif state == STATE_GAME_OVER:
                draw_game_over(screen, players)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
```

- [ ] **步骤 2：验证导入（不运行游戏）**

运行: `python -c "import main; print('imports OK')"`
预期: 输出 `imports OK`

- [ ] **步骤 3：提交**

```bash
git add main.py
git commit -m "创建 main.py 主游戏入口（场景管理器 + 游戏循环）"
```

---

## 任务 8：集成测试与修复

**文件：**
- 修改: 上述各文件中的 bug

- [ ] **步骤 1：运行游戏测试**

运行: `python main.py`
手动测试：
- 菜单画面是否正确显示标题和5个关卡按钮
- 点击关卡1是否进入关卡介绍画面
- 介绍画面是否在2秒后自动进入游戏
- 双人操作是否正常（方向键 + WASD）
- 吃豆子是否正常计分
- 幽灵是否正常移动和追踪
- 动力豆是否生效
- 金豆子是否存在并可收集
- 游戏结束和胜利是否正常触发

- [ ] **步骤 2：测试特殊机制**

- 关卡2：树丛是否减速
- 关卡3：传送门是否工作
- 关卡4：冰面是否滑行
- 关卡5：重力区是否反转操作

- [ ] **步骤 3：修复发现的 bug**

根据测试结果修复

- [ ] **步骤 4：提交修复**

```bash
git add -A
git commit -m "修复集成测试中发现的问题"
```

---

## 任务 9：清理与最终提交

**文件：**
- 无新文件

- [ ] **步骤 1：确认旧 pacman.py 不受影响**

运行: `python pacman.py`
预期: 旧版仍然可以运行

- [ ] **步骤 2：更新 requirements.txt**

确认 requirements.txt 包含 pygame 和 numpy

- [ ] **步骤 3：最终提交**

```bash
git add -A
git commit -m "吃豆人双人合作版 v2.0 完成"
```

---

## 规格覆盖检查

| 规格要求 | 对应任务 |
|----------|----------|
| 模块化架构（7个文件） | 任务1-6 |
| 双人同屏（方向键+WASD） | 任务5（Pacman类）、任务7（main.py） |
| 5个主题关卡 | 任务3（迷宫）、任务4（关卡配置） |
| 经典关 | 任务3 LEVEL_1 |
| 森林关（树丛减速） | 任务3 LEVEL_2 + 任务5 move() |
| 糖果关（传送门） | 任务3 LEVEL_3 + 任务7 handle_teleport() |
| 冰霜关（冰面滑行） | 任务3 LEVEL_4 + 任务5 move() |
| 太空关（重力反转） | 任务3 LEVEL_5 + 任务5 move() |
| 视觉区分（单眼/双眼） | 任务5 Pacman.draw() |
| 共享分数 | 任务6 draw_hud() |
| 共享生命 | 任务7 main() lives逻辑 |
| 动力豆两人共享 | 任务7 handle_teleport后逻辑 |
| 救援机制 | 任务7 handle_revive() |
| 金豆子 | 任务5 GoldenDot、任务3 get_golden_dot_position |
| 粒子效果 | 任务2 particles.py |
| 主题配色 | 任务1 LEVEL_PALETTES |
| 菜单画面 | 任务6 draw_menu() |
| 关卡介绍 | 任务6 draw_level_intro() |
| 渐进式解锁 | 任务7 unlocked_level |
| HUD | 任务6 draw_hud() |
| 渲染顺序 | 任务7 渲染部分 |
