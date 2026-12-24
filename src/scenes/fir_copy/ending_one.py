# -*- coding: utf-8 -*-
# src/scenes/fir_copy/ending_one.py
import pygame
import sys
import os

def run_ending(screen, size):
    sw, sh = size
    clock = pygame.time.Clock()

    # 初始化字体
    try:
        font_large = pygame.font.Font("assets/fonts/京華老宋体v3.0.ttf", 48)
        font_mid = pygame.font.Font("assets/fonts/京華老宋体v3.0.ttf", 36)
    except:
        font_large = pygame.font.Font(None, 48)
        font_mid = pygame.font.Font(None, 36)

    running = True
    while running:
        clock.tick(60)

        # 事件监听
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            # 按空格/回车 退出结局
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    running = False

        # 直接纯黑背景，无任何渐变
        screen.fill((0, 0, 0))

        # 直接绘制文字，一直显示
        text2 = font_mid.render("再看看我吧……", True, (180, 180, 180))
        hint = font_mid.render("按空格重新尝试", True, (120, 120, 120))


        screen.blit(text2, text2.get_rect(center=(sw//2, sh//2)))
        screen.blit(hint, hint.get_rect(center=(sw//2, sh//2 + 80)))
        pygame.display.flip()

    # 结局播放完毕返回
    return