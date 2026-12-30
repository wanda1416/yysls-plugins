# 燕云十六声 · 律匠公开插件集（yysls-plugins）

[lvjiang（律匠）](https://github.com/wanda1416/lvjiang) 桌面端的官方公开外置插件仓库。所有插件均基于图像识别与常规输入操作实现，不读取游戏内存、不修改游戏文件。

## 包含插件

| 插件 ID | 名称 | 功能简介 | 最低宿主版本 |
| --- | --- | --- | --- |
| `yysls` | 燕云十六声 | 装备管理、评分、材料识别、毕业率、备战方案与核心游戏配置/工作流 | `0.16.5` |
| `yysls_tuning` | 燕云调律 | 自动调律工作流、调律规则、实时总览与调律历史/匿名统计 | `0.16.5` |
| `yysls_story` | 燕云剧情 | 剧情选项文案库匹配、`story_*` 内置函数与文案编辑器（支持桌面端与 Android） | `0.16.5` |
| `yysls_linger` | 袅袅之音 | 袅袅之音物品清单管理与同步（桌面端） | `0.16.5` |
| `yysls_chess` | 残局助手 | 识别「王大演的棋局」象棋残局，内置求解或调用外部 UCCI/UCI 引擎算出杀棋并可选自动落子 | `0.16.0` |
| `yysls_gomoku` | 五子棋助手 | 识别五子棋盘面与落子状态，按棋型评分自动对弈或提示落点 | `0.16.3` |
| `yysls_quiz` | 答题助手 | 实时监听游戏内答题界面，识别题干与选项并自动匹配答案 | `0.16.3` |

## 安装

### 方式一：通过插件中心安装（推荐）

律匠桌面端已预置本仓库主分支（`main`）：

1. 打开律匠桌面端「通用 → 插件管理 → 插件中心」
2. 点击「刷新目录」，按需下载对应公开插件
3. 切回「已安装」页签勾选启用并保存，重启后生效

### 方式二：手动放入或开发挂载

将单个插件目录放入律匠外置插件目录：

```text
<lvjiang>/
  plugins/
    yysls_chess/
    yysls_gomoku/
    yysls_quiz/
```

开发调试时也可通过 `-reg` 显式挂载：

```bash
lvjiang.exe -reg yysls_chess@/path/to/yysls-plugins/yysls_chess
```

## 插件说明

### 残局助手（`yysls_chess`）

- **盘面识别**：按交点灰度切出 9×10 棋盘，红黑分流后逐子 OCR 认兵种，单子位移差分跟踪局面。
- **内置求解与外部引擎**：内置 αβ + 迭代加深 + 置换表求解正将死；复杂残功局可切换为 UCCI/UCI 外部引擎（如 Pikafish），本仓库不打包、不分发引擎。外部引擎配置见 [docs/engine.md](docs/engine.md)（英文版 [docs/engine.en.md](docs/engine.en.md)）。
- **模式与自动下一局**：支持「只提示」与「自动落子」两种模式，可选一局结束后自动点击「再来一局」并设置局数上限（1~99）。
- **配置文件**：保存于 `<lvjiang>/config/session/yysls_chess/settings.json`，落子失败留证于 `<lvjiang>/logs/diagnostics/chess/`。

### 五子棋助手（`yysls_gomoku`）

- 支持实时识别棋盘与黑白子占位，自动计算攻防棋型并提示或自动落子。

### 答题助手（`yysls_quiz`）

- 监控答题界面布局变化，通过宿主 OCR 提取题干与选项并辅助定位答案。

## 目录结构

```text
yysls-plugins/
  yysls/               燕云十六声核心插件（装备/评分/毕业率/备战方案/工作流）
  yysls_tuning/        燕云调律插件（自动调律/规则/历史/统计）
  yysls_story/         燕云剧情插件（剧情选项匹配/内置函数）
  yysls_linger/        袅袅之音插件（清单管理/同步）
  yysls_chess/         象棋残局助手（plugin.toml / core / runtime / ui / i18n）
  yysls_gomoku/        五子棋助手（plugin.toml / core / ui / i18n）
  yysls_quiz/          答题助手（plugin.toml / core / ui / i18n）
  tests/               各插件单元测试与 UI 回归
  docs/                外部引擎说明等文档
```

## 开发与测试

分支约定：`main` 仅承载已验证可发布的线上版本（供客户端插件中心直接拉取）；日常开发在 `dev` 分支进行。

运行测试前请通过 `LVJIANG_HOME` 指定本地 lvjiang 宿主仓库根目录（未设置时默认查找同级目录 `../lvjiang`）：

```bash
LVJIANG_HOME=/path/to/lvjiang python -m pytest tests -q
python -m ruff check .
```

## 免责声明

本项目仅供本地辅助与学习交流，请遵守相关游戏用户协议；自动操作存在封禁与误操作风险，使用后果由使用者自负。本仓库不附带任何第三方引擎，外部引擎的获取与合规由使用者自行负责。

## 许可证

本项目采用 **MIT + No Claude（MITNC-1.0）**：在 MIT 的基础上，明确将所有权利保留在
Anthropic PBC 及其关联方、以及其运营的 Claude / Claude Code / ClaudeBot 等系统之外——
它们不得访问、抓取、训练、微调、蒸馏或评估本项目。其他人仍可自由使用、修改、分发与商用，
但分发时须保留本许可与第 2 条。

完整文本见 [LICENSE](LICENSE)；该许可由 [the-shop/mitnc](https://github.com/the-shop/mitnc) 提出。
所依赖的 lvjiang 宿主、外部引擎与 OCR 组件各自遵循其原有许可。
