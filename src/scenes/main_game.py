import pygame
import sys
import random
import math
import os

# 自动把游戏根目录加入Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
from pygame import gfxdraw
from src.utils.rain import EnhancedRainDrop, RAIN_DROP_COUNT
from src.utils.audio_config import get_bgm_volume, get_sfx_volume
# Initialize pygame
pygame.init()
pygame.mixer.pre_init(44100, -16, 2, 2048)
pygame.mixer.init()
BGM_VOLUME = get_bgm_volume()    # 背景音乐音量
SFX_VOLUME = get_sfx_volume() 
# Color definitions
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
BLUE = (100, 150, 255)
LETTER_COLOR = (200, 180, 150)

# 信纸大小参数
LETTER_SCREEN_PERCENT = 0.9

# 定义一系列字幕，并且规定是在信纸出现前出现还是出现后出现
SUBTITLES = [
    {"text": "我在哪里...", "color": BLUE, "show_after_letter": False},
    {"text": "头好痛!!!!!", "color": RED, "show_after_letter": True}, 
    {"text": "....老毛病怎么又犯了...", "color": WHITE, "show_after_letter": True},
    {"text": "......", "color": WHITE, "show_after_letter": True},
    {"text": "好了，继续出发吧...", "color": WHITE, "show_after_letter": True},
]

#加载资源函数（图片，字体以及屏幕自适应）
def load_resources(screen_width, screen_height):
    resources = {}
    try:
        # Load background image
        resources['background'] = pygame.image.load("assets/images/environment/outside1.jpg").convert()
        resources['background'] = pygame.transform.scale(resources['background'], (screen_width, screen_height))
        
        # Load letter image
        resources['letter'] = pygame.image.load("assets/images/things/letter.png").convert_alpha()
        letter_width = int(screen_width * LETTER_SCREEN_PERCENT)
        letter_height = int(letter_width * (resources['letter'].get_height() / resources['letter'].get_width()))
      
        resources['letter'] = pygame.transform.scale(resources['letter'], (letter_width, letter_height))
        
        # Load fonts
        base_font_size = int(screen_height * 0.05)
        resources['font_subtitle'] = pygame.font.Font("assets/fonts/京華老宋体v3.0.ttf", base_font_size)
        resources['font_large'] = pygame.font.Font("assets/fonts/临海隶书.ttf", int(base_font_size * 0.8))
        resources['font_hint'] = pygame.font.Font("assets/fonts/临海隶书.ttf", 28)
        resources['fog_left'] = pygame.image.load("assets/images/things/fog_left.png").convert_alpha()
        resources['fog_right'] = pygame.image.load("assets/images/things/fog_right.png").convert_alpha()
        # ====================== 3. 加载音频 
        resources['bgm'] = "assets/audio/music/maingame.mp3"
        # 音效（短音频，用 Sound 对象）
        resources['sfx_wakeup'] = pygame.mixer.Sound("assets/audio/sfx/wakeup.mp3")
        resources['sfx_letter'] = pygame.mixer.Sound("assets/audio/sfx/letter.mp3")
        resources['sfx_walkmountain'] = pygame.mixer.Sound("assets/audio/sfx/walkmountain.mp3")
        
        # 设置音量
        resources['sfx_wakeup'].set_volume(get_sfx_volume())
        resources['sfx_letter'].set_volume(get_sfx_volume())
        resources['sfx_walkmountain'].set_volume(get_sfx_volume())

        # 缩放到屏幕高度
        fog_h = screen_height
        fog_w = int(fog_h * resources['fog_left'].get_width() / resources['fog_left'].get_height())
        resources['fog_left'] = pygame.transform.scale(resources['fog_left'], (fog_w, fog_h))
        resources['fog_right'] = pygame.transform.scale(resources['fog_right'], (fog_w, fog_h))
    except Exception as e:
        print(f"Resource loading error: {e}")
        sys.exit()
    return resources

