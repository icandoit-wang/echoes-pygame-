# -*- coding: utf-8 -*-  # 强制声明UTF-8编码（解决中文问题）环境设置与模块导入
import pygame,sys,os,math,random
from enum import Enum

FONT_HINT = "assets/fonts/京華老宋体v3.0.ttf"
FONT_DIALOG = "assets/fonts/临海隶书.ttf"

# 解决模块导入路径问题（关键！）
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
sys.path.append(project_root)

# 导入核心实体
try:
    from src.core.player import Player, Direction
    from src.core.entities import Obstacle, Decoration, SpecialItem
    from src.core.puzzle import ClockPuzzle
    from src.ui.dialog import DialogBox
    from src.ui.inventory import Inventory
    from src.scene.background import Background
    from src.utils.tools import load_image_safe, scale_image
except ImportError as e:
    # 用Python 3.8兼容的字符串格式化（替代f-string）
    print("无法加载核心模块: %s" % e)  # 去掉f-string，兼容所有Python3版本
    sys.exit(1)



#结局处理函数 show_ending_one
def show_ending_one(screen, screen_width, screen_height):
    try:
        import ending_one  # 导入结局模块
        # 传递当前屏幕对象和尺寸
        ending_one.run_ending(screen, (screen_width, screen_height))
    except ImportError as e:
        # 关键：替换f-string为%格式化（解决SyntaxError）
        print("无法加载结局模块: %s" % e)  # 原来的f-string改成%格式
        # 回退到简单结局显示
        font = pygame.font.Font(None, 100)
        screen.fill((50, 0, 0))
        text = font.render("结局一", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=(screen_width//2, screen_height//2)))
        pygame.display.flip()
        pygame.time.delay(3000)



#主函数
def run(screen=None, screen_width=None, screen_height=None, inventory=None):
    
    
    
    
    #1 初始化 Pygame
    pygame.init()
    #设置按键重复延迟（200ms 后每 50ms 触发一次重复）。
    pygame.key.set_repeat(0)  # 参数0表示禁用按键重复
    pygame.key.set_repeat(200, 50)
    #尝试禁用文本输入（某些版本可能无此方法）
    from pathlib import Path
    FONT_HINT = "assets/fonts/京華老宋体v3.0.ttf"
    FONT_DIALOG = "assets/fonts/临海隶书.ttf"
    try:
        hint_font = pygame.font.Font(str(FONT_HINT), 36)
    except:
        hint_font = pygame.font.Font(None, 36)
    try:
        pygame.key.stop_text_input()
    except AttributeError:
        pass
    #获取屏幕分辨率，创建全屏窗口。
    screen_info = pygame.display.Info()
    screen_width, screen_height = screen_info.current_w, screen_info.current_h
    screen = pygame.display.set_mode((screen_width, screen_height), pygame.NOFRAME | pygame.SCALED)
  
    # 强制获取焦点（新增代码）
    pygame.event.post(pygame.event.Event(pygame.ACTIVEEVENT, gain=1, state=1))
    pygame.display.set_caption("我的游戏")
    
    clock = pygame.time.Clock()
    
    if inventory is None:
        inventory = Inventory(screen_width, screen_height)
    
    
    # 2 加载游戏资源
    bg_path = os.path.join("assets", "images", "environment", "inside1.png")
    background = Background(bg_path, screen_width, screen_height)
    
    dialog_box = DialogBox(screen_width, screen_height)
    
    
    decoration_data = [
        #((0, 0), "assets/images/obstacle/aprt--d.png"),
        #((0, 0), "assets/images/obstacle/2-1.png"),
        #((0, 0), "assets/images/obstacle/40.png"),
        #((0, 0), "assets/images/obstacle/dr0.png"),
        #((0, 0), "assets/images/obstacle/21.png"),
        #((0, 0), "assets/images/obstacle/rd.png"),
        #((0, 0), "assets/images/obstacle/dl1--d.png"),
        ((0, 0), "assets/images/obstacle/dr2.png")
    ]
    
    obstacle_data = [
        #((0, 0), "assets/images/obstacle/ri.png"),
        #((0, 0), "assets/images/obstacle/aprt.png"),
        #((0, 0), "assets/images/obstacle/ru.png"),
        #((0, 0), "assets/images/obstacle/0.png"),
        #((0, 0), "assets/images/obstacle/1.png"),
        #((0, 0), "assets/images/obstacle/2.png"),
        #((0, 0), "assets/images/obstacle/20.png"), 
        #((0, 0), "assets/images/obstacle/rd--d.png"),
        #((0, 0), "assets/images/obstacle/2-1--d.png"),
        #((0, 0), "assets/images/obstacle/40--d.png"),
        #((0, 0), "assets/images/obstacle/dl1.png"),
        #((0, 0), "assets/images/obstacle/dl2.png"),
        #((0, 0), "assets/images/obstacle/dr0--d.png"),
        #((0, 0), "assets/images/obstacle/dr1.png"),
        #((0, 0), "assets/images/obstacle/dr2--d.png"),
        #((0, 0), "assets/images/obstacle/dr3.png"),
        #((0, 0), "assets/images/obstacle/sr0.png"),
        #((0, 0), "assets/images/obstacle/21--d.png"),
        ((0, 0), "assets/images/obstacle/apart2.png")
    ]
    
    special_items_data = [
        {
            'id': 'bagage',
            'name': 'bagage',
            'dialog_text': '',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/bagage.png',
            'original_pos': (0, 0),
            'description': "神秘的玻璃瓶，里面装着未知的液体"
        }
    ]
    
    # 新增：门的资源数据（单独定义，不加入特殊物品/障碍物）
    door_data = {
        'original_pos': (0, 0),  # 和其他元素一致的初始位置
        'image_path': "assets/images/obstacle/dor.png",  # 门的图片路径
        'hint_text': "need key",  # 触碰提示文字
        'hint_image': "assets/images/face/smile.png"  # 提示对话框的表情图（可选）
    }
    # 新增：创建门的精灵对象（复用Obstacle类，仅用于渲染和碰撞检测）
    door_sprite = Obstacle(
        original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
        original_pos=door_data['original_pos'],
        image_path=door_data['image_path'],
        bg_transform=(background.scale, background.scale, background.x, background.y)
    )
    door_mask = pygame.mask.from_surface(door_sprite.image)
    print(f"【门加载调试】门图片路径: {door_data['image_path']}")
    print(f"【门加载调试】门图片是否存在: {os.path.exists(door_data['image_path'])}")
    print(f"【门加载调试】门精灵image: {door_sprite.image} (None表示加载失败)")
# 计算玩家和门的碰撞偏移量
    def check_door_collision(player, door_sprite, door_mask):
        offset_x = player.hitbox.x - door_sprite.rect.x 
        offset_y = player.hitbox.y - door_sprite.rect.y 
    # 检测mask重叠（仅不透明区域碰撞）
        return door_mask.overlap(player.mask, (offset_x, offset_y)) is not None
   # 新增：绘制门的碰撞面积（矩形 + mask）
    def draw_door_outline(screen, door_sprite, door_mask):
    # 1. 画矩形碰撞框（红色实线）
        pygame.draw.rect(screen, (255, 0, 0), door_sprite.rect, 2)
    # 2. 画不透明区域（红色半透明）
        mask_surface = door_mask.to_surface(setcolor=(255, 0, 0, 128), unsetcolor=(0, 0, 0, 0))
        screen.blit(mask_surface, door_sprite.rect)
   
   
   
    # 创建精灵组
    all_sprites = pygame.sprite.Group()
    obstacles = pygame.sprite.Group()
    decorations = pygame.sprite.Group() 
    special_items = pygame.sprite.Group()
    
    # 创建玩家

    player = Player(
        screen_width//2, 
        screen_height//1.12, 
        background.mask, 
        background.x, 
        background.y,
        screen_width,
        screen_height
    )
    
    # 创建装饰物
    for pos, path in decoration_data:
        decorations.add(Decoration(
            original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
            original_pos=pos,
            image_path=path,
            bg_transform=(background.scale, background.scale, background.x, background.y)
        ))
    
    # 创建障碍物
    for pos, path in obstacle_data:
        obstacles.add(Obstacle(
            original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
            original_pos=pos,
            image_path=path,
            bg_transform=(background.scale, background.scale, background.x, background.y)
        ))
    
    # 创建特殊物品
    for item_data in special_items_data:
        special_items.add(SpecialItem(
            original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
            original_pos=item_data['original_pos'],
            image_path=item_data['image_path'],
            bg_transform=(background.scale, background.scale, background.x, background.y),
            item_data=item_data
        ))
    
    # 3游戏状态
    show_outlines = False
    story_flags = {
        'has_key': False,
        'used_key': False,
    }
    door_closed_triggered = False
    # ↓↓↓ 在这里添加两行 ↓↓↓
    pending_clock_activation = False      # 等待对话框关闭后激活时钟
    clock_collision_triggered = False     # 是否已因碰撞显示过对话框（防止重复触发）
    show_clock_hint = False  # 时钟交互提示开关
    show_door_hint = False                # 新增：门提示开关
    door_collision_triggered = False      # 新增：门碰撞触发标记（防止重复弹对话框）
    # 闪屏效果
    flash_state = {
    'last_flash_time': pygame.time.get_ticks(),
    'flash_interval': 60 * 1000,  # 初始间隔1分钟
    'flash_duration': 0,
    'max_flash_duration': 30,
    'flash_alpha': 50,  # 透明度(0-255)
    'flash_red': 0,    # 红色分量(0-255)
    'min_interval': 1000,  # 最小间隔1秒
    'flash_acceleration': 0.5,  # 每次闪屏后间隔时间乘以这个系数
    'max_red': 255,    # 最大红色值
    'max_alpha': 255   # 最大透明度
    }
    
    running = True
    
    
       # 创建时钟对象
    clock_puzzle = ClockPuzzle(
        original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
        original_pos=(0, 0),  # 修改为屏幕中央
        image_path="assets/images/obstacle/clock.png",
        bg_transform=(background.scale, background.scale, background.x, background.y),
        correct_password="1234"   # 设置密码，例如1234
    )
   
    
   
    obstacles.add(clock_puzzle)  # 确保添加到障碍物组

# 调试输出
    print("Clock puzzle created at:", clock_puzzle.rect)
    
    # 钥匙物品数据(解谜解开后出现)
    key_item_data = {
        'id': 'key',
        'name': 'Old Key',
        'dialog_text': 'The clock clicked and a key dropped out!',
        'dialog_image': 'assets/images/face/surprise.png',
        'image_path': 'assets/images/things/key.png',
        'original_pos': (clock_puzzle.rect.right+10, clock_puzzle.rect.bottom),
        'description': "An antique key that fell out of the clock mechanism"
    }
    # 4辅助回调函数
    def unlock_player_only():
        """普通对话框关闭时，仅解锁玩家"""
        player.movement_locked = False

# 新增：激活时钟（给时钟对话框用）
    def activate_clock_puzzle():
        """时钟对话框关闭时，激活时钟谜题"""
        nonlocal pending_clock_activation, clock_collision_triggered
        if not clock_puzzle.solved and not clock_puzzle.active:
            clock_puzzle.active = True  # 这里可以取消注释了
            pending_clock_activation = False
            clock_collision_triggered = False
        # 无论如何都解锁玩家，防止卡死
        player.movement_locked = False

# 主循环


#1事件处理
#遍历 pygame.event.get() 中的事件。
#若 dialog_box.active 为真，则调用 dialog_box.handle_event(event)，若对话框关闭则调用 unlock_player_only() 并跳过其他处理。
# 否则，若 inventory.active 为真，则调用 inventory.handle_event(event) 处理物品栏交互。
#否则，若 clock_puzzle.active 为真，则调用 clock_puzzle.handle_event(event) 处理谜题输入，并在谜题关闭时解锁玩家。
#否则，处理 KEYDOWN 事件：
#K_ESCAPE：强制关闭时钟谜题，退出游戏。
#K_o：切换碰撞框显示。
#K_LSHIFT：打开/关闭物品栏。
#K_RETURN：手动激活时钟谜题（调试用）。
    while running:
    # 1. 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
           
            # 处理对话框事件（封装后统一处理）
             # 🟡 对话框优先处理（如果激活，跳过其他逻辑）
            if dialog_box.active:
                if dialog_box.handle_event(event):
            # 对话框关闭时，检查是否需要激活时钟
                    unlock_player_only()
                continue
    
            # 优先处理物品栏事件
            if inventory.active and inventory.handle_event(event):
                continue  # 如果物品栏处理了事件，跳过其他逻辑
        
           # 事件循环中优先处理时钟谜题（如果激活）
            if clock_puzzle.active:
                clock_puzzle.handle_event(event)  # 先处理事件
                # 关键：如果时钟谜题已关闭，强制解锁
                if not clock_puzzle.active:
                    player.movement_locked = False
                    show_clock_hint = False  # 新增：解谜成功/关闭后清除提示
                     # 新增：解谜成功则生成钥匙
                    if clock_puzzle.solved and not story_flags['has_key']:
                        key_item = SpecialItem(
                            original_bg_size=(background.original_image.get_width(), background.original_image.get_height()),
                            original_pos=key_item_data['original_pos'],
                            image_path=key_item_data['image_path'],
                            bg_transform=(background.scale, background.scale, background.x, background.y),
                            item_data=key_item_data
                        )
                        special_items.add(key_item)
                        story_flags['has_key'] = True  # 标记已拿到钥匙
                
                
                
                continue 
   
   
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                     # 新增：强制关闭时钟谜题
                    clock_puzzle.active = False
                    player.movement_locked = False
                    running = False
                elif event.key == pygame.K_o:  # 调试键：显示碰撞框
                    show_outlines = not show_outlines
                elif event.key == pygame.K_LSHIFT:  # 打开/关闭物品栏
                    inventory.toggle()
                elif event.key == pygame.K_RETURN:  # 手动激活时钟（兜底）
                    if not clock_puzzle.solved and player.hitbox.colliderect(clock_puzzle.interact_area):
                        clock_puzzle.active = True
                        player.movement_locked = True
                        clock_collision_triggered = False  # 重置触发标志
        
   
    # 2. 游戏状态更新
        #根据 UI 状态（对话框、物品栏、时钟谜题是否激活）决定是否锁定玩家移动，并调用 player.update(obstacles) 更新位置和动画。
        item_collided = False  
        is_locked = dialog_box.active or inventory.active or clock_puzzle.active
        player.movement_locked = is_locked
        player.update(obstacles)  # 更新玩家位置和动画
        

        # 1111时钟碰撞检测：若时钟未解开且无物品碰撞且对话框未激活，且玩家与时钟碰撞区域重叠，则显示提示对话框，并在关闭后激活时钟谜题。
        if not clock_puzzle.solved and not item_collided and not dialog_box.active:
        # 检测玩家是否碰撞时钟
                if player.rect.colliderect(clock_puzzle.hitbox):
            # 显示对话框（每次碰撞都弹，直到解谜成功）
                    show_clock_hint = True
                    keys = pygame.key.get_pressed()
                    if (keys[pygame.K_SPACE] or keys[pygame.K_RETURN]) and not clock_collision_triggered:
                        show_clock_hint = False
                        print("对话框已显示，绑定关闭回调：激活时钟")
                        dialog_box.show(
                        "locked",
                        "assets/images/face/think.png",
                        on_close=activate_clock_puzzle
                        )
                    # 临时锁定触发（避免对话框显示时重复弹）
                        clock_collision_triggered = True
                else:
                    show_clock_hint = False
                    # 玩家离开时钟区域，重置触发标志（允许下次碰撞再触发）
                    clock_collision_triggered = False
                    pending_clock_activation = False
                    
   
        # ========== 新增：门的碰撞交互逻辑（和时钟逻辑平行） ==========
        if not dialog_box.active and not inventory.active and not clock_puzzle.active:
    # 1. 检测玩家是否碰到门
            if check_door_collision(player, door_sprite, door_mask):
                show_door_hint = True  # 显示space提示
        # 2. 检测是否按空格
                keys = pygame.key.get_pressed()
                if keys[pygame.K_SPACE] and not door_collision_triggered:
                    door_collision_triggered = True
            # 3. 判断是否有钥匙
                    if not story_flags['has_key']:
                # 无钥匙：显示need key对话框
                        dialog_box.show(
                            door_data['hint_text'],  # "need key"
                            door_data['hint_image'],
                            on_close=unlock_player_only
                        )
                    else:
                    
                    # 有钥匙：先渐变黑屏，再跳转到sec场景
                        story_flags['used_key'] = True  # 标记钥匙已使用
                        fade_alpha = 0  # 渐变透明度（0=全透，255=全黑）
                        fade_surface = pygame.Surface((screen_width, screen_height))
                        fade_surface.fill((0, 0, 0))  # 黑色遮罩
                    
                    
                    
                    # 渐变黑动画（30帧，约0.5秒）
                        for _ in range(30):
                            fade_alpha += 8.5  # 每次增加透明度
                            if fade_alpha > 255:
                                fade_alpha = 255
                            fade_surface.set_alpha(int(fade_alpha))
        # 绘制当前画面 + 黑色遮罩
                            screen.blit(background.image, (background.x, background.y))  # 原背景
        # 绘制其他元素（玩家、门、UI等）
                            screen.blit(player.image, player.rect)
                            screen.blit(fade_surface, (0, 0))  # 叠加黑色遮罩
                            pygame.display.flip()
                            clock.tick(60)# 渐变完成后，跳转到sec场景（保留所有数据）
                        try:
                            all_sprites.empty()
                            obstacles.empty()
                            decorations.empty()
                            special_items.empty()
                            
                            
                            from src.scenes.fir_copy2.ground import run as run_fir_copy2
                            run_fir_copy2(screen, screen_width, screen_height, inventory)
                        except ImportError as e:
                            print("加载fir_copy2场景失败: %s" % e)
                            
                                                
                    
                    
                    
                    
                    
                  
            else:
        # 玩家离开门：重置提示和标记
                show_door_hint = False
                door_collision_triggered = False
        
        
        
        #2222物品收集：遍历 special_items，若玩家与物品碰撞，则显示该物品的对话，将物品加入物品栏，销毁物品，标记 item_collided 为 True（避免同时触发时钟）。            
        item_collided = False  # 初始化物品碰撞标记
        for item in special_items:
            if player.hitbox.colliderect(item.hitbox):
                dialog_box.show(
                    item.item_data['dialog_text'],
                    item.item_data['dialog_image'],
                    on_close=unlock_player_only
                )
                inventory.add_item(
                    item.item_data['id'],
                    item.item_data['image_path'],
                    item.item_data['name']
                )
                if item.item_data['id'] == 'key':
                    story_flags['has_key'] = True
                item.kill()
                item_collided = True
                break    
        #3333更新物品栏
        inventory.update()  
    
    
    
  
    
    
    
        #4444 检查玩家是否到达底部区域(触发门关闭事件)
        bottom_threshold = screen_height - int(screen_height * 0.05)  # 离底部5%区域
        if player.rect.bottom >= bottom_threshold and not door_closed_triggered:
            dialog_box.show("closed", None, on_close=unlock_player_only)
            door_closed_triggered = True
        elif player.rect.bottom < bottom_threshold and door_closed_triggered:
            door_closed_triggered = False  # 重置状态当玩家离开底部区域时
        
    
    # 55555闪屏效果更新(随时间增强的红色闪烁)
        current_time = pygame.time.get_ticks()
        if current_time - flash_state['last_flash_time'] > flash_state['flash_interval']:
        # 触发闪屏
            flash_state['flash_duration'] = flash_state['max_flash_duration']
            flash_state['last_flash_time'] = current_time
        
        # 缩短下次闪屏间隔(增加紧张感)
            flash_state['flash_interval'] = max(
                flash_state['min_interval'],
                int(flash_state['flash_interval'] * flash_state['flash_acceleration'])
            )
        
        # 增加红色分量和透明度
            flash_state['flash_red'] = min(
                flash_state['max_red'], 
                flash_state['flash_red'] + 20
            )
            flash_state['flash_alpha'] = min(
                flash_state['max_alpha'],
                flash_state['flash_alpha'] + 20
            )
        
        # 检查是否达到最大强度(触发结局)
            if (flash_state['flash_red'] >= flash_state['max_red'] and 
                flash_state['flash_alpha'] >= flash_state['max_alpha']):
                show_ending_one(screen, screen_width, screen_height)
                return  # 结束游戏循环
    
        
    # 3. 渲染
        screen.fill((0, 0, 0))  # 清屏
    
    # 绘制背景
        screen.blit(background.image, (background.x, background.y))
    
        obstacles.draw(screen)
        special_items.draw(screen)
        # 新增：绘制门的精灵（在障碍物之后、玩家之前）
        screen.blit(door_sprite.image, door_sprite.rect)   
    #绘制密码锁    
        if clock_puzzle.active:
            clock_puzzle.draw(screen)
    # 绘制玩家(在大多数物品之上)
        screen.blit(player.image, player.rect)
    
    # 绘制装饰物(在最上层)
        decorations.draw(screen)
    
    # 闪屏效果渲染
        if flash_state['flash_duration'] > 0:
            flash_surface = pygame.Surface((screen_width, screen_height), pygame.SRCALPHA)
            flash_surface.fill((
                flash_state['flash_red'],  # 红色分量
                0,  # 绿色分量
                0,  # 蓝色分量
                flash_state['flash_alpha']  # 透明度
            ))
            screen.blit(flash_surface, (0, 0))
            flash_state['flash_duration'] -= 1
    
    # 调试绘制(按O键切换)
        if show_outlines:
            clock_puzzle.draw_hitbox(screen)
            background.draw_outline(screen)
            player.draw_hitbox(screen)
            for obstacle in obstacles:
                obstacle.draw_outline(screen)
            for item in special_items:
                item.draw_hitbox(screen)
            draw_door_outline(screen, door_sprite, door_mask)
    
    # 绘制UI元素
        dialog_box.draw(screen)
        inventory.draw(screen)
        # 绘制时钟交互提示
        if show_clock_hint:
        # 初始化字体（如果没初始化过）
            if not hasattr(pygame, 'hint_font'):
                pygame.hint_font = pygame.font.Font(None, 36)  # 36号字体，用默认字体最简便
    # 渲染提示文字
            hint_text = pygame.hint_font.render("space to use", True, (255, 255, 255))
    # 把提示放在时钟位置下方（也可以放屏幕底部居中）
            hint_pos = (screen_width//2 - hint_text.get_width()//2, screen_height - 50)
            screen.blit(hint_text, hint_pos)
            
            
        if show_door_hint :
                if not hasattr(pygame, 'hint_font'):
                    pygame.hint_font = pygame.font.Font(None, 36)
                door_hint_text = pygame.hint_font.render("space to us", True, (0, 255, 0))
    # 提示放在门的正上方
                door_hint_pos = (screen_width//2 - door_hint_text.get_width()//2, screen_height - 50)
                screen.blit(door_hint_text, door_hint_pos)
            
    # 更新显示
        pygame.display.flip()
        clock.tick(60)  # 60 FPS
    
    
    
    
     
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    run()