"""剪贴板操作模块。

负责获取用户选中的文字（通过模拟 Ctrl+C 获取选中内容）。
"""

import time
import pyperclip


def get_selected_text() -> str:
    """获取用户当前选中的文字。

    原理：
    1. 保存当前剪贴板内容
    2. 模拟 Ctrl+C 复制选中文字
    3. 读取剪贴板新内容
    4. 恢复原剪贴板内容

    Returns:
        str: 选中的文字，未选中任何文字时返回空字符串
    """
    # 保存原始剪贴板
    original = pyperclip.paste()

    # 清空剪贴板，以便检测是否有新内容
    pyperclip.copy("")

    # 模拟 Ctrl+C（使用 keyboard 库发送组合键）
    import keyboard as kb
    kb.send("ctrl+c")

    # 等待剪贴板更新（短暂延迟确保可靠）
    time.sleep(0.1)

    # 读取剪贴板
    selected = pyperclip.paste()

    # 恢复原始内容
    pyperclip.copy(original)

    return selected.strip() if selected else ""
