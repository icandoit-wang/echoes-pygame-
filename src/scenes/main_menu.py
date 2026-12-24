import pygame
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from src.utils.audio_config import (
    BGM_VOLUME, SFX_VOLUME,
    set_bgm_volume, set_sfx_volume,
    get_bgm_volume, get_sfx_volume
)

pygame.init()
pygame.mixer.init()
pygame.mixer.music.load("assets/audio/music/menumusic.MP3")
pygame.mixer.music.set_volume(BGM_VOLUME)
pygame.mixer.music.play(-1)

class ParallaxLayer:
    def __init__(self, image_path, move_factor, center_x_percent=50, center_y_percent=50):
        self.original_image = pygame.image.load(image_path).convert_alpha()
        self.move_factor = move_factor
        self.center_x_percent = center_x_percent
        self.center_y_percent = center_y_percent
        self.scaled_image = None
        self.base_rect = None
        
    def resize(self, screen_size):
        w, h = screen_size
        self.scaled_image = pygame.transform.smoothscale(self.original_image, (w + 150, h))
        center_x = int(screen_size[0] * (self.center_x_percent / 100))
        center_y = int(screen_size[1] * (self.center_y_percent / 100))
        self.base_rect = self.scaled_image.get_rect(center=(center_x, center_y))

class Button:
    def __init__(self, text, y_offset, action):
        self.text = text
        self.y_offset = y_offset
        self.action = action
        self.font = pygame.font.Font("assets/fonts/临海隶书.ttf", 50)
        self.color = (50, 50, 50)
        self.hover_color = (180, 0, 0)
        self.current_color = self.color

    def draw(self, screen, screen_width, screen_height):
        x = screen_width // 2
        y = screen_height // 2 + 1.5 * self.y_offset
        text_surf = self.font.render(self.text, True, (255, 255, 255))
        text_rect = text_surf.get_rect(center=(x, y))
        bg_rect = text_rect.inflate(30, 20)
        btn_surface = pygame.Surface(bg_rect.size, pygame.SRCALPHA)
        if self.current_color == self.color:
            btn_surface.fill((50, 50, 50, 70)) 
        else:
            btn_surface.fill((180, 0, 0, 70)) 
        screen.blit(btn_surface, bg_rect)
        screen.blit(text_surf, text_rect)
        
    def check_hover(self, mouse_pos, screen_width, screen_height):
        x = screen_width // 2
        y = screen_height // 2 + 1.5 * self.y_offset
        text_surf = self.font.render(self.text, True, (255, 255, 200))
        text_rect = text_surf.get_rect(center=(x, y))
        bg_rect = text_rect.inflate(30, 20)
        if bg_rect.collidepoint(mouse_pos):
            self.current_color = self.hover_color
            return True
        else:
            self.current_color = self.color
            return False

    def handle_event(self, event, screen_width, screen_height):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.check_hover(event.pos, screen_width, screen_height):
                if callable(self.action):
                    self.action()

# 滑动条控件
class Slider:
    def __init__(self, x, y, w, h, min_val, max_val, start_val, text):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.min = min_val
        self.max = max_val
        self.value = start_val
        self.text = text
        self.dragging = False
        self.font = pygame.font.Font(None, 32)

    def draw(self, screen):
        pygame.draw.rect(screen, (100, 100, 100), (self.x, self.y, self.w, self.h))
        fill_width = (self.value - self.min) / (self.max - self.min) * self.w
        pygame.draw.rect(screen, (150, 200, 255), (self.x, self.y, fill_width, self.h))
        text_surf = self.font.render(f"{self.text}: {int(self.value*100)}%", True, (255, 255, 255))
        screen.blit(text_surf, (self.x, self.y - 30))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if self.x <= mx <= self.x+self.w and self.y <= my <= self.y+self.h:
                self.dragging = True
        if event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        if event.type == pygame.MOUSEMOTION and self.dragging:
            mx, _ = event.pos
            ratio = (mx - self.x) / self.w
            ratio = max(0, min(1, ratio))
            self.value = self.min + ratio * (self.max - self.min)
        return self.value

