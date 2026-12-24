import pygame
import math
from enum import Enum
from src.utils.tools import load_image_safe

# 引入方向枚举，和 Player 保持一致
class Direction(Enum):
    DOWN = 0
    UP = 1
    LEFT = 2
    RIGHT = 3

class Boss(pygame.sprite.Sprite):
    """
    增强版Boss类：拥有和Player一样的四方向动画系统
    """
    
    # ======================
    # 🆕 Boss 也用同样的皮肤配置
    # 这里可以直接用 Player 的图，或者你换成 Boss 自己的图路径
    # ======================
    SKINS = {
        "default": { # 这里用 Player 的 default 套装，或者你改成 Boss 专属的图
            "down": "assets/images/characters/player/walk-down.png",
            "up":   "assets/images/characters/player/walk-up.png",
            "left": "assets/images/characters/player/walk-left.png",
            "right":"assets/images/characters/player/walk-right.png"
        },
        # 如果你想给 Boss 单独一套红衣服，可以在这里加
        # "boss_evil": { ... }
    }

    def __init__(self, player, screen_width, screen_height):
        super().__init__()
        
        self.player = player
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # 基础属性
        self.base_screen_width = 1920
        self.base_screen_height = 1080
        self.scale = min(screen_width / self.base_screen_width, 
                        screen_height / self.base_screen_height) * 5
        
        self.speed = 2.2 # 这里的速度可以稍微调慢一点，因为有动画了
        self.active = False
        
        # 动画相关 (和 Player 一样)
        self.direction = Direction.DOWN
        self.moving = False
        self.current_frame = 0
        self.animation_speed = 0.2 # Boss 动画可以稍微慢一点点
        
        # 加载动画
        self.current_skin_id = "default"
        self.load_animations()
        
        # 设置初始图像
        self.image = self.animations["walk"][self.direction][0]
        self.rect = self.image.get_rect()
        
        # 初始位置
        self.rect.centerx = screen_width * 4 / 5
        self.rect.centery = screen_height * 8.5 / 10
        
        # 记录出生位置
        self.start_x = self.rect.x
        self.start_y = self.rect.y

    def load_animations(self, skin_id=None):
        """加载角色动画帧 (逻辑照搬 Player)"""
        if skin_id is None:
            skin_id = self.current_skin_id
            
        if skin_id not in self.SKINS:
            print(f"Boss Error: 找不到皮肤 '{skin_id}'")
            skin_id = "default"
        
        self.current_skin_id = skin_id
        skin_config = self.SKINS[skin_id]

        self.animations = {
            "walk": {
               Direction.DOWN: self.load_frames(skin_config["down"], frame_count=3, scale=self.scale),
               Direction.UP:   self.load_frames(skin_config["up"],   frame_count=3, scale=self.scale),
               Direction.LEFT: self.load_frames(skin_config["left"], frame_count=3, scale=self.scale),
               Direction.RIGHT:self.load_frames(skin_config["right"],frame_count=3, scale=self.scale),
            }
        }
        # 待机动画
        self.animations["idle"] = {
            dir: [frames[0]] for dir, frames in self.animations["walk"].items()
        }

    def load_frames(self, path, frame_count, scale=1):
        """加载并切割动画帧 (逻辑照搬 Player)"""
        try:
            sheet = pygame.image.load(path).convert_alpha()
            frame_width = sheet.get_width() // frame_count
            frames = []
            for i in range(frame_count):
                frame = sheet.subsurface(pygame.Rect(i * frame_width, 0, frame_width, sheet.get_height()))
                if scale != 1:
                    new_size = (int(frame_width*scale), int(sheet.get_height()*scale))
                    frame = pygame.transform.scale(frame, new_size)
                frames.append(frame)
            return frames
        except Exception as e:
            print(f"Boss无法加载动画帧: {path} - {e}")
            placeholder = pygame.Surface((32, 48), pygame.SRCALPHA)
            pygame.draw.rect(placeholder, (255, 0, 0), (0, 0, 32, 48))
            return [placeholder] * frame_count

    def animate(self):
        """更新动画帧 (逻辑照搬 Player)"""
        action = "walk" if self.moving else "idle"
        frames = self.animations[action][self.direction]
        
        if not frames:
            return
        
        if self.moving:
            self.current_frame += self.animation_speed
            if self.current_frame >= len(frames):
                self.current_frame %= len(frames)
        
        frame_index = min(int(self.current_frame), len(frames) - 1)
        self.image = frames[frame_index]

    def activate(self):
        self.active = True

    def update(self, collision_sprites):
        if not self.active:
            self.moving = False
            self.animate()
            return

        # 1. 计算追踪方向
        dx = self.player.rect.centerx - self.rect.centerx
        dy = self.player.rect.centery - self.rect.centery
        distance = math.hypot(dx, dy)

        self.moving = False
        
        if distance > 10:
            self.moving = True
            dx /= distance
            dy /= distance
            
            # 2. 🆕 关键逻辑：根据玩家位置判断 Boss 朝向
            # 比较 x 和 y 哪个分量更大，决定是优先显示上下还是左右
            if abs(dx) > abs(dy):
                if dx > 0:
                    self.direction = Direction.RIGHT
                else:
                    self.direction = Direction.LEFT
            else:
                if dy > 0:
                    self.direction = Direction.DOWN
                else:
                    self.direction = Direction.UP
            
            # 3. 执行移动
            self.rect.x += dx * self.speed
            self.rect.y += dy * self.speed

        # 4. 播放动画
        self.animate()

    def draw(self, screen):
        screen.blit(self.image, self.rect)