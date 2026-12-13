"""餐點關鍵字查詢的命令列入口。"""

import argparse
from pathlib import Path
import sys

from .csv_loader import load_dishes
from .search import match_dishes, normalize_keyword


DEFAULT_DATA_PATH = Path(__file__).resolve().with_name("sample_data.csv")


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="python -m core_v02",
        description="使用關鍵字查詢餐點和提供餐點的店家。",
    )
    parser.add_argument("keyword", nargs="?", help="要查詢的餐點名稱或其中一部分")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_PATH, help="UTF-8 CSV 路徑")
    args = parser.parse_args()

    keyword = args.keyword
    if keyword is None:
        try:
            keyword = input("請輸入餐點關鍵字：")
        except EOFError:
            keyword = ""
    try:
        query = normalize_keyword(keyword)
    except ValueError as error:
        print(error, file=sys.stderr)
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

    matches = match_dishes(dishes, query)
    if not matches:
        print("查無符合的餐點。")
        return 0

    print(f"找到 {len(matches)} 筆餐點：")
    for dish in matches:
        print(f"{dish.store_name}｜{dish.dish_name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
