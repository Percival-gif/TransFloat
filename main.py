"""TransFloat — Windows 实时翻译悬浮窗。

面向编程初学者的桌面翻译工具，支持中英文互译，
悬浮置顶、快捷键划词翻译，侧重编程报错信息翻译。

GitHub: https://github.com/yourname/TransFloat
"""

import json
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtGui import QIcon

from ui.float_window import FloatWindow


def load_config() -> dict:
    """加载用户配置文件。"""
    config_path = os.path.join(PROJECT_ROOT, "config", "settings.json")
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def show_setup_guide() -> None:
    """显示首次使用配置引导。"""
    msg = QMessageBox()
    msg.setWindowTitle("TransFloat — 首次配置")
    msg.setIcon(QMessageBox.Information)
    msg.setText("欢迎使用 TransFloat！\n\n"
                "翻译功能需要配置有道翻译 API 密钥（免费）：\n\n"
                "1. 打开 https://ai.youdao.com 注册账号\n"
                "2. 进入控制台 → 应用总览 → 创建应用\n"
                "3. 选择「自然语言翻译服务」→「文本翻译」\n"
                "4. 将获取的「应用ID」和「应用密钥」\n"
                "   填入 config/settings.json 文件中\n\n"
                "配置完成后重新启动即可使用翻译功能。")
    msg.setStandardButtons(QMessageBox.Ok)
    msg.exec()


def main():
    """应用入口函数。"""
    app = QApplication(sys.argv)
    app.setApplicationName("TransFloat")

    config = load_config()

    icon_path = os.path.join(PROJECT_ROOT, "resources", "icon.png")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    # 检查 API 是否已配置
    has_api = bool(config.get("youdao_app_key", "").strip()
                   and config.get("youdao_app_secret", "").strip())

    window = FloatWindow(
        app_key=config.get("youdao_app_key", ""),
        app_secret=config.get("youdao_app_secret", ""),
    )
    window.show()

    # 首次启动显示配置引导
    if not has_api:
        show_setup_guide()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
