import pygame
from src.utils.tools import load_image_safe # 后面会创建这个工具

class Obstacle(pygame.sprite.Sprite):
    """障碍物类(与背景同步自适应)"""
    def __init__(self, original_bg_size, original_pos, image_path, bg_transform):
        super().__init__()
        try:
            self.original_image = pygame.image.load(image_path).convert_alpha()
            self.image = self.original_image.copy()
            
            self.bg_scale_x, self.bg_scale_y, self.bg_offset_x, self.bg_offset_y = bg_transform
            self.original_pos = original_pos
            
            self.resize_and_position()
            
            # 预处理轮廓点
            self.outline_points = self.get_outline_points()
            
            # 计算障碍物的底部Y坐标（用于深度排序）
            self.bottom_y = self.get_bottom_y()
            
        except Exception as e:
            print(f"无法加载障碍物图片: {image_path} - {e}")
            self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
            self.image.fill((255, 0, 0, 128))
            self.rect = self.image.get_rect(topleft=(
                self.bg_offset_x + original_pos[0] * self.bg_scale_x,
                self.bg_offset_y + original_pos[1] * self.bg_scale_y
            ))
            self.mask = pygame.mask.from_surface(self.image)
            self.outline_points = []
            self.bottom_y = self.rect.bottom
            mask = pygame.mask.from_surface(self.image)
            self.hitbox = mask.get_bounding_rects()[0]
            self.hitbox.topleft = self.rect.topleft
    
    def resize_and_position(self):
        """根据背景变换调整大小和位置"""
        new_width = int(self.original_image.get_width() * self.bg_scale_x)
        new_height = int(self.original_image.get_height() * self.bg_scale_y)
        self.image = pygame.transform.scale(self.original_image, (new_width, new_height))
        
        x = self.bg_offset_x + self.original_pos[0] * self.bg_scale_x
        y = self.bg_offset_y + self.original_pos[1] * self.bg_scale_y
        self.rect = self.image.get_rect(topleft=(x, y))
        
        self.mask = pygame.mask.from_surface(self.image)
        mask = pygame.mask.from_surface(self.image)
        self.hitbox = mask.get_bounding_rects()[0]
        self.hitbox.topleft = self.rect.topleft
    
    def get_outline_points(self):
        """获取图像非透明部分的轮廓点"""
        mask = pygame.mask.from_surface(self.image)
        outline = mask.outline()
        return outline
    
    def get_bottom_y(self):
        """获取障碍物非透明部分的最低Y坐标"""
        if not hasattr(self, 'mask') or self.mask is None:
            return self.rect.bottom
        
        # 获取掩码的非透明区域
        mask_rect = self.mask.get_bounding_rects()
        if mask_rect:
            # 取所有边界矩形中最大的bottom值
            max_bottom = max(rect.bottom for rect in mask_rect)
            return self.rect.y + max_bottom
        return self.rect.bottom
    
    def draw_outline(self, surface):
        """绘制精确碰撞边框"""
        if not self.outline_points:
            return
            
        outline_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        
        if len(self.outline_points) > 1:
            pygame.draw.lines(outline_surface, (255, 0, 0), True, self.outline_points, 2)
        
        surface.blit(outline_surface, (self.rect.x, self.rect.y))
class Decoration(pygame.sprite.Sprite):
    """装饰物类，显示在所有图层上方但不参与碰撞检测"""
    def __init__(self, original_bg_size, original_pos, image_path, bg_transform):
        super().__init__()
        try:
            self.original_image = pygame.image.load(image_path).convert_alpha()
            self.image = self.original_image.copy()
            
            self.bg_scale_x, self.bg_scale_y, self.bg_offset_x, self.bg_offset_y = bg_transform
            self.original_pos = original_pos
            
            self.resize_and_position()
            
        except Exception as e:
            print(f"无法加载装饰图片: {image_path} - {e}")
            self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
            self.image.fill((0, 255, 0, 128))
            self.rect = self.image.get_rect(topleft=(
                self.bg_offset_x + original_pos[0] * self.bg_scale_x,
                self.bg_offset_y + original_pos[1] * self.bg_scale_y
            ))
    
    def resize_and_position(self):
        """根据背景变换调整大小和位置"""
        new_width = int(self.original_image.get_width() * self.bg_scale_x)
        new_height = int(self.original_image.get_height() * self.bg_scale_y)
        self.image = pygame.transform.scale(self.original_image, (new_width, new_height))
        
        x = self.bg_offset_x + self.original_pos[0] * self.bg_scale_x
        y = self.bg_offset_y + self.original_pos[1] * self.bg_scale_y
        self.rect = self.image.get_rect(topleft=(x, y))
class SpecialItem(pygame.sprite.Sprite):
    def draw_hitbox(self, surface):
        """绘制碰撞边框"""
        pygame.draw.rect(surface, (255, 0, 255), self.hitbox, 2)  # 使用紫色显示物品碰撞框
    def __init__(self, original_bg_size, original_pos, image_path, bg_transform, item_data):
        super().__init__()
        self.item_data = item_data  # 包含id, name, dialog_text, dialog_image等
        self.item_data.setdefault('description', "一件神秘的物品")
        # 加载原始图像并保留透明通道
        self.original_image = pygame.image.load(image_path).convert_alpha()
        
        self.bg_scale_x, self.bg_scale_y, self.bg_offset_x, self.bg_offset_y = bg_transform
        self.original_pos = original_pos
        
        self.resize_and_position()
    
    def resize_and_position(self):
        """根据背景变换调整大小和位置"""
        new_width = int(self.original_image.get_width() * self.bg_scale_x)
        new_height = int(self.original_image.get_height() * self.bg_scale_y)
        self.image = pygame.transform.scale(self.original_image, (new_width, new_height))
        
        x = self.bg_offset_x + self.original_pos[0] * self.bg_scale_x
        y = self.bg_offset_y + self.original_pos[1] * self.bg_scale_y
        self.rect = self.image.get_rect(topleft=(x, y))
        
        # 创建基于图像非透明部分的精确碰撞框
        self.mask = pygame.mask.from_surface(self.image)
        
        # 获取非透明部分的边界矩形
        if self.mask:
            mask_rects = self.mask.get_bounding_rects()
            if mask_rects:
                # 使用第一个边界矩形作为碰撞框
                self.hitbox = mask_rects[0].move(self.rect.topleft)
            else:
                # 如果没有非透明部分，使用默认小碰撞框
                self.hitbox = pygame.Rect(
                    self.rect.x + self.rect.width * 0.3,
                    self.rect.y + self.rect.height * 0.3,
                    self.rect.width * 0.4,
                    self.rect.height * 0.4
                )
        else:
            self.hitbox = self.rect.copy()
