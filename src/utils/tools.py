# -*- coding: utf-8 -*-
import pygame
import os

def load_image_safe(path):
    """安全加载图片，找不到时返回默认占位图"""
    if not os.path.exists(path):
        print(f"警告：图片路径不存在 - {path}")
        # 创建默认占位图（50x50灰色方块）
        surf = pygame.Surface((50, 50), pygame.SRCALPHA)
        surf.fill((100, 100, 100))
        return surf
    try:
        return pygame.image.load(path).convert_alpha()
    except Exception as e:
        print(f"加载图片失败: {path}，错误: {e}")
        surf = pygame.Surface((50, 50), pygame.SRCALPHA)
        surf.fill((255, 0, 0))  # 红色占位图表示错误
        return surf

def scale_image(image, scale):
    """按比例缩放图片"""
    width = int(image.get_width() * scale)
    height = int(image.get_height() * scale)
    return pygame.transform.scale(image, (width, height))

# 可选：添加其他通用工具函数（比如文本换行、碰撞检测）
def wrap_text(text, font, max_width):
    """文本自动换行"""
    words = text.split(' ')
    lines = []
    current_line = []
    for word in words:
        test_line = ' '.join(current_line + [word])
        if font.size(test_line)[0] <= max_width:
            current_line.append(word)
        else:
            lines.append(' '.join(current_line))
            current_line = [word]
    if current_line:
        lines.append(' '.join(current_line))
    return lines