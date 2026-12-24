# -*- coding: utf-8 -*-
import pygame
import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
sys.path.append(project_root)
FONT_PATH = os.path.join("assets", "fonts", "京華老宋体v3.0.ttf")
try:
    from src.core.player import Player
    from src.core.entities import Obstacle, Decoration, SpecialItem
    from src.ui.dialog import DialogBox
    from src.ui.inventory import Inventory
    from src.scene.background import Background
except ImportError as e:
    print("无法加载核心模块: %s" % e)
    sys.exit(1)
def eye_open_effect(screen, screen_width, screen_height, background, obstacles, items, decorations, font, text_target_pos):
    """
    纯黑缓慢睁眼效果（完全按你要求）
    1. 先黑屏
    2. 慢慢显示模糊场景
    3. 慢慢黑屏 → 再慢慢显示更清晰的场景
    4. 更快一点黑屏一次
    5. 最后显示完全清晰的正常场景
    6. 第二次黑屏时显示字幕（字体和位置已修改）
    """
    clock = pygame.time.Clock()
    fade_surface = pygame.Surface((screen_width, screen_height))

    # ============= 第一步：初始黑屏 =============
    screen.fill((0, 0, 0))
    pygame.display.flip()
    pygame.time.delay(300)

    # ============= 第二步：慢慢显示模糊场景 =============
    for alpha in range(255, -1, -8):
        fade_surface.set_alpha(alpha)
        screen.fill((0, 0, 0))
        screen.blit(background.image, (background.x, background.y))
        obstacles.draw(screen)
        items.draw(screen)
        decorations.draw(screen)
        screen.blit(fade_surface, (0, 0))
        pygame.display.flip()
        clock.tick(60)
    pygame.time.delay(400)

    # ============= 第三步：慢慢黑屏 =============
    for alpha in range(0, 256, 8):
        fade_surface.set_alpha(alpha)
        screen.fill((0, 0, 0))
        screen.blit(background.image, (background.x, background.y))
        obstacles.draw(screen)
        items.draw(screen)
        decorations.draw(screen)
        screen.blit(fade_surface, (0, 0))
        pygame.display.flip()
        clock.tick(60)

    # ============= 【第二次黑屏 → 显示字幕】（已修改字体和位置）=============
    screen.fill((0, 0, 0))
    subtitle = font.render("……", True, (255, 255, 255))
    screen.blit(subtitle, subtitle.get_rect(center=text_target_pos))
    pygame.display.flip()
    pygame.time.delay(300)

    # ============= 第四步：慢慢显示更清晰的场景 =============
    for alpha in range(255, -1, -6):
        fade_surface.set_alpha(alpha)
        screen.fill((0, 0, 0))
        screen.blit(background.image, (background.x, background.y))
        obstacles.draw(screen)
        items.draw(screen)
        decorations.draw(screen)
        screen.blit(fade_surface, (0, 0))
        pygame.display.flip()
        clock.tick(60)
    pygame.time.delay(300)

    # ============= 第五步：更快一点黑屏 =============
    for alpha in range(0, 256, 10):
        fade_surface.set_alpha(alpha)
        screen.fill((0, 0, 0))
        screen.blit(background.image, (background.x, background.y))
        obstacles.draw(screen)
        items.draw(screen)
        decorations.draw(screen)
        screen.blit(fade_surface, (0, 0))
        pygame.display.flip()
        clock.tick(60)
    pygame.time.delay(200)

    # ============= 第六步：显示完全清晰的正常场景 =============
    fade_surface.set_alpha(0)
    screen.fill((0, 0, 0))
    screen.blit(background.image, (background.x, background.y))
    obstacles.draw(screen)
    items.draw(screen)
    decorations.draw(screen)
    screen.blit(fade_surface, (0, 0))
    pygame.display.flip()
    pygame.time.delay(300)

