# -*- coding: utf-8 -*-
import pygame
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
sys.path.append(project_root)

FONT_SONG = os.path.join("assets", "fonts", "京華老宋体v3.0.ttf")
FONT_LISHU = os.path.join("assets", "fonts", "临海隶书.ttf")

def run_ending(screen, screen_width, screen_height):
    pygame.init()
    clock = pygame.time.Clock()
    running = True

    # 停止所有音效
    pygame.mixer.stop()
    pygame.mixer.music.stop()

    # ===================== 音效系统 =====================
    # 1. 雨声（底层白噪音，和开场呼应）
    rain_sound = None
    try:
        rain_sound = pygame.mixer.Sound("assets/audio/music/maingame.mp3")
        rain_sound.set_volume(0.0)
        rain_sound.play(loops=-1)
    except:
        pass

    # 2. 坏结局专属BGM（和背景图同步播放）
    be_bgm = None
    bgm_volume = 0.0
    try:
        be_bgm = pygame.mixer.Sound("assets/audio/music/nostalgic_bgm.mp3")
        be_bgm.set_volume(0.0)
    except:
        print("未找到坏结局BGM，将仅播放雨声")

    # 加载字体
    try:
        font_large = pygame.font.Font(FONT_SONG, 48)
        font_medium = pygame.font.Font(FONT_SONG, 36)
        font_small = pygame.font.Font(FONT_LISHU, 32)
    except:
        font_large = pygame.font.Font(None, 48)
        font_medium = pygame.font.Font(None, 36)
        font_small = pygame.font.Font(None, 32)

    # 加载最终背景（永远的夏夜）
    bg_image = None
    try:
        bg_image = pygame.image.load("assets/images/environment/outside1.jpg").convert()
        bg_image = pygame.transform.scale(bg_image, (screen_width, screen_height))
    except:
        bg_image = pygame.Surface((screen_width, screen_height))
        bg_image.fill((20, 30, 50))

    # 状态变量
    stage = 0
    current_text = ""
    text_index = 0
    last_type_time = 0
    typing_speed = 120  # 比平时慢一点，更沉重
    stage_timer = 0
    bg_alpha = 0
    rain_volume = 0.0
    final_alpha = 0
    bgm_started = False  # 标记BGM是否已经开始播放

    # 结局台词脚本
    script = [
        ("", 1000),  # 开场黑屏留白
        ("你还是选择了留下。", 2000),
        ("", 800),
        ("是啊，为什么要回去呢。", 2500),
        ("", 800),
        ("回去面对永远做不完的工作，", 2000),
        ("面对永远不够好的自己，", 2000),
        ("面对那些再也回不来的人和事。", 2500),
        ("", 1000),
        ("这里多好啊。", 2000),
        ("永远是凉爽的夏夜，", 2000),
        ("永远有蝉鸣和雨声，", 2000),
        ("永远不用长大，永远不用告别。", 3000),
        ("", 1500),
        ("就这样吧。", 2000),
        ("", 2000),
        ("睡吧。", 3000),
        ("", 5000),
    ]

    while running:
        current_time = pygame.time.get_ticks()

        # ===================== ✅ 核心修改：事件处理 =====================
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # 全局只有ESC能退出游戏
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                # ✅ 按空格：立刻显示完整当前句子，不跳过后续
                elif event.key == pygame.K_SPACE:
                    if stage < len(script):
                        text, _ = script[stage]
                        # 只有当句子正在打字时才触发
                        if text and text_index < len(text):
                            text_index = len(text)
                            current_text = text
                            last_type_time = 0  # 停止打字机效果
            
            # ✅ 鼠标左键点击：和空格完全相同逻辑
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左键点击
                    if stage < len(script):
                        text, _ = script[stage]
                        if text and text_index < len(text):
                            text_index = len(text)
                            current_text = text
                            last_type_time = 0

        # ===================== 剧情阶段控制 =====================
        if stage < len(script):
            text, delay = script[stage]

            if text == "":
                # 留白阶段：点击无效果，自动计时
                if stage_timer == 0:
                    stage_timer = current_time
                elif current_time - stage_timer > delay:
                    stage += 1
                    stage_timer = 0
                    current_text = ""
                    text_index = 0
            else:
                # 打字机阶段
                if text_index < len(text):
                    if current_time - last_type_time > typing_speed:
                        current_text = text[:text_index + 1]
                        text_index += 1
                        last_type_time = current_time
                else:
                    # 句子显示完成后，自动计时进入下一句
                    if stage_timer == 0:
                        stage_timer = current_time
                    elif current_time - stage_timer > delay:
                        stage += 1
                        stage_timer = 0
                        current_text = ""
                        text_index = 0

        # ===================== 音效和背景同步 =====================
        # 雨声全程慢慢变大
        if rain_volume < 0.2:
            rain_volume += 0.001
            if rain_sound:
                rain_sound.set_volume(rain_volume)

        # 台词结束后，背景图和BGM同步淡入
        if stage >= len(script) - 1:
            if bg_alpha < 180:
                bg_alpha += 0.5
                # BGM和背景图透明度同步增加
                if be_bgm and not bgm_started:
                    be_bgm.play(loops=-1)
                    bgm_started = True
                if be_bgm and bgm_volume < 0.4:
                    bgm_volume += 0.0012
                    be_bgm.set_volume(bgm_volume)
            # 最后慢慢变黑
            else:
                if final_alpha < 255:
                    final_alpha += 0.3
                    # 黑屏时BGM和雨声慢慢减弱
                    if be_bgm:
                        be_bgm.set_volume(max(0, bgm_volume - 0.001))
                    if rain_sound:
                        rain_sound.set_volume(max(0, rain_volume - 0.0005))

        # ===================== 绘制 =====================
        screen.fill((0, 0, 0))

        # 背景图
        if bg_alpha > 0:
            bg_copy = bg_image.copy()
            bg_copy.set_alpha(int(bg_alpha))
            screen.blit(bg_copy, (0, 0))

        # 台词
        if current_text:
            text_surf = font_medium.render(current_text, True, (220, 220, 220))
            text_rect = text_surf.get_rect(center=(screen_width // 2, screen_height // 2))
            screen.blit(text_surf, text_rect)

        # 最终黑屏
        if final_alpha > 0:
            black_surf = pygame.Surface((screen_width, screen_height))
            black_surf.fill((0, 0, 0))
            black_surf.set_alpha(int(final_alpha))
            screen.blit(black_surf, (0, 0))

            # 最后显示结局标题
            if final_alpha >= 255:
                title_surf = font_large.render("坏结局：永恒的夏夜", True, (200, 180, 150))
                title_rect = title_surf.get_rect(center=(screen_width // 2, screen_height // 2 - 50))
                screen.blit(title_surf, title_rect)

                subtitle_surf = font_small.render("你选择了永远留在梦里", True, (150, 150, 150))
                subtitle_rect = subtitle_surf.get_rect(center=(screen_width // 2, screen_height // 2 + 50))
                screen.blit(subtitle_surf, subtitle_rect)

                exit_surf = font_small.render("按 ESC 退出游戏", True, (100, 100, 100))
                exit_rect = exit_surf.get_rect(center=(screen_width // 2, screen_height - 100))
                screen.blit(exit_surf, exit_rect)

        pygame.display.flip()
        clock.tick(60)

    # 退出前彻底清理所有音效
    if rain_sound:
        rain_sound.stop()
    if be_bgm:
        be_bgm.stop()
    pygame.mixer.quit()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    pygame.init()
    screen_info = pygame.display.Info()
    w, h = screen_info.current_w, screen_info.current_h
    screen = pygame.display.set_mode((w, h), pygame.NOFRAME | pygame.SCALED)
    run_ending(screen, w, h)