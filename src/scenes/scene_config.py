import os
ASSETS = "assets"
SCENE_1 = {
    "bg_path": os.path.join(ASSETS, "images", "environment", "inside1.png"),
    
    "world_offset": (0, 0),
    "decorations": [
        ((0, 0), "assets/images/decoration/first/1.png"),
        ((0, 0), "assets/images/decoration/first/4.png"),
        ((0, 0), "assets/images/decoration/first/6.png"),
        ((0, 0), "assets/images/decoration/first/2.png")
    ],
    "obstacles": [
        ((0, 0), "assets/images/obstacle/first/3.png"),
        ((0, 0), "assets/images/obstacle/first/5.png"),
        ((0, 0), "assets/images/obstacle/first/6.png"),
        ((0, 0), "assets/images/obstacle/first/8.png"),
        ((0, 0), "assets/images/obstacle/first/9.png"),
        ((0, 0), "assets/images/obstacle/first/10.png"),
        ((0, 0), "assets/images/obstacle/first/block.png"),
        ((0, 0), "assets/images/obstacle/first/2.png")
    ],
    
    # --------------------------
    # 👇 把你fir_copy/ground.py里的special_items_data完整复制到这里
    # --------------------------
    "special_items": [
        {
            'id': '粮票',
            'name': '粮票',
            'dialog_text': '粮票快没用，你们以后不用挨饿，但要记得，好日子来之不易。',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/first/2.png',
            'original_pos': (0, 0),
            'description': "粮票快没用，你们以后不用挨饿，但要记得，好日子来之不易。"
        },
        {
            'id': '床单',
            'name': '床单',
            'dialog_text': '温暖的下午，阳光味道的床单，还有袅袅升起的炊烟。',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/first/1.png',
            'original_pos': (0, 0),
            'description': "温暖的下午，阳光味道的床单，还有袅袅升起的炊烟。"
        },
        {
            'id': '搪瓷缸',
            'name': '搪瓷缸',
            'dialog_text': '挤在出租屋，用这只蓝底搪瓷缸泡方便面、喝白开水。',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/first/3.png',
            'original_pos': (0, 0),
            'description': "挤在出租屋，用这只蓝底搪瓷缸泡方便面、喝白开水。"
        }
    ],
    
    # --------------------------
    # 👇 把你fir_copy/ground.py里的door_data完整复制到这里
    # --------------------------
    "door": {
        'original_pos': (0, 0),
        'image_path': "assets/images/obstacle/first/dor.png",
        'hint_text': "need key",
        'hint_image': "assets/images/face/smile.png",
        'leads_to_scene': 2  # 这个门通往场景2，不要改
    },
    
    # --------------------------
    # 👇 把你fir_copy/ground.py里的clock数据完整复制到这里
    # --------------------------
    "clock": {
        'original_pos': (0, 0),
        'image_path': "assets/images/obstacle/first/clock.png",
        'password': "1234"
    }
}

# ======================================
# 场景2：对应你原来的 src/scenes/fir_copy2/ground.py
# ======================================
SCENE_2 = {
    "bg_path": os.path.join(ASSETS, "images", "environment", "inside1.png"),
    # 如果你场景2有自己的bgm就填，没有就留None
    "bgm_path": None,
    
    # 世界偏移量（这个我们后面代码会自动计算，先填(0,0)不要改）
    "world_offset": (0, 0),
    
    # --------------------------
    # 👇 把你fir_copy2/ground.py里的decoration_data完整复制到这里
    # --------------------------
    "decorations": [
        ((0, 0), "assets/images/obstacle/dr2.png")
    ],
    
    # --------------------------
    # 👇 把你fir_copy2/ground.py里的obstacle_data完整复制到这里
    # --------------------------
    "obstacles": [
        ((0, 0), "assets/images/obstacle/apart2.png")
    ],
    
    # --------------------------
    # 👇 把你fir_copy2/ground.py里的special_items_data完整复制到这里
    # --------------------------
    "special_items": [
        {
            'id': 'bagage',
            'name': 'bagage',
            'dialog_text': '',
            'dialog_image': 'assets/images/face/smile.png',
            'image_path': 'assets/images/things/bagage.png',
            'original_pos': (0, 0),
            'description': "神秘的玻璃瓶，里面装着未知的液体"
        }
    ],
    
    # --------------------------
    # 👇 把你fir_copy2/ground.py里的door_data完整复制到这里
    # --------------------------
    "door": {
        'original_pos': (0, 0),
        'image_path': "assets/images/obstacle/dor.png",
        'hint_text': "需要钥匙",
        'hint_image': "assets/images/face/smile.png",
        'leads_to_scene': None  # 场景2的门如果有下一个场景就填3，没有就留None
    },
    
    # --------------------------
    # 👇 把你fir_copy2/ground.py里的clock数据完整复制到这里
    # --------------------------
    "clock": {
        'original_pos': (0, 0),
        'image_path': "assets/images/obstacle/clock.png",
        'password': "1234"
    }
}