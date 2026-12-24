import pygame
import sys
import os
from pathlib import Path

# 自动适配路径（打包）
if getattr(sys, 'frozen', False):
    os.chdir(sys._MEIPASS)

def main():
    pygame.init()
    from src.scenes.main_menu import GameCover

    game_cover = GameCover()  
    game_cover.run()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()