import pygame
import random
from src.ui.dialog import DialogBox

class Door(pygame.sprite.Sprite):
    def __init__(self, original_bg_size, original_pos, image_path, bg_transform, dialog_box):
        super().__init__()
        self.original_bg_size = original_bg_size
        self.original_pos = original_pos  # 门的初始位置(0,0)
        self.image_path = image_path
        self.bg_transform = bg_transform
        self.dialog_box = dialog_box  # 保留兼容
        
        # ========== 1. 图片加载与透明碰撞核心 ==========
        self.image = pygame.image.load(image_path).convert_alpha()

# 正确解析背景变换（和Obstacle、Decoration完全一样！）
        self.bg_scale_x, self.bg_scale_y, self.bg_offset_x, self.bg_offset_y = bg_transform
        self.scale = self.bg_scale_x

# 正确缩放
        new_w = int(self.image.get_width() * self.bg_scale_x)
        new_h = int(self.image.get_height() * self.bg_scale_y)
        self.image = pygame.transform.scale(self.image, (new_w, new_h))

# 正确对齐背景（关键修复！）
        final_x = self.bg_offset_x + original_pos[0] * self.bg_scale_x
        final_y = self.bg_offset_y + original_pos[1] * self.bg_scale_y
        self.rect = self.image.get_rect(topleft=(final_x, final_y))
        
        self.mask = pygame.mask.from_surface(self.image)  
        self.hitbox = self.rect  # 兼容占位
        
        # ========== 2. 精准计算不透明区域尺寸 ==========
        mask_bounding_rects = self.mask.get_bounding_rects()
        if mask_bounding_rects:
            self.mask_local_rect = mask_bounding_rects[0]
            self.mask_width = self.mask_local_rect.width
        else:
            self.mask_local_rect = self.rect
            self.mask_width = self.rect.width
        
        # ========== 3. 移动属性（核心修复：增加复位阈值+分离移动/复位速度） ==========
        self.is_opened = False
        self.is_blocking = True
        self.is_moving = False       # 标记是否在“左移阶段”
        self.is_resetting = False    # 新增：标记是否在“复位阶段”（分离状态，避免冲突）
        self.initial_x = final_x
        self.initial_y = final_y
        self.door_move_distance = self.mask_width * 0.5  # 左移距离
        self.target_x = self.initial_x - self.door_move_distance  # 左移目标（直接写死向左，避免方向计算误差）
        self.wait_start_time = 0
        self.wait_duration = 2000  # 2秒等待
        self.move_speed = 5  # 修复：改用整数速度（避免浮点像素误差）
        self.reset_speed = 5  # 复位速度（单独定义，和左移速度一致）
        # 精准判定阈值（像素）：只要距离目标小于该值，就视为到达
        self.position_threshold = 2  

    # ========== 4. 仅检测不透明区域的阻挡 ==========
    def check_player_block(self, player):
        if not self.is_blocking or abs(self.rect.x - self.target_x) < self.position_threshold:
            return False
        
        # 玩家无mask → 用不透明区域矩形检测
        if not hasattr(player, 'mask') or player.mask is None:
            current_mask_global_rect = pygame.Rect(
                self.rect.x + self.mask_local_rect.x,
                self.rect.y + self.mask_local_rect.y,
                self.mask_local_rect.width,
                self.mask_local_rect.height
            )
            return current_mask_global_rect.colliderect(player.rect)
        
        # 玩家有mask → 精准不透明像素碰撞
        offset_x = player.rect.x - self.rect.x
        offset_y = player.rect.y - self.rect.y
        return self.mask.overlap(player.mask, (offset_x, offset_y)) is not None

    # ========== 5. 触发移动：仅检测不透明区域 ==========
    def check_mask_collision(self, player):
        if not hasattr(player, 'mask') or player.mask is None:
            current_mask_global_rect = pygame.Rect(
                self.rect.x + self.mask_local_rect.x,
                self.rect.y + self.mask_local_rect.y,
                self.mask_local_rect.width,
                self.mask_local_rect.height
            )
            return current_mask_global_rect.colliderect(player.rect)
        
        offset_x = player.rect.x - self.rect.x
        offset_y = player.rect.y - self.rect.y
        return self.mask.overlap(player.mask, (offset_x, offset_y)) is not None

    # ========== 6. 核心修复：门的移动/复位逻辑（分离状态+阈值判定） ==========
    def update(self, player, unlock_player_callback):
        current_time = pygame.time.get_ticks()
        
        # 1. 初始状态：未移动/未复位 → 触发左移
        if not self.is_moving and not self.is_resetting and self.check_mask_collision(player):
            self.is_moving = True
            self.wait_start_time = current_time
        
        # 2. 阶段1：向左移动（到目标位置）
        if self.is_moving:
            # 距离目标大于阈值 → 继续左移
            if self.rect.x - self.target_x > self.position_threshold:
                self.rect.x -= self.move_speed  # 直接向左减速度（避免方向计算误差）
            # 到达目标 → 停止左移，开始等待
            else:
                self.rect.x = self.target_x  # 强制对齐目标位置（消除误差）
                self.is_moving = False
        
        # 3. 阶段2：到达目标后，等待2秒 → 开始复位
        if not self.is_moving and not self.is_resetting and abs(self.rect.x - self.target_x) < self.position_threshold:
            if current_time - self.wait_start_time >= self.wait_duration:
                self.is_resetting = True  # 标记进入复位阶段
                self.is_blocking = True   # 复位开始，重新阻挡
        
        # 4. 阶段3：复位到初始位置（核心修复：阈值判定+强制对齐）
        if self.is_resetting:
            # 距离初始位置大于阈值 → 向右复位
            if self.initial_x - self.rect.x > self.position_threshold:
                self.rect.x += self.reset_speed  # 直接向右加速度（避免方向误差）
            # 到达初始位置 → 复位完成，重置所有状态
            else:
                self.rect.x = self.initial_x  # 强制对齐初始位置
                self.is_resetting = False
                self.is_blocking = True       # 复位完成，保持阻挡
                self.wait_start_time = 0      # 重置等待时间

    # ========== 7. 其他兼容方法 ==========
    def handle_text_event(self, event, unlock_player_callback):
        return False

    def draw(self, screen):
        screen.blit(self.image, self.rect)

    def check_boss_block(self, boss, current_time):
        self.boss_block_time = 3000
        self.boss_block_start = None
        if self.is_opened and self.is_blocking:
            if self.check_mask_collision(boss):
                if self.boss_block_start is None:
                    self.boss_block_start = current_time
                if current_time - self.boss_block_start >= self.boss_block_time:
                    self.is_blocking = False
                    self.boss_block_start = None
                return True
        return False

    # ========== 8. 调试绘制 ==========
    def draw_outline(self, screen):
        # 整体矩形（红色）
        pygame.draw.rect(screen, (255, 0, 0), self.rect, 1)
        # 不透明区域矩形（蓝色=阻挡，绿色=放行）
        current_mask_global_rect = pygame.Rect(
            self.rect.x + self.mask_local_rect.x,
            self.rect.y + self.mask_local_rect.y,
            self.mask_local_rect.width,
            self.mask_local_rect.height
        )
        mask_color = (0, 0, 255) if self.is_blocking else (0, 255, 0)
        pygame.draw.rect(screen, mask_color, current_mask_global_rect, 2)
        # 不透明像素点（绿色）
        for (x, y) in self.mask.outline():
            pygame.draw.circle(screen, (0, 255, 0), (self.rect.x + x, self.rect.y + y), 1)