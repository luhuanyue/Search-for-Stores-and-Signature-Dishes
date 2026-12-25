"""從終端機輸入到 CSV 落盤，再回到查詢畫面。"""

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

APP = Path(__file__).resolve().with_name("app.py")


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "menu.csv"
        self.path.write_text(
            "store_name,dish_name,price\n甲店,炸雞腿飯,90\n乙店,滷雞腿,80\n",
            encoding="utf-8-sig",
        )

    def operate(self, *steps):
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(APP), "--csv", str(self.path)],
            input="\n".join((*steps, "0", "")), encoding="utf-8",
            capture_output=True, cwd=self.path.parent, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(self.path.resolve()), result.stdout)
        return result.stdout

    def test_order(self):
        output = self.operate("1", "雞腿")
        self.assertIn("找到 2 筆餐點", output)
        self.assertLess(output.index("甲店｜炸雞腿飯"), output.index("乙店｜滷雞腿"))

    def test_add_and_lookup(self):
        output = self.operate("2", "3", "丙店", "BBQ飯", "0", "1", " ｂｂｑ ")
        self.assertIn("新增成功", output)
        self.assertIn("丙店｜BBQ飯", output)

    def test_update_and_reload(self):
        self.operate("2", "4", "1", "", "排骨飯", "0")
        output = self.operate("1", "排骨")
        self.assertIn("甲店｜排骨飯", output)
        with self.path.open(encoding="utf-8-sig", newline="") as source:
            self.assertEqual(next(csv.DictReader(source))["price"], "90")

    def test_blank_then_retry(self):
        output = self.operate("1", "　", "1", "滷")
        self.assertIn("不能留白", output)
        self.assertIn("乙店｜滷雞腿", output)

    def test_bad_csv(self):
        self.path.write_text("store_name,dish_name\n甲店,\n", encoding="utf-8")
        before = self.path.read_bytes()
        output = self.operate("1", "飯", "2", "2", "0")
        self.assertIn("CSV 資料錯誤", output)
        self.assertIn("錯誤：CSV 第 2 行", output)
        self.assertEqual(self.path.read_bytes(), before)

    def test_full_session(self):
        original = self.path.read_bytes()
        output = self.operate(
            "2", "3", "丙店", "豆花", "0", "1", "豆花",
            "2", "4", "3", "", "紅茶", "0", "1", "豆花", "1", "紅茶",
            "2", "5", "3", "y", "0", "1", "紅茶",
        )
        for expected in ("新增成功", "丙店｜豆花", "修改成功", "查無符合",
                         "丙店｜紅茶", "刪除成功", "查無符合"):
            self.assertIn(expected, output)
            output = output.split(expected, 1)[1]
        self.assertEqual(self.path.read_bytes(), original)
