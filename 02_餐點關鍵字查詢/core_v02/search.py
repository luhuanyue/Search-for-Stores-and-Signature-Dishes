"""依餐點名稱比對關鍵字。"""

import unicodedata

from .models import Dish


EMPTY_KEYWORD = "請輸入餐點關鍵字，不能留白。"


def normalize_search_text(text: str) -> str:
    return unicodedata.normalize("NFKC", text).strip().casefold()


def normalize_keyword(keyword: str) -> str:
    """回傳可供比對的關鍵字，空白輸入會引發 ValueError。"""
    query = normalize_search_text(keyword)
    if not query:
        raise ValueError(EMPTY_KEYWORD)
    return query


def match_dishes(dishes: list[Dish], query: str) -> list[Dish]:
    """使用 normalize_keyword 的結果比對餐點，保留資料原順序。"""
    return [dish for dish in dishes if query in normalize_search_text(dish.dish_name)]


def search_dishes(dishes: list[Dish], keyword: str) -> list[Dish]:
    """接受原始關鍵字並回傳餐點名稱包含關鍵字的紀錄。"""
    return match_dishes(dishes, normalize_keyword(keyword))
