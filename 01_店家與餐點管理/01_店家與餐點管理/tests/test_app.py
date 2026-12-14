import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path

import main
from manager import DishManager, InputError
from storage import CsvError

# 測試用固定資料，不受共享 CSV 內容影響
DATA = """store_name,dish_name,price
甲店,招牌雞腿飯,100
甲店,排骨飯,90
乙店,香煎雞腿排,120
丙店,ＢＢＱ豬肋排,200
丁店,滷雞腿便當,110
"""


class AppTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        self.path = Path(folder) / "dishes.csv"
        self.path.write_text(DATA, encoding="utf-8-sig")
        self.manager = DishManager(self.path)

    def dishes(self):
        return [item[2] for item in DishManager(self.path).list_all()]

    def test_search_keeps_csv_order(self):
        found = [item[2] for item in self.manager.search("雞腿")]
        self.assertEqual(found, ["招牌雞腿飯", "香煎雞腿排", "滷雞腿便當"])

    def test_search_ignores_width_and_case(self):
        self.assertEqual(self.manager.search("bbq")[0][2], "ＢＢＱ豬肋排")

    def test_search_no_result(self):
        self.assertEqual(self.manager.search("草莓蛋糕"), [])

    def test_blank_keyword(self):
        with self.assertRaises(InputError):
            self.manager.search("　")

    def test_add(self):
        self.manager.add("戊店", "牛肉麵")
        self.assertEqual(self.dishes()[-1], "牛肉麵")

    def test_add_duplicate(self):
        with self.assertRaises(InputError):
            self.manager.add("丙店", "bbq豬肋排")

    def test_update_keeps_extra_column(self):
        self.manager.update(1, "甲店", "雞排飯")
        self.assertIn("甲店,雞排飯,100", self.path.read_text(encoding="utf-8-sig"))

    def test_delete(self):
        self.manager.delete(2)
        self.assertNotIn("排骨飯", self.dishes())

    def test_bad_number(self):
        for number in (0, -1, 99):
            with self.assertRaises(InputError):
                self.manager.delete(number)

    def test_bom_is_kept(self):
        self.manager.delete(1)
        self.assertTrue(self.path.read_bytes().startswith(b"\xef\xbb\xbf"))

    def test_missing_file(self):
        with self.assertRaises(CsvError):
            DishManager(self.path.parent / "no.csv")

    def test_missing_column(self):
        self.path.write_text("store_name\n甲店\n", encoding="utf-8")
        with self.assertRaises(CsvError):
            DishManager(self.path)

    def test_exit_codes(self):
        cases = [("雞腿", 0), ("草莓蛋糕", 0), ("　", 2)]
        sink = io.StringIO()
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            for keyword, code in cases:
                self.assertEqual(main.main(["--csv", str(self.path), "search", keyword]), code)


if __name__ == "__main__":
    unittest.main()
