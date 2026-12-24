# src/core/camera.py
import pygame

class Camera:
    def __init__(self, world_width, world_height, screen_width, screen_height):
        self.camera = pygame.Rect(0, 0, screen_width, screen_height)
        self.world_width = world_width
        self.world_height = world_height
        self.screen_width = screen_width
        self.screen_height = screen_height

    def apply(self, entity_rect):
        return entity_rect.move(-self.camera.left, -self.camera.top)

    def update(self, target_rect):
        """
        专门为上下卷轴游戏优化的相机
        """
        # 1. 【修改】左右方向：直接锁死在 0，或者让背景居中
        # 如果你的背景图比屏幕宽，这里可以算居中；如果是上下卷轴，直接锁0即可
        target_x = 0 
        
        # 2. 上下方向：让玩家保持在屏幕中央
        target_y = target_rect.centery - self.screen_height // 2

        # 3. 【修改】只限制上下方向的边界，不管左右（或者左右也简单限制）
        # 左右：如果世界比屏幕宽，才限制，否则就0
        if self.world_width > self.screen_width:
            target_x = max(0, min(target_x, self.world_width - self.screen_width))
        else:
            target_x = 0
            
        # 上下：限制不能走出世界
        target_y = max(0, min(target_y, self.world_height - self.screen_height))

        # 4. 更新摄像机
        self.camera = pygame.Rect(target_x, target_y, self.screen_width, self.screen_height)