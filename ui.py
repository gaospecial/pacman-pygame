"""UI 组件 - HUD、菜单、关卡介绍、结算画面"""
import math
import pygame
from settings import (
    WINDOW_WIDTH, WINDOW_HEIGHT, WHITE, BLACK, GRAY, GOLD,
    RED, YELLOW, CYAN, HEART_COLOR, MAX_LIVES, VERSION, LEVEL_PALETTES,
)

_font_cache = {}

# 中文字体路径（macOS）
_CN_FONT_PATH = '/System/Library/Fonts/STHeiti Medium.ttc'


def _get_font(size):
    if size not in _font_cache:
        try:
            _font_cache[size] = pygame.font.Font(_CN_FONT_PATH, size)
        except Exception:
            _font_cache[size] = pygame.font.Font(None, size)
    return _font_cache[size]


def draw_hud(screen, players, level_config, lives, power_timer_pct, palette):
    """绘制游戏内 HUD（顶部栏 + 底部栏）"""
    font_sm = _get_font(28)
    font_md = _get_font(36)

    # 顶部栏
    team_score = sum(p.score for p in players)
    name_color = palette.get('accent', GOLD)

    name_surf = font_md.render(f'第{level_config.num}关 - {level_config.name}', True, name_color)
    p1_surf = font_sm.render(f'P1: {players[0].score}', True, YELLOW)
    p2_surf = font_sm.render(f'P2: {players[1].score}', True, CYAN)
    team_surf = font_sm.render(f'团队: {team_score}', True, WHITE)

    screen.blit(name_surf, (15, 10))
    screen.blit(p1_surf, (WINDOW_WIDTH // 2 - 150, 14))
    screen.blit(p2_surf, (WINDOW_WIDTH // 2 + 20, 14))
    screen.blit(team_surf, (WINDOW_WIDTH - 200, 14))

    # 分隔线
    pygame.draw.line(screen, GRAY, (0, 48), (WINDOW_WIDTH, 48), 1)

    # 底部栏 - 生命（心形）
    bottom_y = WINDOW_HEIGHT - 35
    for i in range(MAX_LIVES):
        hx = 20 + i * 30
        if i < lives:
            _draw_heart(screen, hx, bottom_y, 10, HEART_COLOR)
        else:
            _draw_heart(screen, hx, bottom_y, 10, GRAY)

    # 动力豆计时条
    if power_timer_pct > 0:
        bar_w = 200
        bar_h = 10
        bar_x = WINDOW_WIDTH - bar_w - 20
        bar_y = bottom_y - 5
        pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_w, bar_h), 1)
        fill_w = int(bar_w * power_timer_pct)
        pygame.draw.rect(screen, RED, (bar_x, bar_y, fill_w, bar_h))

    # 底部分隔线
    pygame.draw.line(screen, GRAY, (0, WINDOW_HEIGHT - 50), (WINDOW_WIDTH, WINDOW_HEIGHT - 50), 1)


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


def draw_menu(screen, unlocked_level, selected=0):
    """绘制主菜单"""
    screen.fill(BLACK)
    font_title = _get_font(84)
    font_sub = _get_font(32)
    font_btn = _get_font(42)
    font_ver = _get_font(24)

    # 标题
    title = font_title.render('吃豆人双人版', True, YELLOW)
    screen.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 100))

    sub = font_sub.render('双人合作 · 主题关卡', True, CYAN)
    screen.blit(sub, (WINDOW_WIDTH // 2 - sub.get_width() // 2, 200))

    # 关卡选择按钮
    buttons = []
    btn_radius = 45
    start_x = WINDOW_WIDTH // 2 - 2 * 120
    btn_y = 350

    for i in range(5):
        bx = start_x + i * 120
        level_num = i + 1
        unlocked = level_num <= unlocked_level
        is_selected = (i == selected)
        color = LEVEL_PALETTES[level_num]['accent'] if unlocked else GRAY
        btn_rect = pygame.Rect(bx - btn_radius, btn_y - btn_radius,
                               btn_radius * 2, btn_radius * 2)
        buttons.append((btn_rect, level_num, unlocked))

        # 选中时画外圈高亮
        if is_selected and unlocked:
            pygame.draw.circle(screen, WHITE, (bx, btn_y), btn_radius + 4)
        pygame.draw.circle(screen, color, (bx, btn_y), btn_radius)
        num_text = font_btn.render(str(level_num), True, WHITE if unlocked else BLACK)
        screen.blit(num_text, (bx - num_text.get_width() // 2,
                                btn_y - num_text.get_height() // 2))
        # 关卡名
        name = LEVEL_PALETTES[level_num]['name']
        name_text = font_ver.render(name, True, color)
        screen.blit(name_text, (bx - name_text.get_width() // 2, btn_y + btn_radius + 8))

    # 操作提示
    hint = font_sub.render('点击关卡开始 | 方向键+WASD双人操作', True, GRAY)
    screen.blit(hint, (WINDOW_WIDTH // 2 - hint.get_width() // 2, 520))

    # 版本
    ver = font_ver.render(f'v{VERSION} | by 高子琦 高子瑞', True, GRAY)
    screen.blit(ver, (WINDOW_WIDTH // 2 - ver.get_width() // 2, WINDOW_HEIGHT - 40))

    return buttons


def draw_level_intro(screen, level_config, palette, timer, duration):
    """绘制关卡介绍画面"""
    bg = palette.get('background', BLACK)
    screen.fill(bg)

    font_num = _get_font(120)
    font_name = _get_font(56)
    font_hint = _get_font(32)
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
                             WINDOW_HEIGHT // 2 + 70))

    # 进度条
    bar_w = 400
    bar_h = 6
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

    font_big = _get_font(72)
    font_md = _get_font(42)
    font_sm = _get_font(32)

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
    screen.blit(p1_text, (WINDOW_WIDTH // 2 - 150, WINDOW_HEIGHT // 2 + 60))
    screen.blit(p2_text, (WINDOW_WIDTH // 2 + 30, WINDOW_HEIGHT // 2 + 60))

    if is_final:
        hint = font_sm.render('按 R 重新开始 | 按 M 返回菜单', True, GRAY)
    else:
        hint = font_sm.render('按 N 进入下一关', True, GRAY)
    screen.blit(hint, (WINDOW_WIDTH // 2 - hint.get_width() // 2,
                        WINDOW_HEIGHT * 2 // 3 + 40))


def draw_game_over(screen, players):
    """绘制游戏结束画面"""
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    font_big = _get_font(72)
    font_md = _get_font(42)
    font_sm = _get_font(32)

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
