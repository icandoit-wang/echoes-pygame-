import pygame
from enum import Enum

# 方向枚举
class Direction(Enum):
    DOWN = 0
    UP = 1
    LEFT = 2
    RIGHT = 3

class Player(pygame.sprite.Sprite):
    
    # ======================
    # 🆕 修改 1/5：把皮肤配置挪到类的顶部作为静态变量
    # ======================
    SKINS = {
        "default": {
            "down": "assets/images/characters/player/walk-down.png",
            "up":   "assets/images/characters/player/walk-up.png",
            "left": "assets/images/characters/player/walk-left.png",
            "right":"assets/images/characters/player/walk-right.png"
        },
        # 你可以在这里继续加第二套、第三套...
        # "red": { ... }
    }

    def __init__(self, x, y, scaled_bg_mask, bg_offset_x, bg_offset_y, screen_width, screen_height):
        super().__init__()
        # 基础属性
        self.base_screen_width = 1920  # 基准屏幕宽度
        self.base_screen_height = 1080  # 基准屏幕高度
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.walk_sound = None
        self.walk_channel = pygame.mixer.Channel(7)
        self.step_timer = 0
        self.scale = min(screen_width / self.base_screen_width, 
                        screen_height / self.base_screen_height) * 5
        
        # 速度根据宽度自适应
        self.speed = int(7 * (screen_width / self.base_screen_width))
        self.direction = Direction.UP
        self.moving = False
        self.scaled_bg_mask = scaled_bg_mask
        self.bg_offset_x = bg_offset_x
        self.bg_offset_y = bg_offset_y
        
        # ======================
        # 🆕 修改 2/5：初始化当前皮肤ID
        # ======================
        self.current_skin_id = "default" 
        
        # 加载角色动画素材 (注意这里现在不传参了，或者传默认ID)
        self.load_animations()
        
        # 设置初始图像
        self.image = self.animations["walk"][self.direction][0]
        self.rect = self.image.get_rect(center=(x, y))
        
        # 碰撞体积 (按比例缩小)
        hitbox_width = self.rect.width * 0.6
        hitbox_height = self.rect.height * 0.3
        self.hitbox = pygame.Rect(0, 0, hitbox_width, hitbox_height)
        self.hitbox.midbottom = self.rect.midbottom
        
        # 动画参数
        self.current_frame = 0
        self.animation_speed = 0.3

        self.movement_locked = False  # 新增移动锁定状态
        self.collected = False # 新增标记
    
    # ======================
    # 🆕 修改 3/5：load_animations 增加 skin_id 参数，默认加载 default
    # ======================
    def load_animations(self, skin_id=None):
        """加载角色动画帧，如果不传 skin_id 则使用当前皮肤"""
        if skin_id is None:
            skin_id = self.current_skin_id
            
        # 安全检查
        if skin_id not in self.SKINS:
            print(f"Player Error: 找不到皮肤 '{skin_id}'，使用默认皮肤")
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
        # 使用行走第一帧作为待机动画
        self.animations["idle"] = {
            dir: [frames[0]] for dir, frames in self.animations["walk"].items()
        }
    
    def load_frames(self, path, frame_count, scale=1):
        """加载并切割动画帧"""
        try:
            sheet = pygame.image.load(path).convert_alpha()
            frame_width = sheet.get_width() // frame_count
            frames = []
            
            for i in range(frame_count):
                frame = sheet.subsurface(pygame.Rect(
                    i * frame_width, 0, frame_width, sheet.get_height()
                ))
                if scale != 1:
                    new_size = (int(frame_width*scale), int(sheet.get_height()*scale))
                    frame = pygame.transform.scale(frame, new_size)
                frames.append(frame)
            return frames
        except Exception as e:
            print(f"无法加载动画帧: {path} - {e}")
            placeholder = pygame.Surface((32, 48), pygame.SRCALPHA)
            pygame.draw.rect(placeholder, (255, 0, 0), (0, 0, 32, 48))
            return [placeholder] * frame_count
    
    # ======================
    # 🆕 修改 4/5：新增对外接口 change_skin
    # ======================
    def change_skin(self, skin_id):
        """
        切换角色皮肤
        :param skin_id: 皮肤的ID (如 "default", "red_dress")
        """
        if skin_id == self.current_skin_id:
            return # 如果是一样的，就不浪费性能重载
        
        # 重新加载动画
        self.load_animations(skin_id)
        
        # 强制刷新当前显示的图片，防止画面闪一下或变成老图
        self.image = self.animations["idle"][self.direction][0]
        
        # 如果需要，这里也可以重置一下 rect 大小，防止两套图尺寸不一样
        # 如果你两套图尺寸一样，下面这行可以注释掉
        self.rect = self.image.get_rect(center=self.rect.center)
        # 注意：如果尺寸变了，hitbox 最好也重新算一下，这里暂时保持原样

    def update_hitbox(self):
        """更新碰撞框位置"""
        self.hitbox.midbottom = self.rect.midbottom
        
    def set_walk_sound(self, sound_path, volume=0.5):
        """
        设置或切换角色的走路音效。
        :param sound_path: 音效文件路径 (如 "assets/audio/steps/wood.wav")
        :param volume: 音量 (0.0 - 1.0)
        """
        try:
            # 先停止之前的音效（如果有）
            if self.walk_sound:
                self.walk_sound.stop()
            self.walk_sound = pygame.mixer.Sound(sound_path)
            self.walk_sound.set_volume(volume)
        except Exception as e:
                print(f"Player警告：无法加载走路音效 {sound_path}，错误：{e}")
                self.walk_sound = None
            
    def animate(self):
        """更新动画帧"""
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
        self.mask = pygame.mask.from_surface(self.image)
        
        
        if self.walk_sound:
        # 正在走 → 播放循环音效
            if self.moving and not self.movement_locked :
                self.step_timer += 1
                if self.step_timer >= 12:
                    self.walk_channel.play(self.walk_sound)
                    self.step_timer = 0
            else:
                self.step_timer = 0

    def update(self, obstacles):
        if self.movement_locked:  # 如果移动被锁定则直接返回
            self.moving = False
           # self.animate()
            return
        keys = pygame.key.get_pressed()
        move_x, move_y = 0, 0
        
        if keys[pygame.K_LEFT]:
            move_x = -self.speed
            self.direction = Direction.LEFT
        if keys[pygame.K_RIGHT]:
            move_x = self.speed
            self.direction = Direction.RIGHT
        if keys[pygame.K_UP]:
            move_y = -self.speed
            self.direction = Direction.UP
        if keys[pygame.K_DOWN]:
            move_y = self.speed
            self.direction = Direction.DOWN
            
        self.moving = move_x != 0 or move_y != 0
        
        if move_x != 0:
            self.try_move(move_x, 0, obstacles)
        if move_y != 0:
            self.try_move(0, move_y, obstacles) 
        self.update_hitbox()
        self.animate()
    def try_move(self, dx, dy, obstacles):
        """尝试移动并检查是否在有效区域内"""
        old_x, old_y = self.rect.x, self.rect.y
        self.rect.x += dx
        self.rect.y += dy
        self.update_hitbox()
        
        # 检查是否在背景的非透明区域内
        if not self.is_position_valid():
            self.rect.x, self.rect.y = old_x, old_y
            return
        
        # 检查障碍物碰撞
        for obj in obstacles:
            if self.hitbox.colliderect(obj.rect):
                offset_x = self.hitbox.x - obj.rect.x
                offset_y = self.hitbox.y - obj.rect.y
                
                if obj.mask.overlap_area(
                    pygame.mask.Mask((self.hitbox.width, self.hitbox.height), fill=True),
                    (offset_x, offset_y)
                ) > 0:
                    self.rect.x, self.rect.y = old_x, old_y
                    return
    
    def is_position_valid(self):
        if self.scaled_bg_mask is None:
            return True

        cx = self.hitbox.centerx
        cy = self.hitbox.centery + 5
        w = self.hitbox.width * 0.4

        points = [
            (cx - w/2, cy),
            (cx + w/2, cy),
            (cx, cy),
        ]

        for (x, y) in points:
            try:
                bg_x = int(x- self.bg_offset_x )
                bg_y = int(y- self.bg_offset_y )
            
                if not self.scaled_bg_mask.get_at((bg_x, bg_y)):
                    return False
            except:
                return False

        return True
    
    def draw_hitbox(self, surface):
        """绘制碰撞边框"""
        pygame.draw.rect(surface, (255, 0, 0), self.hitbox, 2)