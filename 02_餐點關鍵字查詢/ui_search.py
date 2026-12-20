"""桌面版與網頁版共用的查詢流程。"""

from pathlib import Path

from core_v02.csv_loader import load_dishes
from core_v02.models import Dish
from core_v02.search import match_dishes, normalize_keyword

DATA = Path(__file__).resolve().parents[1] / "stores_and_dishes.csv"


def lookup(keyword: str, path: Path = DATA) -> tuple[str, list[Dish]]:
    try:
        query = normalize_keyword(keyword)
    except ValueError as error:
        return str(error), []

    try:
        dishes = load_dishes(path)
    except FileNotFoundError:
        return f"找不到 {path.name}，請確認資料檔位置。", []
    except UnicodeDecodeError:
        return "資料檔必須使用 UTF-8 編碼。", []
    except OSError as error:
        return f"無法讀取資料檔，請檢查檔案權限（{error.strerror}）。", []
    except ValueError as error:
        return f"CSV 資料錯誤：{error}", []

    matches = match_dishes(dishes, query)
    if not matches:
        return "查無符合的餐點。試試較短的關鍵字，例如「雞」。", []
    return f"「{keyword.strip()}」找到 {len(matches)} 筆餐點", matches
