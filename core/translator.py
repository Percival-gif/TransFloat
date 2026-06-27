"""翻译引擎封装。

封装有道翻译 API 调用，集成编程报错术语库。
策略：原文直接送 API 翻译，翻译结果后附加匹配到的术语解释。
"""

import hashlib
import json
import os
import random
import time
from typing import Optional

import requests


class Translator:
    """翻译器。

    负责：
    1. 调用有道翻译 API 进行中英文互译
    2. 翻译后扫描原文，匹配术语库，附加术语解释
    """

    API_URL = "https://openapi.youdao.com/api"

    def __init__(self, app_key: str = "", app_secret: str = "") -> None:
        """初始化翻译器。

        Args:
            app_key: 有道应用 ID
            app_secret: 有道应用密钥
        """
        self.app_key = app_key
        self.app_secret = app_secret
        self.terms: dict[str, str] = {}
        self._load_terms()

    # ---- 术语库 ----

    def _load_terms(self) -> None:
        """加载编程报错术语库。"""
        terms_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "dict", "error_terms.json"
        )
        try:
            if os.path.exists(terms_path):
                with open(terms_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.terms = {
                        k: v for k, v in data.items()
                        if not k.startswith("_")
                    }
        except (json.JSONDecodeError, OSError):
            self.terms = {}

    def match_terms(self, text: str) -> list[tuple[str, str]]:
        """扫描文本中匹配到的已知术语。

        按术语长度降序匹配，短术语若被长术语包含则跳过去重。

        Args:
            text: 待扫描文本

        Returns:
            [(术语英文, 中文释义), ...]
        """
        matched: list[tuple[str, str]] = []
        matched_spans: list[tuple[int, int]] = []  # 已匹配的字符区间

        # 按术语长度降序排列，优先匹配长术语
        sorted_terms = sorted(self.terms.keys(), key=len, reverse=True)

        for term in sorted_terms:
            # 查找 term 在 text 中的所有位置
            start = 0
            while True:
                pos = text.find(term, start)
                if pos == -1:
                    break

                # 检查是否与已匹配区间重叠
                overlap = False
                for ms, me in matched_spans:
                    if pos < me and pos + len(term) > ms:
                        overlap = True
                        break

                if not overlap:
                    matched.append((term, self.terms[term]))
                    matched_spans.append((pos, pos + len(term)))

                start = pos + 1

        return matched

    # ---- 翻译 API ----

    def _build_sign(self, text: str, salt: str) -> str:
        """构建有道 API 签名。"""
        raw = self.app_key + text + salt + self.app_secret
        return hashlib.md5(raw.encode("utf-8")).hexdigest()

    def _detect_lang(self, text: str) -> str:
        """简单检测文本主要语言。"""
        chinese_chars = sum(1 for c in text if '一' <= c <= '鿿')
        if chinese_chars > len(text) * 0.3:
            return "ZH_CN"
        return "EN"

    def translate(
        self, text: str, source: str = "auto", target: str = "auto"
    ) -> dict:
        """翻译文本。

        Args:
            text: 待翻译文本
            source: 源语言（auto 自动 / EN / ZH_CN）
            target: 目标语言（auto 自动 / EN / ZH_CN）

        Returns:
            dict: {
                "success": True/False,
                "result": "翻译结果（含术语解释）",
                "source_lang": "检测到的源语言",
                "term_hints": ["术语解释列表"],
                "error": "错误信息（仅失败时）"
            }
        """
        text = text.strip()
        if not text:
            return {"success": False, "result": "", "error": "输入为空"}

        if not self.is_configured():
            return {
                "success": False, "result": "",
                "error": "API 密钥未配置"
            }

        # 自动检测语言方向
        detected = self._detect_lang(text) if source == "auto" else source
        if target == "auto":
            target = "ZH_CN" if detected == "EN" else "EN"

        # 匹配术语库（翻译前扫描原文）
        matched_terms = self.match_terms(text)

        # 构建 API 请求
        salt = str(random.randint(10000, 99999))
        sign = self._build_sign(text, salt)

        params = {
            "q": text,
            "from": detected,
            "to": target,
            "appKey": self.app_key,
            "salt": salt,
            "sign": sign,
        }

        try:
            resp = requests.get(self.API_URL, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()

            error_code = data.get("errorCode", "")
            if error_code != "0":
                error_msgs = {
                    "101": "APP Key 无效，请检查配置",
                    "102": "目标语言不支持",
                    "103": "翻译文本过长（单次最多5000字符）",
                    "108": "应用ID或密钥无效",
                    "110": "无可用翻译服务实例",
                    "111": "商家账号异常",
                    "113": "账户欠费",
                    "202": "签名验证失败",
                    "401": "账户已欠费，请充值",
                    "411": "访问频率受限，请稍后重试",
                }
                friendly_msg = error_msgs.get(error_code, f"翻译失败（错误码: {error_code}）")
                return {"success": False, "result": "", "error": friendly_msg}

            translated = "".join(data.get("translation", []))

            # 构建最终结果：翻译 + 术语解释
            result_parts = [translated]

            if matched_terms:
                result_parts.append("")  # 空行
                result_parts.append("[术语解释]")
                for term, meaning in matched_terms:
                    result_parts.append(f"  - {term} -> {meaning}")

            return {
                "success": True,
                "result": "\n".join(result_parts),
                "source_lang": detected,
                "term_hints": [f"{t} → {m}" for t, m in matched_terms],
            }

        except requests.ConnectionError:
            return {
                "success": False, "result": "",
                "error": "网络连接失败，请检查网络后重试"
            }
        except requests.Timeout:
            return {
                "success": False, "result": "",
                "error": "翻译请求超时，请稍后重试"
            }
        except Exception as e:
            return {
                "success": False, "result": "",
                "error": f"翻译出错: {str(e)}"
            }

    def is_configured(self) -> bool:
        """检查 API 密钥是否已配置。"""
        return bool(self.app_key and self.app_secret)
