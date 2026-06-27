"""悬浮窗主界面。

始终置顶的翻译悬浮窗，支持：
- 手动输入翻译 + 快捷键划词翻译
- 标题栏拖拽移动 + 关闭按钮
- 系统托盘最小化
- 加载动画 + 淡入效果
- 窗口位置记忆
"""

import json
import os

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QPushButton, QLabel,
    QSystemTrayIcon, QMenu, QApplication,
    QSizePolicy,
)
from PySide6.QtCore import Qt, Signal, QThread, QTimer, QPropertyAnimation, QEasingCurve, QPoint
from PySide6.QtGui import (
    QAction, QMouseEvent, QIcon, QPixmap,
    QPainter, QColor, QFont,
)

from core.translator import Translator
from core.hotkey import HotkeyManager
from core.clipboard import get_selected_text


# ---- 常量 ----

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETTINGS_PATH = os.path.join(PROJECT_ROOT, "config", "settings.json")


def _save_window_pos(x: int, y: int) -> None:
    """保存窗口位置到配置文件。"""
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception:
        cfg = {}
    cfg["window_x"] = x
    cfg["window_y"] = y
    try:
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=4, ensure_ascii=False)
    except Exception:
        pass


def _load_window_pos() -> tuple[int | None, int | None]:
    """从配置文件读取上次窗口位置。"""
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        return cfg.get("window_x"), cfg.get("window_y")
    except Exception:
        return None, None


# ---- TitleBar ----

