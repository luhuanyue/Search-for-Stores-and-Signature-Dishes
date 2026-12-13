import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from core_v02.csv_loader import load_dishes
from core_v02.models import Dish
from core_v02.search import search_dishes


class SearchTests(unittest.TestCase):
    def test_tc01_preserves_order_and_duplicates(self):
        dishes = [
            Dish("便當店", "雞腿便當"),
            Dish("便當店", "排骨飯"),
            Dish("學生餐廳", "滷雞腿飯"),
            Dish("便當店", "雞腿便當"),
        ]
        expected = [
            Dish("便當店", "雞腿便當"),
            Dish("學生餐廳", "滷雞腿飯"),
            Dish("便當店", "雞腿便當"),
        ]

        matches = search_dishes(dishes, "雞腿")

        self.assertEqual(matches, expected)

    def test_tc02_normalizes_both_inputs_and_preserves_display_text(self):
        dishes = [Dish("餐廳甲", "ＢＢＱ 雞腿飯"), Dish("餐廳乙", "Bbq 豬肋排")]
        expected = [Dish("餐廳甲", "ＢＢＱ 雞腿飯"), Dish("餐廳乙", "Bbq 豬肋排")]

        matches = search_dishes(dishes, "  ｂＢq　")

        self.assertEqual(matches, expected)

    def test_tc03_matches_contiguous_text_in_dish_name_only(self):
        dishes = [Dish("雞腿小舖", "排骨飯"), Dish("便當店", "雞肉腿排")]

        matches = search_dishes(dishes, "雞腿")

        self.assertEqual(matches, [])

    def test_tc04_searches_empty_dataset(self):
        self.assertEqual(search_dishes([], "雞腿"), [])

    def test_tc05_rejects_blank_keyword_with_or_without_data(self):
        for dishes in ([], [Dish("便當店", "雞腿飯")]):
            for keyword in ("", " \t　"):
                with self.subTest(dishes=dishes, keyword=keyword):
                    with self.assertRaisesRegex(ValueError, "關鍵字，不能留白"):
                        search_dishes(dishes, keyword)


class CsvLoadTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.csv_path = Path(directory.name) / "menu.csv"

    def test_tc06_reads_bom_quoted_names_and_reordered_columns(self):
        self.csv_path.write_text(
            'dish_name,備註,store_name\n"滷肉飯,加蛋",, 學生餐廳 \n\n 雞腿飯 ,,便當店\n',
            encoding="utf-8-sig",
        )

        dishes = load_dishes(self.csv_path)

        self.assertEqual(dishes, [Dish("學生餐廳", "滷肉飯,加蛋"), Dish("便當店", "雞腿飯")])

    def test_tc07_loads_header_only_file_as_empty_list(self):
        self.csv_path.write_text("store_name,dish_name\n", encoding="utf-8")

        self.assertEqual(load_dishes(self.csv_path), [])

    def test_tc08_rejects_missing_or_repeated_required_headers(self):
        for header in ("", "store_name,price", "store_name,dish_name,dish_name"):
            with self.subTest(header=header):
                self.csv_path.write_text(f"{header}\n" if header else "", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "表頭須各包含一次 store_name 和 dish_name"):
                    load_dishes(self.csv_path)

    def test_tc09_rejects_wrong_row_width_and_blank_required_fields(self):
        for row, error_text in (
            ("學生餐廳", "第 2 行的欄數"),
            ("學生餐廳,雞腿飯,多餘", "第 2 行的欄數"),
            ("學生餐廳,　", "第 2 行.*不可留白"),
            (",排骨飯", "第 2 行.*不可留白"),
        ):
            with self.subTest(row=row):
                self.csv_path.write_text(f"store_name,dish_name\n{row}\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, error_text):
                    load_dishes(self.csv_path)

    def test_tc10_reports_malformed_csv_quotes(self):
        self.csv_path.write_text('store_name,dish_name\n學生餐廳,"雞腿飯\n', encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "第 2 行的 CSV 格式有誤"):
            load_dishes(self.csv_path)


class CliTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.csv_path = self.directory / "menu.csv"

    def run_cli(self, *arguments, input_text=""):
        feature_dir = Path(__file__).resolve().parents[1]
        return subprocess.run(
            [sys.executable, "-B", "-m", "core_v02", *arguments],
            input=input_text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONPATH": os.fspath(feature_dir)},
            cwd=self.directory,
            check=False,
            timeout=10,
        )

    def test_tc11_default_file_lists_three_matches_in_source_order(self):
        expected = [
            "找到 3 筆餐點：",
            "學生餐廳｜滷雞腿飯",
            "校外便當店｜香酥雞腿便當",
            "義大利麵餐廳｜ＢＢＱ 雞腿義大利麵",
        ]

        result = self.run_cli("雞腿")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.splitlines(), expected)
        self.assertEqual(result.stderr, "")

    def test_tc12_reads_interactive_keyword_and_reports_no_match(self):
        self.csv_path.write_text("store_name,dish_name\n學生餐廳,滷雞腿飯\n", encoding="utf-8")

        result = self.run_cli("--data", "menu.csv", input_text="草莓蛋糕\n")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "請輸入餐點關鍵字：查無符合的餐點。\n")
        self.assertEqual(result.stderr, "")

    def test_tc13_validates_blank_keyword_before_opening_missing_file(self):
        result = self.run_cli("--data", "menu.csv", "　")

        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "請輸入餐點關鍵字，不能留白。\n")

    def test_tc14_treats_interactive_eof_as_blank(self):
        result = self.run_cli("--data", "menu.csv")

        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "請輸入餐點關鍵字：")
        self.assertEqual(result.stderr, "請輸入餐點關鍵字，不能留白。\n")

    def test_tc15_reports_missing_file(self):
        result = self.run_cli("--data", "menu.csv", "雞腿")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "找不到資料檔：menu.csv\n")

    def test_tc16_reports_missing_csv_header_column(self):
        self.csv_path.write_text("store_name,price\n學生餐廳,90\n", encoding="utf-8")

        result = self.run_cli("--data", "menu.csv", "雞腿")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "CSV 資料錯誤：表頭須各包含一次 store_name 和 dish_name。\n")

    def test_tc17_reports_invalid_utf8(self):
        self.csv_path.write_bytes(b"store_name,dish_name\n\xff\n")

        result = self.run_cli("--data", "menu.csv", "雞腿")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "資料檔必須使用 UTF-8 編碼：menu.csv\n")

    def test_tc18_reports_unreadable_path(self):
        result = self.run_cli("--data", ".", "雞腿")

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("無法讀取資料檔", result.stderr)

    def test_tc19_accepts_custom_csv_path_and_displays_source_text(self):
        self.csv_path.write_text("store_name,dish_name\n餐廳甲,ＢＢＱ 豬肋排\n", encoding="utf-8")

        result = self.run_cli("--data", "menu.csv", "bbq")

        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.splitlines(), ["找到 1 筆餐點：", "餐廳甲｜ＢＢＱ 豬肋排"])
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
