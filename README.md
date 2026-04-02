# 星际飞行大战 (Space Striker)

基于 Python + Pygame 的桌面飞机大战游戏，支持 Windows / macOS / Linux。

## 1. How to Run

### 快速启动（推荐）

**Linux / macOS:**
```bash
chmod +x start.sh
./start.sh
```

**Windows:**
```bash
start.bat
```

启动脚本会自动检测 Python 环境、创建虚拟环境、安装依赖并启动游戏。

> **关于 Pygame 版本**：本项目使用 `pygame-ce`（Pygame Community Edition），它是原版 Pygame 的社区维护分支，API 完全兼容，且支持最新版 Python（3.12+/3.14+）。如果你的环境中已安装原版 `pygame` 且 Python 版本 ≤ 3.11，也可将 `requirements.txt` 中的 `pygame-ce` 替换为 `pygame`。

### 手动启动

```bash
cd backend-app
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/main.py
```

## 2. Services

| 服务 | 说明 |
|------|------|
| Pygame 桌面应用 | 运行后直接打开游戏窗口 (480×720) |

## 3. 测试账号

本项目为单机游戏，无需登录账号。

## 4. 题目内容

帮我使用python制作一个飞机大战的游戏

## 5. 项目结构

```
label-02924/
├── start.sh                   # Linux/macOS 一键启动
├── start.bat                  # Windows 一键启动
├── backend-app/               # 游戏主目录
│   ├── src/
│   │   ├── main.py            # 游戏入口
│   │   ├── core/              # 核心模块
│   │   │   ├── settings.py    # 全局配置与常量
│   │   │   ├── renderer.py    # 图形绘制工具
│   │   │   ├── sound.py       # 合成音效管理
│   │   │   ├── storage.py     # 排行榜 JSON 持久化
│   │   │   └── logging_config.py # 日志配置
│   │   ├── game/              # 游戏逻辑
│   │   │   ├── engine.py      # 游戏引擎与状态机
│   │   │   ├── player.py      # 玩家飞机
│   │   │   ├── enemies.py     # 敌机（普通/精英/Boss）
│   │   │   ├── bullets.py     # 子弹系统
│   │   │   ├── items.py       # 道具系统
│   │   │   ├── explosion.py   # 爆炸粒子特效
│   │   │   ├── waves.py       # 波次/关卡管理
│   │   │   ├── collision.py   # 碰撞检测
│   │   │   └── starfield.py   # 视差星空背景
│   │   └── ui/                # 界面模块
│   │       ├── menu.py        # 主菜单
│   │       ├── hud.py         # 游戏内 HUD
│   │       ├── pause.py       # 暂停界面
│   │       ├── gameover.py    # 游戏结束界面
│   │       └── leaderboard_ui.py # 排行榜界面
│   ├── data/
│   │   └── leaderboard.json   # 排行榜数据（预置5条记录）
│   ├── logs/                 # 运行时日志（game.log，自动创建）
│   ├── assets/
│   │   └── fonts/
│   │       ├── NotoSansCJKsc-Regular.otf  # 内嵌中文字体（主）
│   │       └── NotoSansSC-Regular.ttf     # 备用
│   └── requirements.txt       # Python 依赖
├── docs/
│   └── project_design.md      # 设计文档
├── .gitignore
└── README.md
```

## 6. 功能清单

- [x] 玩家飞机操控（方向键/WASD 移动，自动射击/空格射击）
- [x] 三种敌机类型：普通机（直线下落）、精英机（正弦波移动，可射击）、Boss 机（巡逻+俯冲+弹幕）
- [x] 子弹系统：玩家子弹 + 敌方子弹，精准碰撞检测
- [x] 道具系统：护盾（5 秒无敌）、散弹（6 秒五向射击）、炸弹（清屏）
- [x] 波次/关卡机制：难度递增，每 5 波出现 Boss
- [x] 爆炸粒子特效：多粒子扩散，白→黄→橙→红颜色渐变
- [x] 视差星空背景：三层不同速度的星星
- [x] 计分系统：击杀得分，分数滚动动画
- [x] 排行榜系统：本地 JSON 持久化，TOP 10 排名
- [x] 完整 UI 状态机：主菜单 → 游戏 → 暂停 → 结束 → 排行榜
- [x] 合成音效：射击、爆炸、拾取道具等音效（程序生成，无需外部文件）
- [x] 玩家无敌帧：受伤后 2 秒闪烁无敌
- [x] Boss 血量条：实时显示 Boss 剩余生命
- [x] 游戏结束高分输入：达到排行榜分数时可输入名字
- [x] 静音切换：按 M 键 

## 操作说明

| 按键 | 功能 |
|------|------|
| 方向键 / WASD | 移动飞机 |
| 空格 | 射击（默认自动射击） |
| B | 使用炸弹清屏 |
| ESC | 暂停游戏 |
| M | 静音/取消静音 |
| 回车 | 确认选择 |

## 编码说明

本项目所有文件使用 UTF-8 编码，确保中文正常显示：
- 源代码：UTF-8 without BOM
- 所有 Python 文件包含 `# -*- coding: utf-8 -*-` 声明
- JSON 数据文件使用 `ensure_ascii=False` 保持中文原样
- 启动脚本设置 `LANG=zh_CN.UTF-8` (Linux/macOS) 和 `chcp 65001` (Windows)

## 7. 开发与数据说明

本项目排行榜预置 5 条示例记录用于演示：
- **数据来源**：`backend-app/data/leaderboard.json`
- **用途**：展示排行榜功能，游戏中产生的新分数会自动写入
- **重置方式**：删除 `leaderboard.json` 文件即可清空排行榜
