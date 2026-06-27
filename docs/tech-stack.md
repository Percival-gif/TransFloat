# 技术选型文档

## 技术栈总览

| 层级 | 技术 | 选型理由 |
|------|------|----------|
| **运行环境** | Python 3.11+ | Windows 原生支持好，生态丰富 |
| **GUI 框架** | PySide6 (Qt 6) | 原生窗口控制、系统托盘、全局热键、现代UI |
| **翻译 API** | 有道翻译 API | 免费额度充足，中英互译质量高，国内访问稳定 |
| **打包工具** | PyInstaller | 打包为单文件 .exe，用户无需安装 Python |
| **配置存储** | JSON 配置文件 | 轻量、人类可读 |
| **报错词库** | JSON 格式术语表 | 易维护、易扩展 |

---

## 详细技术说明

### 1. Python 3.11+
- Windows 安装简单（官网一键安装包）
- 丰富的第三方库支持
- 适合快速开发桌面工具

### 2. PySide6 (Qt 6 for Python)
- **官方 Qt 的 Python 绑定**，LGPL 协议，商用友好
- 原生支持：
  - `WindowStaysOnTopHint` → 始终置顶
  - `QSystemTrayIcon` → 系统托盘
  - `QHotkey`（第三方库）→ 全局快捷键
  - `setWindowOpacity()` → 半透明效果
  - QSS 样式表 → 科技感 UI
- 比 Electron 轻量得多（不需要内嵌 Chromium）

### 3. 有道翻译 API
- 官方提供 Python SDK
- 免费额度：每月 100 万字符（个人开发者足够）
- 支持语种自动检测
- 国内网络延迟低

### 备选方案
| 方案 | 优点 | 缺点 |
|------|------|------|
| 百度翻译 API | 中文支持好 | 免费额度较少 |
| Google 翻译 | 免费 | 需要代理，不稳定 |
| 本地模型 (Ollama) | 离线可用 | 翻译质量不如云端，占用资源大 |

---

## 项目目录结构

```
TransFloat/
├── main.py                 # 应用入口
├── ui/
│   ├── __init__.py
│   ├── float_window.py     # 悬浮窗主界面
│   ├── tray_icon.py        # 系统托盘
│   └── styles.py           # QSS 样式定义
├── core/
│   ├── __init__.py
│   ├── translator.py       # 翻译引擎封装
│   ├── hotkey.py           # 全局热键监听
│   └── clipboard.py        # 剪贴板/划词获取
├── dict/
│   ├── __init__.py
│   ├── error_terms.json    # 编程报错术语库
│   └── dict_manager.py     # 术语库管理
├── config/
│   ├── __init__.py
│   └── settings.json       # 用户配置
├── resources/
│   └── icon.png            # 应用图标
├── docs/                   # 项目文档
├── dev-logs/               # 开发日志
├── requirements.txt        # Python 依赖
└── build.bat               # 打包脚本
```

---

## 依赖清单 (requirements.txt)

```
PySide6>=6.5.0          # GUI 框架
keyboard>=0.13.5         # 全局热键监听
requests>=2.31.0         # HTTP 请求
pyperclip>=1.8.2         # 剪贴板操作
pyinstaller>=6.0.0       # 打包工具（开发环境）
```

---

*版本：v1.0 | 创建日期：2026-06-27*
