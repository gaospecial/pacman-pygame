import pygame
import sys
import math  # 添加 math 模块导入
import random  # 添加 random 模块导入
import pygame.mixer
import numpy as np

# 初始化 Pygame
pygame.init()
pygame.mixer.init()

# 设置游戏窗口
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
CELL_SIZE = 40

# 颜色定义
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 0, 255)
WHITE = (255, 255, 255)
WALL_BLUE = (0, 0, 190)
GHOST_RED = (255, 0, 0)
GAME_OVER_BG = (0, 0, 0, 180)  # 半透明黑色背景
POWER_DOT_COLOR = (255, 50, 50)  # 鲜艳的红色

# 创建游戏窗口
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption('Pacman Game')

def create_simple_sounds():
    try:
        sample_rate = 44100
        duration = 0.5  # 声音持续时间（秒）
        
        # 创建时间数组
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        
        # 生成不同的音调
        # 背景音乐（低音）
        background = np.sin(2 * np.pi * 220 * t) * 0.3
        background = np.tile(background, 4)  # 重复4次
        background = (background * 32767).astype(np.int16)
        background_sound = pygame.sndarray.make_sound(background)
        
        # 死亡音效（下降音调）
        freq = np.linspace(440, 110, int(sample_rate * duration))
        death = np.sin(2 * np.pi * freq * t) * 0.5
        death = (death * 32767).astype(np.int16)
        death_sound = pygame.sndarray.make_sound(death)
        
        # 胜利音效（上升音调）
        freq = np.linspace(440, 880, int(sample_rate * duration))
        victory = np.sin(2 * np.pi * freq * t) * 0.5
        victory = (victory * 32767).astype(np.int16)
        victory_sound = pygame.sndarray.make_sound(victory)
        
        # 吃豆子音效（短促高音）
        eat = np.sin(2 * np.pi * 880 * t[:1000]) * 0.3
        eat = (eat * 32767).astype(np.int16)
        eat_sound = pygame.sndarray.make_sound(eat)
        
        return {
            'background': background_sound,
            'death': death_sound,
            'victory': victory_sound,
            'eat': eat_sound
        }
    except:
        print("Warning: Could not create sounds. Game will run without sound.")
        return None

# 替换原来的 load_sounds 函数
def load_sounds():
    return create_simple_sounds()

class Dot:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 2  # 减小豆子尺寸
        self.is_active = True

    def draw(self):
        if self.is_active:
            pygame.draw.circle(screen, WHITE, (self.x, self.y), self.radius)

class Wall:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
    
    def draw(self):
        pygame.draw.rect(screen, WALL_BLUE, self.rect)

