"""全局热键监听。

监听 Ctrl+Shift+T 快捷键，触发划词翻译。
使用 keyboard 库实现全局键盘钩子，支持在任意应用中触发。
"""

from PySide6.QtCore import QObject, Signal
import keyboard  # type: ignore


class HotkeyManager(QObject):
    """全局热键管理器。

    注册 Ctrl+Shift+T 全局热键，在后台监听键盘事件。
    检测到热键时发出 hotkey_triggered 信号。

    注意：keyboard 库的回调在钩子线程中执行，
    Qt 信号跨线程传递会自动排队到主线程处理。
    """

    hotkey_triggered = Signal()

    HOTKEY_COMBO = "ctrl+alt+t"

    def __init__(self) -> None:
        """初始化热键管理器。"""
        super().__init__()
        self._enabled = False

    def start(self) -> None:
        """启动热键监听。"""
        if self._enabled:
            return

        self._enabled = True
        try:
            keyboard.add_hotkey(self.HOTKEY_COMBO, self._on_hotkey, suppress=True)
            print(f"[Hotkey] 已注册 {self.HOTKEY_COMBO} (suppress=True)")
        except Exception as e:
            print(f"[Hotkey] 注册失败: {e}")
            self._enabled = False

    def stop(self) -> None:
        """停止热键监听。"""
        self._enabled = False
        try:
            keyboard.remove_hotkey(self.HOTKEY_COMBO)
            print("[Hotkey] 已注销")
        except Exception:
            pass

    def is_running(self) -> bool:
        """检查热键是否正在监听。"""
        return self._enabled

    def _on_hotkey(self) -> None:
        """热键触发回调（keyboard 钩子线程中执行）。

        通过 Qt 信号将事件传递到主线程处理。
        """
        if self._enabled:
            self.hotkey_triggered.emit()