# 交互光标类
class InteractiveCursor:
    #初始化鼠标光标
    def __init__(self):
        self.radius = 15
        self.color = (255, 255, 255, 100)
        self.pulse_speed = 0.05
        self.pulse_size = 5
        self.time = 0
    #每一帧更新光标状态
    def update(self):
        self.time += self.pulse_speed
        pulse = (math.sin(self.time) + 1) * 0.5
        current_radius = self.radius + pulse * self.pulse_size
        
        pos = pygame.mouse.get_pos()
        buttons = pygame.mouse.get_pressed()
        
        if buttons[0]:  # Left mouse button pressed
            self.color = (255, 100, 100, 150)
            current_radius *= 1.2
        else:
            self.color = (255, 255, 255, 100)
        
        return pos, current_radius
    #把光标画到屏幕上
    def draw(self, surface):
        pos, radius = self.update()
        pygame.draw.circle(surface, self.color, pos, int(radius), 2)
        pygame.draw.circle(surface, (255, 255, 255, 200), pos, 2)

# Main game class
class ImmersiveGame:
    
    def __init__(self):
        pygame.init()
        screen_info = pygame.display.Info()
        self.screen_width, self.screen_height = screen_info.current_w, screen_info.current_h
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), pygame.NOFRAME | pygame.SCALED)
        pygame.display.set_caption("Immersive Interactive Game")
        self.resources = load_resources(self.screen_width, self.screen_height)
        self.setup_game()
        
    def cleanup_before_leave(self):
        """跳转前强制清理所有资源"""
        print("正在清理 main_game 资源...")
    # 1. 清空所有精灵组
        self.raindrops.clear()
        self.rain_surface = None
        self.cursor = None
    
    # 2. 清空 resources 里的所有图片
        for key in list(self.resources.keys()):
            if 'image' in key or 'background' in key or 'letter' in key or 'fog' in key:
                self.resources[key] = None
        self.resources = {}
    
    # 3. 强制垃圾回收
        import gc
        gc.collect()
        
    def setup_game(self):
        self.raindrops = [EnhancedRainDrop(self.screen_width, self.screen_height) for _ in range(RAIN_DROP_COUNT)]
        self.rain_surface = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        self.cursor = InteractiveCursor()
        self.letter_text = ""
        
        self.states = {
            'raining': 0,
            'first_subtitle': 1,
            'background_fading': 2,
            'waiting_for_letter': 3,
            'show_letter': 4,
            'letter_displaying': 5,
            'letter_shake_finished':6,
            'darkening': 6,
            'showing_subtitle': 7,
            'recovering': 8,
            'complete': 9
        }
        self.current_state = self.states['raining']
        self.init_parameters()
        
        pygame.mixer.music.load(self.resources['bgm'])
        pygame.mixer.music.set_volume(BGM_VOLUME)
        pygame.mixer.music.play(loops=-1)

    def init_parameters(self):
        self.current_subtitle_index = -1
        self.subtitle_alpha = 0
        self.fade_speed = 150
        
        self.letter_target_y = (self.screen_height - self.resources['letter'].get_height()) // 2
        self.letter_current_y = 1.1*self.screen_height
        self.letter_speed = 900
        
        self.darken_alpha = 0
        self.max_darken = 200
        self.darken_speed = 150
        
        self.background_alpha = 0
        self.background_fade_speed = 150
        self.background_scale = 1.0
        self.background_scale_speed = 0.8
        
        self.state_timer = 0
        self.letter_display_timer = 0
        self.letter_display_duration = 3.0
        
        self.up_key_pressed = False
        self.max_scale_reached = False
        self.is_darkening = False
        self.is_recovering = False
        self.show_background = False
        self.is_background_fading_in = False
        
        self.wind_strength = 0
        self.wind_direction = 1
        
        self.heartbeat_alpha = 0
        self.heartbeat_timer = 0
        
        self.letter_shake_started = False
        self.letter_shake_time = 0
        self.shake_duration = 2
        self.shake_intensity = 9
        self.shake_offset_x = 0
        self.shake_offset_y = 0

        self.fog_alpha = 0
        self.fog_left_x = 0
        self.fog_right_x = self.screen_width - self.resources['fog_right'].get_width()
        self.fog_speed = 300
        self.scene_black_alpha = 0
        self.scene_wait_timer = 0
        self.scene_can_switch = False

        # 行走音效控制
        self.mountain_sound_played = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_UP and self.current_state == self.states['complete'] and not self.max_scale_reached:
                    self.up_key_pressed = True
                    # 按下播放（正常播放，不循环）
                    if self.scene_black_alpha < 255:
                        self.resources['sfx_walkmountain'].play()
                elif event.key == pygame.K_SPACE:
                    if self.current_state == self.states['letter_shake_finished']:
                        self.start_darkening()
                elif event.key == pygame.K_SPACE and self.current_state == self.states['raining']:
                    self.start_subtitle_sequence()
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_UP:
                    self.up_key_pressed = False
                    # 松开暂停
                    if self.scene_black_alpha < 255:
                        self.resources['sfx_walkmountain'].stop()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if self.current_state == self.states['raining']:
                        self.start_subtitle_sequence()
                    elif self.current_state == self.states['first_subtitle']:
                        self.start_background_fade()
                    elif self.current_state == self.states['waiting_for_letter']:
                        self.show_letter()
                    elif self.current_state == self.states['letter_shake_finished']:
                        self.start_darkening()
                    elif self.current_state == self.states['showing_subtitle']:
                        self.next_subtitle()
        return True

    def update_fog(self, dt):
        if self.is_background_fading_in:
            self.fog_alpha = min(255, self.fog_alpha + self.background_fade_speed * dt)

        if (self.current_state == self.states['complete'] and
            self.up_key_pressed and
            self.scene_black_alpha < 255):
            if not self.max_scale_reached:
                self.background_scale += self.background_scale_speed * dt
                if self.background_scale >= 2.0:
                    self.background_scale = 2.0
                    self.max_scale_reached = True
            self.scene_black_alpha = min(self.scene_black_alpha + 180 * dt, 255)
            self.fog_left_x -= self.fog_speed * dt
            self.fog_right_x += self.fog_speed * dt

        # 黑屏后播放一次，不循环
        if self.scene_black_alpha >= 255 and not self.mountain_sound_played:
            self.resources['sfx_walkmountain'].play()
            self.mountain_sound_played = True

        if self.scene_black_alpha >= 255:
            self.scene_wait_timer += dt
            if self.scene_wait_timer >= 3.0:
                # 切换场景前停止所有音效！！！
                self.resources['sfx_walkmountain'].stop()
                self.transition_to_next_scene()
  
    def draw_fog(self):
        fog_left = self.resources['fog_left'].copy()
        fog_left.set_alpha(self.fog_alpha)
        self.screen.blit(fog_left, (self.fog_left_x, 0))
        fog_right = self.resources['fog_right'].copy()
        fog_right.set_alpha(self.fog_alpha)
        self.screen.blit(fog_right, (self.fog_right_x, 0))
