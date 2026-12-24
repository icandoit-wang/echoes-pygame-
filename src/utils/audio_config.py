# src/utils/audio_config.py
import pygame

BGM_VOLUME = 0.3    # 背景音乐默认音量
SFX_VOLUME = 0.5    # 音效默认音量

def set_bgm_volume(volume):
    global BGM_VOLUME
    BGM_VOLUME = max(0.0, min(1.0, volume))
    pygame.mixer.music.set_volume(BGM_VOLUME)

def set_sfx_volume(volume):
    global SFX_VOLUME
    SFX_VOLUME = max(0.0, min(1.0, volume))

def get_bgm_volume():
    return BGM_VOLUME

def get_sfx_volume():
    return SFX_VOLUME