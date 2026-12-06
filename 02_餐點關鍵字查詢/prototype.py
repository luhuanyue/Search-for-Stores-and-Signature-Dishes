import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
import sys
import unicodedata


DEFAULT_DATA_PATH = Path(__file__).resolve().with_name("sample_data.csv")
REQUIRED_COLUMNS = ("store_name", "dish_name")
EMPTY_KEYWORD = "請輸入餐點關鍵字，不能留白。"


@dataclass(frozen=True)
class Dish:
    store_name: str
    dish_name: str


def load_dishes(path: Path) -> list[Dish]:
    """讀取 UTF-8 CSV，每列回傳一筆店家與餐點。"""
    dishes = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        try:
            header = next(reader, [])
            if any(header.count(column) != 1 for column in REQUIRED_COLUMNS):
                raise ValueError("表頭須各包含一次 store_name 和 dish_name。")
            store_column, dish_column = (header.index(column) for column in REQUIRED_COLUMNS)

            for row in reader:
                if not row:
                    continue
                if len(row) != len(header):
                    raise ValueError(f"第 {reader.line_num} 行的欄數與表頭不同。")
                store_name = row[store_column].strip()
                dish_name = row[dish_column].strip()
                if not store_name or not dish_name:
                    raise ValueError(f"第 {reader.line_num} 行的店家名稱和餐點名稱均不可留白。")
                dishes.append(Dish(store_name, dish_name))
        except csv.Error as error:
            raise ValueError(f"第 {reader.line_num} 行的 CSV 格式有誤。") from error
    return dishes


def normalize_search_text(text: str) -> str:
    return unicodedata.normalize("NFKC", text).strip().casefold()


def search_dishes(dishes: list[Dish], keyword: str) -> list[Dish]:
    """依餐點名稱的部分字串比對，保留資料原順序。"""
    query = normalize_search_text(keyword)
    if not query:
        raise ValueError(EMPTY_KEYWORD)
    return [dish for dish in dishes if query in normalize_search_text(dish.dish_name)]


def main() -> int:
    parser = argparse.ArgumentParser(description="使用關鍵字查詢餐點和提供餐點的店家。")
    parser.add_argument("keyword", nargs="?", help="要查詢的餐點名稱或其中一部分")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_PATH, help="UTF-8 CSV 路徑")
    args = parser.parse_args()

    keyword = args.keyword
    if keyword is None:
        try:
            keyword = input("請輸入餐點關鍵字：")
        except EOFError:
            keyword = ""
    if not normalize_search_text(keyword):
        print(EMPTY_KEYWORD, file=sys.stderr)
        return 2

    try:
        dishes = load_dishes(args.data)
    except FileNotFoundError:
        print(f"找不到資料檔：{args.data}", file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print(f"資料檔必須使用 UTF-8 編碼：{args.data}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"無法讀取資料檔：{error}", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"CSV 資料錯誤：{error}", file=sys.stderr)
        return 1

    matches = search_dishes(dishes, keyword)
    if not matches:
        print("查無符合的餐點。")
        return 0

    print(f"找到 {len(matches)} 筆餐點：")
    for dish in matches:
        print(f"{dish.store_name}｜{dish.dish_name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