# ================= 主游戏函数 =================
def run(screen=None, screen_width=None, screen_height=None, inventory=None):
    
    pygame.init()
    pygame.mixer.init()
    pygame.key.set_repeat(200, 50)
    
    # ========== 进入新场景：立刻停止雨声 ==========
    pygame.mixer.music.stop()

    screen_info = pygame.display.Info()
    screen_width, screen_height = screen_info.current_w, screen_info.current_h
    if screen is None:
        screen = pygame.display.set_mode((screen_width, screen_height), pygame.NOFRAME | pygame.SCALED)
    pygame.display.set_caption("山行者 - 第三章")
    
    clock = pygame.time.Clock()

    # ========== 加载闹钟音效 ==========
    alarm_sound = None
    try:
        alarm_sound = pygame.mixer.Sound("assets/audio/music/alarm1.mp3")  # 你自己的叮铃铃
        alarm_sound.set_volume(0.8)
    except:
        print("未找到闹钟音效")
    door_sound = None
    try:
    # 把这里改成你的开门音效文件名
        door_sound = pygame.mixer.Sound("assets/audio/music/door1.1.mp3")
        door_sound.set_volume(0.5)  # 音量可调
    except:
        print("未找到开门音效")
    # 2. 加载背景
    bg_path = os.path.join("assets", "images", "environment", "inside3.png")
    background = Background(bg_path, screen_width, screen_height)
    
    bg_original_size = (background.original_image.get_width(), background.original_image.get_height())
    bg_transform = (background.scale, background.scale, background.x, background.y)

    # 3. 初始化 UI
    dialog_box = DialogBox(screen_width, screen_height)
    if inventory is None:
        inventory = Inventory(screen_width, screen_height)
    
    try:
        hint_font = pygame.font.Font("assets/fonts/京華老宋体v3.0.ttf", 36)
    except:
        hint_font = pygame.font.Font(None, 36)

    # 4. 游戏数据
    decoration_data = [
       # ((0, 0), "assets/images/decoration/third/inside3.png"),
    ]
    
    obstacle_data = [
        ((0, 0), "assets/images/obstacle/third/inside3.png"),
        ((0, 0), "assets/images/decoration/third/inside3.png"),
    ]
    
    special_items_data = [
        {
            'id': 'phone',
            'name': '手机',
            'dialog_text': '原来是闹钟一直在响，先把它收起来吧。',
            'dialog_image': 'assets/images/face/sm.png',
            'image_path': 'assets/images/things/third/phone.png',
            'original_pos': (0, 0),
            'description': "一部旧手机"
        },
    ]
    
    door_data = {
        'original_pos': (0, 0),
        'image_path': "assets/images/obstacle/third/dor.png",
        'hint_text': "这扇门需要钥匙才能打开。",
        'hint_image': "assets/images/face/think.png"
    }

    # 5. 创建实体
    decorations = pygame.sprite.Group()
    obstacles = pygame.sprite.Group()
    special_items = pygame.sprite.Group()

    def create_entity(data_list, group, entity_class, is_special=False):
        for item in data_list:
            try:
                if is_special:
                    ent = entity_class(
                        original_bg_size=bg_original_size,
                        original_pos=item['original_pos'],
                        image_path=item['image_path'],
                        bg_transform=bg_transform,
                        item_data=item
                    )
                else:
                    pos, path = item
                    ent = entity_class(
                        original_bg_size=bg_original_size,
                        original_pos=pos,
                        image_path=path,
                        bg_transform=bg_transform
                    )
                group.add(ent)
            except Exception as e:
                print(f"加载实体出错: {e}")

    create_entity(decoration_data, decorations, Decoration)
    create_entity(obstacle_data, obstacles, Obstacle)
    create_entity(special_items_data, special_items, SpecialItem, is_special=True)
    
    door_sprite = Obstacle(
        original_bg_size=bg_original_size,
        original_pos=door_data['original_pos'],
        image_path=door_data['image_path'],
        bg_transform=bg_transform
    )
    obstacles.add(door_sprite)
    door_mask = pygame.mask.from_surface(door_sprite.image)

    # 6. 玩家

    player = Player(
        screen_width // 2, 
        screen_height // 1.5, 
        background.mask, 
        background.x, 
        background.y,
        screen_width,
        screen_height
    )
    player.set_walk_sound(os.path.join("assets", "audio","music" ,"walk.mp3"), volume=0.4)

    # 7. 状态
    running = True
    story_flags = {
        'has_key': True,
        'door_open': False,
        'showed_thirst_tip': False,
        'has_phone': False  # ✅ 新增【是否已拾取手机】全局状态
    }
    
    show_door_hint = False
    door_triggered = False
    phone_tip_triggered = False  # ✅ 新增【手机提示防重复】独立标记
    show_player = False

    # ========== 音效控制标记 ==========
    alarm_playing = False

    def unlock_player():
        nonlocal door_triggered, phone_tip_triggered, show_player
        player.movement_locked = False
        door_triggered = False
        phone_tip_triggered = False  # ✅ 关闭对话框后自动重置手机提示
        show_player = True

    def check_door_collision(p, d_sprite, d_mask):
        offset_x = p.hitbox.x - d_sprite.rect.x 
        offset_y = p.hitbox.y - d_sprite.rect.y 
        return d_mask.overlap(p.mask, (offset_x, offset_y)) is not None

    # ===================== 开场动画 =====================
    screen.fill((0,0,0))
    screen.blit(background.image, (background.x, background.y))
    obstacles.draw(screen)
    special_items.draw(screen)
    decorations.draw(screen)
    pygame.display.flip()

    overlay = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
    text_target_pos = (screen_width//2, screen_height//2 + 150)
    typing_speed = 85
    try:
        font = pygame.font.Font("assets/fonts/京華老宋体v3.0.ttf", 38)
    except:
        font = pygame.font.Font(None, 38)

    eye_open_effect(screen, screen_width, screen_height, background, obstacles, special_items, decorations, font, text_target_pos)

    # ===================== 第一段台词：呼———— =====================
    text_first = "呼————"
    current_text = ""
    index = 0
    last_time = pygame.time.get_ticks()

    # ========== 这里开始：滴答 & 梦境音 缓慢淡出 ==========
    for ch in range(2):
        pygame.mixer.Channel(2).set_volume(0.5 - ch*0.25)
        pygame.mixer.Channel(3).set_volume(0.5 - ch*0.25)
        pygame.time.delay(300)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        if index < len(text_first):
            now = pygame.time.get_ticks()
            if now - last_time > typing_speed:
                current_text = text_first[:index+1]
                index += 1
                last_time = now
        else:
            pygame.time.delay(1000)
            break

        screen.fill((0, 0, 0))
        screen.blit(background.image, (background.x, background.y))
        obstacles.draw(screen)
        special_items.draw(screen)
        decorations.draw(screen)
        overlay.fill((0, 0, 0, 210))
        screen.blit(overlay, (0, 0))
        txt_surface = font.render(current_text, True, (230, 230, 230))
        txt_rect = txt_surface.get_rect(center=text_target_pos)
        screen.blit(txt_surface, txt_rect)

        pygame.display.flip()
        clock.tick(60)

    screen.fill((0, 0, 0))
    screen.blit(background.image, (background.x, background.y))
    obstacles.draw(screen)
    special_items.draw(screen)
    decorations.draw(screen)
    overlay.fill((0, 0, 0, 210))
    screen.blit(overlay, (0, 0))
    pygame.display.flip()
    pygame.time.delay(400)

    # ===================== 第二段台词 =====================
    text_second = "怎么又在白天睡着了，还是这个梦。"
    current_text = ""
    index = 0
    last_time = pygame.time.get_ticks()

    # ========== 继续淡出到几乎听不见 ==========
    pygame.mixer.Channel(2).set_volume(0.2)
    pygame.mixer.Channel(3).set_volume(0.2)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        if index < len(text_second):
            now = pygame.time.get_ticks()
            if now - last_time > typing_speed:
                current_text = text_second[:index+1]
                index += 1
                last_time = now
        else:
            pygame.time.delay(1400)
            break

        screen.fill((0, 0, 0))
        screen.blit(background.image, (background.x, background.y))
        obstacles.draw(screen)
        special_items.draw(screen)
        decorations.draw(screen)
        overlay.fill((0, 0, 0, 210))
        screen.blit(overlay, (0, 0))
        txt_surface = font.render(current_text, True, (230, 230, 230))
        txt_rect = txt_surface.get_rect(center=text_target_pos)
        screen.blit(txt_surface, txt_rect)

        pygame.display.flip()
        clock.tick(60)

    # ===================== 台词结束：彻底停掉所有梦境声音 =====================
    pygame.mixer.Channel(2).stop()   # 滴答
    pygame.mixer.Channel(3).stop()   # 梦境音
    pygame.time.delay(500)           # 留白 0.5 秒

    # ===================== 播放闹钟 =====================
    if alarm_sound:
        alarm_sound.play(-1)
        alarm_playing = True

    show_player = True

    # ================= 主循环 =================
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if dialog_box.active:
                if dialog_box.handle_event(event):
                    unlock_player()

                    # ✅ 核心修改：只有拿到手机后，才会显示口渴提示，且只显示一次
                    if not story_flags['showed_thirst_tip'] and story_flags['has_phone']:
                        story_flags['showed_thirst_tip'] = True
                        dialog_box.show(
                            "好口渴，水好像放在客厅了。",
                            "assets/images/face/think.png",
                            on_close=unlock_player,
                            style="dream"
                        )
                continue
            
            if inventory.active:
                inventory.handle_event(event)
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_LSHIFT:
                    inventory.toggle()
                
                # ✅ 核心开门逻辑：先判断手机 → 再判断钥匙 → 最后开门
                elif event.key == pygame.K_SPACE:
                    if show_door_hint and not door_triggered and not phone_tip_triggered:
                        # 优先级1：没拿手机 → 强制提示拿手机
                        if not story_flags['has_phone']:
                            phone_tip_triggered = True
                            dialog_box.show(
                                "还是把手机拿上吧，万一有什么事呢。",
                                "assets/images/face/think.png",
                                on_close=unlock_player,
                                style="dream"
                            )
                        # 优先级2：拿了手机但没钥匙 → 显示原钥匙提示
                        elif not story_flags['has_key']:
                            door_triggered = True
                            dialog_box.show(
                                door_data['hint_text'],
                                door_data['hint_image'],
                                on_close=unlock_player,
                                style="dream"
                            )
                        # 优先级3：手机和钥匙都有 → 正常开门
                        else:
                            door_triggered = True
                            story_flags['door_open'] = True
                            if door_sound:
                                door_sound.play()
                            dialog_box.show(
                                "门开了，后面是一条长长的走廊...",
                                door_data['hint_image'],
                                on_close=unlock_player,
                                style="dream"
                            )

        is_locked = dialog_box.active or inventory.active
        player.movement_locked = is_locked
        player.update(obstacles)
        inventory.update()

        # 手机震动
        for item in special_items:
            if item.item_data['id'] == 'phone':
                if not hasattr(item, 'original_x'):
                    item.original_x = item.rect.x
                    item.original_y = item.rect.y
                item.rect.x = item.original_x + pygame.time.get_ticks() % 4 - 2
                item.rect.y = item.original_y + pygame.time.get_ticks() % 4 - 2

        # 捡到手机 → 关闭闹钟 + 标记已拾取
        for item in special_items:
            if player.hitbox.colliderect(item.hitbox) and not is_locked:
                dialog_box.show(
                    item.item_data['dialog_text'],
                    item.item_data['dialog_image'],
                    on_close=unlock_player,
                    style="dream"
                )
                inventory.add_item(
                    item.item_data['id'],
                    item.item_data['image_path'],
                    item.item_data['name']
                )
                # ✅ 拾取手机时更新全局状态
                if item.item_data['id'] == 'phone':
                    story_flags['has_phone'] = True
                # 关掉闹钟
                if alarm_sound:
                    alarm_sound.stop()
                item.kill()
                break

        # 门
        show_door_hint = False
        if not story_flags['door_open'] and not is_locked:
            if check_door_collision(player, door_sprite, door_mask):
                show_door_hint = True
            else:
                door_triggered = False
                phone_tip_triggered = False  # ✅ 离开门区域自动重置所有提示标记
        
        # 跳转场景
        if story_flags['door_open'] and not dialog_box.active and not is_locked:
             if check_door_collision(player, door_sprite, door_mask):
                try:
                    from src.scenes.sec import ground as sec_ground
                    sec_ground.run(screen, screen_width, screen_height, player, inventory, story_flags)
                    running = False
                except ImportError as e:
                    print(f"无法加载下一场景: {e}")
                    story_flags['door_open'] = False

        # 绘制
        screen.fill((0, 0, 0))
        screen.blit(background.image, (background.x, background.y))
        obstacles.draw(screen)
        special_items.draw(screen)
        
        if show_player:
            screen.blit(player.image, player.rect)
        
        decorations.draw(screen)
        dialog_box.draw(screen)
        inventory.draw(screen)
        
        if show_door_hint:
            txt = hint_font.render("按空格开门", True, (0, 255, 0))
            screen.blit(txt, (screen_width//2 - txt.get_width()//2, screen_height - 50))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    run()