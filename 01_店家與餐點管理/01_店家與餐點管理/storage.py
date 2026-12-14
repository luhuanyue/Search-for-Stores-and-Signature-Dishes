"""CSV 讀取與寫入（含欄位檢查）。"""

import csv
import os
import tempfile
from pathlib import Path

REQUIRED_FIELDS = ("store_name", "dish_name")


class CsvError(Exception):
    """CSV 檔案不存在或內容有問題。"""


def load(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """讀取 CSV，回傳 (欄位名稱, 資料列)。"""
    path = Path(path)
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file, strict=True)
            fields = list(reader.fieldnames or [])
            missing = [name for name in REQUIRED_FIELDS if name not in fields]
            if missing:
                raise CsvError(f"CSV 缺少欄位：{', '.join(missing)}")
            if len(fields) != len(set(fields)):
                raise CsvError("CSV 的欄位名稱重複")

            rows = []
            for row in reader:
                line = reader.line_num
                if None in row or None in row.values():
                    raise CsvError(f"CSV 第 {line} 行的欄位數量不符")
                if any(not row[name].strip() for name in REQUIRED_FIELDS):
                    raise CsvError(f"CSV 第 {line} 行的店家或餐點是空白")
                rows.append(row)
    except FileNotFoundError:
        raise CsvError(f"找不到 CSV 檔案：{path}") from None
    except UnicodeDecodeError:
        raise CsvError("CSV 不是 UTF-8 編碼，請另存為 UTF-8") from None
    except (csv.Error, OSError) as error:
        raise CsvError(f"無法讀取 CSV：{error}") from None
    return fields, rows


def save(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    """先寫到暫存檔再取代原檔，避免寫到一半時資料損毀。"""
    path = Path(path)
    temp_name = None
    try:
        # 原檔若有 BOM（Excel 常見）就保留
        has_bom = path.read_bytes().startswith(b"\xef\xbb\xbf")
        encoding = "utf-8-sig" if has_bom else "utf-8"
        with tempfile.NamedTemporaryFile(
            "w", encoding=encoding, newline="", delete=False,
            dir=path.parent, suffix=".tmp",
        ) as file:
            temp_name = file.name
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        os.replace(temp_name, path)
    except OSError as error:
        if temp_name and os.path.exists(temp_name):
            os.remove(temp_name)
        raise CsvError(f"無法寫入 CSV（檔案是否正用 Excel 開啟？）：{error}") from None
