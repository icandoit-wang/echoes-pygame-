# -*- coding: utf-8 -*-
import pygame
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
FONT_PATH = os.path.join(project_root, "assets", "fonts", "京華老宋体v3.0.ttf")

# 音效 & 图片路径
SIGH_SOUND_PATH = os.path.join(project_root, "assets", "audio", "music", "sigh.mp3")
BG_IMAGE_PATH    = os.path.join(project_root, "assets", "images", "environment", "inside5.png")
IMG1_PATH        = os.path.join(project_root, "assets", "images", "face", "1.png")
IMG2_PATH        = os.path.join(project_root, "assets", "images", "face", "2.png")
IMG3_PATH        = os.path.join(project_root, "assets", "images", "face", "3.png")


# ====================== 对话框类 ======================
class DialogBox:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.active = False
        self.full_text = ""
        self.display_text = ""
        self.image = None
        self.font = pygame.font.Font(FONT_PATH, 36)
        self.char_speed = 50
        self.last_char_time = 0
        self.typing_complete = False
        self.style = "normal"

        self.width = int(screen_width * 0.8)
        self.height = int(screen_height * 0.27)
        self.x = (screen_width - self.width) // 2
        self.y = self.screen_height - self.height - 8

        self.avatar_width = 300
        self.avatar_x = self.x + 20
        self.avatar_y = 0

        self.on_close = None
        self.image_side = 'left'
        self.line_width = self.width - 100
        self.line_height = 45

    def wrap_text(self, text):
        lines = []
        current_line = ""
        for char in text:
            test_line = current_line + char
            if self.font.size(test_line)[0] <= self.line_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = char
        if current_line:
            lines.append(current_line)
        return lines

    def show(self, text, image_path=None, on_close=None, style="normal", image_side='left'):
        self.active = True
        self.full_text = text
        self.display_text = ""
        self.typing_complete = False
        self.last_char_time = pygame.time.get_ticks()
        self.on_close = on_close
        self.style = style
        self.image_side = image_side
        self.image = None

    def update_typing(self):
        if not self.typing_complete and self.full_text:
            current_time = pygame.time.get_ticks()
            if current_time - self.last_char_time > self.char_speed:
                if len(self.display_text) < len(self.full_text):
                    self.display_text = self.full_text[:len(self.display_text)+1]
                    self.last_char_time = current_time
                else:
                    self.typing_complete = True

    def hide(self):
        self.active = False
        self.display_text = ""
        self.typing_complete = False
        if self.on_close:
            self.on_close()
            self.on_close = None

    def draw(self, surface):
        if not self.active:
            return
        self.update_typing()
        dialog_rect = pygame.Rect(self.x, self.y, self.width, self.height)

        if self.style == "normal":
            pygame.draw.rect(surface, (60, 70, 50), dialog_rect)
            pygame.draw.rect(surface, (120, 100, 60), dialog_rect, 3)
            text_color = (220, 200, 160)

        elif self.style == "gray":
            pygame.draw.rect(surface, (30, 30, 35), dialog_rect)
            pygame.draw.rect(surface, (220, 110, 40), dialog_rect, 3)
            text_color = (235, 230, 225)

        elif self.style == "dream":
            s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            s.fill((40, 40, 40, 180))
            surface.blit(s, (self.x, self.y))
            pygame.draw.rect(surface, (0, 0, 0), dialog_rect, 3)
            pygame.draw.rect(surface, (95, 85, 70), dialog_rect, 2)
            text_color = (215, 205, 190)

        elif self.style == "black":
            pygame.draw.rect(surface, (0, 0, 0), dialog_rect)
            text_color = (255, 255, 255)

        else:
            pygame.draw.rect(surface, (0, 0, 0), dialog_rect)
            text_color = (255, 255, 255)

        if self.image:
            surface.blit(self.image, (self.avatar_x, self.avatar_y))

        lines = self.wrap_text(self.display_text)
        y_offset = 0
        for line in lines:
            text_surf = self.font.render(line, True, text_color)
            surface.blit(text_surf, (self.x + 50, self.y + 40 + y_offset))
            y_offset += self.line_height

        hint_font = pygame.font.Font(FONT_PATH, 22)
        hint = hint_font.render("space继续", True, (160, 160, 160))
        surface.blit(hint, hint.get_rect(bottomright=(self.x + self.width - 15, self.y + self.height - 12)))

    def handle_event(self, event):
        if not self.active:
            return False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if self.typing_complete:
                self.hide()
            else:
                self.display_text = self.full_text
                self.typing_complete = True
            return True
        return False


def run_ending(screen, screen_width, screen_height):
    clock = pygame.time.Clock()
    pygame.font.init()
    pygame.mixer.init()

    # 叹气音效
    sigh_sound = None
    try:
        sigh_sound = pygame.mixer.Sound(SIGH_SOUND_PATH)
        sigh_sound.set_volume(0.6)
    except:
        pass

    # 加载背景（拉伸全屏）
    try:
        bg = pygame.image.load(BG_IMAGE_PATH).convert()
        bg = pygame.transform.scale(bg, (screen_width, screen_height))
    except:
        bg = pygame.Surface((screen_width, screen_height))
        bg.fill((0, 0, 0))

    # 加载人物图 → 也拉伸全屏（和背景一样）
    def load_img(p):
        try:
            img = pygame.image.load(p).convert_alpha()
            # 关键：人物也拉伸到全屏
            img = pygame.transform.scale(img, (screen_width, screen_height))
            return img
        except:
            return pygame.Surface((screen_width, screen_height))

    img1 = load_img(IMG1_PATH)
    img2 = load_img(IMG2_PATH)
    img3 = load_img(IMG3_PATH)

    current_img = img1
    alpha = 255

    dialog = DialogBox(screen_width, screen_height)

    script = [
        ("为什么要走!", True),
        ("你挣扎了这么久不还是花白费力气竹篮打水", True),
        ("与其三缄其口不得自由", True),
        ("不如就停在这里!", True),
        ("。。。。。。", False),
        ("我不会跟你走。", False),
        ("..........", False),
        ("他山攻错,迎山破阵,乃见十万春生", False),
        ("……春生？", True),
    ]

    # ====================== 统一绘制：全屏背景 + 全屏人物 + 对话框 ======================
    def draw_scene():
        screen.blit(bg, (0, 0))  # 背景全屏
        if current_img:
            s = current_img.copy()
            s.set_alpha(alpha)
            screen.blit(s, (0, 0))  # 人物也全屏（0,0）
        dialog.draw(screen)

    # 对话流程
    for idx, (text, is_boss) in enumerate(script):
        if not text.strip():
            continue

        style = "black" if is_boss else "dream"
        dialog.show(text, style=style)

        if text == "。。。。。。" and sigh_sound:
            sigh_sound.play()

        while dialog.active:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                dialog.handle_event(e)

            draw_scene()
            pygame.display.flip()
            clock.tick(60)

        # 切换表情
        if idx == 0:
            current_img = img2
        if text == "就看不见落日了。":
            current_img = img3

    # 结尾渐隐
    pygame.time.delay(500)
    for _ in range(60):
        alpha -= 4
        if alpha < 0:
            alpha = 0
        draw_scene()
        pygame.display.flip()
        pygame.time.delay(30)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

    pygame.time.delay(1000)


if __name__ == "__main__":
    pygame.init()
    screen = pygame.display.set_mode((1280, 720))
    run_ending(screen, 1280, 720)