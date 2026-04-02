# 项目设计文档 - 星际飞行大战

## 1. 系统架构

```mermaid
flowchart TD
    ENTRY[main.py 入口] --> ENGINE[Game Engine 游戏引擎]
    ENGINE --> SM[State Machine 状态机]
    SM --> MENU[MainMenu 主菜单]
    SM --> PLAY[Playing 游戏进行]
    SM --> PAUSE[PauseScreen 暂停]
    SM --> OVER[GameOverScreen 结束]
    SM --> LB[LeaderboardScreen 排行榜]

    PLAY --> PLAYER[Player 玩家飞机]
    PLAY --> WAVE[WaveManager 波次管理]
    PLAY --> COLL[CollisionManager 碰撞检测]
    PLAY --> HUD[HUD 信息显示]

    WAVE --> NE[NormalEnemy 普通机]
    WAVE --> EE[EliteEnemy 精英机]
    WAVE --> BE[BossEnemy Boss机]

    PLAYER --> PB[PlayerBullet 玩家子弹]
    NE & EE & BE --> EB[EnemyBullet 敌方子弹]
    NE & EE & BE --> ITEM[PowerUp 道具]
    COLL --> EXP[Explosion 爆炸特效]

    OVER --> STORAGE[storage.py JSON持久化]
    LB --> STORAGE

    subgraph Core 核心模块
        SETTINGS[settings.py 全局配置]
        RENDERER[renderer.py 图形绘制]
        SOUND[sound.py 合成音效]
        STORAGE
    end

    subgraph Background 背景层
        STAR[Starfield 视差星空]
        GRAD[Gradient 渐变背景]
    end
```

## 2. 数据模型

本项目为纯前端桌面游戏，无数据库。唯一的持久化数据为排行榜 JSON 文件。

### 排行榜数据结构 (`data/leaderboard.json`)

```json
[
  {
    "name": "玩家名称",
    "score": 12800,
    "wave": 8,
    "date": "2026-02-20 14:30"
  }
]
```

- 最多存储 10 条记录
- 按分数降序排列
- 新记录自动插入并截断

## 3. 接口清单

纯前端桌面应用，无 HTTP 接口。核心内部接口如下：

| 模块 | 方法 | 描述 |
|------|------|------|
| Game | run() | 游戏主循环入口 |
| Player | update(dt, keys) | 更新玩家位置与状态 |
| Player | try_shoot(time, group) | 发射子弹 |
| Player | take_damage(dmg) | 受到伤害 |
| Player | activate_shield() | 激活护盾 |
| Player | activate_spread() | 激活散弹 |
| WaveManager | update(dt, group) | 更新波次，生成敌机 |
| CollisionManager | check_*() | 各类碰撞检测 |
| storage | load_leaderboard() | 读取排行榜 |
| storage | add_score(name, score, wave) | 添加新分数 |
| SoundManager | play(name) | 播放合成音效 |

## 4. 页面清单

| 页面/状态 | 功能描述 |
|-----------|---------|
| 主菜单 (MENU) | 游戏标题动画、三选项（开始游戏/排行榜/退出）、键盘导航 |
| 游戏进行 (PLAYING) | 核心游戏画面：星空背景、玩家飞机、敌机编队、子弹、道具、爆炸特效、HUD |
| 暂停 (PAUSED) | 半透明遮罩 + 暂停面板、继续/返回主菜单选项 |
| 游戏结束 (GAME_OVER) | 最终分数展示、高分时输入名字、再来一局/返回主菜单 |
| 排行榜 (LEADERBOARD) | TOP 10 记录展示、金银铜排名高亮、可滚动 |

## 5. 示例数据规划

排行榜预置 5 条示例记录：
- ACE: 12800 分，第 8 波
- NOVA: 9500 分，第 6 波
- BLAZE: 7200 分，第 5 波
- STORM: 5100 分，第 4 波
- HAWK: 3600 分，第 3 波

数据文件：`data/leaderboard.json`，随应用加载注入。

## 6. 前端设计规范

### 6.1 设计方向

- 美学风格：深空赛博朋克 (Deep Space Cyberpunk) — 深邃的太空背景搭配霓虹色调的 UI 和游戏元素
- 设计关键词：霓虹、深空、像素感、动感、沉浸

### 6.2 色彩体系

| 用途 | 色值 | 说明 |
|------|------|------|
| 主色（玩家/UI 强调） | #00DCE8 (0,220,235) | 青色霓虹，用于玩家飞机、UI高亮、子弹 |
| 辅色（危险/敌方） | #DC2832 (220,40,50) | 红色，用于 Boss、敌方子弹、危险提示 |
| 强调色（得分/奖励） | #FFD732 (255,215,50) | 金色，用于分数、排名、道具高亮 |
| 背景顶部 | #050519 (5,5,25) | 深空黑蓝 |
| 背景底部 | #0F0A28 (15,10,40) | 深紫黑 |
| 正常敌机 | #3CD250 (60,210,80) | 绿色 |
| 精英敌机 | #FFB428 (255,180,40) | 琥珀色 |
| 护盾道具 | #3C8CFF (60,140,255) | 蓝色 |
| 散弹道具 | #FFA01E (255,160,30) | 橙色 |
| 炸弹道具 | #FF323C (255,50,60) | 亮红 |

色彩遵循 60-30-10 法则：60% 深色背景，30% 中性 UI 元素，10% 霓虹强调色。

### 6.3 字体体系

- 使用 Pygame SysFont 优先加载 Consolas/Menlo/Courier New，呈现复古等宽科幻感
- 字号阶梯：12(提示) / 14(说明) / 16(正文) / 18(次标题) / 24(菜单项) / 32(标题) / 38(主标题)
- 重要信息使用加粗

### 6.4 间距与布局

- 竖版画面 480×720，模拟经典街机比例
- UI 元素居中对齐，留白适度
- 菜单项间距 55-60px
- 面板内边距 20px
- 圆角半径 8-10px

### 6.5 组件规范

- 面板组件：半透明深色背景 + 霓虹色细边框 + 圆角
- 选中态：内嵌高亮面板 + 字号放大 + 颜色变亮
- 血量条：圆角矩形，绿色（>30%）/ 红色（≤30%）
- Boss 血量条：置于 Boss 上方，红色主题

### 6.6 动效规范

- 过渡时长：快 80ms / 中 150ms / 慢 300ms
- 引擎火焰：6 帧循环动画
- Boss 旋转内部结构：持续缓慢旋转
- 精英机脉冲光效：正弦波缩放
- 爆炸粒子：14 粒子扩散 + 颜色渐变 (白→黄→橙→红) + 透明度衰减
- 菜单标题浮动：正弦波 Y 轴偏移
- 场景淡入：alpha 渐变
- 分数滚动：平滑插值到目标值
- 子弹辉光：外围半透明光圈
- 道具闪烁：正弦波尺寸脉冲

### 6.7 平台适配说明

- 目标平台：Windows / macOS / Linux 桌面
- 使用 Pygame 跨平台 API
- 音效使用程序合成波形，无需外部音频文件
- 图形使用基本几何绘制，无需外部图片素材
- 排行榜使用本地 JSON 文件持久化
- 启动脚本自动处理 Python 环境与依赖安装

### 6.8 图片与媒体资源清单

本项目不使用外部图片或音频文件。所有视觉效果通过 Pygame 基本图形绘制（多边形、圆形、线条），所有音效通过程序合成波形生成。这保证了零外部依赖、跨平台一致性、极小的项目体积。
