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


def generate_level_maze(level_num):
    """为指定关卡生成迷宫布局（含特殊格子标记）"""
    m = _base_walls()
    _open_room(m, MAZE_COLS // 2, MAZE_ROWS // 2, size=2)
    _spawn_areas(m)

    if level_num == 1:
        pass  # 纯经典，无特殊格子

    elif level_num == 2:
        import random
        random.seed(42)
        bush_count = 0
        for r in range(2, MAZE_ROWS - 2):
            for c in range(2, MAZE_COLS - 2):
                if m[r][c] == EMPTY and random.random() < 0.08 and bush_count < 20:
                    m[r][c] = BUSH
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
                if m[r1][c1] in (EMPTY, WALL_CELL):
                    m[r1][c1] = TELEPORT_A
            if 0 < r2 < MAZE_ROWS - 1 and 0 < c2 < MAZE_COLS - 1:
                if m[r2][c2] in (EMPTY, WALL_CELL):
                    m[r2][c2] = TELEPORT_B

    elif level_num == 4:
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
        random.seed(123)
        pos = random.choice(candidates)
        random.seed()
        return pos
    return (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
