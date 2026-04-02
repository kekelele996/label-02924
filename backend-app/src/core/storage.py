# -*- coding: utf-8 -*-
"""
排行榜本地持久化模块

使用 JSON 文件存储 TOP N 分数，支持加载、保存、新增记录及高分判定。
数据目录：backend-app/data/，文件：leaderboard.json
"""

import json
import logging
import os
from datetime import datetime

from .settings import LEADERBOARD_FILE, DATA_DIR, MAX_LEADERBOARD_ENTRIES

_logger = logging.getLogger(__name__)


def _ensure_data_dir() -> None:
    """确保数据目录存在。"""
    os.makedirs(DATA_DIR, exist_ok=True)


def load_leaderboard() -> list[dict]:
    """
    从 JSON 文件加载排行榜，按分数降序。

    :return: 排行榜列表，异常或文件不存在时返回空列表
    """
    _ensure_data_dir()
    if not os.path.exists(LEADERBOARD_FILE):
        return []
    try:
        with open(LEADERBOARD_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return sorted(data, key=lambda e: e.get("score", 0), reverse=True)
    except (json.JSONDecodeError, IOError) as e:
        _logger.warning("排行榜加载失败: %s，将使用空列表", e)
    return []


def save_leaderboard(entries: list[dict]) -> None:
    """
    将排行榜写入 JSON 文件。

    :param entries: 排行榜条目列表，会按分数排序并截断至 MAX_LEADERBOARD_ENTRIES
    """
    _ensure_data_dir()
    entries = sorted(entries, key=lambda e: e.get("score", 0), reverse=True)
    entries = entries[:MAX_LEADERBOARD_ENTRIES]
    try:
        with open(LEADERBOARD_FILE, "w", encoding="utf-8") as f:
            json.dump(entries, f, ensure_ascii=False, indent=2)
    except IOError as e:
        _logger.error("排行榜保存失败: %s", e)
        raise  # 调用方可决定是否继续运行


def add_score(name: str, score: int, wave: int) -> list[dict]:
    """
    添加一条新分数并保存。

    :param name: 玩家名称
    :param score: 分数
    :param wave: 到达波次
    :return: 更新后的完整排行榜
    """
    entries = load_leaderboard()
    entry = {
        "name": name,
        "score": score,
        "wave": wave,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    entries.append(entry)
    entries = sorted(entries, key=lambda e: e.get("score", 0), reverse=True)
    entries = entries[:MAX_LEADERBOARD_ENTRIES]
    save_leaderboard(entries)
    return entries


def is_high_score(score: int) -> bool:
    """
    判断分数是否可入榜。

    :param score: 分数，≤0 恒为 False
    :return: 榜未满或超过最后一名时为 True
    """
    if score <= 0:
        return False
    entries = load_leaderboard()
    if len(entries) < MAX_LEADERBOARD_ENTRIES:
        return True
    return score > entries[-1].get("score", 0)