class Pacman:
    def __init__(self, start_pos):
        self.x = start_pos[0]
        self.y = start_pos[1]
        self.speed = 5  # 稍微提高速度
        self.radius = 12  # 保持吃豆人大小适中
        self.direction = 0
        self.mouth_angle = 30
        self.mouth_change = 3
        self.score = 0
        self.power_mode = False
        self.power_timer = 0
        self.power_duration = 300  # 5秒 * 60帧

    def draw(self):
        # 计算嘴巴的当前角度（转换为弧度）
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

        # 创建一个表面来绘制吃豆人
        pacman_surface = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        pacman_surface.fill((0, 0, 0, 0))  # 完全透明的背景

        # 绘制黄色圆形
        pygame.draw.circle(pacman_surface, YELLOW, (self.radius, self.radius), self.radius)
        
        # 绘制黑色扇形作为嘴巴
        pygame.draw.arc(pacman_surface, BLACK, 
                       (0, 0, self.radius * 2, self.radius * 2),
                       start_angle, end_angle, 3)
        pygame.draw.line(pacman_surface, BLACK,
                        (self.radius, self.radius),
                        (self.radius + self.radius * math.cos(start_angle),
                         self.radius + self.radius * math.sin(start_angle)), 3)
        pygame.draw.line(pacman_surface, BLACK,
                        (self.radius, self.radius),
                        (self.radius + self.radius * math.cos(end_angle),
                         self.radius + self.radius * math.sin(end_angle)), 3)
        
        # 将吃豆人绘制到屏幕上
        screen.blit(pacman_surface, (self.x - self.radius, self.y - self.radius))

    def check_wall_collision(self, walls, new_x, new_y):
        # 创建吃豆人的矩形边界
        pacman_rect = pygame.Rect(new_x - self.radius, new_y - self.radius,
                                self.radius * 2, self.radius * 2)
        # 检查是否与任何墙壁相撞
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

        # 检查墙壁碰撞
        if not self.check_wall_collision(walls, new_x, new_y):
            self.x, self.y = new_x, new_y

        # 更新嘴部动画
        if moving:
            self.mouth_angle += self.mouth_change
            if self.mouth_angle >= 45 or self.mouth_angle <= 15:
                self.mouth_change = -self.mouth_change
        else:
            self.mouth_angle = 30

    def check_dot_collision(self, dots):
        for dot in dots:
            if dot.is_active:
                distance = ((self.x - dot.x) ** 2 + (self.y - dot.y) ** 2) ** 0.5
                if distance < self.radius + dot.radius:
                    dot.is_active = False
                    self.score += 10
                    # 播放吃豆子音效
                    try:
                        if sounds:
                            sounds['eat'].play()
                    except:
                        pass

    def update(self):
        # 更新能量模式状态
        if self.power_mode:
            self.power_timer -= 1
            if self.power_timer <= 0:
                self.power_mode = False

    def check_power_dot_collision(self, power_dots):
        for dot in power_dots:
            if dot.is_active:
                distance = ((self.x - dot.x) ** 2 + (self.y - dot.y) ** 2) ** 0.5
                if distance < self.radius + dot.radius:
                    dot.is_active = False
                    self.power_mode = True
                    self.power_timer = self.power_duration
                    # 播放能量豆音效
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
        self.speed = 0.67  # 将速度从2降低到0.67
        self.chase_time = 0  # 追逐时间计数器
        self.random_direction = [0, 0]  # 随机移动方向
        self.direction_change_timer = 0  # 改变随机方向的计时器
        self.chase_threshold = 200  # 追逐范围阈值
        
    def draw(self):
        # 绘制鬼的身体（红色圆形）
        pygame.draw.circle(screen, GHOST_RED, (self.x, self.y), self.radius)
        # 绘制鬼的眼睛（白色小圆）
        eye_radius = 3
        pygame.draw.circle(screen, WHITE, (self.x - 4, self.y - 2), eye_radius)
        pygame.draw.circle(screen, WHITE, (self.x + 4, self.y - 2), eye_radius)
        
    def move_towards_pacman(self, pacman, walls):
        # 计算到吃豆人的距离
        dx = pacman.x - self.x
        dy = pacman.y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        # 决定是追逐还是随机移动
        if distance < self.chase_threshold:  # 当吃豆人在范围内时追逐
            self.chase_time = 0  # 重置追逐时间
            if distance != 0:
                # 标准化方向向量
                dx = dx / distance * self.speed
                dy = dy / distance * self.speed
        else:
            self.chase_time += 1
            if self.chase_time > 60 or self.direction_change_timer <= 0:  # 1秒后或需要改变方向时
                # 生成新的随机方向
                angle = random.uniform(0, 2 * math.pi)
                self.random_direction = [
                    math.cos(angle) * self.speed,
                    math.sin(angle) * self.speed
                ]
                self.direction_change_timer = random.randint(60, 180)  # 1-3秒后改变方向
            
            # 使用随机方向
            dx, dy = self.random_direction
            self.direction_change_timer -= 1
        
        # 尝试移动
        new_x = self.x + dx
        new_y = self.y + dy
        
        # 检查碰撞
        ghost_rect = pygame.Rect(new_x - self.radius, new_y - self.radius,
                               self.radius * 2, self.radius * 2)
        can_move = True
        for wall in walls:
            if ghost_rect.colliderect(wall.rect):
                can_move = False
                # 如果是随机移动时撞墙，立即改变方向
                if self.chase_time > 60:
                    self.direction_change_timer = 0
                break
        
        if can_move:
            self.x = new_x
            self.y = new_y
        else:
            # 如果撞墙且在追逐模式，尝试沿墙滑动
            if distance < self.chase_threshold:
                # 尝试水平移动
                ghost_rect_h = pygame.Rect(self.x + dx - self.radius, self.y - self.radius,
                                         self.radius * 2, self.radius * 2)
                can_move_h = True
                for wall in walls:
                    if ghost_rect_h.colliderect(wall.rect):
                        can_move_h = False
                        break
                if can_move_h:
                    self.x += dx
                
                # 尝试垂直移动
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
        self.radius = 4  # 普通豆子的2倍大小
        self.is_active = True
        self.glow_value = 0
        self.glow_direction = 5  # 光晕效果变化速度

    def draw(self):
        if self.is_active:
            # 创建光晕效果
            self.glow_value += self.glow_direction
            if self.glow_value >= 255 or self.glow_value <= 0:
                self.glow_direction = -self.glow_direction
            
            # 绘制外圈光晕
            glow_color = (255, self.glow_value//2, self.glow_value//2)
            pygame.draw.circle(screen, glow_color, (self.x, self.y), self.radius + 2)
            # 绘制实心圆
            pygame.draw.circle(screen, POWER_DOT_COLOR, (self.x, self.y), self.radius)

def create_maze():
    # 减少网格大小以使通道更宽
    MAZE_ROWS = 17
    MAZE_COLS = 23
    CELL_WIDTH = WINDOW_WIDTH // MAZE_COLS
    CELL_HEIGHT = WINDOW_HEIGHT // MAZE_ROWS
    
    # 初始化迷宫数组（1表示墙，0表示通道）
    maze = [[1 for x in range(MAZE_COLS)] for y in range(MAZE_ROWS)]
    
    def carve_path(x, y):
        maze[y][x] = 0
        
        # 定义四个方向：右、下、左、上
        directions = [(0, 2), (2, 0), (0, -2), (-2, 0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            new_x, new_y = x + dx, y + dy
            if (0 <= new_x < MAZE_COLS and 0 <= new_y < MAZE_ROWS and 
                maze[new_y][new_x] == 1):
                # 在两个单元格之间开通道
                maze[y + dy//2][x + dx//2] = 0
                carve_path(new_x, new_y)
    
    # 从随机的奇数坐标开始生成迷宫
    start_x = 1
    start_y = 1
    carve_path(start_x, start_y)
    
    # 确保入口和出口
    maze[1][1] = 0  # 入口
    maze[MAZE_ROWS-2][MAZE_COLS-2] = 0  # 出口
    
    # 在迷宫中心创建一个房间
    center_x = MAZE_COLS // 2
    center_y = MAZE_ROWS // 2
    room_size = 3  # 房间大小为3x3
    
    # 清空中心区域创��房间
    for y in range(center_y - room_size//2, center_y + room_size//2 + 1):
        for x in range(center_x - room_size//2, center_x + room_size//2 + 1):
            maze[y][x] = 0
    
    # 确保房间有一个出口
    maze[center_y][center_x - room_size//2 - 1] = 0  # 左出口
    
    # 转换迷宫数组为墙壁对象列表
    walls = []
    
    # 创建墙壁，稍微缩小墙壁尺寸以增加通道宽度
    wall_margin = 2
    for y in range(MAZE_ROWS):
        for x in range(MAZE_COLS):
            if maze[y][x] == 1:
                wall_x = x * CELL_WIDTH + wall_margin
                wall_y = y * CELL_HEIGHT + wall_margin
                wall_width = CELL_WIDTH - wall_margin * 2
                wall_height = CELL_HEIGHT - wall_margin * 2
                walls.append(Wall(wall_x, wall_y, wall_width, wall_height))
    
    # 调整起始位置，确保不会卡在墙上
    start_x = CELL_WIDTH * 1.5
    start_y = CELL_HEIGHT * 1.5
    
    ghost_x = center_x * CELL_WIDTH + CELL_WIDTH // 2
    ghost_y = center_y * CELL_HEIGHT + CELL_HEIGHT // 2
    
    return walls, (start_x, start_y), maze, MAZE_ROWS, MAZE_COLS, CELL_WIDTH, CELL_HEIGHT, (ghost_x, ghost_y)

def create_dots(maze, MAZE_ROWS, MAZE_COLS, CELL_WIDTH, CELL_HEIGHT):
    dots = []
    
    # 遍历迷宫数组
    for y in range(1, MAZE_ROWS-1):
        for x in range(1, MAZE_COLS-1):
            # 只在通道上生成豆子（maze[y][x] == 0 表示是通道）
            if maze[y][x] == 0:
                # 计算豆子在幕上的实际位置（单元格中心）
                dot_x = x * CELL_WIDTH + CELL_WIDTH // 2
                dot_y = y * CELL_HEIGHT + CELL_HEIGHT // 2
                dots.append(Dot(dot_x, dot_y))
    
    return dots

def create_power_dots(maze, MAZE_ROWS, MAZE_COLS, CELL_WIDTH, CELL_HEIGHT):
    available_positions = []
    
    # 收集所有可用的位置
    for y in range(1, MAZE_ROWS-1):
        for x in range(1, MAZE_COLS-1):
            if maze[y][x] == 0:
                pos_x = x * CELL_WIDTH + CELL_WIDTH // 2
                pos_y = y * CELL_HEIGHT + CELL_HEIGHT // 2
                available_positions.append((pos_x, pos_y))
    
    # 随机选择5个位置
    power_dot_positions = random.sample(available_positions, 5)
    return [PowerDot(x, y) for x, y in power_dot_positions]

def main():
    clock = pygame.time.Clock()
    walls, start_pos, maze, MAZE_ROWS, MAZE_COLS, CELL_WIDTH, CELL_HEIGHT, ghost_pos = create_maze()
    pacman = Pacman(start_pos)
    ghost = Ghost(ghost_pos[0], ghost_pos[1])
    dots = create_dots(maze, MAZE_ROWS, MAZE_COLS, CELL_WIDTH, CELL_HEIGHT)
    power_dots = create_power_dots(maze, MAZE_ROWS, MAZE_COLS, CELL_WIDTH, CELL_HEIGHT)
    game_over = False
    victory = False
    
    # 加载并开始播放背景音乐
    sounds = load_sounds()
    try:
        if sounds:
            sounds['background'].play(-1)  # -1表示无限循环
    except:
        pass

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    # 重新开始游戏
                    walls, start_pos, maze, MAZE_ROWS, MAZE_COLS, CELL_WIDTH, CELL_HEIGHT, ghost_pos = create_maze()
                    pacman = Pacman(start_pos)
                    ghost = Ghost(ghost_pos[0], ghost_pos[1])
                    dots = create_dots(maze, MAZE_ROWS, MAZE_COLS, CELL_WIDTH, CELL_HEIGHT)
                    power_dots = create_power_dots(maze, MAZE_ROWS, MAZE_COLS, CELL_WIDTH, CELL_HEIGHT)
                    game_over = False
                    victory = False
                    # 重新开始背景音乐
                    try:
                        if sounds:
                            sounds['background'].play(-1)
                    except:
                        pass

        if not game_over and not victory:
            # 更新游戏状态
            pacman.move(walls)
            pacman.update()  # 更新能量模式状态
            ghost.move_towards_pacman(pacman, walls)
            pacman.check_dot_collision(dots)
            pacman.check_power_dot_collision(power_dots)
            
            # 检查是否被鬼抓到（只在非能量模式时检查）
            if ghost.check_collision_with_pacman(pacman) and not pacman.power_mode:
                game_over = True
                try:
                    if sounds:
                        sounds['death'].play()
                except:
                    pass
            
            # 检查是否吃掉所有豆子
            dots_remaining = False
            for dot in dots:
                if dot.is_active:
                    dots_remaining = True
                    break
            if not dots_remaining:
                victory = True
                # 停止背景音乐并播放胜利音效
                try:
                    if sounds:
                        sounds['victory'].play()
                except:
                    pass

        # 绘制游戏画面
        screen.fill(BLACK)
        for wall in walls:
            wall.draw()
        for dot in dots:
            dot.draw()
        for power_dot in power_dots:
            power_dot.draw()
        pacman.draw()
        ghost.draw()
        
        # 显示分数和能量模式状态
        font = pygame.font.Font(None, 36)
        score_text = font.render(f'Score: {pacman.score}', True, WHITE)
        screen.blit(score_text, (10, 10))
        
        if pacman.power_mode:
            power_text = font.render('INVINCIBLE!', True, POWER_DOT_COLOR)
            screen.blit(power_text, (10, 50))

        # 如果游戏结束或胜利，显示相应画面
        if game_over or victory:
            # 创建半透明遮罩
            overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            overlay.fill(BLACK)
            overlay.set_alpha(180)
            screen.blit(overlay, (0, 0))
            
            # 显示文本
            game_over_font = pygame.font.Font(None, 74)
            if victory:
                main_text = game_over_font.render('VICTORY!', True, WHITE)
                sub_text = font.render(f'Final Score: {pacman.score}', True, WHITE)
            else:
                main_text = game_over_font.render('GAME OVER!', True, WHITE)
                sub_text = font.render('Press R to Restart', True, WHITE)
            
            screen.blit(main_text, 
                       (WINDOW_WIDTH//2 - main_text.get_width()//2, 
                        WINDOW_HEIGHT//2 - main_text.get_height()//2))
            screen.blit(sub_text,
                       (WINDOW_WIDTH//2 - sub_text.get_width()//2,
                        WINDOW_HEIGHT//2 + main_text.get_height()))
            
            # 在胜利时额外显示重新开始提示
            if victory:
                restart_text = font.render('Press R to Start New Game', True, WHITE)
                screen.blit(restart_text,
                           (WINDOW_WIDTH//2 - restart_text.get_width()//2,
                            WINDOW_HEIGHT//2 + main_text.get_height() + sub_text.get_height()))
        
        pygame.display.flip()
        clock.tick(60)

if __name__ == '__main__':
    main() 