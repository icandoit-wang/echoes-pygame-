import pygame
import math
from src.core.entities import Obstacle

class ClockPuzzle(Obstacle):
    def __init__(self, original_bg_size, original_pos, image_path, bg_transform, correct_password="1234"):
        # 调用父类（Obstacle）的初始化
        super().__init__(original_bg_size, original_pos, image_path, bg_transform)
        
        # 密码相关属性
        self.correct_password = correct_password   # 正确密码
        self.input_buffer = ""                     # 当前输入缓冲区
        self.active = False                        # 是否处于交互状态
        self.solved = False                        # 是否解开谜题
        
        # 确保碰撞框存在
        # 确保碰撞框存在（直接使用图片矩形）
        if hasattr(self, 'mask') and self.mask is not None:
            # 获取mask的有效区域（不透明区域的最小包围矩形）
            bounding_rects = self.mask.get_bounding_rects()
            if bounding_rects:
            # 取第一个有效矩形（图片的不透明区域）
                self.hitbox = bounding_rects[0]
            # 修正碰撞框位置（相对于时钟的rect）
                self.hitbox.x += self.rect.x
                self.hitbox.y += self.rect.y
            else:
                self.hitbox = self.rect  # 兜底：没有mask就用图片矩形
        elif not hasattr(self, 'hitbox'):
            self.hitbox = self.rect  # 兜底
        # 交互区域（玩家站在此处按回车激活）
        self.interact_area = pygame.Rect(
            self.rect.x + self.rect.width * 0.3,
            self.rect.bottom - 80,
            self.rect.width * 0.4,
            80
        )
        
        # 字体（稍后绘制时使用）
        self.font = pygame.font.Font("assets/fonts/京華老宋体v3.0.ttf", 36)
        self.hint_font = pygame.font.Font("assets/fonts/临海隶书.ttf", 24)
        
        # 创建表面用于绘制输入框（可选，直接绘制也行）
        self.input_box_rect = None
    
    def draw_hitbox(self, surface):
        """调试时绘制碰撞框和交互区"""
        pygame.draw.rect(surface, (255, 0, 255), self.hitbox, 2)
        pygame.draw.rect(surface, (0, 255, 255), self.interact_area, 2)
    
    def check_solution(self):
        """检查输入是否匹配密码"""
        if self.input_buffer == self.correct_password and not self.solved:
            self.solved = True
            return True
        return False
    
    def draw(self, surface):
        if self.active:
            sw = surface.get_width()
            sh = surface.get_height()
        
        # 1. 全屏半透明黑色背景（盖住整个游戏画面）
            overlay = pygame.Surface((sw, sh), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 220))
            surface.blit(overlay, (0, 0))
        
        # 2. 居中绘制输入框（固定在屏幕中间，不随相机动）
            input_w = 400
            input_h = 60
            input_x = sw//2 - input_w//2
            input_y = sh//2 - input_h//2
            self.input_box_rect = pygame.Rect(input_x, input_y, input_w, input_h)
        
        # 输入框背景
            pygame.draw.rect(surface, (50,50,70), self.input_box_rect, border_radius=8)
            pygame.draw.rect(surface, (200,200,200), self.input_box_rect, 2, border_radius=8)
        
        # 输入文字
            display_text = "*"*len(self.input_buffer) if self.input_buffer else "填入密码"
            text_col = (255,255,255) if self.input_buffer else (150,150,150)
            text_surf = self.font.render(display_text, True, text_col)
            text_rect = text_surf.get_rect(center=self.input_box_rect.center)
            surface.blit(text_surf, text_rect)
        
        # 提示文字
            hints = [
                "按回车确认 | ESC退出 | 退格删除",
                "输入正确密码即可获得钥匙"
            ]
            for i, text in enumerate(hints):
                ht = self.hint_font.render(text, True, (200,200,0))
                hr = ht.get_rect(center=(sw//2, sh//2 + 80 + i*30))
                surface.blit(ht, hr)
    def handle_event(self, event):
        """处理密码输入交互事件"""
        if not self.active:
            return False
        
        if event.type == pygame.KEYDOWN:
            # 回车确认
            if event.key == pygame.K_RETURN:
                if self.check_solution():
                    # 解谜成功，返回True让主循环知道需要触发后续逻辑
                    # 解谜成功：清空输入，关闭激活状态，标记已解决
                    self.input_buffer = ""
                    self.active = False  # 关闭解密界面
                    return True
                else:
                    # 密码错误，清空输入并提示（可选）
                    self.input_buffer = ""
                    print("密码错误！请重新输入（正确密码：1234）")
                    # 可以播放错误音效等，这里简单显示红色提示（下次绘制时）
                    return False
            
            # ESC取消输入
            elif event.key == pygame.K_ESCAPE:
                self.active = False
                self.input_buffer = ""  # 清空输入
                return True  # 返回True表示退出交互
            
            # 退格删除
            elif event.key == pygame.K_BACKSPACE:
                self.input_buffer = self.input_buffer[:-1]
                return False
            
            # 其他可打印字符（限制长度，比如最多8位）
            else:
                # 过滤只允许字母数字（可选）
                if event.unicode.isprintable() and not event.unicode.isspace():
                    # 限制长度避免过长
                    if len(self.input_buffer) < 8:
                        self.input_buffer += event.unicode
                return False
        
        return False