# jimeng-helper 项目说明书

## 项目概述

jimeng-helper 是一款集梦 AI 帮助工具，旨在提供便捷的图像处理辅助功能。

## 技术栈

- **语言**: Python 3.12.13
- **CLI 框架**: [Click](https://click.palletsprojects.com/)

## 功能列表

### 1. 图片背景透明化

将指定图片的背景移除，生成带透明背景的 PNG 图片。

## 项目结构

```
jimeng-helper/
├── docs/
│   └── project.md        # 项目说明书
├── jimeng_helper/         # 主程序包
│   ├── __init__.py
│   └── cli.py             # CLI 入口
└── pyproject.toml         # 项目配置
```
