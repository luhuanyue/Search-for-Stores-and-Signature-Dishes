"""店家與餐點的資料模型。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Dish:
    """一筆店家供應某道餐點的紀錄。"""

    store_name: str
    dish_name: str
