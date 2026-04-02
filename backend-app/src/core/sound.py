# -*- coding: utf-8 -*-
"""
音效管理器

使用 Pygame 程序化生成合成音效，无需外部音频文件。
支持正弦波、方波、噪声等波形，用于射击、爆炸、拾取道具等事件。
"""

import logging
import math
import struct
import pygame

_logger = logging.getLogger(__name__)


class SoundManager:
    _initialized = False
    _sounds: dict[str, pygame.mixer.Sound] = {}
    _muted = False

    @classmethod
    def init(cls) -> None:
        """初始化 mixer 并生成所有音效，失败时静默禁用音效。"""
        if cls._initialized:
            return
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            cls._initialized = True
            cls._generate_sounds()
            _logger.debug("音效模块初始化成功")
        except pygame.error as e:
            cls._initialized = False
            _logger.warning("音效模块初始化失败，将静音运行: %s", e)

    @classmethod
    def _make_wave(cls, freq: float, duration: float, volume: float = 0.3,
                   wave_type: str = "square") -> pygame.mixer.Sound:
        sample_rate = 22050
        n_samples = int(sample_rate * duration)
        buf = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            env = max(0, 1 - t / duration)
            if wave_type == "sine":
                val = math.sin(2 * math.pi * freq * t)
            elif wave_type == "square":
                val = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
            elif wave_type == "noise":
                val = (((i * 1103515245 + 12345) >> 16) & 0x7FFF) / 16383.5 - 1.0
            else:
                val = math.sin(2 * math.pi * freq * t)
            sample = int(val * volume * env * 32767)
            sample = max(-32768, min(32767, sample))
            buf.extend(struct.pack("<h", sample))
        return pygame.mixer.Sound(buffer=bytes(buf))

    @classmethod
    def _generate_sounds(cls):
        cls._sounds["shoot"] = cls._make_wave(880, 0.06, 0.15, "square")
        cls._sounds["shoot_spread"] = cls._make_wave(1100, 0.08, 0.12, "square")
        cls._sounds["hit"] = cls._make_wave(220, 0.1, 0.2, "noise")
        cls._sounds["explosion"] = cls._make_wave(100, 0.3, 0.25, "noise")
        cls._sounds["explosion_big"] = cls._make_wave(60, 0.5, 0.3, "noise")
        cls._sounds["item_pickup"] = cls._make_wave(660, 0.15, 0.2, "sine")
        cls._sounds["bomb"] = cls._make_wave(40, 0.6, 0.35, "noise")
        cls._sounds["player_hit"] = cls._make_wave(150, 0.2, 0.25, "noise")
        cls._sounds["menu_select"] = cls._make_wave(440, 0.08, 0.15, "sine")
        cls._sounds["menu_confirm"] = cls._make_wave(880, 0.12, 0.18, "sine")
        cls._sounds["game_over"] = cls._make_wave(200, 0.8, 0.2, "sine")
        cls._sounds["wave_clear"] = cls._make_wave(523, 0.3, 0.2, "sine")

    @classmethod
    def play(cls, name: str):
        if not cls._initialized or cls._muted:
            return
        sound = cls._sounds.get(name)
        if sound:
            sound.play()

    @classmethod
    def toggle_mute(cls):
        cls._muted = not cls._muted
        return cls._muted

    @classmethod
    def is_muted(cls) -> bool:
        return cls._muted
