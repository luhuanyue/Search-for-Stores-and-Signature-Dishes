"""第 16 週整合入口，管理和查詢共用同一份 CSV。"""

import argparse
import sys
from pathlib import Path

# 兩份原作業均以各自的資料夾為匯入起點。
ROOT = Path(__file__).resolve().parent
MANAGEMENT = ROOT / "01_店家與餐點管理"
sys.path[:0] = [str(MANAGEMENT / MANAGEMENT.name), str(ROOT / "02_餐點關鍵字查詢")]

from main import run_menu
from ui_search import DATA, lookup


def run(path: Path) -> int:
    print(f"店家與招牌餐點查詢｜資料檔：{path}")
    try:
        while True:
            print("\n1. 關鍵字查詢　2. 店家與餐點管理（選 0 返回）　0. 離開")
            choice = input("請選擇：").strip()
            if choice == "0":
                return 0
            if choice == "1":
                message, dishes = lookup(input("餐點關鍵字："), path)
                print(message)
                for dish in dishes:
                    print(f"{dish.store_name}｜{dish.dish_name}")
            elif choice == "2":
                run_menu(path)
            else:
                print("請輸入 0、1 或 2。")
    except (EOFError, KeyboardInterrupt):
        print()
        return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="查詢和管理店家餐點")
    parser.add_argument("--csv", type=Path, default=DATA, help="指定共用的餐點 CSV")
    raise SystemExit(run(parser.parse_args().csv.resolve()))
