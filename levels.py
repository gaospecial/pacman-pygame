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
