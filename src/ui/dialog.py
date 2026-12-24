import pygame
import os

class DialogBox:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.active = False          
        self.full_text = ""          
        self.display_text = ""       
        self.image = None            
        self.font = pygame.font.Font("assets/fonts/临海隶书.ttf", 36)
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
        # 自动换行配置
        self.line_width = self.width - 100  # 文字区域宽度
        self.line_height = 45

    # ======================================
    # 【核心新增】中文自动换行（最重要）
    # ======================================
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

        if image_path and os.path.exists(image_path):
            try:
                raw_img = pygame.image.load(image_path).convert_alpha()
                ori_w, ori_h = raw_img.get_size()
                scale = self.avatar_width / ori_w
                new_w = int(ori_w * scale)
                new_h = int(ori_h * scale)
                self.image = pygame.transform.scale(raw_img, (new_w, new_h))
                if self.image_side == 'left':
                    self.avatar_x = self.x + 20
                else:
                    self.avatar_x = self.x + self.width - new_w - 20
                self.avatar_y = self.y - new_h
            except Exception as e:
                print(f"加载对话框图片失败: {e}")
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

        # 样式
        # ========== 风格1：80年代供销社风（第一个场景·楼下）==========
        if self.style == "normal":
    # 80年代：军绿/土黄/旧报纸感
            pygame.draw.rect(surface, (60, 70, 50), dialog_rect)      # 旧军绿/深土黄背景
            pygame.draw.rect(surface, (120, 100, 60), dialog_rect, 3) # 旧木框/旧报纸边框
            text_color = (220, 200, 160)                                # 旧报纸/泛黄文字

# ========== 风格2：90年代网吧/大头贴风（第二个场景·楼上）==========
        elif self.style == "gray":
    # 90年代：灰绿/荧光橙/旧电视感
            pygame.draw.rect(surface, (30, 30, 35), dialog_rect)      # 旧网吧/灰绿背景
            pygame.draw.rect(surface, (220, 110, 40), dialog_rect, 3) # 旧显示器/荧光绿边框
            text_color = (235, 230, 225) 
# ========== 风格3：梦醒室内 专属样式（你第三章用）==========
        elif self.style == "dream":
    # 暗调朦胧梦醒质感
            s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            s.fill((40, 40, 40, 180))
            surface.blit(s, (self.x, self.y))
            pygame.draw.rect(surface, (0, 0, 0), dialog_rect, 3)
            text_color = (255, 255, 255)
            pygame.draw.rect(surface, (95, 85, 70), dialog_rect, 2)
            text_color = (215, 205, 190)
        elif self.style == "black":
            # 纯黑色背景，无边框，纯白色文字
            pygame.draw.rect(surface, (0, 0, 0), dialog_rect)
            text_color = (255, 255, 255)
        elif self.style == "white":
            # 纯黑色背景，无边框，纯白色文字
            pygame.draw.rect(surface, (255, 255, 255), dialog_rect)
            text_color = (0, 0, 0)

        if self.image:
            avatar_rect = pygame.Rect(
                self.avatar_x,
                self.avatar_y,
                self.image.get_width(),
                self.image.get_height()
            )
            surface.blit(self.image, avatar_rect)

        # ======================================
        # 【自动换行绘制】
        # ======================================
        lines = self.wrap_text(self.display_text)
        y_offset = 0
        for line in lines:
            text_surface = self.font.render(line, True, text_color)
            surface.blit(text_surface, (self.x + 50, self.y + 40 + y_offset))
            y_offset += self.line_height

        # ============================
        # 右下角退出提示（半透明）
        # ============================
        hint_font = pygame.font.Font("assets/fonts/临海隶书.ttf", 22)
        hint_text = hint_font.render("space可退出对话", True, (180,180,180))
        hint_rect = hint_text.get_rect(
            bottomright = (self.x + self.width - 15, self.y + self.height - 12)
        )
        surface.blit(hint_text, hint_rect)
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