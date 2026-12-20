from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from core_v02.models import Dish
from ui_search import lookup
from web_ui import render


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "menu.csv"

    def test_blank_before_file_access(self):
        self.assertIn("不能留白", lookup("　 ", self.path)[0])

    def test_missing(self):
        self.assertIn("找不到", lookup("飯", self.path)[0])

    def test_invalid_data(self):
        self.path.write_text("store_name,dish_name\n店,\n", encoding="utf-8")
        self.assertIn("第 2 行", lookup("飯", self.path)[0])

    def test_search_and_reload(self):
        self.path.write_text("store_name,dish_name\n甲,BBQ飯\n", encoding="utf-8")
        self.assertEqual(lookup(" ｂｂｑ ", self.path)[1], [Dish("甲", "BBQ飯")])
        self.path.write_text("store_name,dish_name\n乙,麵\n", encoding="utf-8")
        self.assertIn("查無符合", lookup("飯", self.path)[0])

    def test_initial_and_blank_pages(self):
        self.assertNotIn("不能留白", render())
        self.assertIn("不能留白", render(" "))

    def test_web_escapes_input_and_data(self):
        with patch("web_ui.lookup", return_value=("1 筆", [Dish("A&B", "<飯>")])):
            page = render('"><script>')
        self.assertIn("&quot;&gt;&lt;script&gt;", page)
        self.assertIn("A&amp;B", page)
        self.assertIn("&lt;飯&gt;", page)
        self.assertNotIn("<script>", page)
