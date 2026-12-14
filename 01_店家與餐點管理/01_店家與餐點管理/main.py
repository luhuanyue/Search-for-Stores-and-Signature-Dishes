"""店家與餐點管理：直接執行進入選單，也可用命令列指令。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from manager import DishManager, InputError
from storage import CsvError

DEFAULT_CSV = Path(__file__).resolve().parent.parent / "stores_and_dishes.csv"

MENU = """
===== 店家與餐點管理 =====
1. 查詢餐點
2. 顯示全部
3. 新增餐點
4. 修改餐點
5. 刪除餐點
0. 離開"""


def show(items: list[tuple[int, str, str]], empty_message: str) -> None:
    if not items:
        print(empty_message)
        return
    print(f"共 {len(items)} 筆")
    for number, store, dish in items:
        print(f"[{number}] {store} - {dish}")


def ask_number(prompt: str) -> int:
    text = input(prompt).strip()
    try:
        return int(text)
    except ValueError:
        raise InputError("編號必須是整數") from None


def run_menu(path: Path) -> int:
    while True:
        print(MENU)
        try:
            choice = input("請選擇：").strip()
            if choice == "0":
                return 0
            # 每次操作前重新讀檔，才看得到 CSV 的最新內容
            manager = DishManager(path)
            if choice == "1":
                show(manager.search(input("餐點關鍵字：")), "查無符合的餐點")
            elif choice == "2":
                show(manager.list_all(), "目前沒有資料")
            elif choice == "3":
                manager.add(input("店家名稱："), input("餐點名稱："))
                print("新增成功")
            elif choice == "4":
                number = ask_number("要修改的編號：")
                old_store, old_dish = manager.get(number)
                store = input(f"店家名稱（Enter 保留「{old_store}」）：")
                dish = input(f"餐點名稱（Enter 保留「{old_dish}」）：")
                manager.update(number, store or old_store, dish or old_dish)
                print("修改成功")
            elif choice == "5":
                number = ask_number("要刪除的編號：")
                store, dish = manager.get(number)
                if input(f"確定刪除 {store} - {dish}？(y/N)：").strip().lower() == "y":
                    manager.delete(number)
                    print("刪除成功")
                else:
                    print("已取消")
            else:
                print("請輸入 0 到 5")
        except (InputError, CsvError) as error:
            print(f"錯誤：{error}")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="店家與餐點管理")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV, help="CSV 檔案路徑")
    commands = parser.add_subparsers(dest="command")

    commands.add_parser("list", help="顯示全部")
    commands.add_parser("search", help="查詢餐點").add_argument("keyword")

    add = commands.add_parser("add", help="新增餐點")
    add.add_argument("store")
    add.add_argument("dish")

    update = commands.add_parser("update", help="修改餐點")
    update.add_argument("number", type=int)
    update.add_argument("store")
    update.add_argument("dish")

    commands.add_parser("delete", help="刪除餐點").add_argument("number", type=int)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command is None:
        return run_menu(args.csv)

    try:
        manager = DishManager(args.csv)
        if args.command == "list":
            show(manager.list_all(), "目前沒有資料")
        elif args.command == "search":
            show(manager.search(args.keyword), "查無符合的餐點")
        elif args.command == "add":
            manager.add(args.store, args.dish)
            print("新增成功")
        elif args.command == "update":
            manager.update(args.number, args.store, args.dish)
            print("修改成功")
        elif args.command == "delete":
            store, dish = manager.delete(args.number)
            print(f"已刪除：{store} - {dish}")
    except InputError as error:
        print(f"錯誤：{error}", file=sys.stderr)
        return 2
    except CsvError as error:
        print(f"錯誤：{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
