"""QSS 样式定义。

定义应用的整体视觉风格：暗色科技风。
所有样式集中管理，方便统一调整。
"""

# 全局应用样式（QApplication 级别）
GLOBAL_STYLE = """
* {
    font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
}

QToolTip {
    background-color: #1e1e2e;
    color: #e0e0e0;
    border: 1px solid #3a3a50;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}
"""

# 颜色常量（方便代码中引用）
COLORS = {
    "bg_primary": "#141423",       # 主背景色
    "bg_secondary": "#1e1e2e",     # 次要背景色
    "bg_input": "#1e1e28",         # 输入框背景
    "border": "#3a3a50",           # 边框色
    "text_primary": "#e0e0e0",     # 主文字色
    "text_secondary": "#a0a0b0",   # 次要文字色
    "accent": "#00d4ff",           # 强调色（青色）
    "accent_hover": "#00b8e0",     # 强调色悬停
    "accent_pressed": "#009bbf",   # 强调色按下
    "btn_bg": "#3a3a50",           # 按钮背景
    "btn_hover": "#4a4a60",        # 按钮悬停
}
