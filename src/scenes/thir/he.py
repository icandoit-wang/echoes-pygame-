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
# 【新增】BGM路径
ENDING_BGM_PATH = os.path.join(project_root, "assets", "audio","music",  "厄.mp3")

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

    # 目标：完全重叠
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

    # 加载四方向动画（和你 Player/Boss 完全一样）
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
    fade_out_alpha = 0
    final_text_alpha = 0
    bgm_played = False # 【新增】BGM状态标记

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
        # 【核心：1:1 复刻 Boss 移动逻辑】
        # ======================
        if phase == 0:
            dx = target_x - player_x
            dy = target_y - player_y
            dist = math.hypot(dx, dy)

            # 【修改】这里从 dist > 1 改成 dist > 60，距离60像素就停下
            if dist > 60:
                # 归一化（和 Boss 完全一样）
                dx_norm = dx / dist
                dy_norm = dy / dist

                # ======================
                # 自动判断方向（和你 Boss 代码一模一样！）
                # ======================
                if abs(dx_norm) > abs(dy_norm):
                    if dx_norm > 0:
                        direction = Direction.RIGHT
                    else:
                        direction = Direction.LEFT
                else:
                    if dy_norm > 0:
                        direction = Direction.DOWN
                    else:
                        direction = Direction.UP

                # 移动
                player_x += dx_norm * walk_speed
                player_y += dy_norm * walk_speed

                # 动画
                current_frame += animation_speed
                frames = walk_anims[direction]
                if current_frame >= len(frames):
                    current_frame = 0
            else:
                # 【修改】到达安全距离，不再强制修改坐标
                phase = 1

        elif phase == 1:
            # 【新增】BGM 从此处开始播放
            if not bgm_played:
                try:
                    pygame.mixer.music.load(ENDING_BGM_PATH)
                    pygame.mixer.music.play(1) # 播放一次
                except:
                    print("未找到结局BGM，请检查路径")
                bgm_played = True

            text_alpha += 2
            if text_alpha >= 255:
                text_alpha = 255
                pygame.time.delay(2000)
                phase = 2

        elif phase == 2:
            fade_out_alpha += 3
            if fade_out_alpha >= 255:
                fade_out_alpha = 255
                phase = 3

        elif phase == 3:
            final_text_alpha += 2
            if final_text_alpha >= 255:
                final_text_alpha = 255
                pygame.time.delay(6000) # 【修改】这里从3000改成6000，多停留一会儿
                running = False

        # ======================
        # 绘制
        # ======================
        screen.fill((255, 255, 255))

        if phase < 2:
            screen.blit(boss_img, (boss_x, boss_y))
            
            # 绘制当前动画帧（和 Boss 逻辑一样）
            frames = walk_anims[direction]
            idx = min(int(current_frame), len(frames)-1)
            screen.blit(frames[idx], (player_x, player_y))

        if phase >= 2:
            fade = pygame.Surface((screen_width, screen_height))
            fade.fill((255,255,255))
            fade.set_alpha(fade_out_alpha)
            screen.blit(fade, (0,0))

        if phase >= 1 and phase < 2:
            text = font.render("一双手出现在视野里", True, (0,0,0))
            text.set_alpha(text_alpha)
            r = text.get_rect(center=(screen_width//2, screen_height//2 + 150))
            screen.blit(text, r)

        if phase >= 3:
            # 【修改】最后这句话改成你要的
            final = big_font.render("跟上我吧，除了明天,我们还能去哪里？", True, (0,0,0))
            final.set_alpha(final_text_alpha)
            r = final.get_rect(center=(screen_width//2, screen_height//2))
            screen.blit(final, r)

        pygame.display.flip()
        clock.tick(60)