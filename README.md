# TransFloat

> 🔤 Windows 实时翻译悬浮窗 — 选中即译，编程报错不再怕

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-green.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-lightgrey.svg)]()

![](resources/screenshot.png)

## 这是什么

**TransFloat** 是一款 Windows 桌面翻译工具，专为编程初学者设计。选中任何英文文本 → 按 `Ctrl+Alt+T` → 悬浮窗弹出中文翻译。

不再需要掏出手机拍照翻译报错信息。

## 功能

- 🖱️ **划词翻译** — 任意应用中选中文字，按 `Ctrl+Alt+T` 即时翻译
- 📝 **手动输入** — 在悬浮窗中直接输入或粘贴文字翻译
- 📖 **报错解释** — 内置 70+ 条编程术语库，自动识别并附加解释
- 📌 **始终置顶** — 悬浮窗常驻最上层，不影响当前工作
- 🎯 **拖拽移动** — 标题栏可拖动，位置自动记忆
- 🔔 **系统托盘** — 最小化到通知区域，不占用任务栏空间
- 🌐 **中英互译** — 自动检测语言方向

## 效果

```
选中: "NullPointerException: cannot read properties of undefined"

翻译:
  空指针异常：无法读取未定义的属性

  [术语解释]
    - NullPointerException -> 空指针异常（访问了空对象/null）
    - cannot read properties of undefined -> 无法读取undefined的属性
```

## 安装

### 方式一：下载 EXE（推荐）

从 [Releases](../../releases) 页面下载 `TransFloat.exe`，双击运行即可，无需安装 Python。

### 方式二：从源码运行

```bash
# 1. 克隆仓库
git clone https://github.com/yourname/TransFloat.git
cd TransFloat

# 2. 创建虚拟环境
python -m venv venv
venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置 API 密钥（见下方说明）
copy config\settings.example.json config\settings.json
# 编辑 config\settings.json，填入你的有道翻译 API 密钥

# 5. 运行
python main.py
```

### 方式三：自行打包

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name TransFloat --add-data "dict/error_terms.json;dict" --add-data "config/settings.json;config" main.py
```

## 获取 API 密钥

TransFloat 使用有道翻译 API（免费，每月 100 万字符额度）：

1. 打开 [ai.youdao.com](https://ai.youdao.com) 注册账号
2. 进入控制台 → 应用总览 → 创建应用
3. 选择「自然语言翻译服务」→「文本翻译」
4. 将获取的 **应用 ID** 和**应用密钥** 填入 `config/settings.json`

## 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Ctrl+Alt+T` | 翻译当前选中的文字 |
| 拖拽标题栏 | 移动悬浮窗 |
| 点击 ✕ | 最小化到托盘 |

## 技术栈

| 层级 | 技术 |
|------|------|
| GUI 框架 | PySide6 (Qt 6) |
| 翻译引擎 | 有道翻译 API |
| 热键监听 | keyboard |
| 打包工具 | PyInstaller |

## 项目结构

```
TransFloat/
├── main.py              # 应用入口
├── ui/
│   ├── float_window.py  # 悬浮窗主界面
│   └── styles.py        # QSS 样式
├── core/
│   ├── translator.py    # 翻译引擎封装
│   ├── hotkey.py        # 全局热键
│   └── clipboard.py     # 剪贴板操作
├── dict/
│   └── error_terms.json # 编程报错术语库
├── config/
│   ├── settings.example.json  # 配置模板
│   └── settings.json          # 用户配置（已 gitignore）
└── docs/                # 开发文档
```

## 许可

[MIT License](LICENSE)

---

> 由 Claude Code Agent 辅助开发 · 一个不懂代码的小白的需求驱动
