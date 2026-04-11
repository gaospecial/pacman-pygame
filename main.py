"""吃豆人双人合作版 v2.0 - 主入口"""
# SDL_AUDIODRIVER 在 settings.py 中已设置

import sys
import math
import random
import pygame
import pygame.mixer
import numpy as np

from settings import (
    VERSION, WINDOW_WIDTH, WINDOW_HEIGHT, FPS, POWER_MODE_DURATION,
    MAZE_COLS, MAZE_ROWS, BLACK, WHITE, RED, YELLOW,
    CYAN, LEVEL_PALETTES, MECHANIC_TELEPORT, PLAYER_COLORS,
)
from game_objects import Pacman, Ghost, Dot, PowerDot, GoldenDot
from maze import (
    maze_to_walls, get_spawn_positions,
    get_ghost_spawn_positions, get_dot_positions, get_power_dot_positions,
    get_golden_dot_position, get_special_cells,
    CELL_W, CELL_H, BUSH, ICE, TELEPORT_A, TELEPORT_B, GRAVITY,
)
from levels import get_level, get_level_count
from particles import ParticleManager
from ui import (
    draw_hud, draw_menu, draw_level_intro, draw_level_complete, draw_game_over,
    _get_font,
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
            'eat_ghost': pygame.sndarray.make_sound(eat),
            'eat_fruit': pygame.sndarray.make_sound(eat),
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
    menu_selection = 0  # 菜单中选中的关卡索引 (0-4)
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
            return max_timer / POWER_MODE_DURATION
        return 0

    def handle_teleport(player):
        """处理传送门机制"""
        if not special_cells:
            return
        if player.teleport_cooldown > 0:
            return
        r, c = player.get_grid_pos()
        cell_type = special_cells.get((r, c), 0)

        if cell_type == TELEPORT_A:
            for (tr, tc), ttype in special_cells.items():
                if ttype == TELEPORT_B and (tr, tc) != (r, c):
                    player.x = tc * CELL_W + CELL_W * 0.5
                    player.y = tr * CELL_H + CELL_H * 0.5
                    player.teleport_cooldown = 30
                    particles.ring(player.x, player.y, CYAN, count=10)
                    break
        elif cell_type == TELEPORT_B:
            for (tr, tc), ttype in special_cells.items():
                if ttype == TELEPORT_A and (tr, tc) != (r, c):
                    player.x = tc * CELL_W + CELL_W * 0.5
                    player.y = tr * CELL_H + CELL_H * 0.5
                    player.teleport_cooldown = 30
                    particles.ring(player.x, player.y, CYAN, count=10)
                    break

    def handle_revive():
        """处理救援机制：检查存活玩家是否走到被吃掉队友的重生点"""
        for i, p in enumerate(players):
            if p.is_eaten:
                for j, other in enumerate(players):
                    if i != j and other.alive and not other.is_eaten:
                        dist = math.sqrt((other.x - p.spawn_x) ** 2 +
                                         (other.y - p.spawn_y) ** 2)
                        if dist < 30:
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

                elif state == STATE_MENU:
                    if event.key == pygame.K_LEFT:
                        menu_selection = max(0, menu_selection - 1)
                    elif event.key == pygame.K_RIGHT:
                        menu_selection = min(4, menu_selection + 1)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        level_num = menu_selection + 1
                        if level_num <= unlocked_level:
                            current_level_num = level_num
                            start_level(current_level_num)
                            lives = 3
                            state = STATE_LEVEL_INTRO
                            intro_timer = 0

            elif event.type == pygame.MOUSEBUTTONDOWN and state == STATE_MENU:
                mx, my = event.pos
                btn_radius = 45
                start_x = WINDOW_WIDTH // 2 - 2 * 120
                btn_y = 350
                for i in range(5):
                    bx = start_x + i * 120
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
                player.check_dot_collision(dots, sounds, particles, palette)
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
            for (r, c), cell_type in special_cells.items():
                if cell_type == BUSH:
                    rect = pygame.Rect(c * CELL_W, r * CELL_H, CELL_W, CELL_H)
                    pygame.draw.rect(screen, (0, 80, 0), rect)
                    cx, cy = c * CELL_W + CELL_W // 2, r * CELL_H + CELL_H // 2
                    pygame.draw.circle(screen, (0, 120, 0), (cx - 3, cy - 3), 5)
                    pygame.draw.circle(screen, (0, 100, 0), (cx + 4, cy + 2), 4)
                elif cell_type == ICE:
                    rect = pygame.Rect(c * CELL_W + 1, r * CELL_H + 1, CELL_W - 2, CELL_H - 2)
                    pygame.draw.rect(screen, (150, 220, 255), rect)
                    pygame.draw.line(screen, WHITE,
                                     (c * CELL_W + 3, r * CELL_H + 3),
                                     (c * CELL_W + CELL_W - 6, r * CELL_H + 3), 1)
                elif cell_type == GRAVITY:
                    rect = pygame.Rect(c * CELL_W, r * CELL_H, CELL_W, CELL_H)
                    pygame.draw.rect(screen, (40, 0, 60), rect)
                    cx, cy = c * CELL_W + CELL_W // 2, r * CELL_H + CELL_H // 2
                    pygame.draw.polygon(screen, (138, 43, 226), [
                        (cx, cy + 5), (cx - 5, cy - 5), (cx + 5, cy - 5)
                    ])
                elif cell_type in (TELEPORT_A, TELEPORT_B):
                    cx, cy = c * CELL_W + CELL_W // 2, r * CELL_H + CELL_H // 2
                    color = (0, 200, 255) if cell_type == TELEPORT_A else (255, 100, 0)
                    pygame.draw.circle(screen, color, (cx, cy), CELL_W // 3)
                    pygame.draw.circle(screen, WHITE, (cx, cy), CELL_W // 6)

            # 墙壁（使用关卡配色）
            wall_color = palette.get('wall', (0, 0, 190))
            for wall in walls:
                wall.color = wall_color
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

            # 粒子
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
            font_sm = _get_font(28)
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
