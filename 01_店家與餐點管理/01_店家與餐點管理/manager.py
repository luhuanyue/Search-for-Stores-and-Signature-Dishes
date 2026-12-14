"""店家與餐點的查詢、新增、修改、刪除。"""

from pathlib import Path

import storage
from normalization import normalize


class InputError(Exception):
    """使用者輸入有問題。"""


class DishManager:
    def __init__(self, csv_path: Path):
        self.path = Path(csv_path)
        self.fields, self.rows = storage.load(self.path)

    def list_all(self) -> list[tuple[int, str, str]]:
        """回傳 (編號, 店家, 餐點)，編號從 1 開始。"""
        return [
            (number, row["store_name"], row["dish_name"])
            for number, row in enumerate(self.rows, start=1)
        ]

    def search(self, keyword: str) -> list[tuple[int, str, str]]:
        """依餐點名稱中的連續字串比對，維持 CSV 順序。"""
        key = normalize(keyword)
        if not key:
            raise InputError("關鍵字不可留白")
        return [item for item in self.list_all() if key in normalize(item[2])]

    def add(self, store: str, dish: str) -> None:
        store, dish = self._clean(store, dish)
        self._check_duplicate(store, dish)
        row = {name: "" for name in self.fields}
        row.update(store_name=store, dish_name=dish)
        self._commit(self.rows + [row])

    def update(self, number: int, store: str, dish: str) -> None:
        index = self._index(number)
        store, dish = self._clean(store, dish)
        self._check_duplicate(store, dish, skip=index)
        rows = list(self.rows)
        rows[index] = {**rows[index], "store_name": store, "dish_name": dish}
        self._commit(rows)

    def delete(self, number: int) -> tuple[str, str]:
        index = self._index(number)
        rows = list(self.rows)
        removed = rows.pop(index)
        self._commit(rows)
        return removed["store_name"], removed["dish_name"]

    def get(self, number: int) -> tuple[str, str]:
        row = self.rows[self._index(number)]
        return row["store_name"], row["dish_name"]

    def _commit(self, rows: list[dict[str, str]]) -> None:
        # 寫檔成功後才更新記憶體中的資料
        storage.save(self.path, self.fields, rows)
        self.rows = rows

    def _index(self, number: int) -> int:
        if not 1 <= number <= len(self.rows):
            raise InputError(f"沒有編號 {number} 的資料")
        return number - 1

    @staticmethod
    def _clean(store: str, dish: str) -> tuple[str, str]:
        store, dish = store.strip(), dish.strip()
        if not normalize(store) or not normalize(dish):
            raise InputError("店家名稱和餐點名稱不可留白")
        return store, dish

    def _check_duplicate(self, store: str, dish: str, skip: int = -1) -> None:
        key = (normalize(store), normalize(dish))
        for index, row in enumerate(self.rows):
            if index != skip and key == (
                normalize(row["store_name"]), normalize(row["dish_name"])
            ):
                raise InputError("這家店已經有這道餐點了")
