# 项目指引文档

> **最后更新：2026-06-27**

---

## 📁 项目文档索引

本项目所有标准文档位于 `docs/` 文件夹。如果你是首次参与本项目，请按以下顺序阅读：

| 序号 | 文档 | 路径 | 说明 |
|------|------|------|------|
| 1 | 📋 **开发需求** | [requirements.md](requirements.md) | 项目功能需求、非功能需求、用户故事 |
| 2 | 🔧 **技术选型** | [tech-stack.md](tech-stack.md) | 技术栈、目录结构、依赖清单 |
| 3 | 📐 **编码规范** | [coding-standards.md](coding-standards.md) | 代码风格、注释规范、开发原则、禁止事项 |
| 4 | 🗺️ **执行计划** | [execution-plan.md](execution-plan.md) | 分阶段开发计划、里程碑、验收标准 |

---

## 📝 开发日志

开发日志位于 `dev-logs/` 文件夹，按日期命名（如 `2026-06-27.md`）。

- 每次开发会话结束后更新
- 记录：**当日完成事项** + **待办事项** + **遇到的问题**

---

## 🚀 快速开始

### 环境搭建
1. 确认 Python 3.11+ 已安装：`python --version`
2. 在项目根目录创建虚拟环境：`python -m venv venv`
3. 激活虚拟环境：`venv\Scripts\activate`
4. 安装依赖：`pip install -r requirements.txt`

### 运行应用
```bash
python main.py
```

### 打包 EXE（阶段 5）
```bash
build.bat
```

---

## 🗂️ 项目目录总览

```
TransFloat/                   # 项目根目录
├── main.py                   # 🚀 应用入口
├── requirements.txt          # 📦 Python 依赖
├── build.bat                 # 📦 打包脚本
├── ui/                       # 🎨 UI 层
│   ├── float_window.py       #    悬浮窗主界面
│   ├── tray_icon.py          #    系统托盘
│   └── styles.py             #    QSS 样式
├── core/                     # ⚙️ 核心逻辑层
│   ├── translator.py         #    翻译引擎
│   ├── hotkey.py             #    全局热键
│   └── clipboard.py          #    剪贴板操作
├── dict/                     # 📖 术语库
│   ├── error_terms.json      #    报错术语数据
│   └── dict_manager.py       #    术语库管理
├── config/                   # ⚙️ 配置
│   └── settings.json         #    用户配置文件
├── resources/                # 🖼️ 资源文件
│   └── icon.png              #    应用图标
├── docs/                     # 📚 项目文档
│   ├── project-guide.md      #    ⭐ 本文件 — 项目指引
│   ├── requirements.md       #    开发需求
│   ├── tech-stack.md         #    技术选型
│   ├── coding-standards.md   #    编码规范
│   └── execution-plan.md     #    执行计划
└── dev-logs/                 # 📝 开发日志
    └── 2026-06-27.md         #    今日日志
```

---

## 👤 角色说明

本项目的开发者是 **Claude Code Agent**，在你（项目 Owner）的指导下进行开发。

- **你（Owner）**：做决策、确认需求、验收成果
- **Agent（执行者）**：写代码、写文档、执行开发计划
- **沟通方式**：Agent 提出方案 → 你确认 → Agent 执行 → 你验收

---

*版本：v1.0 | 创建日期：2026-06-27*
