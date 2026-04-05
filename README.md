# jimeng-helper

集梦 AI 帮助工具，提供便捷的图像处理辅助功能。

## 环境要求

- Python >= 3.12

## 安装

```bash
git clone <repo-url>
cd jimeng-helper
pip install -e .
```

## 依赖

| 包 | 用途 |
|---|---|
| click >= 8.1 | CLI 框架 |
| Pillow >= 10.0 | 图像读写与像素操作 |
| numpy >= 1.26 | 高性能数组计算 |

## 功能

### 1. 图片背景透明化 (`bg-transparent`)

将目录中所有 PNG 图片的纯白色背景智能转为透明，输出到同目录下的 `output/` 子目录。

**算法原理** — Flood-Fill 边缘连通扩散：

1. 从图片四条边收集所有白色像素作为种子点
2. BFS 8 方向向内扩散，标记与边缘连通的白色区域为背景
3. 前景内部被包围的白色不会被误伤
4. 背景与前景交界处做抗锯齿半透明过渡，边缘更自然

**使用方式：**

```bash
# 基本用法
jimeng-helper bg-transparent /path/to/png/directory

# 调整白色容差（默认 30，值越大越宽松）
jimeng-helper bg-transparent -t 50 /path/to/png/directory
```

**输出示例：**

```
input_dir/
├── image1.png
├── image2.png
└── output/
    ├── image1.png
    └── image2.png
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|---|---|---|
| `DIRECTORY` | 包含 PNG 图片的目录路径 | (必填) |
| `-t, --threshold` | 白色容差阈值 (0-255) | 30 |

## 项目结构

```
jimeng-helper/
├── docs/
│   └── project.md            # 项目说明书
├── jimeng_helper/
│   ├── __init__.py
│   ├── cli.py                # CLI 入口
│   └── transparent.py        # 背景透明化核心算法
├── pyproject.toml            # 项目配置
└── README.md
```