class GameCover:
    def cleanup_before_leave(self):
        """跳转前强制清理所有资源"""
        print("正在清理 GameCover 资源...")
    # 1. 清空所有图层图片
        for layer in self.old_layers + self.new_layers:
            layer.original_image = None
            layer.scaled_image = None
        self.old_layers = []
        self.new_layers = []
        self.layers = []
    
    # 2. 清空 Logo
        self.logo_image = None
        self.title_surface = None
    
    # 3. 强制垃圾回收
        import gc
        gc.collect()
    def __init__(self):
        self.screen = pygame.display.set_mode((1024, 768), pygame.RESIZABLE)
        pygame.display.set_caption("Echoes")
        pygame.event.post(pygame.event.Event(pygame.ACTIVEEVENT, gain=1, state=1))

        self.old_layers = [
            ParallaxLayer("assets/images/ui/background/6.png", 0.4, 50, 50),
            ParallaxLayer("assets/images/ui/background/7.png", 0.3, 50, 50),
            ParallaxLayer("assets/images/ui/background/8.png", 0.2, 50, 50),
            ParallaxLayer("assets/images/ui/background/9.png", -0.2, 50, 50),
            ParallaxLayer("assets/images/ui/background/10.png", -0.1, 50, 50)
        ]
        self.new_layers = [
              ParallaxLayer("assets/images/ui/background/5.png", 0.4, 50, 50),
            ParallaxLayer("assets/images/ui/background/4.png", 0.3, 50, 50),
            ParallaxLayer("assets/images/ui/background/3.png", 0, 50, 50),
            ParallaxLayer("assets/images/ui/background/2.png", -0.2, 48, 50),
            ParallaxLayer("assets/images/ui/background/1.png", -0.1, 50, 50)
        ]

        self.layers = self.old_layers
        self.use_new_background = False
        self.fade_alpha = 255
        self.fade_speed = 5

        self.buttons = [
            Button("开始     >>start", -50, self.start_game),
            Button("设置     >>set", 20, self.open_settings),
            Button("退出     >>quit", 90, self.quit_game)
        ]

        self.in_transition = False
        self.transition_alpha = 0
        self.transition_speed = 1
        self.music_fading = False 
        self.logo_image = pygame.image.load("assets/images/ui/logo.png").convert_alpha()
        self.logo_image = pygame.transform.scale(self.logo_image, (960, 960))
        self.title_surface = None
        self.title_rect = None
        self.black_screen_duration = 0
        self.max_black_screen_duration = 100

        self.offsets = [(0, 0)] * len(self.layers)
        self.resize_all_layers(self.screen.get_size())

        # 设置面板状态
        self.show_settings = False
        mid_w = self.screen.get_width() // 2
        self.bgm_slider = Slider(mid_w-150, 300, 300, 20, 0.0, 1.0, get_bgm_volume(), "背景音乐")
        self.sfx_slider = Slider(mid_w-150, 400, 300, 20, 0.0, 1.0, get_sfx_volume(), "音效")
        self.close_btn = Button("关闭设置", 150, self.close_settings)
        self.close_btn.font = pygame.font.Font("assets/fonts/临海隶书.ttf", 35)

    def use_new_bg(self):
        if not self.use_new_background:
            self.use_new_background = True
            self.layers = self.new_layers
            self.fade_alpha = 0

    def use_old_bg(self):
        if self.use_new_background:
            self.use_new_background = False
            self.layers = self.old_layers
            self.fade_alpha = 0

    def resize_all_layers(self, new_size):
        for layer in self.old_layers:
            layer.resize(new_size)
        for layer in self.new_layers:
            layer.resize(new_size)
        self.offsets = [(0, 0)] * len(self.layers)

    def calculate_offset(self, mouse_rel, screen_size):
        max_offset = 50
        norm_x = (mouse_rel[0] / screen_size[0]) * 2 - 1
        for i, layer in enumerate(self.layers):
            offset_x = norm_x * max_offset * layer.move_factor
            self.offsets[i] = (offset_x, 0)

    def start_game(self):
        self.in_transition = True
        self.transition_alpha = 0
        self.black_screen_duration = 0
        self.title_surface = self.logo_image
        self.title_rect = self.title_surface.get_rect(center=self.screen.get_rect().center)
        self.music_fading = False

    def open_settings(self):
        self.show_settings = True
        self.bgm_slider.value = get_bgm_volume()
        self.sfx_slider.value = get_sfx_volume()

    def close_settings(self):
        self.show_settings = False

    def quit_game(self):
        pygame.quit()
        sys.exit()

    def update_transition(self):
        if not self.in_transition:
            return False
        self.transition_alpha += self.transition_speed
        if self.transition_alpha >= 120 and not self.music_fading:
            self.music_fading = True
            pygame.mixer.music.fadeout(800)
        if self.transition_alpha >= 255:
            self.black_screen_duration += 1
            if self.black_screen_duration >= self.max_black_screen_duration:
                self.in_transition = False
                return True
        return False

    def draw_settings_panel(self):
        if not self.show_settings:
            return
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        title_font = pygame.font.Font("assets/fonts/临海隶书.ttf", 40)
        title = title_font.render("音量设置", True, (255, 255, 255))
        self.screen.blit(title, (self.screen.get_width()//2 - title.get_width()//2, 200))
        self.bgm_slider.draw(self.screen)
        self.sfx_slider.draw(self.screen)
        self.close_btn.draw(self.screen, *self.screen.get_size())

    def draw_normal(self, screen):
        screen.fill((0, 0, 0))
        for i, layer in enumerate(self.layers):
            offset = self.offsets[i]
            draw_rect = layer.base_rect.move(offset[0], offset[1])
            screen.blit(layer.scaled_image, draw_rect)
        if self.fade_alpha < 255:
            fade_surface = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            fade_surface.fill((0,0,0, 255 - self.fade_alpha))
            screen.blit(fade_surface, (0,0))
            self.fade_alpha = min(255, self.fade_alpha + self.fade_speed)
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((255, 240, 180, 30))
        screen.blit(overlay, (0, 0))
        if not self.in_transition and not self.show_settings:
            for btn in self.buttons:
                btn.draw(screen, *screen.get_size())
        self.draw_settings_panel()

    def draw_transition(self, screen):
        self.draw_normal(screen)
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, min(self.transition_alpha, 200)))
        screen.blit(overlay, (0, 0))
        if self.title_surface:
            self.title_surface.set_alpha(min(self.transition_alpha, 255))
            screen.blit(self.title_surface, self.title_rect)
        if self.black_screen_duration > 0:
            black_screen = pygame.Surface(screen.get_size())
            black_screen.fill((0, 0, 0))
            screen.blit(black_screen, (0, 0))

    def run(self):
        clock = pygame.time.Clock()
        running = True
        while running:
            mouse_pos = pygame.mouse.get_pos()
            screen_size = self.screen.get_size()
            mouse_rel = (mouse_pos[0]-screen_size[0]//2, mouse_pos[1]-screen_size[1]//2)
            self.calculate_offset(mouse_rel, screen_size)
            if not self.show_settings:
                for btn in self.buttons:
                    if btn.check_hover(mouse_pos, *screen_size):
                        if btn.text == "开始     >>start":
                            self.use_new_bg()
                        if btn.text == "退出     >>quit":
                            self.use_old_bg()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.VIDEORESIZE:
                    self.screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                    self.resize_all_layers((event.w, event.h))
                if self.show_settings:
                    new_bgm = self.bgm_slider.handle_event(event)
                    new_sfx = self.sfx_slider.handle_event(event)
                    set_bgm_volume(new_bgm)
                    set_sfx_volume(new_sfx)
                    self.close_btn.handle_event(event, *self.screen.get_size())
                elif not self.in_transition:
                    for btn in self.buttons:
                        btn.handle_event(event, *self.screen.get_size())
            transition_complete = self.update_transition()
            if transition_complete:
                print("进入主游戏！")
                self.cleanup_before_leave()
                pygame.quit()
                from src.scenes.main_game import main_game_function
                main_game_function()
            if self.in_transition:
                self.draw_transition(self.screen)
            else:
                self.draw_normal(self.screen)
            pygame.display.flip()
            clock.tick(60)

if __name__ == "__main__":
    game = GameCover()
    game.run()