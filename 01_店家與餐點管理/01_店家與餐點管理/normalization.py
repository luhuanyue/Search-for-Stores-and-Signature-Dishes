"""文字正規化：讓比對忽略全半形、英文大小寫與前後空白。"""

import unicodedata


def normalize(text: str) -> str:
    """回傳比對用的文字（不會改到 CSV 裡的原始名稱）。"""
    return unicodedata.normalize("NFKC", text).casefold().strip()
