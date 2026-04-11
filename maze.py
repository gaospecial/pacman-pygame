"""迷宫生成与地图数据"""
import random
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


def _carve_maze(level_num):
    """使用递归回溯算法生成迷宫（和原版 pacman.py 一样的算法）"""
    maze = [[WALL_CELL] * MAZE_COLS for _ in range(MAZE_ROWS)]

    def carve_path(x, y):
        maze[y][x] = EMPTY
        directions = [(0, 2), (2, 0), (0, -2), (-2, 0)]
        random.shuffle(directions)
        for dx, dy in directions:
            new_x, new_y = x + dx, y + dy
            if (0 <= new_x < MAZE_COLS and 0 <= new_y < MAZE_ROWS
                    and maze[new_y][new_x] == WALL_CELL):
                maze[y + dy // 2][x + dx // 2] = EMPTY
                carve_path(new_x, new_y)

    # 用关卡号作为种子，每关迷宫固定但不同
    random.seed(level_num * 1000 + 42)
    carve_path(1, 1)

    # 确保入口和出口
    maze[1][1] = EMPTY
    maze[MAZE_ROWS - 2][MAZE_COLS - 2] = EMPTY

    # 中心房间（幽灵出生点）
    cx = MAZE_COLS // 2
    cy = MAZE_ROWS // 2
    for y in range(cy - 1, cy + 2):
        for x in range(cx - 1, cx + 2):
            maze[y][x] = EMPTY
    # 确保中心房间有出口
    maze[cy][cx - 2] = EMPTY

    # 确保重生区有足够空间
    maze[1][2] = EMPTY
    maze[2][1] = EMPTY
    maze[1][MAZE_COLS - 2] = EMPTY
    maze[1][MAZE_COLS - 3] = EMPTY
    maze[2][MAZE_COLS - 2] = EMPTY

    random.seed()
    return maze


def _add_special_cells(maze, level_num):
    """在已生成的迷宫通道上添加特殊格子"""
    if level_num == 2:
        random.seed(42 + level_num)
        bush_count = 0
        for r in range(2, MAZE_ROWS - 2):
            for c in range(2, MAZE_COLS - 2):
                if maze[r][c] == EMPTY and random.random() < 0.08 and bush_count < 20:
                    maze[r][c] = BUSH
                    bush_count += 1
        random.seed()

    elif level_num == 3:
        teleport_pairs = [
            (3, 3, 3, MAZE_COLS - 4),
            (5, 5, MAZE_ROWS - 6, MAZE_COLS - 6),
            (MAZE_ROWS - 4, 3, MAZE_ROWS - 4, MAZE_COLS - 4),
            (7, 7, MAZE_ROWS - 8, MAZE_COLS - 8),
        ]
        for r1, c1, r2, c2 in teleport_pairs:
            if 0 < r1 < MAZE_ROWS - 1 and 0 < c1 < MAZE_COLS - 1:
                if maze[r1][c1] in (EMPTY, WALL_CELL):
                    maze[r1][c1] = TELEPORT_A
            if 0 < r2 < MAZE_ROWS - 1 and 0 < c2 < MAZE_COLS - 1:
                if maze[r2][c2] in (EMPTY, WALL_CELL):
                    maze[r2][c2] = TELEPORT_B

    elif level_num == 4:
        random.seed(99 + level_num)
        ice_count = 0
        for r in range(2, MAZE_ROWS - 2):
            for c in range(2, MAZE_COLS - 2):
                if maze[r][c] == EMPTY and random.random() < 0.12 and ice_count < 25:
                    maze[r][c] = ICE
                    ice_count += 1
        random.seed()

    elif level_num == 5:
        random.seed(77 + level_num)
        grav_count = 0
        for r in range(2, MAZE_ROWS - 2):
            for c in range(2, MAZE_COLS - 2):
                if maze[r][c] == EMPTY and random.random() < 0.08 and grav_count < 15:
                    maze[r][c] = GRAVITY
                    grav_count += 1
        random.seed()


def generate_level_maze(level_num):
    """为指定关卡生成迷宫布局（含特殊格子标记）"""
    maze = _carve_maze(level_num)
    _add_special_cells(maze, level_num)
    return maze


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
    """获取两个玩家的重生位置（左上角和右上角）"""
    p1_x = CELL_W * 1.5
    p1_y = CELL_H * 1.5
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
    candidates = []
    for r in range(MAZE_ROWS // 2, MAZE_ROWS - 2):
        for c in range(MAZE_COLS // 2, MAZE_COLS - 2):
            if maze_data[r][c] == EMPTY:
                candidates.append((
                    c * CELL_W + CELL_W // 2,
                    r * CELL_H + CELL_H // 2,
                ))
    if candidates:
        random.seed(123)
        pos = random.choice(candidates)
        random.seed()
        return pos
    return (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
