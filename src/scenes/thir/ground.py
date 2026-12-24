# -*- coding: utf-8 -*-
import pygame,sys,os,math,random

from enum import Enum
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
sys.path.append(project_root)
FONT_PATH = os.path.join("assets", "fonts", "京華老宋体v3.0.ttf")
try:
    from src.core.player import Player, Direction
    from src.core.entities import Obstacle, Decoration, SpecialItem
    from src.ui.dialog import DialogBox
    from src.scene.background import Background
    from src.utils.tools import load_image_safe, scale_image
    from src.scenes.thir.door import Door
    from src.scenes.thir.boss import Boss
except ImportError as e:
    print("无法加载核心模块: %s" % e)
    sys.exit(1)

def show_ending_one(screen, screen_width, screen_height):
    try:
        import ending_two
        ending_two.run_ending(screen, (screen_width, screen_height))
    except ImportError as e:
        print("无法加载结局模块: %s" % e)
        font = pygame.font.Font(None, 100)
        screen.fill((50, 0, 0))
        text = font.render("结局", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=(screen_width//2, screen_height//2)))
        pygame.display.flip()
        pygame.time.delay(3000)


# ======================
# 最终版：无淡入淡出 · 瞬间硬切 · 同步音效 · 完全对齐
# ======================
class CorruptionManager:
    def __init__(self, original_background, corrupted_image_path):
        self.bg = original_background
        self.original_corrupted_image = load_image_safe(corrupted_image_path)
        
        if not self.original_corrupted_image:
            self.original_corrupted_image = pygame.Surface(
                (self.bg.original_image.get_width(), self.bg.original_image.get_height())
            )
            self.original_corrupted_image.fill((50, 0, 0))
        else:
            self.original_corrupted_image = pygame.transform.scale(
                self.original_corrupted_image,
                (self.bg.original_image.get_width(), self.bg.original_image.get_height())
            )

        self.active = False
        self.alpha = 0
        self.start_tick = 0
        self.duration = 0
        self.total_collected = 0
        self.permanent_corruption = False

        self.scaled_image = None
        self.draw_rect = None
        self.sync_with_background()

        # 音效
        pygame.mixer.init()
        self.sound = None
        try:
            self.sound = pygame.mixer.Sound("assets/audio/corruption.wav")
            self.sound.set_volume(0.8)
        except:
            self.sound = None

    def sync_with_background(self):
        self.scaled_image = pygame.transform.scale(
            self.original_corrupted_image,
            (self.bg.width, self.bg.height)
        )
        self.draw_rect = self.bg.rect.copy()

    def trigger(self, count):
        if self.permanent_corruption: return
        self.sync_with_background()
        self.active = True
        self.alpha = 255  # 直接满屏，无渐变
        self.start_tick = pygame.time.get_ticks()
        self.total_collected = count
        self.duration = 1800 + (count-1)*1200

        # 播放恍惚音效
        if self.sound:
            self.sound.play()

    def set_permanent(self):
        self.sync_with_background()
        self.permanent_corruption = True
        self.active = True
        self.alpha = 255

    def update(self):
        if self.permanent_corruption:
            return
            
        if self.active:
            current_tick = pygame.time.get_ticks()
            elapsed = current_tick - self.start_tick
            if elapsed >= self.duration:
                self.active = False
                self.alpha = 0  # 瞬间关闭

    def draw(self, screen):
        if self.active and self.alpha == 255 and self.scaled_image:
            screen.blit(self.scaled_image, self.draw_rect.topleft)

# 移除了参数 inventory
def run(screen, screen_width, screen_height, player=None, inventory=None, story_flags=None):
  #  pygame.init()
  #  pygame.mixer.init()找不到 nonlocal "background" 的绑定

    def clean_scene_memory():
        try:
            # 停止所有声音
            pygame.mixer.stop()
            pygame.mixer.music.stop()
            
            # 清空所有精灵
            all_sprites.empty()
            obstacles.empty()
            decorations.empty()
            open_items.empty()
            special_item.empty()
            doors.empty()
            normal_doors.empty()
            
            # 删除大对象释放内存
            nonlocal background, corruption, boss, dialog_box
            del background
            del corruption
            del boss
            del dialog_box
            
            # 强制垃圾回收
            import gc
            gc.collect()
            print("✅ 场景内存已清理完成")
        except Exception as e:
            print("⚠️ 内存清理忽略错误：", e)

    # 下面是你原来的代码：
    # PLAYER_RADIUS = 150
    # pygame.mixer.music.set_volume(0.2)
    # ... 你的原有代码 ...
    PLAYER_RADIUS = 150
    pygame.mixer.music.set_volume(0.2)  
    clock = pygame.time.Clock()
    running = True
    pygame.key.set_repeat(200, 50)
    try:
        pygame.key.stop_text_input()
    except AttributeError:
        pass
    pygame.display.set_caption("我的游戏")

    bg_path = os.path.join("assets", "images", "environment", "inside4.png")
    background = Background(bg_path, screen_width, screen_height)
    background.rect = pygame.Rect(background.x, background.y, background.width, background.height)
    background.collision_rect = background.rect

    corrupted_bg_path = os.path.join("assets", "images", "environment", "inside4_corrupted.png")
    corruption = CorruptionManager(background, corrupted_bg_path)

    blocker_image = load_image_safe("assets/images/face/blocker1.png")
    if blocker_image:
        blocker_image = pygame.transform.scale(blocker_image, (80, 120))

    blocker_image2 = load_image_safe("assets/images/face/blocker2.png")
    if blocker_image2:
        blocker_image2 = pygame.transform.scale(blocker_image2, (80, 120))

    dialog_box = DialogBox(screen_width, screen_height)
    pickup_sound = None
    try:
        pickup_sound = pygame.mixer.Sound("assets/audio/music/specialthings.mp3")
        pickup_sound.set_volume(0.7)
    except Exception as e:
        print(f"拾取音效加载失败: {e}")

    # 2. Boss走路的循环音效
    boss_walk_sound = None
    try:
        boss_walk_sound = pygame.mixer.Sound("assets/audio/music/walk.mp3")
        boss_walk_sound.set_volume(0.05)
    except Exception as e:
        print(f"Boss走路音效加载失败: {e}")

    # 3. 追逐战BGM路径（先存路径，后面切换用）
    CHASE_BGM_PATH = "assets/audio/music/chase_bgm.mp3"
    decoration_data = []
    obstacle_data = [
        ((0, 0), "assets/images/obstacle/fence/fence.png"),
        ((0, 0), "assets/images/obstacle/fence/fence1.png"),
        ((0, 0), "assets/images/obstacle/fence/fence2.png"),
        ((0, 0), "assets/images/obstacle/fence/fence3.png")
    ]
    
    open_items_data = [
        {
            'id': 'bagage',
            'name': 'bagage',
            'dialog_text': '获得了神秘包裹！',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/fence,.png',
            'original_pos': (0, 0),
            'description': "神秘的玻璃瓶"
        },
    ]
    
    special_item_data = [
        {
            'id': 'unique_item_1',
            'name': 'unique_item',
            'dialog_text': '小虎队的新歌CD,妈妈和我说当年才抢到的时候高兴了好久!!',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/obstacle/fence/4.png',
            'original_pos': (0, 0), 
            'description': "特殊物品1"
        },
        {
            'id': 'unique_item_2',
            'name': 'unique_item',
            'dialog_text': '这不是父亲最舍不得丢的二八大杠的照片吗,我记得它多年前就被火烧了啊......难道我已经能百日做梦了?',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/obstacle/fence/2.png',
            'original_pos': (0, 0), 
            'description': "特殊物品2"
        },
        {
            'id': 'unique_item_3',
            'name': 'unique_item',
            'dialog_text': '我想起来了,,被这个抽人确实很痛.小时候我和姐姐因为偷用外婆的电话费订阅星座占卜短信,被外婆拿着这个追得慢屋跑.',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/obstacle/fence/3.png',
            'original_pos': (0, 0), 
            'description': "特殊物品3"
        },
        {
            'id': 'unique_item_4',
            'name': 'unique_item',
            'dialog_text': '粮票和瓷杯,也和梦里那些东西一模一样,,,,,,,我究竟是在哪里?',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/obstacle/fence/1.png',
            'original_pos': (0, 0), 
            'description': "特殊物品4"
        },
    ]
    
    door_data = [
        {'original_pos': (0,0), 'image_path': 'assets/images/obstacle/door/door1.png'},
        {'original_pos': (0,0), 'image_path': 'assets/images/obstacle/door/door2.png'},
        {'original_pos': (0,0), 'image_path': 'assets/images/obstacle/door/door3.png'},
        {'original_pos': (0,0), 'image_path': 'assets/images/obstacle/door/door4.png'}
    ]

    all_sprites = pygame.sprite.Group()
    obstacles = pygame.sprite.Group()
    decorations = pygame.sprite.Group()
    open_items = pygame.sprite.Group()
    special_item = pygame.sprite.Group()
    doors = pygame.sprite.Group()
    normal_doors = pygame.sprite.Group()

    class EndDoor(pygame.sprite.Sprite):
        def __init__(self, background):
            super().__init__()
            self.image = load_image_safe("assets/images/obstacle/door/he_door.png")
            self.scale = background.scale
            self.bg_x = background.x
            self.bg_y = background.y
            self.original_image = self.image.copy()
            self.width = int(self.original_image.get_width() * self.scale)
            self.height = int(self.original_image.get_height() * self.scale)
            self.image = pygame.transform.scale(self.original_image, (self.width, self.height))
            self.rect = self.image.get_rect(topleft=(background.x, background.y))
            self.mask = pygame.mask.from_surface(self.image)

        def check_player_block(self, player):
            return False

        def is_player_on_door(self, player):
            if not self.rect.colliderect(player.hitbox):
                return False
            offset_x = player.hitbox.centerx - self.rect.left
            offset_y = player.hitbox.centery - self.rect.top
            try:
                return self.mask.get_at((offset_x, offset_y))
            except IndexError:
                return False

        def update(self, player, callback):
            pass

        def draw_outline(self, screen):
            pygame.draw.rect(screen, (0,255,0), self.rect, 2)

    end_door = EndDoor(background)
    doors.add(end_door)

    for door_info in door_data:
        door_instance = Door(
            original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
            original_pos=door_info['original_pos'],
            image_path=door_info['image_path'],
            bg_transform=(background.scale, background.scale, background.x, background.y),
            dialog_box=dialog_box
        )
        doors.add(door_instance)
        normal_doors.add(door_instance)

    if player is None:
        player = Player(
            screen_width//2,
            screen_height//1.12,
            background.mask,
            background.x,
            background.y,
            screen_width,
            screen_height
        )
    player.change_skin("default")
    player.set_walk_sound("assets/audio/music/walkk.mp3", volume=0.3)
    boss = Boss(player, screen_width, screen_height)
    boss_triggered = False

    player_initial_x = screen_width // 2
    player_initial_y = screen_height // 1.25
    player.rect.x = player_initial_x
    player.rect.y = player_initial_y
    player.speed = 5

    if hasattr(player, 'x'):
        player.x = player_initial_x
    if hasattr(player, 'y'):
        player.y = player_initial_y
    if hasattr(player, 'position'):
        player.position = (player_initial_x, player_initial_y)
    player.background_mask = background.mask
    player.scaled_bg_mask = background.mask
    player.bg_offset_x = background.x
    player.bg_offset_y = background.y

    for pos, path in decoration_data:
        decorations.add(Decoration(
            original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
            original_pos=pos,
            image_path=path,
            bg_transform=(background.scale, background.scale, background.x, background.y)
        ))

    for pos, path in obstacle_data:
        obstacles.add(Obstacle(
            original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
            original_pos=pos,
            image_path=path,
            bg_transform=(background.scale, background.scale, background.x, background.y)
        ))

    for item_data in open_items_data:
        open_items.add(SpecialItem(
            original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
            original_pos=item_data['original_pos'],
            image_path=item_data['image_path'],
            bg_transform=(background.scale, background.scale, background.x, background.y),
            item_data=item_data
        ))
        
    for item_data in special_item_data:
        special_item.add(SpecialItem(
            original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
            original_pos=item_data['original_pos'],
            image_path=item_data['image_path'],
            bg_transform=(background.scale, background.scale, background.x, background.y),
            item_data=item_data
        ))

    show_outlines = False
    door_closed_triggered = False
    
    collected_special_items = set()
    show_dots_text = False
    dots_timer = 0
    show_final_weird_text = False
    final_weird_timer = 0
    total_special_collected = 0

    save_count = 0
    is_rescuing = False
    rescue_end_tick = 0
    rescue_text = ""
    original_player_speed = 2.5
    slow_speed = 1.5
    fast_speed = 4.0
    boss_pause_time = 0
    after_be = False
    end_door_unlocked = False
    boss_intro_started = False
    boss_intro_stage = 0
    boss_light_flashing = False

    # ======================
    # 【只加了这2个变量】
    # ======================
    boss_visible = False
    boss_body_flash = False

    PATH_MY_FACE = "assets/images/face/smile.png"
    PATH_BOSS_FACE = "assets/images/face/sm.png"

    def unlock_player_only():
        player.movement_locked = False
    def on_item_collected():
        unlock_player_only()
        boss.activate()
        nonlocal boss_triggered
        boss_triggered = True
        corruption.set_permanent()
        try:
            pygame.mixer.music.stop() # 停止当前场景的BGM
            pygame.mixer.music.load(CHASE_BGM_PATH) # 加载追逐战BGM
            pygame.mixer.music.set_volume(0.7) # 设置音量
            pygame.mixer.music.play(loops=-1) # 无限循环播放
        except Exception as e:
            print(f"追逐战BGM切换失败: {e}")
    # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    # 【新增】Boss剧情核心逻辑
    # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
    def advance_boss_intro():
        nonlocal boss_intro_stage, boss_light_flashing, boss_triggered
        nonlocal boss_visible, boss_body_flash
        
        boss_intro_stage += 1

        script = [
             ("为什么这里……会有血？", PATH_MY_FACE, 'left'),
            ("", None, None),
            ("你好", PATH_BOSS_FACE, 'right'),
            ("你好?你为什么和我长得一模一样？", PATH_MY_FACE, 'left'),
            ("你不该回来的", PATH_BOSS_FACE, 'right'),
        ]

        if boss_intro_stage - 1 < len(script):
            idx = boss_intro_stage - 1
            text, img_path, side = script[idx]
            if text:
                dialog_box.show(text, img_path, image_side=side, style="dream")
        
        # ======================
        # 【只改了这里】
        # ======================
        if boss_intro_stage == 2:
            boss_visible = True
            boss_body_flash = True
            boss_light_flashing = True
            pygame.time.set_timer(pygame.USEREVENT + 1, 1500)
            
        elif boss_intro_stage == 3:
            boss_body_flash = False
            
        elif boss_intro_stage > len(script):
            boss_visible = False
            on_item_collected()

    # ==========================
    # 字体：和对话框完全统一
    # ==========================
    try:
        text_font = pygame.font.Font(FONT_PATH, 36)
    except:
        text_font = pygame.font.Font(None, 36)

    while running:
        current_tick = pygame.time.get_ticks()
        corruption.update()

        if show_dots_text and current_tick > dots_timer:
            show_dots_text = False
        if show_final_weird_text and current_tick > final_weird_timer:
            show_final_weird_text = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.USEREVENT + 1:
                pygame.time.set_timer(pygame.USEREVENT + 1, 0)
                boss_light_flashing = False
                advance_boss_intro()              
            if dialog_box.active:
                if dialog_box.handle_event(event):
                        if boss_intro_started:
                            advance_boss_intro()
                        else:
                            unlock_player_only()
                            if total_special_collected > 0 and not boss_triggered:
                                if total_special_collected == len(special_item_data):
                                    show_final_weird_text = True
                                    final_weird_timer = current_tick + 3000
                                else:
                                    show_dots_text = True
                                    dots_timer = current_tick + 2000
                continue
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_o:
                    show_outlines = not show_outlines

        is_locked = dialog_box.active
        is_blocked_by_door = False
        for door in doors:
            if door.check_player_block(player):
                is_blocked_by_door = True
                break
        player.movement_locked = is_locked or is_blocked_by_door

        collide_group = pygame.sprite.Group()
        collide_group.add(obstacles)
        collide_group.add(normal_doors)
        player.update(collide_group)

        for item in open_items:
            if player.hitbox.colliderect(item.hitbox) and not boss_triggered and not boss_intro_started:
                boss_intro_started = True
                player.movement_locked = True
                item.kill()
                advance_boss_intro()
                break
        
        for item in special_item:
            if player.hitbox.colliderect(item.hitbox) and item not in collected_special_items:
                dialog_box.show(
                    item.item_data['dialog_text'],
                    item.item_data['dialog_image'],
                    on_close=unlock_player_only
                )
                collected_special_items.add(item)
                if pickup_sound:
                    pickup_sound.play()
                item.kill()
                total_special_collected += 1
                corruption.trigger(total_special_collected)
                break

        for door in doors:
            door.update(player, unlock_player_only)

        if boss_triggered:
            boss.update(collide_group)
                # ======================================
        # 【新增】Boss走路音效控制
        # ======================================
        if boss_walk_sound:
            # Boss正在激活、没被暂停、没抓到人、正在移动 → 播放音效
            if boss.active and not is_rescuing and current_tick >= boss_pause_time and boss.moving:
                dist = math.hypot(player.rect.centerx - boss.rect.centerx, player.rect.centery - boss.rect.centery)
                detect_distance = PLAYER_RADIUS * 1.5 
                
                if (boss.active and not is_rescuing and current_tick >= boss_pause_time and boss.moving and dist < detect_distance):
                    volume = max(0.05, 1.0 - (dist / detect_distance))
                    boss_walk_sound.set_volume(volume)
                    if not pygame.mixer.get_busy(): 
                         boss_walk_sound.play(loops=-1)
                else:
                    boss_walk_sound.stop()                  
        if boss.active and not is_rescuing and save_count < 4:
            dist = math.hypot(player.rect.centerx - boss.rect.centerx, player.rect.centery - boss.rect.centery)
            if dist < 60:
                if dist < 60:
                # 【新增】抓到玩家，立刻停止Boss脚步声
                    if boss_walk_sound:
                        boss_walk_sound.stop()
                    is_rescuing = True
                if save_count == 0:
                    rescue_text = "brother！wake up!"
                elif save_count == 1:
                    rescue_text = "hey!look out!"
                elif save_count == 2:
                    import src.scenes.thir.jiangshu as jiangshu
                    player_pos_backup = (player.rect.x, player.rect.y)
                    boss_pos_backup = (boss.rect.x, boss.rect.y)
                    jiangshu.run_ending(screen, screen_width, screen_height)
                    player.rect.x, player.rect.y = player_pos_backup
                    boss.rect.x = boss.start_x
                    boss.rect.y = boss.start_y
                    player.speed = fast_speed
                    boss_pause_time = pygame.time.get_ticks() + 5000
                    after_be = True
                    end_door_unlocked = True
                    is_rescuing = False
                    boss.speed += 0.3
                    save_count += 1
                    boss.active = False
                    player.movement_locked = False
                    continue
                elif save_count == 3:
                    clean_scene_memory()
                    import src.scenes.thir.be as be
                    be.run_ending(screen, screen_width, screen_height)
                    running = False
                    continue

        screen.fill((0,0,0))
        screen.blit(background.image, background.rect)
        corruption.draw(screen)

        obstacles.draw(screen)
        open_items.draw(screen)
        special_item.draw(screen)
        screen.blit(player.image, player.rect)
        doors.draw(screen)
        # 【这里把原来的 boss.draw(screen) 删掉了】

        if is_rescuing and save_count in (0,1):
            # ==============================================
            # 【只改这里：纯黑底 + 定格BOSS + 长对话】
            # ==============================================
            # 1. 纯黑背景（没有半透明）
            screen.fill((0, 0, 0))

            # 2. 在被抓位置定格画 Boss
            boss.draw(screen)
            pygame.display.flip()
            # 3. 准备对话内容
            if save_count == 0:
                rescue_script = [
                    ("为什么要走，我们躲在这里,就不会被那些贯穿一生的无意义找到", PATH_BOSS_FACE, 'right'),
                    ("还记得那张CD吗,当年父亲被下岗,就是一遍又一遍听着这首歌,一次又一次回忆母亲当年笑容挺过来的.", PATH_MY_FACE, 'left'),
                    ("人活得就是这样的一个瞬间啊", PATH_MY_FACE, 'left'),
                    ("可是瞬间之后呢?", PATH_BOSS_FACE, 'right'),
                    ("现在停下还来得及,一切都不会再继续了", PATH_BOSS_FACE, 'right'),
                    ("这里是凉爽的夏夜,可供人无忧的安眠.", PATH_BOSS_FACE, 'right'),
                ]
            else:
                rescue_script = [
                    ("还是要离开吗,回到那个泥沼,回到喘气都费劲的世界", PATH_BOSS_FACE, 'right'),
                    ("回去了,就只能永远活在弥补不完的缺点里", PATH_BOSS_FACE, 'right'),
                    ("连你也要欺负自己吗?", PATH_MY_FACE, 'left'),
                    ("还记得大家都嘲笑的那张自行车照片吗,拍的歪歪扭扭糊成一团,可是父亲不还是把它当成宝贝一样收着", PATH_MY_FACE, 'left'),
                    ("观我旧往，同我仰春。知我晦暗，许我春朝。", PATH_MY_FACE, 'left'),
                ]
            for line_text, img_path, side in rescue_script:
                # 显示对话框（会自动带打字机效果）
                dialog_box.show(line_text, img_path, image_side=side, style="dream")
                
                # 等待对话框播放完并关闭
                dialog_waiting = True
                while dialog_waiting:
                    for e in pygame.event.get():
                        if e.type == pygame.QUIT:
                            running = False
                            dialog_waiting = False
                            is_rescuing = False
                        # 把事件传给对话框处理（打字机、点击继续）
                        if dialog_box.handle_event(e):
                            dialog_waiting = False
                    
                    # 保持画面：黑屏 + Boss
                    screen.fill((0, 0, 0))
                    boss.draw(screen)
                    # 画对话框在最上面
                    dialog_box.draw(screen)
                    pygame.display.flip()
                    clock.tick(60)

          
  
            # ==============================================
            # 【后面的逻辑完全不动】
            # ==============================================
            player.speed = slow_speed
            rescue_end_tick = pygame.time.get_ticks() + 3000
            save_count += 1
            is_rescuing = False
            boss.active = False
            boss.rect.x = boss.start_x
            boss.rect.y = boss.start_y
            player.movement_locked = False

        current_tick = pygame.time.get_ticks()
        if is_rescuing and current_tick < rescue_end_tick:
            boss.active = False
        elif after_be and current_tick < boss_pause_time:
            boss.active = False
        else:
            boss.active = True

        obstacles.draw(screen)
        decorations.draw(screen)

        if show_outlines:
            pygame.draw.rect(screen, (255,0,0), background.rect, 2)
            background.draw_outline(screen)
            player.draw_hitbox(screen)
            for obs in obstacles:
                obs.draw_outline(screen)
            for item in open_items:
                item.draw_hitbox(screen)
            for item in special_item:
                item.draw_hitbox(screen)
            for door in doors:
                door.draw_outline(screen)

        # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
        # 【完全重写光照 + Boss显隐，完全按你的要求】
        # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
        light_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
        light_surface.fill((0, 0, 0, 255))
        pygame.draw.circle(light_surface, (0,0,0,0), player.rect.center, PLAYER_RADIUS)

        if boss_visible:
            pygame.draw.circle(light_surface, (0,0,0,0), boss.rect.center, PLAYER_RADIUS)

        screen.blit(light_surface, (0, 0))

        draw_boss = False
        if boss_visible:
            draw_boss = True
        elif boss_triggered:
            dist = math.hypot(player.rect.centerx - boss.rect.centerx, player.rect.centery - boss.rect.centery)
            if dist < PLAYER_RADIUS:
                draw_boss = True

        if draw_boss:
            boss.draw(screen)
            if boss_body_flash:
                flash_val = math.sin(current_tick * 0.02)
                alpha = int((flash_val + 1) * 120)
                flash_layer = pygame.Surface((boss.rect.width, boss.rect.height), pygame.SRCALPHA)
                flash_layer.fill((0,0,0, alpha))
                screen.blit(flash_layer, boss.rect.topleft)
        # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

        if show_dots_text or show_final_weird_text:
            text = "......"
            if show_final_weird_text:
                text = "不对，一直都在不对劲"

            box_w = int(screen_width * 0.9)
            box_h = int(screen_height * 0.25)
            box_x = (screen_width - box_w) // 2
            box_y = screen_height - box_h - 20

            pygame.draw.rect(screen, (0,0,0), (box_x, box_y, box_w, box_h))
            surf = text_font.render(text, True, (255,255,255))
            r = surf.get_rect(center=(box_x + box_w//2, box_y + box_h//2))
            screen.blit(surf, r)

        he_trigger = False
        if end_door_unlocked:
            if end_door.is_player_on_door(player):
                he_trigger = True

        if he_trigger:
            font = pygame.font.Font(FONT_PATH, 60)
            tip = font.render("按 SPACE 进入结局", True, (255,255,0))
            tip_rect = tip.get_rect(center=(screen_width//2, screen_height//2 - 100))
            bg_surf = pygame.Surface(tip_rect.inflate(40,20).size)
            bg_surf.fill((0,0,0))
            bg_surf.set_alpha(180)
            screen.blit(bg_surf, tip_rect.inflate(40,20).topleft)
            screen.blit(tip, tip_rect)

        keys = pygame.key.get_pressed()
        if he_trigger and keys[pygame.K_SPACE]:
            player.movement_locked = True
            player.speed = 0
            boss.active = False
            
            # 2. 停止所有音效
            try:
                pygame.mixer.music.stop()
                if boss_walk_sound:
                    boss_walk_sound.stop()
            except:
                pass

            # 3. 白屏渐变变量
                            # 3. 白屏过渡变量
            transition_white_alpha = 0
            transition_done = False

            # 4. 【零地图露出·完美过渡循环】
            while not transition_done:
                for e in pygame.event.get():
                    if e.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()

                # ==============================================
                # 【第一层：纯黑底，彻底不画地图/障碍物/门，杜绝露丑】
                # ==============================================
                screen.fill((0, 0, 0))

                # ==============================================
                # 【第二层：保留你原来的黑色光照遮罩，和游戏原有氛围统一】
                # ==============================================
                transition_light_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
                transition_light_surface.fill((0, 0, 0, 255))
                # 保留玩家和BOSS的光圈，和游戏里的视觉完全一致
                pygame.draw.circle(transition_light_surface, (0,0,0,0), player.rect.center, PLAYER_RADIUS)
                pygame.draw.circle(transition_light_surface, (0,0,0,0), boss.rect.center, PLAYER_RADIUS)
                screen.blit(transition_light_surface, (0, 0))

                # ==============================================
                # 【第三层：白色遮罩，直接盖在黑色遮罩上面，慢慢淡入】
                # ==============================================
                if transition_white_alpha < 255:
                    transition_white_alpha += 2  # 数值越小过渡越慢，2是丝滑的速度
                else:
                    transition_white_alpha = 255
                    transition_done = True

                white_surface = pygame.Surface((screen_width, screen_height))
                white_surface.fill((255, 255, 255))
                white_surface.set_alpha(transition_white_alpha)
                screen.blit(white_surface, (0, 0))

                # ==============================================
                # 【最顶层：永远画主角和BOSS，全程不被盖住，永远清晰】
                # ==============================================
                screen.blit(player.image, player.rect)
                boss.draw(screen)

                pygame.display.flip()
                clock.tick(60)    
            # ==============================================
            # 【第二步：切到结局文件，传图和位置】
            # ==============================================
            p_img = player.image.copy()
            b_img = boss.image.copy()
            p_pos = (player.rect.x, player.rect.y)
            b_pos = (boss.rect.x, boss.rect.y)
            clean_scene_memory()
            import src.scenes.thir.he as he
            he.run_ending(screen, screen_width, screen_height, p_img, b_img, p_pos, b_pos)
            
            running = False

        dialog_box.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    pygame.init()
    pygame.mixer.init()
    screen_info = pygame.display.Info()
    screen_width, screen_height = screen_info.current_w, screen_info.current_h
    screen = pygame.display.set_mode((screen_width, screen_height), pygame.NOFRAME)
    run(screen, screen_width, screen_height)