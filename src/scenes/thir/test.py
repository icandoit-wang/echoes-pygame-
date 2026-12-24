# -*- coding: utf-8 -*-
import pygame
import sys
import os
import math
from enum import Enum

# ======================
# 完全和你的游戏统一
# ======================
class Direction(Enum):
    DOWN = 0
    UP = 1
    LEFT = 2
    RIGHT = 3

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
sys.path.append(project_root)

FONT_PATH = os.path.join(project_root,"assets", "fonts", "京華老宋体v3.0.ttf")
ENDING_BGM_PATH = os.path.join(project_root, "assets","audio","music", "厄.mp3")

def run_ending(screen, screen_width, screen_height, player_img, boss_img, player_start_pos, boss_start_pos):
    clock = pygame.time.Clock()
    running = True

    # 1. 加载字体
    try:
        font = pygame.font.Font(FONT_PATH, 36)
        big_font = pygame.font.Font(FONT_PATH, 60)
    except:
        font = pygame.font.Font(None, 36)
        big_font = pygame.font.Font(None, 60)

    # 初始位置
    player_x, player_y = player_start_pos
    boss_x, boss_y = boss_start_pos
    target_x = boss_x
    target_y = boss_y

    # ======================
    # 1:1 复刻 Boss 动画加载
    # ======================
    scale = 1.0
    frame_count = 3
    animation_speed = 0.3
    current_frame = 0
    direction = Direction.DOWN

    def load_frames(path):
        try:
            sheet = pygame.image.load(path).convert_alpha()
            frame_w = sheet.get_width() // frame_count
            frames = []
            for i in range(frame_count):
                frame = sheet.subsurface((i * frame_w, 0, frame_w, sheet.get_height()))
                orig_h = frame.get_height()
                target_h = player_img.get_height()
                scale = target_h / orig_h
                new_w = int(frame_w * scale)
                new_h = int(orig_h * scale)
                frame = pygame.transform.scale(frame, (new_w, new_h))
                frames.append(frame)
            return frames
        except:
            return [player_img]

    walk_anims = {
        Direction.DOWN: load_frames("assets/images/characters/player/walk-down.png"),
        Direction.UP: load_frames("assets/images/characters/player/walk-up.png"),
        Direction.LEFT: load_frames("assets/images/characters/player/walk-left.png"),
        Direction.RIGHT: load_frames("assets/images/characters/player/walk-right.png"),
    }

    # ======================
    # 状态
    # ======================
    phase = 0
    walk_speed = 2.5
    text_alpha = 0
    final_text_alpha = 0
    bgm_played = False
    bg_alpha = 0  # 背景柔和渐变

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        # ======================
        # 核心移动逻辑
        # ======================
        if phase == 0:
            dx = target_x - player_x
            dy = target_y - player_y
            dist = math.hypot(dx, dy)

            # 【修改1】背景从人物一开始走就慢慢渐变
            bg_alpha += 1.2
            if bg_alpha > 255:
                bg_alpha = 255

            if dist > 60:
                dx_norm = dx / dist
                dy_norm = dy / dist

                if abs(dx_norm) > abs(dy_norm):
                    direction = Direction.RIGHT if dx_norm > 0 else Direction.LEFT
                else:
                    direction = Direction.DOWN if dy_norm > 0 else Direction.UP

                player_x += dx_norm * walk_speed
                player_y += dy_norm * walk_speed

                current_frame += animation_speed
                frames = walk_anims[direction]
                if current_frame >= len(frames):
                    current_frame = 0
            else:
                phase = 1

        elif phase == 1:
            if not bgm_played:
                try:
                    pygame.mixer.music.load(ENDING_BGM_PATH)
                    pygame.mixer.music.play(1)
                except:
                    print("未找到结局BGM")
                bgm_played = True

            text_alpha += 2
            # 【修改2】删掉这里的bg_alpha增加，移到上面去了

            if text_alpha >= 255:
                pygame.time.delay(2000)
                phase = 2

        elif phase == 2:
            final_text_alpha += 2
            if final_text_alpha >= 255:
                final_text_alpha = 255
                pygame.time.delay(6000)
                running = False

        # ======================
        # 绘制 —— 只改这里！
        # ======================
        # 从纯白 → 暖黄色 渐变（超级明显）
        r = 255
        g = int(255 - (70 * bg_alpha / 255))
        b = int(255 - (130 * bg_alpha / 255))
        screen.fill((r, g, b))

        # 人物
        if phase < 2:
            screen.blit(boss_img, (boss_x, boss_y))
            frames = walk_anims[direction]
            idx = min(int(current_frame), len(frames)-1)
            screen.blit(frames[idx], (player_x, player_y))

        # 第一句文字
        if phase == 1:
            text = font.render("主角向你伸出了手", True, (0,0,0))
            text.set_alpha(text_alpha)
            r = text.get_rect(center=(screen_width//2, screen_height//2 + 150))
            screen.blit(text, r)

        # 最终台词
        if phase >= 2:
            final = big_font.render("跟上我吧，除了明天我们还能去哪里？", True, (0,0,0))
            final.set_alpha(final_text_alpha)
            r = final.get_rect(center=(screen_width//2, screen_height//2))
            screen.blit(final, r)

        pygame.display.flip()
        clock.tick(60)

# ======================
# 独立测试入口
# ======================
if __name__ == "__main__":
    pygame.init()
    pygame.mixer.init()
    SCREEN_WIDTH = 800
    SCREEN_HEIGHT = 600
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("结局测试")

    player_img = pygame.Surface((50,80), pygame.SRCALPHA)
    player_img.fill((50,100,200))
    boss_img = pygame.Surface((50,80), pygame.SRCALPHA)
    boss_img.fill((200,50,50))

    run_ending(screen, SCREEN_WIDTH, SCREEN_HEIGHT, player_img, boss_img, (100,300), (400,300))

    pygame.quit()
    sys.exit()