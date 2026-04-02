# -*- coding: utf-8 -*-
"""
日志配置模块

统一配置游戏日志：文件输出 + 控制台输出，UTF-8 编码。
日志文件位于应用根目录下的 logs/ 文件夹。
"""

import logging
import os
import sys

# 应用根目录（backend-app/）
_APP_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_LOG_DIR = os.path.join(_APP_ROOT, "logs")
_LOG_FILE = os.path.join(_LOG_DIR, "game.log")

# 默认日志级别
_DEFAULT_LEVEL = logging.INFO
_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
_DATE_FMT = "%Y-%m-%d %H:%M:%S"

_initialized = False


def setup_logging(
    level: int = _DEFAULT_LEVEL,
    log_file: str | None = _LOG_FILE,
    console: bool = True,
) -> logging.Logger:
    """
    初始化并配置全局日志。

    :param level: 日志级别，默认 INFO
    :param log_file: 日志文件路径，None 表示仅控制台输出
    :param console: 是否同时输出到控制台
    :return: 配置后的 root logger
    """
    global _initialized
    root = logging.getLogger()
    if _initialized:
        return root

    root.setLevel(level)
    root.handlers.clear()

    formatter = logging.Formatter(_FORMAT, datefmt=_DATE_FMT)

    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        fh = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        fh.setLevel(level)
        fh.setFormatter(formatter)
        root.addHandler(fh)

    if console:
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(level)
        ch.setFormatter(formatter)
        root.addHandler(ch)

    _initialized = True
    return root


def get_logger(name: str) -> logging.Logger:
    """获取指定模块的 logger，便于子模块使用。"""
    return logging.getLogger(name)
