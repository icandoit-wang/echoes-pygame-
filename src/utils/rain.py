# 导入pygame游戏库，用于绘图与窗口渲染
import pygame
# 导入随机数库，实现雨滴大小、速度、位置随机效果
import random

# ===================== 雨滴全局配置常量 =====================
# 屏幕中同时存在的雨滴总数
RAIN_DROP_COUNT = 300
# 雨滴最大粗细像素值
RAIN_DROP_THICKNESS = 3
# 雨滴线条最小长度
RAIN_DROP_LENGTH_MIN = 20
# 雨滴线条最大长度
RAIN_DROP_LENGTH_MAX = 50
# 雨滴下落最小速度
RAIN_DROP_SPEED_MIN = 10
# 雨滴下落最大速度
RAIN_DROP_SPEED_MAX = 40


# ===================== 增强版雨滴类 =====================
class EnhancedRainDrop:
    """
    高级雨滴类
    功能：随机生成雨滴、物理下落、风力偏移、边界重置、渐变拖尾绘制
    """
    def __init__(self, width, height):
        """
        雨滴初始化构造函数
        :param width: 游戏窗口宽度
        :param height: 游戏窗口高度
        """
        # 绑定窗口尺寸，用于边界判断与坐标生成
        self.width = width
        self.height = height
        
        # 随机生成雨滴横向初始坐标
        self.x = random.randint(0, width)
        # 初始位置放在屏幕顶部外侧，实现从天而降效果
        self.y = random.randint(-height, -20)
        
        # 随机下落速度
        self.speed = random.randint(RAIN_DROP_SPEED_MIN, RAIN_DROP_SPEED_MAX)
        # 随机雨滴线条长度
        self.length = random.randint(RAIN_DROP_LENGTH_MIN, RAIN_DROP_LENGTH_MAX)
        # 随机雨滴透明度 150-230，数值越大越清晰
        self.opacity = random.randint(150, 230)
        # 随机雨滴粗细
        self.thickness = random.randint(1, RAIN_DROP_THICKNESS)
        # 单滴雨风力偏移系数，正负代表左右偏移方向
        self.wind_effect = random.uniform(-0.5, 0.5)

    def update(self, dt, wind_strength=0):
        """
        每一帧更新雨滴位置，实现物理运动
        :param dt: 帧间隔时间，统一不同设备运行速度
        :param wind_strength: 全局风力强度，控制整体雨倾斜程度
        """
        # 垂直向下移动，乘以dt保证帧率无关匀速下落
        self.y += self.speed * dt * 60
        # 水平方向受风力影响左右偏移
        self.x += self.wind_effect * wind_strength * dt * 60

        # 边界检测：雨滴超出屏幕上下左右范围则重置位置
        if self.y > self.height or self.x < 0 or self.x > self.width:
            self.reset()

    def reset(self):
        """
        雨滴重置函数
        雨滴飞出屏幕后，重新生成初始属性与位置，实现循环下雨
        """
        # 重置纵向位置到屏幕顶部外侧
        self.y = random.randint(-self.height, -20)
        # 重置横向随机位置
        self.x = random.randint(0, self.width)
        # 重新随机下落速度
        self.speed = random.randint(RAIN_DROP_SPEED_MIN, RAIN_DROP_SPEED_MAX)
        # 重新随机雨滴长度
        self.length = random.randint(RAIN_DROP_LENGTH_MIN, RAIN_DROP_LENGTH_MAX)
        # 重新随机透明度
        self.opacity = random.randint(150, 230)

    def draw(self, surface):
        """
        在指定画布上绘制带渐变拖尾的立体雨滴
        :param surface: 绘制目标画布/窗口
        """
        # 定义雨滴基础浅蓝色 + 透明度
        color = (180, 200, 255, self.opacity)
        # 限制渐变拖尾最大长度，避免拖尾过长
        fade_length = min(15, self.length // 3)

        # 循环绘制多层渐变短线，制作从上到下渐隐拖尾效果
        for i in range(fade_length):
            # 逐层降低透明度，实现顶端虚化
            alpha = int(self.opacity * (i / fade_length))
            # 生成渐变透明颜色
            fade_color = (180, 200, 255, alpha)
            # 绘制单段渐变线条
            pygame.draw.line(surface, fade_color,
                            (self.x, self.y + i),
                            (self.x, self.y + i + 1),
                            self.thickness)

        # 绘制雨滴实心主体线条（无渐变，清晰明亮）
        pygame.draw.line(surface, color,
                        (self.x, self.y + fade_length),
                        (self.x, self.y + self.length),
                        self.thickness)

        # 在雨滴最顶端绘制小圆点，模拟雨滴头部，提升真实感
        pygame.draw.circle(surface, color, (self.x, self.y), self.thickness // 2 + 1)