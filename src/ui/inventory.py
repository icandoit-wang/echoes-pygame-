import pygame
import os

class Inventory:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.active = False
        self.items = []
        self.selected_index = 0
        self.last_key_time = 0
        self.key_delay = 200
        self.showing_details = False
        
        self.width = int(screen_width * 0.7)
        self.height = int(screen_height * 0.6)
        self.x = (screen_width - self.width) // 2
        self.y = (screen_height - self.height) // 2
        
        self.slot_size = 80
        self.slot_margin = 10
        self.slots_per_row = 6
        
        # 字体全部统一美化
        self.font = pygame.font.Font("assets/fonts/京華老宋体v3.0.ttf", 24)
        self.title_font = pygame.font.Font("assets/fonts/京華老宋体v3.0.ttf", 36)
        self.detail_font = pygame.font.Font("assets/fonts/临海隶书.ttf", 32)
        self.desc_font = pygame.font.Font("assets/fonts/临海隶书.ttf", 26)
        
        self.detail_width = int(screen_width * 0.5)
        self.detail_height = int(screen_height * 0.55)
        self.detail_x = (screen_width - self.detail_width) // 2
        self.detail_y = (screen_height - self.detail_height) // 2
        # 在 self.item_descriptions 之前添加这段
        self.item_hints = {
            '粮票': ['84'],      # 对应场景1密码 8419
            '床单': ['41'],
            '搪瓷缸': ['19'],
            '蒲扇': ['97', '79', '98', '9798'],      # 对应场景2密码 9798
            '磁带': ['97', '98'],
            '二八大杠': ['79', '98', '78'],
            'key_1': ['84', '19'],                     # 钥匙1也可以加一点提示
            'key_2': ['97', '98'],
        }
        self.item_descriptions = {
            '粮票': "看上去是好多年前的东西。饿肚子的恐惧、排队的慌张，连活下去都要小心翼翼的滋味……记得那年排队排到了巷子外，前面还有84个人在等。",
            '床单': "旧床单，上面绣着国营棉麻纺,几十年里，有好几辈人都盖过它，一代又一代，针脚里还藏着41号的纺织工号。",
            '搪瓷缸': "好像一切的起点，都是19年的这一只缸、一场梦、一条走不出去的循环。",
            '蒲扇': "蒲扇摇啊摇，空气都像回到了97年。老风扇的声音、老屋子的味道，时间好像真的停在了那年的夏天，再也没往前走。",
            '磁带': "一盒旧磁带，上面贴着98的编号，里的黑色磁条都松了，像被人扯断过。",
            '二八大杠': "老式二八自行车，锈迹斑斑，车牌尾号是78。好像有人曾骑着它风雨兼程，才有了现在这个房间。",
            'key_1': "从旧家具里掉出来的钥匙，柄上刻着模糊的84和19。",
            'key_2': "从旧挂钟里掉出来的钥匙，背面有97和98的划痕。",
        }
    
    # 中文自动换行（修复版）
    def wrap_text(self, text, font, max_width):
        lines = []
        current_line = ""
        for char in text:
            test_line = current_line + char
            if font.size(test_line)[0] <= max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = char
        if current_line:
            lines.append(current_line)
        return lines

    def crop_transparent(self, surface):
        mask = pygame.mask.from_surface(surface)
        bounding_rects = mask.get_bounding_rects()
        if bounding_rects:
            rect = bounding_rects[0]
            cropped = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            cropped.blit(surface, (0, 0), rect)
            return cropped
        return surface

    def add_item(self, item_id, item_image_path, item_name):
        try:
            if os.path.exists(item_image_path):
                image = pygame.image.load(item_image_path).convert_alpha()
                image = self.crop_transparent(image)
                image = pygame.transform.scale(image, (self.slot_size-10, self.slot_size-10))
            else:
                image = pygame.Surface((self.slot_size-10, self.slot_size-10), pygame.SRCALPHA)
                pygame.draw.rect(image, (100, 100, 100), (0,0,self.slot_size-10,self.slot_size-10))
            
            for item in self.items:
                if item['id'] == item_id:
                    return False
            
            self.items.append({
                'id': item_id,
                'image': image,
                'name': item_name,
                'description': self.item_descriptions.get(item_id, "一件神秘的物品")
            })
            return True
        except Exception as e:
            print(f"添加物品失败: {e}")
            return False

    def remove_item(self, item_id):
        self.items = [item for item in self.items if item['id'] != item_id]
        if self.selected_index >= len(self.items) and self.items:
            self.selected_index = len(self.items) - 1

    def toggle(self):
        self.active = not self.active
        self.showing_details = False
        if self.active and self.items:
            self.selected_index = 0

    def handle_event(self, event):
        if not self.active:
            return False
        
        if self.showing_details:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                self.showing_details = False
                return True
            return False
        
        if event.type == pygame.KEYDOWN:
            current_time = pygame.time.get_ticks()
            if current_time - self.last_key_time < self.key_delay:
                return False
            self.last_key_time = current_time
            
            if event.key == pygame.K_LEFT and self.selected_index > 0:
                self.selected_index -= 1
                return True
            elif event.key == pygame.K_RIGHT and self.selected_index < len(self.items)-1:
                self.selected_index += 1
                return True
            elif event.key == pygame.K_UP and self.selected_index >= self.slots_per_row:
                self.selected_index -= self.slots_per_row
                return True
            elif event.key == pygame.K_DOWN and self.selected_index + self.slots_per_row < len(self.items):
                self.selected_index += self.slots_per_row
                return True
            elif event.key == pygame.K_RETURN and self.items:
                self.showing_details = True
                return True
            elif event.key == pygame.K_LSHIFT:
                self.toggle()
                return True
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = event.pos
            inv_rect = pygame.Rect(self.x, self.y, self.width, self.height)
            if not inv_rect.collidepoint(pos):
                self.toggle()
                return True
        return False

    # 【美化完整版】物品详情页（居中 + 大字 + 舒适行间距 + 高级配色）
    def draw_details(self, surface):
        if not self.items or self.selected_index >= len(self.items):
            return
        
        selected_item = self.items[self.selected_index]
        item_id = selected_item['id']
        
        detail_rect = pygame.Rect(self.detail_x, self.detail_y, self.detail_width, self.detail_height)
        pygame.draw.rect(surface, (20, 20, 30, 240), detail_rect, border_radius=12)
        pygame.draw.rect(surface, (220, 180, 80), detail_rect, width=3, border_radius=12)
        
        img_area_width = int(self.detail_width * 0.4)
        img_area = pygame.Rect(
            self.detail_x + 25,
            self.detail_y + (self.detail_height - 220) // 2,
            img_area_width - 50,
            220
        )
        
        if selected_item['image']:
            img_ratio = selected_item['image'].get_height() / selected_item['image'].get_width()
            scaled_h = int(img_area.width * img_ratio)
            scaled_img = pygame.transform.scale(
                selected_item['image'], (img_area.width, min(scaled_h, img_area.height))
            )
            img_rect = scaled_img.get_rect(center=img_area.center)
            surface.blit(scaled_img, img_rect)
            pygame.draw.rect(surface, (180,180,180), img_rect.inflate(12,12), 2)
        
        text_area = pygame.Rect(
            self.detail_x + img_area_width,
            self.detail_y + 40,
            self.detail_width - img_area_width - 40,
            self.detail_height - 80
        )
        
        # 物品名称（居中、金色）
        name_text = self.detail_font.render(selected_item['name'], True, (230, 190, 90))
        surface.blit(name_text, (text_area.centerx - name_text.get_width()//2, text_area.top))
        
        pygame.draw.line(surface, (120,120,120),
            (text_area.left+20, text_area.top+50),
            (text_area.right-20, text_area.top+50), 2)
        
        # ==========================
        # 物品描述（美化最终版）
        # ==========================
        desc = self.item_descriptions.get(item_id, "暂无描述")
        lines = self.wrap_text(desc, self.desc_font, text_area.width - 20)
        
        line_height = 38        # 行间距更大更舒服
        total_h = len(lines) * line_height
        start_y = text_area.top + 70 + (text_area.height - 70 - total_h) // 2
        
        hints = self.item_hints.get(selected_item['id'], [])
        
        for i, line in enumerate(lines):
            # 1. 先算整行文本的总宽度，保证文字居中
            total_width = self.desc_font.size(line)[0]
            current_x = text_area.centerx - total_width // 2
            y = start_y + i * line_height
            
            idx = 0  # 当前处理到文字的第几个字符
            line_length = len(line)
            
            while idx < line_length:
                # 优先匹配“最长的数字”（比如先匹配8419，再匹配84）
                matched_hint = None
                for hint in sorted(hints, key=lambda h: -len(h)):
                    if idx + len(hint) <= line_length and line[idx:idx+len(hint)] == hint:
                        matched_hint = hint
                        break
                
                if matched_hint:
                    # 2. 如果是提示数字，用黄色渲染
                    text_surf = self.desc_font.render(matched_hint, True, (255, 255, 0))
                    surface.blit(text_surf, (current_x, y))
                    current_x += text_surf.get_width()
                    idx += len(matched_hint)
                else:
                    # 3. 如果是普通文字，用原来的米白色
                    char_surf = self.desc_font.render(line[idx], True, (240, 240, 235))
                    surface.blit(char_surf, (current_x, y))
                    current_x += char_surf.get_width()
                    idx += 1
        # 底部提示
        hint = self.desc_font.render("enter返回", True, (160,160,160))
        hr = hint.get_rect(center=(self.detail_x + self.detail_width//2, self.detail_y + self.detail_height - 35))
        pygame.draw.rect(surface, (40,40,50), hr.inflate(24,12), border_radius=6)
        surface.blit(hint, hr)

    def update(self):
        pass

    def draw(self, surface):
        if not self.active:
            return
        
        if self.showing_details:
            self.draw_details(surface)
            return
        
        inventory_rect = pygame.Rect(self.x, self.y, self.width, self.height)
        pygame.draw.rect(surface, (40, 40, 55, 230), inventory_rect)
        pygame.draw.rect(surface, (200,200,210), inventory_rect, 2)
        
        title = self.title_font.render("物品栏", True, (255,255,255))
        surface.blit(title, (self.x + 25, self.y + 20))
        
        for i, item in enumerate(self.items):
            row = i // self.slots_per_row
            col = i % self.slots_per_row
            sx = self.x + 25 + col * (self.slot_size + self.slot_margin)
            sy = self.y + 70 + row * (self.slot_size + self.slot_margin)
            r = pygame.Rect(sx, sy, self.slot_size, self.slot_size)
            
            color = (120,120,150) if i == self.selected_index else (80,80,100)
            pygame.draw.rect(surface, color, r)
            pygame.draw.rect(surface, (200,200,210), r, 2)
            
            if item['image']:
                ir = item['image'].get_rect(center=r.center)
                surface.blit(item['image'], ir)
            
            nt = self.font.render(item['name'], True, (245,245,245))
            nr = nt.get_rect(centerx=r.centerx, top=r.bottom+6)
            surface.blit(nt, nr)
        
        if self.items:
            ht = self.font.render("enter查看详情/shift返回", True, (220,220,220))
            surface.blit(ht, (self.x + 25, self.y + self.height - 35))