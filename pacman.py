import os
os.environ['SDL_AUDIODRIVER'] = 'coreaudio'

import pygame
import sys
import math
import random
import pygame.mixer
import numpy as np
from game_objects import Dot, Wall, Pacman, Ghost, PowerDot

# 游戏版本
VERSION = "1.1.0"

# 初始化 Pygame
pygame.init()
pygame.mixer.init()

# 设置游戏窗口
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
CELL_SIZE = 40

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GAME_OVER_BG = (0, 0, 0, 180)  # 半透明黑色背景

# 创建游戏窗口
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption('Pacman Game')

def load_sounds():
    try:
        # 使用解压后的音效文件
        sounds = {
            'background': pygame.mixer.Sound('sounds/pacman_beginning.wav'),
            'death': pygame.mixer.Sound('sounds/pacman_death.wav'),
            'victory': pygame.mixer.Sound('sounds/pacman_intermission.wav'),
            'eat': pygame.mixer.Sound('sounds/pacman_chomp.wav'),
            'eat_ghost': pygame.mixer.Sound('sounds/pacman_eatghost.wav'),
            'eat_fruit': pygame.mixer.Sound('sounds/pacman_eatfruit.wav')
        }
        return sounds
    except Exception as e:
        print(f"Error loading sound files: {e}")
        print("Using built-in beep sounds instead")
        return create_beep_sounds()

def create_beep_sounds():
    """创建简单的蜂鸣音效作为备用"""
    try:
        # 创建基本音效
        sample_rate = 44100
        duration = 0.1
        
        # 背景音乐
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        background = np.sin(2 * np.pi * 440 * t) * 0.1
        background = (background * 32767).astype(np.int16)
        
        # 其他音效
        eat = np.sin(2 * np.pi * 880 * t) * 0.2
        eat = (eat * 32767).astype(np.int16)
        
        death = np.sin(2 * np.pi * 220 * t) * 0.3
        death = (death * 32767).astype(np.int16)
        
        victory = np.sin(2 * np.pi * 660 * t) * 0.3
        victory = (victory * 32767).astype(np.int16)
        
        return {
            'background': pygame.sndarray.make_sound(background),
            'death': pygame.sndarray.make_sound(death),
            'victory': pygame.sndarray.make_sound(victory),
            'eat': pygame.sndarray.make_sound(eat)
        }
    except Exception as e:
        print(f"Could not create beep sounds: {e}")
        return None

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
    
    # 清空中心区域创建房间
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
            pacman.check_dot_collision(dots, sounds)
            pacman.check_power_dot_collision(power_dots, sounds)
            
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
            wall.draw(screen)
        for dot in dots:
            dot.draw(screen)
        for power_dot in power_dots:
            power_dot.draw(screen)
        pacman.draw(screen)
        ghost.draw(screen)
        
        # 显示分数和能量模式状态
        font = pygame.font.Font(None, 36)
        score_text = font.render(f'Score: {pacman.score}', True, WHITE)
        screen.blit(score_text, (10, 10))
        
        if pacman.power_mode:
            power_text = font.render('INVINCIBLE!', True, (255, 50, 50))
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
