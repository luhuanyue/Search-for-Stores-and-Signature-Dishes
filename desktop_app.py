"""第 16 週桌面版，沿用查詢視窗與管理模組。"""

import argparse
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog

from app import DATA  # 載入整合入口設定的兩個模組路徑
from core_v02.models import Dish
from core_v02.search import normalize_keyword, normalize_search_text
from desktop_ui import DishWindow, GREEN
from manager import DishManager, InputError
from storage import CsvError


class DishEditor(simpledialog.Dialog):
    def __init__(self, parent, manager, number, save):
        self.save = save
        self.values = ("", "") if number is None else manager.get(number)
        self.number = number
        super().__init__(parent, "新增餐點" if number is None else "修改餐點")

    def body(self, panel):
        self.entries = []
        for i, label in enumerate(("店家名稱", "餐點名稱")):
            tk.Label(panel, text=label).grid(row=i, column=0, padx=10)
            entry = tk.Entry(panel, width=30)
            entry.grid(row=i, column=1, padx=10, pady=8, ipady=4)
            entry.insert(0, self.values[i])
            self.entries.append(entry)
        return self.entries[0]

    def buttonbox(self):
        bar = tk.Frame(self)
        bar.pack(pady=10)
        tk.Button(bar, text="儲存", command=self.ok, bg=GREEN, fg="white",
                  relief="flat", width=10).pack(side="left", padx=5)
        tk.Button(bar, text="取消", command=self.cancel, width=10).pack(side="left")
        self.bind("<Return>", self.ok)
        self.bind("<Escape>", self.cancel)

    def validate(self):
        values = tuple(entry.get() for entry in self.entries)
        try:
            self.save(self.number, values)
        except (InputError, CsvError) as error:
            messagebox.showerror("無法儲存", str(error), parent=self)
            return False
        return True


class MenuWindow(DishWindow):
    def __init__(self, root, path):
        self.root = root
        self.path = path
        self.manager = None
        self.numbers = {}
        bar = tk.Frame(root, bg="#faf8f1")
        bar.pack(side="bottom", fill="x", padx=24, pady=(0, 18))
        super().__init__(root)
        root.title(f"店家與招牌餐點查詢及管理｜{path}")
        root.minsize(640, 500)
        self.table.configure(selectmode="browse")
        self.table.bind("<<TreeviewSelect>>", self.selection_changed)
        self.table.bind("<Double-1>", self.double_click)
        for label, action, bg, fg in (
            ("顯示全部", self.clear, "#e1ede6", GREEN),
            ("＋ 新增餐點", self.add, GREEN, "white"),
            ("修改", self.edit, "#e1ede6", GREEN),
            ("刪除", self.delete, "#f8e3db", "#902f24"),
        ):
            button = tk.Button(bar, text=label, command=action, relief="flat",
                               bg=bg, fg=fg, padx=14, pady=5)
            button.pack(side="left", padx=(0, 10))
            if label == "修改":
                self.edit_button = button
            elif label == "刪除":
                self.delete_button = button
        self.clear()

    def selection_changed(self, event=None):
        state = "normal" if self.table.selection() else "disabled"
        self.edit_button.configure(state=state)
        self.delete_button.configure(state=state)

    def double_click(self, event):
        if self.table.identify_row(event.y):
            self.edit()

    def refresh(self, query=None, notice=""):
        try:
            self.manager = DishManager(self.path)
        except CsvError as error:
            self.manager = None
            self.show(str(error), [])
            self.selection_changed()
            return

        # 保留原始編號，避免把篩選後的第一列當成 CSV 的第一筆。
        rows = [(number, Dish(store, dish))
                for number, store, dish in self.manager.list_all()
                if query is None or query in normalize_search_text(dish)]
        if query is None:
            message = f"全部 {len(rows)} 筆餐點　選取一列即可修改或刪除。"
        elif rows:
            message = f"「{self.entry.get().strip()}」找到 {len(rows)} 筆餐點"
        else:
            message = "查無符合的餐點。試試較短的關鍵字，例如「雞」。"
        self.show(notice + message, [dish for _, dish in rows])
        self.numbers = dict(zip(self.table.get_children(), [n for n, _ in rows]))
        self.selection_changed()

    def search(self):
        try:
            query = normalize_keyword(self.entry.get())
        except ValueError as error:
            self.show(str(error), [])
            self.selection_changed()
            return
        self.refresh(query)

    def clear(self, notice=""):
        self.entry.delete(0, "end")
        self.refresh(notice=notice)
        self.entry.focus_set()

    def add(self):
        self.change(None)

    def edit(self):
        if self.table.selection():
            self.change(self.numbers[self.table.selection()[0]])

    def delete(self):
        if self.table.selection():
            self.change(self.numbers[self.table.selection()[0]], delete=True)

    def change(self, number, delete=False):
        if self.manager is None:
            self.refresh()
            if self.manager is None:
                return
        if not delete:
            DishEditor(self.root, self.manager, number, self.save)
            return
        store, dish = self.manager.get(number)
        if not messagebox.askyesno("確認刪除", f"確定刪除「{store}｜{dish}」？",
                                   parent=self.root, default="no"):
            return
        try:
            self.save(number, None)
        except (InputError, CsvError) as error:
            messagebox.showerror("無法儲存", str(error), parent=self.root)

    def save(self, number, values):
        latest = DishManager(self.path)
        if (latest.fields, latest.rows) != (self.manager.fields, self.manager.rows):
            self.clear("資料已變更，未儲存，請重新操作。")
            return
        if values is None:
            latest.delete(number)
            action = "刪除"
        elif number is None:
            latest.add(*values)
            action = "新增"
        else:
            latest.update(number, *values)
            action = "修改"
        self.clear(f"{action}成功。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="桌面版餐點查詢與管理")
    parser.add_argument("--csv", type=Path, default=DATA, help="指定共用的餐點 CSV")
    path = parser.parse_args().csv.resolve()
    window = tk.Tk()
    MenuWindow(window, path)
    window.mainloop()
