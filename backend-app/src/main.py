# -*- coding: utf-8 -*-
"""
星际飞行大战 — 程序入口

基于 Python + Pygame 的桌面飞机大战游戏。
含全局异常捕获与日志记录，确保异常可追溯并优雅退出。

操作说明：
  方向键/WASD  移动飞机
  空格/自动    射击
  B           使用炸弹清屏
  ESC         暂停游戏
  M           静音切换
"""

import os
import sys
import traceback

# 确保可导入 src 模块（以 backend-app 为工作目录）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 尽早初始化日志，以便后续模块记录
from src.core.logging_config import setup_logging, get_logger

setup_logging()
_logger = get_logger(__name__)


def _excepthook(exc_type, exc_value, exc_tb):
    """全局未捕获异常处理器，记录完整堆栈后退出。"""
    if exc_type is not None:
        lines = traceback.format_exception(exc_type, exc_value, exc_tb)
        _logger.critical("未捕获异常:\n%s", "".join(lines))
    sys.__excepthook__(exc_type, exc_value, exc_tb)


def main() -> int:
    """
    游戏主入口。

    :return: 退出码，0 表示正常退出，非 0 表示异常退出
    """
    sys.excepthook = _excepthook

    try:
        from src.game.engine import Game

        game = Game()
        _logger.info("游戏启动")
        game.run()
        _logger.info("游戏正常退出")
        return 0

    except Exception as e:
        _logger.exception("游戏运行异常: %s", e)
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
