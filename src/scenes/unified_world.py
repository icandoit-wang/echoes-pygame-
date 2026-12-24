# -*- coding: utf-8 -*-
# src/scenes/unified_world.py
import pygame, sys, os, math, random
from enum import Enum
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(current_dir))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
try:
    from src.core.player import Player, Direction
    from src.core.entities import Obstacle, Decoration, SpecialItem
    from src.core.puzzle import ClockPuzzle
    from src.ui.dialog import DialogBox
    from src.ui.inventory import Inventory
    from src.scene.background import Background
    from src.utils.tools import load_image_safe, scale_image
except ImportError as e:
    print(f"无法加载核心模块: {e}")
    sys.exit(1)
from src.core.camera import Camera


def show_ending_one(screen, screen_width, screen_height):
    try:
        from src.scenes.fir_copy.ending_one import run_ending
        run_ending(screen, (screen_width, screen_height))
    except ImportError as e:
        print(f"无法加载结局模块: {e}")
        font = pygame.font.Font(None, 100)
        screen.fill((50, 0, 0))
        text = font.render("结局一", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=(screen_width//2, screen_height//2)))
        pygame.display.flip()
        pygame.time.delay(3000)

def run(screen=None, screen_width=None, screen_height=None, inventory=None):
    pygame.init()
    # 初始化音频 mixer（必须提前初始化）
    pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=4096)
    
    if screen is None:
        screen_info = pygame.info.Info()
        screen_width, screen_height = screen_info.current_w, screen_info.current_h
        screen = pygame.display.set_mode((screen_width, screen_height), pygame.NOFRAME | pygame.SCALED)
    pygame.display.set_caption("山行记")
    clock = pygame.time.Clock()

    # UI组件初始化
    dialog_box = DialogBox(screen_width, screen_height)
    if inventory is None:
        inventory = Inventory(screen_width, screen_height)

    # 提示字体
    from pathlib import Path
    FONT_HINT = "assets/fonts/京華老宋体v3.0.ttf"
    try:
        hint_font = pygame.font.Font(str(FONT_HINT), 36)
        # 警告文字字体（更大）
        warning_font = pygame.font.Font(str(FONT_HINT), 60)
    except:
        hint_font = pygame.font.Font(None, 36)
        warning_font = pygame.font.Font(None, 60)

    # 按键重复设置（关闭长按重复，彻底避免按键误触发）
 #   pygame.key.set_repeat(0)
    try:
        pygame.key.stop_text_input()
    except AttributeError:
        pass

    # ===================== 加载双背景 =====================
    bg1_path = os.path.join("assets", "images", "environment", "inside1.png")
    background1 = Background(bg1_path, screen_width, screen_height)

    bg2_path = os.path.join("assets", "images", "environment", "inside2.png")
    background2 = Background(bg2_path, screen_width, screen_height)
    # ===================== 【新增】加载底图（背景图）=====================
    bg1_bg_path = os.path.join("assets", "images", "environment", "inside1_bg.png")
    bg2_bg_path = os.path.join("assets", "images", "environment", "inside2_bg.png")
    bg1_background_raw = pygame.image.load(bg1_bg_path).convert()
    bg2_background_raw = pygame.image.load(bg2_bg_path).convert()
    bg1_background = pygame.transform.scale(bg1_background_raw, (screen_width, screen_height))
    bg2_background = pygame.transform.scale(bg2_background_raw, (screen_width, screen_height))
    # ===================== 世界尺寸 =====================
    scene_h = int(background1.original_image.get_height() * background1.scale)
    scene_w = int(background1.original_image.get_width() * background1.scale)
    WORLD_W = scene_w
    WORLD_H = scene_h * 2
    OFFSET_SCENE_2 = (0, 0)         
    OFFSET_SCENE_1 = (0, scene_h)   
    camera = Camera(WORLD_W, WORLD_H, screen_width, screen_height)
    # ====================== 音频系统（清醒梦+时代记忆版）======================
    # 1. 怀旧BGM（80/90年代轻音乐，一开始平静）
    nostalgic_bgm_path = "assets/audio/music/背.mp3"
    if os.path.exists(nostalgic_bgm_path):
        pygame.mixer.music.load(nostalgic_bgm_path)
        pygame.mixer.music.set_volume(0.2)  # 你可以在这里固定一个你觉得舒服的音量
        pygame.mixer.music.play(-1) 
    # 2. 时钟滴答音效 (循环，越来越快、越来越响)
    tick_sound = None
    tick_channel = pygame.mixer.Channel(2)
    tick_volume = 0.0
    tick_interval = 1200
    tick_timer = 0
    min_tick_interval = 200
    tick_path = "assets/audio/music/heart2.mp3"
    if os.path.exists(tick_path):
        tick_sound = pygame.mixer.Sound(tick_path)
        tick_channel.set_volume(tick_volume)

    # 3. 耳鸣/空灵高频音效（清醒梦诡异核心）
    tinnitus_sound = None
    tinnitus_channel = pygame.mixer.Channel(3)
    tinnitus_volume = 0.0
    tinnitus_started = False
    # 【新增】记录黑屏次数，用于控制等级
    flash_level = 0 
    tinnitus_path = "assets/audio/music/think.mp3"
    if os.path.exists(tinnitus_path):
        tinnitus_sound = pygame.mixer.Sound(tinnitus_path)
        tinnitus_channel.set_volume(tinnitus_volume)

    # 4. 雨声音量（一开始作为白噪音，后面慢慢压低）
    current_rain_vol = 0.3
    rain_fade_speed = 0.008
    target_rain_vol = 0.0
    rain_path = "assets/audio/music/rain.mp3"
    rain_channel = pygame.mixer.Channel(4)
    if os.path.exists(rain_path):
        rain_sound = pygame.mixer.Sound(rain_path)
        rain_channel.set_volume(current_rain_vol)
        rain_channel.play(-1)

    # ===================== 辅助函数 =====================
    def safe_apply_offset(entity, offset_x, offset_y):
        entity.rect.x += offset_x
        entity.rect.y += offset_y
        if hasattr(entity, 'hitbox') and entity.hitbox is not None:
            entity.hitbox.x += offset_x
            entity.hitbox.y += offset_y
        if hasattr(entity, 'interact_area') and entity.interact_area is not None:
            entity.interact_area.x += offset_x
            entity.interact_area.y += offset_y

    def create_entities_from_data(data_list, offset_x, offset_y, entity_class, bg, is_special_item=False):
        group = pygame.sprite.Group()
        for item in data_list:
            try:
                if is_special_item:
                    entity = entity_class(
                        original_bg_size=(bg.original_image.get_width(), bg.original_image.get_height()),
                        original_pos=item['original_pos'],
                        image_path=item['image_path'],
                        bg_transform=(bg.scale, bg.scale, bg.x, bg.y),
                        item_data=item
                    )
                else:
                    pos, path = item
                    entity = entity_class(
                        original_bg_size=(bg.original_image.get_width(), bg.original_image.get_height()),
                        original_pos=pos,
                        image_path=path,
                        bg_transform=(bg.scale, bg.scale, bg.x, bg.y)
                    )
                safe_apply_offset(entity, offset_x, offset_y)
                group.add(entity)
            except Exception as e:
                print(f"跳过加载实体: {e}")
        return group

    # ===================== 场景数据 =====================
    # 场景2（上方，使用 background2）
    deco_data_2 = [
        ((0, 0), "assets/images/decoration/second/inside2.png"),
         ((0, 0), "assets/images/obstacle/second/green.png")    
    ]
    obs_data_2 = [
        ((0, 0), "assets/images/obstacle/second/ba.png"),
        ((0, 0), "assets/images/obstacle/second/desk.png"),
        ((0, 0), "assets/images/obstacle/second/feng.png"),
        ((0, 0), "assets/images/obstacle/second/guizi.png"),
        ((0, 0), "assets/images/obstacle/second/inside2.png"),
        ((0, 0), "assets/images/obstacle/second/pushan.png"),
        ((0, 0), "assets/images/obstacle/second/weilan.png"),
        ((0, 0), "assets/images/obstacle/second/zhuozi.png")
    ]
    items_data_2 = [
        {
            'id': '蒲扇', 'name': '蒲扇',
            'dialog_text': '扇风很凉快，总觉得打人也很痛。',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/second/pushan.png',
            'original_pos': (0, 0), 'description': "蒲扇"
        },
        {
            'id': '磁带', 'name': '磁带',
            'dialog_text': '两盒旧磁带，里的黑色磁条都松了，像被人扯断过。',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/second/cd.png',
            'original_pos': (0, 0), 'description': "磁带"
        },
        {
            'id': '二八大杠', 'name': '二八大杠',
            'dialog_text': '老式二八自行车，锈迹斑斑。好像有人曾骑着它风雨兼程，才有了现在这个房间。',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/second/bicycle.png',
            'original_pos': (0, 0), 'description': "二八大杠"
        }
        
    ]
    door_data_2 = {'original_pos': (0, 0), 'image_path': "assets/images/obstacle/second/dor.png", 'hint_text': "同样的问题，需要钥匙", 'hint_image': "assets/images/face/think.png"}
    clock_data_2 = {'original_pos': (0, 0), 'image_path': "assets/images/obstacle/second/clock.png", 'password': "9798"}

    # 场景1（下方，使用 background1）
    deco_data_1 = [
        ((0, 0), "assets/images/decoration/first/1.png"),
        ((0, 0), "assets/images/decoration/first/4.png"),
        ((0, 0), "assets/images/decoration/first/6.png"),
        ((0, 0), "assets/images/decoration/first/2.png"),
        ((0, 0), "assets/images/decoration/first/11.png")
    ]
    obs_data_1 = [
        ((0, 0), "assets/images/obstacle/first/3.png"),
        ((0, 0), "assets/images/obstacle/first/5.png"),
        ((0, 0), "assets/images/obstacle/first/6.png"),
        ((0, 0), "assets/images/obstacle/first/8.png"),
        ((0, 0), "assets/images/obstacle/first/9.png"),
        ((0, 0), "assets/images/obstacle/first/10.png"),
        ((0, 0), "assets/images/obstacle/first/block.png"),
        ((0, 0), "assets/images/obstacle/first/2.png")
    ]
    items_data_1 = [
        {
            'id': '粮票', 'name': '粮票',
            'dialog_text': '这是粮票…… 看上去是八十年代的东西.饿肚子的恐惧、排队的慌张，连活下去都要小心翼翼的滋味……',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/first/2.png',
            'original_pos': (0, 0), 'description': "粮票"
        },
        {
            'id': '床单', 'name': '床单',
            'dialog_text': '这床单好旧，上面绣着…………国营棉麻纺。好像……几十年里，有好几辈人都盖过它，一代又一代。',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/first/1.png',
            'original_pos': (0, 0), 'description': "床单"
        },
        {
            'id': '搪瓷缸', 'name': '搪瓷缸',
            'dialog_text': '这个瓷缸……不知道为什么，我总觉得所有怪事都是从它开始的。好像一切的起点，都是这一只缸、一场梦、一条走不出去的循环。',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/first/3.png',
            'original_pos': (0, 0), 'description': "搪瓷缸"
        }
    ]
    door_data_1 = {'original_pos': (0, 0), 'image_path': "assets/images/obstacle/first/dor.png", 'hint_text': "需要钥匙", 'hint_image': "assets/images/face/think.png"}
    clock_data_1 = {'original_pos': (0, 0), 'image_path': "assets/images/obstacle/first/clock.png", 'password': "8419"}
    

    # ===================== 生成实体（分别使用 background1 / background2）=====================
    decorations = pygame.sprite.Group()
    obstacles = pygame.sprite.Group()
    special_items = pygame.sprite.Group()
    doors = pygame.sprite.Group()
    # 房间2（上方）：用 background2
    decos_2 = create_entities_from_data(deco_data_2, *OFFSET_SCENE_2, Decoration, background2)
    obs_2 = create_entities_from_data(obs_data_2, *OFFSET_SCENE_2, Obstacle, background2)
    items_2 = create_entities_from_data(items_data_2, *OFFSET_SCENE_2, SpecialItem, background2, is_special_item=True)

    door_sprite_2 = Obstacle(
        original_bg_size=(background2.original_image.get_width(), background2.original_image.get_height()),
        original_pos=door_data_2['original_pos'],
        image_path=door_data_2['image_path'],
        bg_transform=(background2.scale, background2.scale, background2.x, background2.y)
    )
    safe_apply_offset(door_sprite_2, *OFFSET_SCENE_2)
    doors.add(door_sprite_2)
    obs_2.add(door_sprite_2)
   
    door_mask_2 = pygame.mask.from_surface(door_sprite_2.image)
    clock_puzzle_2 = ClockPuzzle(
        original_bg_size=(background2.original_image.get_width(), background2.original_image.get_height()),
        original_pos=clock_data_2['original_pos'],
        image_path=clock_data_2['image_path'],
        bg_transform=(background2.scale, background2.scale, background2.x, background2.y),
        correct_password=clock_data_2['password']
    )
    safe_apply_offset(clock_puzzle_2, *OFFSET_SCENE_2)
    obs_2.add(clock_puzzle_2)

    decorations.add(decos_2)
    obstacles.add(obs_2)
    special_items.add(items_2)

    # 房间1（下方）：用 background1
    decos_1 = create_entities_from_data(deco_data_1, *OFFSET_SCENE_1, Decoration, background1)
    obs_1 = create_entities_from_data(obs_data_1, *OFFSET_SCENE_1, Obstacle, background1)
    items_1 = create_entities_from_data(items_data_1, *OFFSET_SCENE_1, SpecialItem, background1, is_special_item=True)

    door_sprite_1 = Obstacle(
        original_bg_size=(background1.original_image.get_width(), background1.original_image.get_height()),
        original_pos=door_data_1['original_pos'],
        image_path=door_data_1['image_path'],
        bg_transform=(background1.scale, background1.scale, background1.x, background1.y)
    )
    safe_apply_offset(door_sprite_1, *OFFSET_SCENE_1)
    doors.add(door_sprite_1)
    obs_1.add(door_sprite_1)
    door_mask_1 = pygame.mask.from_surface(door_sprite_1.image)
    clock_puzzle_1 = ClockPuzzle(
        original_bg_size=(background1.original_image.get_width(), background1.original_image.get_height()),
        original_pos=clock_data_1['original_pos'],
        image_path=clock_data_1['image_path'],
        bg_transform=(background1.scale, background1.scale, background1.x, background1.y),
        correct_password=clock_data_1['password']
    )
    safe_apply_offset(clock_puzzle_1, *OFFSET_SCENE_1)
    obs_1.add(clock_puzzle_1)

    decorations.add(decos_1)
    obstacles.add(obs_1)
    special_items.add(items_1)

    # ===================== 玩家：动态切换碰撞背景 =====================
  
    player = Player(
        screen_width * 0.7,
        OFFSET_SCENE_1[1] + screen_height * 0.88,
        background1.mask,
        background1.x,
        background1.y,
        screen_width,
        screen_height,
    )
    player.change_skin("default")
    player.scene_h = scene_h
    player.last_position = player.rect.topleft

    # ===================== 游戏状态（彻底分离两个门的标志）=====================
    show_outlines = False
    story_flags = {
        'has_key_1': False, 
        'has_key_2': False, 
        'used_key': False, 
        'door_1_open': False, 
        'door_2_open': False
    }
    door_closed_triggered = False
    pending_clock_activation = False
    clock_collision_triggered = False
    show_clock_hint = False
    
    # 【核心修复】两个门完全独立的标志，彻底避免冲突
    show_door1_hint = False
    show_door2_hint = False
    door1_triggered = False
    door2_triggered = False

    # 闪屏状态（修改：调整节奏，配合清醒梦）
    flash_state = {
        'last_flash_time': pygame.time.get_ticks(),
        'flash_interval': 60 * 1000,  # 第一次警告60秒出现，给足平静时间
        'flash_duration': 0,
        'max_flash_duration': 30,
        'flash_alpha': 50,
        'min_interval': 1000,
        'flash_acceleration': 0.88,  # 变频繁的速度稍慢，更像梦境
        'black_alpha': 0,
        'max_alpha': 255
    }

    # ====================== 新增：第一次警告提示状态 ======================
    first_warning_triggered = False  # 是否触发第一次警告
    warning_show_time = 0            # 警告显示时长
    warning_duration = 120           # 警告文字显示帧数（2秒）

    def unlock_player_only():
        nonlocal door1_triggered, door2_triggered, clock_collision_triggered
        player.movement_locked = False
        # 【核心修复】对话框关闭后，重置所有交互标志，避免卡死
        door1_triggered = False
        door2_triggered = False
        clock_collision_triggered = False

    def activate_clock_puzzle(clock_puzzle):
        nonlocal pending_clock_activation, clock_collision_triggered
        if not clock_puzzle.solved and not clock_puzzle.active :
            clock_puzzle.active = True
            pending_clock_activation = False
            clock_collision_triggered = False
        player.movement_locked = False

    def check_door_collision(player, door_sprite, door_mask):
        offset_x = player.hitbox.x - door_sprite.rect.x
        offset_y = player.hitbox.y - door_sprite.rect.y
        return door_mask.overlap(player.mask, (offset_x, offset_y)) is not None

    # ===================== 主循环 =====================
    running = True
    while running:
        dt = clock.tick(60) / 1000
        current_time = pygame.time.get_ticks()

        # 2. 滴答音效（随黑屏等级变快/响，平时保持稳定）
        if flash_level >= 2 and tick_sound:
            # 根据等级计算当前速度和音量
            actual_level = max(0, flash_level - 1) 
            current_tick_interval = max(350, 1200 - (actual_level * 90)) # 每次黑屏间隔减少120ms
            current_tick_vol = min(0.7, 0.05 + (actual_level * 0.12))     # 每次黑屏音量增加
            
            if current_time - tick_timer >= current_tick_interval:
                    tick_timer = current_time
                    tick_channel.set_volume(current_tick_vol)
                    tick_channel.play(tick_sound)
                    
                

        # ===================== 自动切换当前房间的碰撞mask =====================
        transition_gap = 30 
        if player.rect.centery < scene_h:
            current_bg = background2
            actual_offset_y = current_bg.y + 0
        else:
            current_bg = background1
            actual_offset_y = current_bg.y + scene_h
        if not hasattr(player, 'boundary_jumped'):
            player.boundary_jumped = False 
        near_boundary = (scene_h - transition_gap < player.rect.centery < scene_h + transition_gap)
        keys = pygame.key.get_pressed()
        is_pressing_up = keys[pygame.K_UP] or keys[pygame.K_w]

# 核心逻辑：只有【没跳过+在边界里+按住上】，才跳一次
        if near_boundary and is_pressing_up and not player.boundary_jumped:
    # 一次性跳30像素，刚好越过边界
            player.rect.y -= 100
            if hasattr(player, 'hitbox'):
                player.hitbox.y -= 100
            player.boundary_jumped = True  # 跳完立刻锁上，绝对不会再跳第二次

            if not dialog_box.active:  # 防止重复弹出
                dialog_box.show(
                "谁推我一把（疑惑）",  # 你要的文字
                "assets/images/face/smile.png",  # 疑惑表情
                on_close=unlock_player_only,
                style="normal"
            )
# 离开边界后，自动解锁，下次碰到还能正常跳
        if not near_boundary:
            player.boundary_jumped = False

        player.scaled_bg_mask = current_bg.mask
        player.bg_offset_x = current_bg.x
        player.bg_offset_y = actual_offset_y  

        # ===================== 【核心修复】事件循环统一处理所有按键，彻底避免重复触发 =====================
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # 对话框激活时，只处理对话框的按键，完全屏蔽其他交互
            if dialog_box.active:
                if dialog_box.handle_event(event):
                    unlock_player_only()
                continue

            if inventory.active:
                inventory.handle_event(event)
                continue

            active_clock = None
            if clock_puzzle_1.active:
                active_clock = clock_puzzle_1
            elif clock_puzzle_2.active:
                active_clock = clock_puzzle_2

            if active_clock:
                active_clock.handle_event(event)
                if not active_clock.active:
                    player.movement_locked = False
                    show_clock_hint = False
                    if active_clock.solved:
                        # ===================== 修改：区分两个时钟掉钥匙 =====================
                        is_clock_1 = (active_clock == clock_puzzle_1)
                        is_clock_2 = (active_clock == clock_puzzle_2)
                        
                        # 楼下时钟掉钥匙1
                        if is_clock_1 and not story_flags.get('has_key_1', False):
                            key_item_data_1 = {
                                'id': 'key_1', 'name': '旧铜钥匙',
                                'dialog_text': '掉出一把锈迹斑斑的旧铜钥匙。',
                                'dialog_image': 'assets/images/face/surprise.png',
                                'image_path': 'assets/images/things/key.png',
                                'original_pos': (screen_width//2, screen_height//2),
                                'description': "80年代旧铜钥匙"
                            }
                            key_item = SpecialItem(
                                original_bg_size=(current_bg.original_image.get_width(), current_bg.original_image.get_height()),
                                original_pos=(0, 0),
                                image_path=key_item_data_1['image_path'],
                                bg_transform=(current_bg.scale, current_bg.scale, current_bg.x, current_bg.y),
                                item_data=key_item_data_1
                            )
                            offset_y = scene_h
                            key_item.rect.y += offset_y
                            if hasattr(key_item, 'hitbox'):
                                key_item.hitbox.y += offset_y
                            key_item.rect.centerx = active_clock.hitbox.centerx
                            key_item.rect.top = active_clock.hitbox.bottom + 10
                            if hasattr(key_item, 'hitbox'):
                                key_item.hitbox.center = key_item.rect.center
                            special_items.add(key_item)
                        
                        # 楼上时钟掉钥匙2
                        if is_clock_2 and not story_flags.get('has_key_2', False):
                            key_item_data_2 = {
                                'id': 'key_2', 'name': '镀铬钥匙',
                                'dialog_text': '掉出来一把钥匙。',
                                'dialog_image': 'assets/images/face/surprise.png',
                                'image_path': 'assets/images/things/key.png',
                                'original_pos': (screen_width//2, screen_height//2),
                                'description': "90年代镀铬钥匙"
                            }
                            key_item = SpecialItem(
                                original_bg_size=(current_bg.original_image.get_width(), current_bg.original_image.get_height()),
                                original_pos=(0, 0),
                                image_path=key_item_data_2['image_path'],
                                bg_transform=(current_bg.scale, current_bg.scale, current_bg.x, current_bg.y),
                                item_data=key_item_data_2
                            )
                            offset_y = 0
                            key_item.rect.y += offset_y
                            if hasattr(key_item, 'hitbox'):
                                key_item.hitbox.y += offset_y
                            key_item.rect.centerx = active_clock.hitbox.centerx
                            key_item.rect.top = active_clock.hitbox.bottom + 10
                            if hasattr(key_item, 'hitbox'):
                                key_item.hitbox.center = key_item.rect.center
                            special_items.add(key_item)
                continue

            # 【核心修复】所有单次交互，统一在KEYDOWN事件里处理，按一次只触发一次
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    clock_puzzle_1.active = False
                    clock_puzzle_2.active = False
                    player.movement_locked = False
                    running = False
                elif event.key == pygame.K_o:
                    show_outlines = not show_outlines
                elif event.key == pygame.K_LSHIFT:
                    inventory.toggle()
                
                # 【核心修复】空格开门交互，只在按下瞬间触发，彻底避免重复弹出
                elif event.key == pygame.K_SPACE:
                    # 门1交互（楼下80年代）
                    if not story_flags.get('door_1_open', False) and show_door1_hint and not door1_triggered:
                        door1_triggered = True
                        if not story_flags.get('has_key_1', False):
                            style = "normal"
                            dialog_box.show(
                                door_data_1['hint_text'],
                                door_data_1['hint_image'],
                                on_close=unlock_player_only,
                                style=style
                            )
                        else:
                            story_flags['door_1_open'] = True
                            if door_sprite_1 in obstacles:
                                obstacles.remove(door_sprite_1)
                            style = "normal"
                            dialog_box.show(
                                "门开了，可以直接走过去了", 
                                door_data_1['hint_image'],
                                on_close=unlock_player_only,
                                style=style
                            )
                    
                    # 门2交互（楼上90年代）
                    elif not story_flags.get('door_2_open', False) and show_door2_hint and not door2_triggered:
                        door2_triggered = True
                        if not story_flags.get('has_key_2', False):
                            style = "gray"
                            dialog_box.show(
                                door_data_2['hint_text'],
                                door_data_2['hint_image'],
                                on_close=unlock_player_only,
                                style=style
                            )
                        else:
                            story_flags['door_2_open'] = True
                            if door_sprite_2 in obstacles:
                                obstacles.remove(door_sprite_2)
                            style = "gray"
                            dialog_box.show(
                                "门开了，后面是一条长长的走廊……", 
                                door_data_2['hint_image'],
                                on_close=unlock_player_only,
                                style=style
                            )
                    
                    # 时钟交互
                    elif show_clock_hint and not clock_collision_triggered:
                        current_clock = clock_puzzle_1 if player.rect.centery >= scene_h else clock_puzzle_2
                        if current_clock and not current_clock.solved and not current_clock.active and not current_clock.active:
                            clock_collision_triggered = True
                            show_clock_hint = False
                            style = "normal" if player.rect.centery >= scene_h else "gray"
                            if player.rect.centery >= scene_h:
                                hint_text = "照片后面有个机关，似乎是要拨对什么数字(可以打开书包看已有线索，按Shift打开)"
                            else:
                                hint_text = "电视机柜下藏着个密码锁，要输四个数。(可以打开书包看已有线索，按Shift打开)"
                            dialog_box.show(
                                hint_text,
                                "assets/images/face/think.png",
                                on_close=lambda: activate_clock_puzzle(current_clock),
                                style=style
                            )

        # 锁定状态
        is_locked = dialog_box.active or inventory.active or clock_puzzle_1.active or clock_puzzle_2.active
        player.movement_locked = is_locked
        player.last_position = player.rect.topleft
        player.camera = camera
        player.update(obstacles)
        camera.update(player.rect)

        # ===================== 【核心修复】只检测是否在交互区，不处理按键，彻底分离逻辑 =====================
        # 门1交互区检测
        show_door1_hint = False
        if not story_flags.get('door_1_open', False) and not is_locked:
            interact_w = int(door_sprite_1.hitbox.width * 0.8)
            interact_h = int(door_sprite_1.hitbox.height * 0.8)
            door_interact_zone_1 = door_sprite_1.hitbox.inflate(interact_w, interact_h)
            if player.rect.colliderect(door_interact_zone_1):
                show_door1_hint = True
            else:
                door1_triggered = False

        # 门2交互区检测
        show_door2_hint = False
        if not story_flags.get('door_2_open', False) and not is_locked:
            interact_w2 = int(door_sprite_2.hitbox.width * 0.8)
            interact_h2 = int(door_sprite_2.hitbox.height * 0.8)
            door_interact_zone_2 = door_sprite_2.hitbox.inflate(interact_w2, interact_h2)
            if player.rect.colliderect(door_interact_zone_2):
                show_door2_hint = True
            else:
                door2_triggered = False

        # 时钟交互区检测
        show_clock_hint = False
        current_clock = clock_puzzle_1 if player.rect.centery >= scene_h else clock_puzzle_2
        if current_clock and not current_clock.solved and not dialog_box.active and not current_clock.active and not is_locked:
            if player.rect.colliderect(current_clock.hitbox):
                show_clock_hint = True
            else:
                clock_collision_triggered = False

        # 如果门2已经开了，走到门口就传送
        if story_flags.get('door_2_open', False) and not is_locked:
            
            interact_w2 = int(door_sprite_2.hitbox.width * 0.8)
            interact_h2 = int(door_sprite_2.hitbox.height * 0.8)
            door_interact_zone_2 = door_sprite_2.hitbox.inflate(interact_w2, interact_h2)
            if player.rect.colliderect(door_interact_zone_2):
                # 门开了，直接传送
                fade_alpha = 0
                fade_surface = pygame.Surface((screen_width, screen_height))
                fade_surface.fill((0, 0, 0))
                for _ in range(30):
                    fade_alpha += 8.5
                    if fade_alpha > 255: fade_alpha = 255
                    fade_surface.set_alpha(int(fade_alpha))
                    screen.blit(current_bg.image, (current_bg.x, current_bg.y))
                    screen.blit(player.image, camera.apply(player.rect))
                    screen.blit(fade_surface, (0, 0))
                    pygame.display.flip()
                    clock.tick(60)
                try:
                    obstacles.empty()
                    special_items.empty()
                    decorations.empty()
                    doors.empty()
                    
                    background1 = None
                    background2 = None
                    bg1_background = None
                    bg2_background = None
                    
                    import gc
                    gc.collect()
                     
                    
                    
                    running = False
                    
                    from src.scenes.fir_copy2.ground import run as run_sec
                    run_sec(screen, screen_width, screen_height, inventory)
                    running = False
                except ImportError as e:
                    print(f"加载sec场景失败: {e}")
                    running = False

        # ===================== 修改：物品拾取（区分两把钥匙）=====================
        for item in special_items:
            if player.hitbox.colliderect(item.hitbox) and not is_locked:
                text = item.item_data['dialog_text']
                wrap_text = ""
                count = 0
                for char in text:
                    wrap_text += char
                    count += 1
                    if count >= 27:
                        count = 0
                style = "normal" if player.rect.centery >= scene_h else "gray"
                dialog_box.show(
                    wrap_text,
                    item.item_data['dialog_image'],
                    on_close=unlock_player_only,
                    style=style
                )
                inventory.add_item(
                    item.item_data['id'],
                    item.item_data['image_path'],
                    item.item_data['name']
                )
                # 区分钥匙
                if item.item_data['id'] == 'key_1':
                    story_flags['has_key_1'] = True
                if item.item_data['id'] == 'key_2':
                    story_flags['has_key_2'] = True
                item.kill()
                break

        inventory.update()

        # 底部边界触发
        bottom_threshold = WORLD_H - int(screen_height * 0.05)
        if player.rect.bottom >= bottom_threshold and not door_closed_triggered and not is_locked:
            style = "normal" if player.rect.centery >= scene_h else "gray"
            dialog_box.show("门锁住了",
                            None, 
                            on_close=unlock_player_only,
                            style=style
                            )
            door_closed_triggered = True
        elif player.rect.bottom < bottom_threshold and door_closed_triggered:
            door_closed_triggered = False

        # ===================== 闪屏 + 警告 + 耳鸣音效逻辑 =====================
        current_time = pygame.time.get_ticks()
        if current_time - flash_state['last_flash_time'] > flash_state['flash_interval']:
            flash_state['flash_duration'] = flash_state['max_flash_duration']
            flash_state['last_flash_time'] = current_time
            flash_state['flash_interval'] = max(flash_state['min_interval'], int(flash_state['flash_interval'] * flash_state['flash_acceleration']))
            flash_state['black_alpha'] = min(255, flash_state['black_alpha'] + 25)
            flash_state['flash_alpha'] = min(flash_state['max_alpha'], flash_state['flash_alpha'] + 20)
            
            # 【核心修改】每次黑屏，等级+1
            flash_level += 1
            if flash_level > 8:    # 到8次就封顶，不再涨了
                flash_level = 8

            # 第一次红闪 → 启动耳鸣（从0开始）
            if tinnitus_sound and not tinnitus_started:
                tinnitus_started = True
                tinnitus_channel.play(tinnitus_sound, loops=-1)
                tinnitus_volume = 0.0
                tinnitus_channel.set_volume(tinnitus_volume)

            # 【核心逻辑】根据黑屏等级设置耳鸣音量（每次黑屏才变大）
            if tinnitus_started:
                # 等级1: 0.05, 等级2: 0.12, 等级3: 0.2... 以此类推，上限0.4
                tinnitus_volume = min(0.4, 0.03 + (flash_level * 0.08)) 
                tinnitus_channel.set_volume(tinnitus_volume)

            # ====================== 第一次红闪：显示警告 ======================
            if not first_warning_triggered:
                first_warning_triggered = True
                warning_show_time = warning_duration

            # 触发结局
            if flash_state['black_alpha'] >= 255:
                # 停止所有音效
                if tick_sound:
                    tick_channel.stop()
                if tinnitus_sound:
                    tinnitus_channel.stop()

                pygame.mixer.music.stop()
                show_ending_one(screen, screen_width, screen_height)
                return

        # 警告文字计时（自动消失）
        if warning_show_time > 0:
            warning_show_time -= 1

        # ===================== 绘制 =====================
        screen.fill((0, 0, 0))
        
        if player.rect.centery < scene_h:
            screen.blit(bg2_background, (0, 0))
        else:
            screen.blit(bg1_background, (0, 0))
        screen.blit(background2.image, (background2.x - camera.camera.x, background2.y - camera.camera.y))
        screen.blit(background1.image, (background1.x - camera.camera.x, background1.y - camera.camera.y + scene_h))

        for e in obstacles:
            if camera.camera.colliderect(e.rect):
                screen.blit(e.image, camera.apply(e.rect))
        for e in special_items:
            if camera.camera.colliderect(e.rect):
                screen.blit(e.image, camera.apply(e.rect))

        # 门绘制
        if not story_flags.get('door_1_open', False):
            screen.blit(door_sprite_1.image, camera.apply(door_sprite_1.rect))
        screen.blit(door_sprite_2.image, camera.apply(door_sprite_2.rect))

        screen.blit(player.image, camera.apply(player.rect))

        for e in decorations:
            if camera.camera.colliderect(e.rect):
                screen.blit(e.image, camera.apply(e.rect))

        # 闪屏覆盖
        flash_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        flash_surface.fill((0, 0, 0, flash_state['black_alpha']))
        screen.blit(flash_surface, (0, 0))

        # UI绘制
        dialog_box.draw(screen)
        inventory.draw(screen)

        # 底部提示文字
        if show_clock_hint:
            txt = hint_font.render("按空格查看", True, (255,255,255))
            screen.blit(txt, (screen_width//2 - txt.get_width()//2, screen_height-50))
        elif show_door1_hint or show_door2_hint:
            txt = hint_font.render("按空格开门", True, (0,255,0))
            screen.blit(txt, (screen_width//2 - txt.get_width()//2, screen_height-50))

        if clock_puzzle_1.active:
            clock_puzzle_1.draw(screen)
        if clock_puzzle_2.active:
            clock_puzzle_2.draw(screen)

        # 调试轮廓
        if show_outlines:
            if hasattr(player, 'hitbox'):
                pygame.draw.rect(screen, (255,0,255), camera.apply(player.hitbox), 3)
            for e in obstacles:
                if hasattr(e, 'mask') and e.mask is not None:
                    outline = e.mask.outline()
                    world_outline = []
                    for (x, y) in outline:
                        wx = x + e.rect.x - camera.camera.x
                        wy = y + e.rect.y - camera.camera.y
                        world_outline.append((wx, wy))
                    if len(world_outline) > 1:
                        pygame.draw.lines(screen, (255,0,0), False, world_outline, 2)
            for bg, offset_y in [(background2, 0), (background1, scene_h)]:
                outline = bg.outline_points
                world_outline = []
                for x, y in outline:
                    wx = x + bg.x - camera.camera.x
                    wy = y + bg.y + offset_y - camera.camera.y
                    world_outline.append((wx, wy))
                if len(world_outline) > 1:
                    pygame.draw.lines(screen, (0, 255, 255), False, world_outline, 2)     
            for i in special_items:
                b = i.hitbox if hasattr(i, 'hitbox') else i.rect
                pygame.draw.rect(screen, (255,255,0), camera.apply(b), 2)

            r1 = camera.apply(door_sprite_1.rect)
            pygame.draw.rect(screen, (255, 0, 0), r1, 2)
            r2 = camera.apply(door_sprite_2.rect)
            pygame.draw.rect(screen, (255, 0, 0), r2, 2)
        
        # ====================== 第一次警告：黑色遮罩 + 白色文字 ======================
        if warning_show_time > 0:
            warning_mask = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            warning_mask.fill((0, 0, 0, 180))
            screen.blit(warning_mask, (0, 0))
            
            warning_text = warning_font.render("好像没有太多时间了", True, (255, 255, 255))
            text_rect = warning_text.get_rect(center=(screen_width//2, screen_height//2))
            screen.blit(warning_text, text_rect)
        
        pygame.display.flip()

    # 退出时停止所有音效
    if tick_sound:
        tick_channel.stop()
    if tinnitus_sound:
        tinnitus_channel.stop()
    if rain_sound:
        rain_channel.stop()
    pygame.mixer.music.stop()
    pygame.quit()

if __name__ == "__main__":
    print("正在以独立调试模式运行 Unified World...")
    pygame.init()
    screen_info = pygame.display.Info()
    w, h = screen_info.current_w, screen_info.current_h
    screen = pygame.display.set_mode((w, h), pygame.NOFRAME | pygame.SCALED)
        # ✅ 这里是安全循环：结局 → 重启 → 结局 → 重启
    while True:
        try:
            run(screen, w, h)
            # 每次 run() 结束，强制清空内存
            import gc
            gc.collect()
        except SystemExit:
            # 结局触发后，重新开始
            continue
        except Exception as e:
            print(f"出错: {e}")
            import traceback
            traceback.print_exc()
            break
    pygame.quit()
    sys.exit()