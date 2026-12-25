"""以暫存 CSV 測試整合桌面視窗。"""

import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

from desktop_app import DishManager, MenuWindow


class DesktopTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "menu.csv"
        self.path.write_text("store_name,dish_name\n甲店,麵\n乙店,BBQ飯\n", encoding="utf-8")
        self.root = tk.Tk()
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.ui = MenuWindow(self.root, self.path)

    def select_match(self):
        self.ui.entry.insert(0, " ｂｂｑ ")
        self.ui.search()
        table = self.ui.table
        item, = table.get_children()
        table.selection_set(item)
        self.root.update()
        self.assertEqual(self.ui.edit_button["state"], "normal")

    def test_filtered_update_and_add(self):
        self.select_match()
        with patch("desktop_app.DishEditor") as editor:
            self.ui.edit_button.invoke()
            _, _, number, save = editor.call_args.args
            save(number, ("乙店", "雞腿飯"))
            self.ui.add()
            _, _, number, save = editor.call_args.args
            save(number, ("丙店", "炒飯"))
        self.assertEqual(DishManager(self.path).list_all(),
                         [(1, "甲店", "麵"), (2, "乙店", "雞腿飯"), (3, "丙店", "炒飯")])
        self.assertEqual(len(self.ui.table.get_children()), 3)

    @patch("desktop_app.messagebox.askyesno", side_effect=[False, True])
    def test_cancel_then_delete(self, confirm):
        self.select_match()
        self.ui.delete_button.invoke()
        self.assertEqual(len(DishManager(self.path).rows), 2)
        self.ui.delete_button.invoke()
        self.assertEqual(DishManager(self.path).list_all(), [(1, "甲店", "麵")])
        self.assertEqual(self.ui.delete_button["state"], "disabled")

    @patch("desktop_app.messagebox.askyesno", return_value=True)
    def test_external_change(self, confirm):
        self.select_match()
        DishManager(self.path).delete(1)
        self.ui.delete()
        self.assertIn("未儲存", self.ui.status["text"])
        self.assertEqual(DishManager(self.path).get(1), ("乙店", "BBQ飯"))

    def test_blank_and_reset(self):
        self.select_match()
        self.ui.entry.delete(0, "end")
        self.ui.search()
        self.assertIn("不能留白", self.ui.status["text"])
        self.assertFalse(self.ui.table.get_children())
        self.ui.clear()
        self.assertEqual(len(self.ui.table.get_children()), 2)
