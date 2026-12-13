"""讀取並驗證餐點 CSV。"""

import csv
from pathlib import Path

from .models import Dish


REQUIRED_COLUMNS = ("store_name", "dish_name")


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
