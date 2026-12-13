import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from prototype_v01.prototype import Dish, load_dishes, search_dishes


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.dishes = [
            Dish("學生餐廳", "滷雞腿飯"),
            Dish("雞腿小舖", "雞腿便當"),
            Dish("田園食堂", "蔬菜沙拉"),
            Dish("義大利麵餐廳", "ＢＢＱ 雞腿飯"),
        ]

    def test_partial_keyword_matches_multiple_dishes_in_source_order(self):
        self.assertEqual(
            search_dishes(self.dishes, "雞腿"),
            [self.dishes[0], self.dishes[1], self.dishes[3]],
        )

    def test_width_case_and_surrounding_whitespace_are_normalized(self):
        self.assertEqual(search_dishes(self.dishes, "  BbQ　"), [self.dishes[3]])
        self.assertEqual(self.dishes[3].dish_name, "ＢＢＱ 雞腿飯")

    def test_store_name_alone_is_not_a_match(self):
        self.assertEqual(search_dishes(self.dishes, "田園食堂"), [])

    def test_unmatched_keyword_returns_empty_list(self):
        self.assertEqual(search_dishes(self.dishes, "草莓蛋糕"), [])

    def test_empty_or_whitespace_keyword_is_rejected(self):
        for keyword in ("", " \t　"):
            with self.subTest(keyword=keyword), self.assertRaisesRegex(ValueError, "關鍵字"):
                search_dishes(self.dishes, keyword)


class CsvAndCliTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.directory = Path(folder.name)
        self.csv_path = self.directory / "menu.csv"

    def write_csv(self, content, encoding="utf-8"):
        self.csv_path.write_text(content, encoding=encoding)

    def run_cli(self, *arguments, input_text=None):
        script = Path(__file__).resolve().parents[1] / "prototype_v01" / "prototype.py"
        return subprocess.run(
            [sys.executable, os.fspath(script), "--data", os.fspath(self.csv_path), *arguments],
            input=input_text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            cwd=self.directory,
            check=False,
        )

    def test_csv_reads_bom_and_quoted_names_and_trims_unneeded_spaces(self):
        self.write_csv(
            'store_name,dish_name\n 校外便當店 , 排骨飯 \n學生餐廳,"滷肉飯,加蛋"\n',
            encoding="utf-8-sig",
        )
        self.assertEqual(
            load_dishes(self.csv_path),
            [Dish("校外便當店", "排骨飯"), Dish("學生餐廳", "滷肉飯,加蛋")],
        )

    def test_csv_rejects_missing_or_duplicate_required_columns(self):
        for header in ("store_name,price", "store_name,dish_name,dish_name"):
            with self.subTest(header=header):
                self.write_csv(header + "\n")
                with self.assertRaisesRegex(ValueError, "store_name.*dish_name"):
                    load_dishes(self.csv_path)

    def test_csv_rejects_empty_fields_and_extra_cells(self):
        for row in ("學生餐廳,", ",排骨飯", "學生餐廳,排骨飯,多餘"):
            with self.subTest(row=row):
                self.write_csv(f"store_name,dish_name\n{row}\n")
                with self.assertRaisesRegex(ValueError, "第 2 行"):
                    load_dishes(self.csv_path)

    def test_header_only_csv_loads_as_empty_list(self):
        self.write_csv("store_name,dish_name\n")
        self.assertEqual(load_dishes(self.csv_path), [])

    def test_cli_prints_dish_and_store_for_positional_keyword(self):
        self.write_csv("store_name,dish_name\n學生餐廳,滷雞腿飯\n校外便當店,排骨飯\n")
        result = self.run_cli("雞腿")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.splitlines(), ["找到 1 筆餐點：", "學生餐廳｜滷雞腿飯"])
        self.assertEqual(result.stderr, "")

    def test_cli_accepts_interactive_keyword_and_reports_no_match(self):
        self.write_csv("store_name,dish_name\n學生餐廳,滷雞腿飯\n")
        result = self.run_cli(input_text="牛肉麵\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("請輸入餐點關鍵字", result.stdout)
        self.assertIn("查無符合的餐點", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_cli_rejects_blank_keyword_before_reading_data(self):
        result = self.run_cli("　")
        self.assertEqual(result.returncode, 2)
        self.assertIn("請輸入餐點關鍵字", result.stderr)

    def test_cli_reports_missing_data(self):
        result = self.run_cli("雞腿")
        self.assertEqual(result.returncode, 1)
        self.assertIn("找不到資料檔", result.stderr)
        self.assertIn("menu.csv", result.stderr)

    def test_cli_reports_invalid_csv(self):
        self.write_csv('store_name,dish_name\n學生餐廳,"未封閉\n')
        result = self.run_cli("雞腿")
        self.assertEqual(result.returncode, 1)
        self.assertIn("CSV 資料錯誤", result.stderr)
        self.assertIn("第 2 行", result.stderr)

    def test_cli_reports_invalid_utf8(self):
        self.csv_path.write_bytes(b"store_name,dish_name\n\xff\n")
        result = self.run_cli("雞腿")
        self.assertEqual(result.returncode, 1)
        self.assertIn("UTF-8", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
