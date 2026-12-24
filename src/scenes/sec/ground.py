# -*- coding: utf-8 -*-
import pygame
import sys
import os
import time

# 解决模块导入路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
sys.path.append(project_root)
FONT_PATH = os.path.join("assets", "fonts", "京華老宋体v3.0.ttf")
# 导入核心模块
try:
    from src.core.player import Player
    from src.ui.inventory import Inventory
    # 导入thir场景（用于跳转）
    from src.scenes.thir import ground as thir_ground
except ImportError as e:
    print("加载核心模块失败: %s" % e)

def run(screen, screen_width, screen_height, player=None, inventory=None, story_flags=None):
    """
    sec场景主函数 - 全黑过渡+打字机文字+渐变消失+跳thir场景
    保留所有传递的玩家/物品栏/剧情标记数据
    """
  #  pygame.init()
 #   pygame.mixer.init()
    clock = pygame.time.Clock()
    running = True
    door_sound = None
    try:
        door_sound = pygame.mixer.Sound("assets/audio/music/door1.2.mp3")
        door_sound.set_volume(0.6)
    except:
        print("未找到 door1.2 音效")
    BGM_PATH = "assets/audio/music/beijing.mp3"  # 👈 改成你的背景音乐路径
    bgm_loaded = False
    sound_finished = False  # 标记：door音效是否播放完毕
    bgm_started = False     
    # 1. 打字机配置
    text_lines = [
        "门开了。。。。。。",
        "可是为什么前面是一条长长的走廊",
        "然而身后也是一片黑暗"
    ]  # 要显示的文字
    current_line = 0  # 当前显示的行
    current_char = 0  # 当前行显示的字符数
    text_speed = 0.1  # 打字机速度（秒/字符）
    text_color = (255, 255, 255)  # 白色文字
    try:
        text_font = pygame.font.Font(FONT_PATH, 48)  # 文字字体
    except:
        text_font = pygame.font.Font(None, 48)
    text_y_start = screen_height // 2 - 60  # 文字起始Y坐标

    # 2. 文字渐变消失配置
    text_fade_alpha = 255  # 文字透明度（255=不透明，0=全透）
    fade_delay = 2  # 文字显示完成后，延迟2秒开始消失
    fade_start_time = None  # 开始渐变的时间戳

    while running:
            # 👇 新增：先播放door音效，播放完后自动启动循环BGM
        if door_sound and not sound_finished:
            door_sound.play()
            sound_finished = True  # 标记音效已触发
        if door_sound and sound_finished:
            if pygame.mixer.get_busy():
                screen.fill((0,0,0))
                pygame.display.flip()
                clock.tick(60)
                continue
    # 👇 新增：检测door音效播放完毕 → 启动全局循环背景音乐
        if sound_finished and not bgm_started :
            try:
                # 加载并循环播放背景音乐（全局生效，跨场景不中断）
                pygame.mixer.music.load(BGM_PATH)
                pygame.mixer.music.set_volume(0.5)  # BGM音量
                pygame.mixer.music.play(-1)  # -1 = 无限循环
                bgm_started = True
                print("背景音乐已启动（跨场景持续播放）")
            except:
                print("未找到背景音乐文件")
                bgm_started = True
        # -------------------------- 事件处理 --------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False  # 按ESC退出

        # -------------------------- 渲染逻辑 --------------------------
        # 核心：全黑背景
        screen.fill((0, 0, 0))
        
        # 3. 打字机效果渲染
        if current_line < len(text_lines):
            
            for i in range(current_line):
                txt = text_lines[i]
                surf = text_font.render(txt, True, text_color)
                rect = surf.get_rect(center=(screen_width//2, text_y_start + i * 50))
                screen.blit(surf, rect)
            
            
            
            
            
            # 逐字符显示当前行
            display_text = text_lines[current_line][:current_char]
            text_surface = text_font.render(display_text, True, text_color)
            text_rect = text_surface.get_rect(
                center=(screen_width//2, text_y_start + current_line * 50)
            )
            screen.blit(text_surface, text_rect)

            # 逐字符推进（控制打字速度）
            if time.time() - text_speed > 0:
                current_char += 1
                time.sleep(text_speed)  # 控制打字间隔
                # 当前行显示完成，切换到下一行
                if current_char > len(text_lines[current_line]):
                    current_char = 0
                    current_line += 1
                    # 最后一行显示完成，记录渐变开始时间
                    if current_line >= len(text_lines):
                        fade_start_time = time.time()

        # 4. 文字渐变消失（所有行显示完成后）
        elif fade_start_time is not None:
            # 等待延迟后开始渐变
            if time.time() - fade_start_time >= fade_delay:
                text_fade_alpha -= 3  # 每次减少透明度
                if text_fade_alpha < 0:
                    text_fade_alpha = 0

            # 渲染所有文字（带透明度）
            for i, line in enumerate(text_lines):
                text_surface = text_font.render(line, True, text_color)
                text_surface.set_alpha(text_fade_alpha)
                text_rect = text_surface.get_rect(
                    center=(screen_width//2, text_y_start + i * 50)
                )
                screen.blit(text_surface, text_rect)

            # 文字完全消失后，跳转到thir场景
            if text_fade_alpha <= 0:
                # 短暂延迟后跳转
                time.sleep(1)
                try:
                    # 跳转到thir场景，保留所有传递的数据
                    thir_ground.run(screen, screen_width, screen_height, player, inventory, story_flags)
                    running = False  # 退出当前sec场景
                except ImportError as e:
                    print("加载thir场景失败: %s" % e)
                    running = False

        # -------------------------- 更新显示 --------------------------
        pygame.display.flip()
        clock.tick(60)  # 60FPS

    # 退出处理（保留数据，不影响主程序）
    pygame.quit()

if __name__ == "__main__":
    # 独立运行测试（兜底）
#    pygame.init()
    screen_info = pygame.display.Info()
    screen_width, screen_height = screen_info.current_w, screen_info.current_h
    screen = pygame.display.set_mode((screen_width, screen_height), 0)
    run(screen, screen_width, screen_height)