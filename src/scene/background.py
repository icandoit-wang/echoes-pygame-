# src/scene/background.py
import pygame
import os

class Background:
    def __init__(self, image_path, screen_width, screen_height):
        try:
            # 安全加载图片（找不到就用默认背景）
            if os.path.exists(image_path):
                self.original_image = pygame.image.load(image_path).convert_alpha()
            else:
                print(f"背景图片不存在: {image_path}，使用默认背景")
                self.original_image = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
                self.original_image.fill((30, 30, 50))
            
            self.image = self.original_image.copy()
            scaled_for_mask = pygame.transform.scale(self.original_image, self.image.get_size())
            self.mask = pygame.mask.from_surface(self.image)
            
            # 计算缩放比例（保持宽高比）
            self.ratio = self.original_image.get_width() / self.original_image.get_height()
            screen_ratio = screen_width / screen_height
            
            if screen_ratio > self.ratio:
                self.scale = screen_height / self.original_image.get_height()
                self.width = int(self.original_image.get_width() * self.scale)
                self.height = screen_height
                self.x = (screen_width - self.width) // 2
                self.y = 0
            else:
                self.scale = screen_width / self.original_image.get_width()
                self.width = screen_width
                self.height = int(self.original_image.get_height() * self.scale)
                self.x = 0
                self.y = (screen_height - self.height) // 2
            
            # 缩放背景图
            self.image = pygame.transform.scale(self.original_image, (self.width, self.height))
            self.mask = pygame.mask.from_surface(self.image)
            self.outline_points = self.mask.outline()
            
        except Exception as e:
            print(f"背景加载失败: {e}")
            self.image = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            self.image.fill((30, 30, 50))
            self.scale = 1
            self.x = 0
            self.y = 0
            self.mask = pygame.mask.from_surface(self.image)
            self.outline_points = []
    
    def draw_outline(self, surface):
        """绘制背景非透明区域轮廓（调试用）"""
        if not self.outline_points:
            return
        outline_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        if len(self.outline_points) > 1:
            pygame.draw.lines(outline_surface, (0, 255, 0), True, self.outline_points, 2)
        surface.blit(outline_surface, (self.x, self.y))