class TitleBar(QLabel):
    """可拖拽标题栏 + 关闭按钮。"""

    def __init__(self, text: str, parent: QWidget) -> None:
        super().__init__(text, parent)
        self.setFixedHeight(32)
        self.setAlignment(Qt.AlignCenter)
        self.setCursor(Qt.OpenHandCursor)
        self._drag_pos: QPoint | None = None

        self.setStyleSheet("""
            QLabel {
                color: #00d4ff;
                font-size: 13px;
                font-weight: bold;
                background-color: rgba(30, 30, 45, 180);
                border-radius: 8px;
                padding: 0 8px;
            }
            QLabel:hover {
                background-color: rgba(40, 40, 60, 200);
            }
        """)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()
            self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._drag_pos is not None:
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.window().move(self.window().pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._drag_pos = None
        self.setCursor(Qt.OpenHandCursor)


class CloseButton(QPushButton):
    """标题栏关闭按钮 — 最小化到托盘。"""

    def __init__(self, parent: QWidget) -> None:
        super().__init__("✕", parent)
        self.setFixedSize(24, 24)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                color: #aaa;
                background: transparent;
                border: none;
                font-size: 14px;
                font-weight: bold;
                border-radius: 4px;
            }
            QPushButton:hover {
                color: #fff;
                background-color: #e04040;
            }
        """)


# ---- 翻译线程 ----

class TranslateWorker(QThread):
    """后台翻译线程，不阻塞 UI。"""
    translation_finished = Signal(dict)

    def __init__(self, translator: Translator, text: str) -> None:
        super().__init__()
        self.translator = translator
        self.text = text

    def run(self) -> None:
        result = self.translator.translate(self.text)
        self.translation_finished.emit(result)


# ---- 主窗口 ----

class FloatWindow(QWidget):
    """翻译悬浮窗。"""

    def __init__(self, app_key: str = "", app_secret: str = "") -> None:
        super().__init__()

        self.setWindowTitle("TransFloat")
        self.setWindowFlags(
            Qt.WindowStaysOnTopHint
            | Qt.FramelessWindowHint
            | Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.resize(380, 260)
        self.setMinimumSize(320, 220)

        # 翻译器
        self.translator = Translator(app_key=app_key, app_secret=app_secret)
        self._worker: TranslateWorker | None = None

        # 加载动画
        self._load_timer = QTimer(self)
        self._load_timer.timeout.connect(self._animate_loading)
        self._load_dots = 0

        # 热键
        self.hotkey = HotkeyManager()
        self.hotkey.hotkey_triggered.connect(self._on_hotkey_triggered)

        self._setup_ui()
        self._setup_tray()
        self._restore_position()

        self.hotkey.start()

    # ================================================================
    #  UI 构建
    # ================================================================

    def _setup_ui(self) -> None:
        """构建全部界面组件。"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 10)
        layout.setSpacing(5)

        # ---------- 标题栏行 ----------
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)

        self.title_bar = TitleBar("TransFloat", self)
        header.addWidget(self.title_bar, 1)

        self.close_btn = CloseButton(self)
        self.close_btn.clicked.connect(self._hide_to_tray)
        header.addWidget(self.close_btn, 0)

        layout.addLayout(header)

        # ---------- 输入区域 ----------
        self.input_text = QTextEdit()
        self.input_text.setPlaceholderText("输入文字，或选中后按 Ctrl+Alt+T...")
        self.input_text.setMaximumHeight(60)
        self.input_text.setStyleSheet("""
            QTextEdit {
                background-color: rgba(30, 30, 42, 230);
                color: #e0e0e0;
                border: 1px solid #3a3a55;
                border-radius: 8px;
                padding: 6px 8px;
                font-size: 12px;
                selection-background-color: #00d4ff;
                selection-color: #1a1a2e;
            }
            QTextEdit:focus {
                border: 1px solid #00d4ff;
            }
        """)
        layout.addWidget(self.input_text)

        # ---------- 按钮行 ----------
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        self.translate_btn = QPushButton("翻译")
        self.translate_btn.setCursor(Qt.PointingHandCursor)
        self.translate_btn.setStyleSheet("""
            QPushButton {
                background-color: #00d4ff;
                color: #1a1a2e;
                border: none;
                border-radius: 6px;
                padding: 6px 18px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #00bde6;
            }
            QPushButton:pressed {
                background-color: #00a3cc;
            }
            QPushButton:disabled {
                background-color: #3a3a50;
                color: #666;
            }
        """)
        self.translate_btn.clicked.connect(self._on_translate)
        btn_row.addWidget(self.translate_btn)

        self.copy_btn = QPushButton("复制")
        self.copy_btn.setCursor(Qt.PointingHandCursor)
        self.copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #2a2a40;
                color: #c0c0c0;
                border: 1px solid #3a3a55;
                border-radius: 6px;
                padding: 6px 14px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #353550;
                border-color: #00d4ff;
            }
        """)
        self.copy_btn.clicked.connect(self._on_copy)
        btn_row.addWidget(self.copy_btn)

        self.clear_btn = QPushButton("清空")
        self.clear_btn.setCursor(Qt.PointingHandCursor)
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #2a2a40;
                color: #c0c0c0;
                border: 1px solid #3a3a55;
                border-radius: 6px;
                padding: 6px 14px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #353550;
                border-color: #00d4ff;
            }
        """)
        self.clear_btn.clicked.connect(self._on_clear)
        btn_row.addWidget(self.clear_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        # ---------- 状态标签 ----------
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                color: #666;
                font-size: 10px;
                padding: 1px;
            }
        """)
        layout.addWidget(self.status_label)

        # ---------- 结果区域 ----------
        self.result_text = QTextEdit()
        self.result_text.setPlaceholderText("翻译结果将显示在这里...")
        self.result_text.setReadOnly(True)
        self.result_text.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.result_text.setStyleSheet("""
            QTextEdit {
                background-color: rgba(35, 35, 52, 230);
                color: #e8e8e8;
                border: 1px solid #3a3a55;
                border-radius: 8px;
                padding: 8px;
                font-size: 12px;
                selection-background-color: #00d4ff;
                selection-color: #1a1a2e;
            }
        """)
        layout.addWidget(self.result_text, 1)

        # ---------- 底栏 ----------
        hint = QLabel("Ctrl+Alt+T 划词翻译 · 鼠标拖动标题栏移动")
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet("color: #444; font-size: 9px; padding: 2px;")
        layout.addWidget(hint)

        # ---------- 整体 ----------
        self.setStyleSheet("""
            FloatWindow {
                background-color: rgba(18, 18, 32, 248);
                border: 1px solid #2a2a45;
                border-radius: 12px;
            }
        """)

    # ================================================================
    #  系统托盘
    # ================================================================

    def _setup_tray(self) -> None:
        """初始化系统托盘图标与菜单。"""
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setToolTip("TransFloat — 实时翻译\nCtrl+Alt+T 划词翻译")

        # 绘制图标
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor("#00d4ff"))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(4, 4, 24, 24)
        painter.setPen(QColor("#1a1a2e"))
        painter.setFont(QFont("Microsoft YaHei", 13, QFont.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "T")
        painter.end()
        self.tray_icon.setIcon(QIcon(pixmap))

        # 菜单
        menu = QMenu()
        menu.addAction("显示窗口", self._show_window)
        menu.addSeparator()
        menu.addAction("退出", self._quit_app)
        self.tray_icon.setContextMenu(menu)
        self.tray_icon.activated.connect(self._on_tray_activated)
        self.tray_icon.show()

    # ================================================================
    #  翻译逻辑
    # ================================================================

    def _on_translate(self) -> None:
        """点击翻译按钮。"""
        text = self.input_text.toPlainText().strip()
        if not text:
            self.result_text.setPlainText("请输入要翻译的文字。")
            return

        if not self.translator.is_configured():
            self.result_text.setPlainText("API 密钥未配置。\n请在 config/settings.json 中设置。")
            return

        # 开始加载动画
        self.translate_btn.setEnabled(False)
        self.translate_btn.setText("翻译中")
        self._load_dots = 0
        self._load_timer.start(400)  # 每 400ms 更新动画
        self.status_label.setText("")
        self.result_text.setPlainText("")

        # 后台翻译
        self._worker = TranslateWorker(self.translator, text)
        self._worker.translation_finished.connect(self._on_translation_done)
        self._worker.start()

    def _animate_loading(self) -> None:
        """加载动画：按钮文字循环加 '.' """
        self._load_dots = (self._load_dots + 1) % 4
        dots = "." * (self._load_dots + 1)
        self.translate_btn.setText(f"翻译中{dots}")

    def _on_translation_done(self, result: dict) -> None:
        """翻译完成。"""
        self._load_timer.stop()
        self.translate_btn.setEnabled(True)
        self.translate_btn.setText("翻译")

        if result["success"]:
            self.result_text.setPlainText(result["result"])
            lang = result.get("source_lang", "")
            lang_map = {"EN": "英文 → 中文", "ZH_CN": "中文 → 英文"}
            self.status_label.setStyleSheet("color: #00d4aa; font-size: 10px; padding: 1px;")
            self.status_label.setText(f"✓ 翻译完成 · {lang_map.get(lang, '自动检测')}")
            # 3 秒后恢复状态栏样式
            QTimer.singleShot(4000, self._reset_status_style)
        else:
            self.result_text.setPlainText(f"翻译失败\n{result.get('error', '未知错误')}")
            self.status_label.setStyleSheet("color: #ff6b6b; font-size: 10px; padding: 1px;")
            self.status_label.setText("✗ 翻译失败")
            QTimer.singleShot(4000, self._reset_status_style)

    def _reset_status_style(self) -> None:
        """恢复状态栏默认样式。"""
        self.status_label.setStyleSheet("color: #666; font-size: 10px; padding: 1px;")
        self.status_label.setText("")

    # ================================================================
    #  按钮操作
    # ================================================================

    def _on_copy(self) -> None:
        """复制翻译结果。"""
        text = self.result_text.toPlainText().strip()
        if text:
            import pyperclip
            pyperclip.copy(text)
            self.status_label.setStyleSheet("color: #00d4ff; font-size: 10px; padding: 1px;")
            self.status_label.setText("已复制到剪贴板")
            QTimer.singleShot(2000, self._reset_status_style)

    def _on_clear(self) -> None:
        """清空输入输出。"""
        self.input_text.clear()
        self.result_text.clear()
        self.status_label.setText("")

    # ================================================================
    #  快捷键划词
    # ================================================================

    def _on_hotkey_triggered(self) -> None:
        """热键触发（keyboard 钩子线程 → Qt 主线程）。"""
        QTimer.singleShot(80, self._do_selection_translate)

    def _do_selection_translate(self) -> None:
        """获取选中文字并翻译。"""
        selected = get_selected_text()

        if not selected:
            self.status_label.setStyleSheet("color: #ff6b6b; font-size: 10px; padding: 1px;")
            self.status_label.setText("未检测到选中文字")
            self._show_window()
            QTimer.singleShot(2500, self._reset_status_style)
            return

        if len(selected) > 5000:
            selected = selected[:5000]

        self.translate_external(selected)

    def translate_external(self, text: str) -> None:
        """外部触发翻译（快捷键/划词）。"""
        if not text.strip():
            return
        self.input_text.setPlainText(text)
        self._on_translate()
        self._show_window()

    # ================================================================
    #  窗口控制
    # ================================================================

    def _hide_to_tray(self) -> None:
        """点击关闭按钮 → 最小化到托盘。"""
        self.hide()

    def _show_window(self) -> None:
        """显示窗口 + 淡入动画。"""
        if not self.isVisible():
            self.show()
            self._fade_in()

    def _fade_in(self) -> None:
        """窗口淡入动画。"""
        self._anim = QPropertyAnimation(self, b"windowOpacity")
        self._anim.setDuration(200)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self._anim.start()

    def _restore_position(self) -> None:
        """恢复上次关闭时的窗口位置。"""
        x, y = _load_window_pos()
        if x is not None and y is not None:
            self.move(x, y)

    def moveEvent(self, event) -> None:
        """窗口移动时保存位置。"""
        super().moveEvent(event)
        _save_window_pos(self.x(), self.y())

    def closeEvent(self, event) -> None:
        """关闭 → 隐藏到托盘。"""
        event.ignore()
        self.hide()

    # ================================================================
    #  托盘交互
    # ================================================================

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.DoubleClick:
            self._show_window()

    def _quit_app(self) -> None:
        """彻底退出应用。"""
        self.hotkey.stop()
        self.tray_icon.hide()
        QApplication.instance().quit()