#开始第一段字幕
    def start_subtitle_sequence(self):
        self.resources['sfx_wakeup'].play()
        self.current_subtitle_index = 0
        self.current_state = self.states['first_subtitle']
    
    def start_background_fade(self):
        self.is_background_fading_in = True
        self.current_state = self.states['background_fading']
    
    def show_letter(self):
        self.letter_current_y = self.screen_height
        self.current_state = self.states['show_letter']
    
    def start_darkening(self):
        self.is_darkening = True
        self.current_state = self.states['darkening']
    
    def next_subtitle(self):
        self.current_subtitle_index += 1
        if self.current_subtitle_index >= len(SUBTITLES):
            self.is_recovering = True
            self.current_state = self.states['recovering']
        else:
            self.subtitle_alpha = 0
    
    def update_rain(self, dt):
        if random.random() < 0.02:
            self.wind_direction *= -1
        self.wind_strength = min(5, max(0, self.wind_strength + random.uniform(-0.1, 0.1) * self.wind_direction))
        
        self.rain_surface.fill((0, 0, 0, 0))
        for drop in self.raindrops:
            drop.update(dt, self.wind_strength)
            drop.draw(self.rain_surface)
    
    def update_letter_animation(self, dt):
        if self.current_state == self.states['show_letter']:
            if self.letter_current_y > self.letter_target_y:
                self.letter_current_y -= self.letter_speed * dt
                self.letter_current_y = max(self.letter_current_y, self.letter_target_y)
                if self.letter_current_y <= self.letter_target_y:
                    self.current_state = self.states['letter_displaying']
                    self.letter_display_timer = 0
        elif self.current_state == self.states['letter_displaying']:
            self.letter_display_timer += dt
            if self.letter_display_timer >= 1.5 and not self.letter_shake_started:
                self.letter_shake_started = True
                self.letter_shake_time = 0
                self.resources['sfx_letter'].play()
            if self.letter_shake_started:
                self.letter_shake_time += dt
                if self.letter_shake_time <= self.shake_duration:
                    self.shake_offset_x = random.randint(-self.shake_intensity, self.shake_intensity)
                    self.shake_offset_y = random.randint(-self.shake_intensity, self.shake_intensity)
                else:
                    self.letter_shake_started = False
                    self.shake_offset_x = 0
                    self.shake_offset_y = 0  
                    self.current_state = self.states['letter_shake_finished']
                    self.start_darkening() 
    
    def update_background_effects(self, dt):
        if self.is_background_fading_in:
            self.background_alpha = min(255, self.background_alpha + self.background_fade_speed * dt)
            if self.background_alpha >= 255:
                self.is_background_fading_in = False
                self.show_background = True
                self.current_state = self.states['waiting_for_letter']
        
    def update_darkening_effect(self, dt):
        if self.is_darkening:
            self.darken_alpha = min(self.darken_alpha + self.darken_speed * dt, self.max_darken)
            if self.darken_alpha >= self.max_darken:
                self.is_darkening = False
                self.current_state = self.states['showing_subtitle']
        
        if self.is_recovering:
            self.darken_alpha = max(0, self.darken_alpha - self.darken_speed * dt)
            if self.darken_alpha <= 0:
                self.current_state = self.states['complete']
                self.is_recovering = False
    
    def update_heartbeat_effect(self, dt):
        if self.up_key_pressed and not self.max_scale_reached:
            self.heartbeat_timer += dt
            if self.heartbeat_timer >= 0.5:
                self.heartbeat_timer = 0
                self.heartbeat_alpha = 255
        
        if self.heartbeat_alpha > 0:
            self.heartbeat_alpha = max(0, self.heartbeat_alpha - 300 * dt)
    
    def transition_to_next_scene(self):
        print("TTransitioning to UNIFIED WORLD...")
        try:
            self.cleanup_before_leave()
            if self.resources.get('sfx_wakeup'):
                self.resources['sfx_wakeup'].stop()
            if self.resources.get('sfx_letter'):
                self.resources['sfx_letter'].stop()
            pygame.mixer.music.set_volume(0.15)
            from src.scenes.unified_world import run
            run(self.screen, self.screen_width, self.screen_height)
        except ImportError as e:
            print(f"Import failed: {e}")
            import traceback
            traceback.print_exc()
            pygame.quit()
            sys.exit()
    
    def draw_background(self):
        if self.show_background or self.is_background_fading_in or self.current_state == self.states['complete']:
            if self.current_state == self.states['complete']:
                scaled_width = int(self.resources['background'].get_width() * self.background_scale)
                scaled_height = int(self.resources['background'].get_height() * self.background_scale)
                scaled_bg = pygame.transform.scale(self.resources['background'], (scaled_width, scaled_height))
                bg_x = (self.screen_width - scaled_width) // 2
                bg_y = (self.screen_height - scaled_height) // 2
                self.screen.blit(scaled_bg, (bg_x, bg_y))
            else:
                background_copy = self.resources['background'].copy()
                background_copy.set_alpha(self.background_alpha)
                self.screen.blit(background_copy, (0, 0))
    
    def draw_rain(self):
        self.screen.blit(self.rain_surface, (0, 0))
    
    def draw_letter(self):
        if self.current_state in [self.states['show_letter'], self.states['letter_displaying'], self.states['letter_shake_finished']]:
            letter_x = (self.screen_width - self.resources['letter'].get_width()) // 2 + self.shake_offset_x
            letter_y = int(self.letter_current_y) + self.shake_offset_y
            self.screen.blit(self.resources['letter'], (letter_x, letter_y))
            
            lines = self.letter_text.split('\n')
            line_height = self.resources['font_large'].get_linesize()
            start_y = self.letter_current_y + (self.resources['letter'].get_height()//2) - (len(lines)*line_height)//2
            
            for i, line in enumerate(lines):
                text = self.resources['font_large'].render(line.strip(), True, (70, 50, 30))
                text_x = self.screen_width//2 + self.shake_offset_x - text.get_width()//2
                text_y = start_y + i*line_height + self.shake_offset_y
                self.screen.blit(text, (text_x, text_y))
    
    def draw_subtitles(self, dt):
        if self.current_subtitle_index >= 0 and self.current_subtitle_index < len(SUBTITLES):
            subtitle = SUBTITLES[self.current_subtitle_index]
            should_show = (
                (self.current_state in [self.states['first_subtitle'], self.states['background_fading']]) or
                (self.current_state in [self.states['darkening'], self.states['showing_subtitle'], 
                                      self.states['recovering']] and subtitle['show_after_letter'])
            )
            
            if should_show:
                self.subtitle_alpha = min(255, self.subtitle_alpha + self.fade_speed * dt)
                text_surface = self.resources['font_subtitle'].render(
                    subtitle['text'], 
                    True, 
                    subtitle['color']
                )
                text_surface.set_alpha(self.subtitle_alpha)
                text_rect = text_surface.get_rect(center=(self.screen_width//2, self.screen_height//2))
                self.screen.blit(text_surface, text_rect)

    def draw_black_overlay(self):
        if self.scene_black_alpha > 0:
            overlay = pygame.Surface((self.screen_width, self.screen_height))
            overlay.fill(BLACK)
            overlay.set_alpha(self.scene_black_alpha)
            self.screen.blit(overlay, (0, 0))
    
    def draw_dark_overlay(self):
        if self.darken_alpha > 0:
            dark_surface = pygame.Surface((self.screen_width, self.screen_height))
            dark_surface.fill(BLACK)
            dark_surface.set_alpha(self.darken_alpha)
            self.screen.blit(dark_surface, (0, 0))
    
    def draw_heartbeat_effect(self):
        if self.heartbeat_alpha > 0:
            heartbeat_surface = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
            pygame.draw.circle(
                heartbeat_surface, 
                (255, 50, 50, self.heartbeat_alpha), 
                (self.screen_width//2, self.screen_height//2), 
                int(self.screen_width * 0.8), 
                10
            )
            self.screen.blit(heartbeat_surface, (0, 0))
    
    def draw_hints(self):
        if self.current_state == self.states['raining']:
            hint = "点击鼠标或者按下空格键开始..."
            text = self.resources['font_hint'].render(hint, True, (200, 200, 200, 150))
            text_rect = text.get_rect(center=(self.screen_width//2, self.screen_height - 100))
            self.screen.blit(text, text_rect)
        
        elif self.current_state == self.states['waiting_for_letter']:
            hint = "点击鼠标打开信件..."
            text = self.resources['font_hint'].render(hint, True, (200, 200, 200, 150))
            text_rect = text.get_rect(center=(self.screen_width//2, self.screen_height - 100))
            self.screen.blit(text, text_rect)
        
        elif self.current_state == self.states['letter_shake_finished']:
            hint = "点击鼠标或按空格继续..."
            text = self.resources['font_hint'].render(hint, True, (200, 200, 200, 150))
            text_rect = text.get_rect(center=(self.screen_width//2, self.screen_height - 100))
            self.screen.blit(text, text_rect)
        
        elif self.current_state == self.states['complete'] and not self.max_scale_reached:
            hint = "按下up键前进..."
            text = self.resources['font_hint'].render(hint, True, (200, 200, 200, 150))
            text_rect = text.get_rect(center=(self.screen_width//2, self.screen_height - 100))
            self.screen.blit(text, text_rect)
    
    def run(self):
        clock = pygame.time.Clock()
        running = True
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000002)
        while running:
            dt = clock.tick(60) / 1000.0
            running = self.handle_events()
            if self.current_state == self.states['complete']:
                self.up_key_pressed = pygame.key.get_pressed()[pygame.K_UP]
            self.screen.fill(BLACK)
            
            self.update_rain(dt)
            self.update_letter_animation(dt)
            self.update_background_effects(dt)
            self.update_darkening_effect(dt)
            self.update_heartbeat_effect(dt)
            self.update_fog(dt)
            
            self.draw_background()
            self.draw_fog()
            self.draw_rain()
            self.draw_letter()
            self.draw_dark_overlay()
            self.draw_subtitles(dt)
            self.draw_heartbeat_effect()
            self.draw_hints()
            self.draw_black_overlay() 
            
            self.cursor.draw(self.screen)
            pygame.display.flip()
           
        pygame.quit()
        sys.exit()

def main_game_function():
    try:
        game = ImmersiveGame()
        game.run()
    except Exception as e:
        print(f"Game run error: {e}")
        pygame.quit()
        sys.exit(1)

if __name__ == "__main__":
    main_game_function()