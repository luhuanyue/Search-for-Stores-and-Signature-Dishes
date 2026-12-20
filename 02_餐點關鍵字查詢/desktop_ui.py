"""以 Tkinter 查詢餐點。"""

import tkinter as tk
from tkinter import ttk

from ui_search import lookup

HINT = "輸入餐點名稱的一部分，例如「雞腿」或「麵」。"
GREEN = "#155747"
FONT = "Microsoft JhengHei UI"


class DishWindow:
    def __init__(self, root):
        root.title("店家與招牌餐點查詢")
        root.minsize(540, 400)
        root.option_add("*Font", (FONT, 11))
        root.configure(bg="#faf8f1")
        header = tk.Frame(root, bg=GREEN, padx=24, pady=20)
        header.pack(fill="x")
        tk.Label(header, text="今天想吃什麼？", font=(FONT, 20, "bold"),
                 fg="white", bg=GREEN).pack(anchor="w")
        bar = tk.Frame(header, bg=GREEN)
        bar.pack(fill="x", pady=(14, 0))
        tk.Label(bar, text="餐點關鍵字", bg=GREEN, fg="white").pack(side="left")
        self.entry = tk.Entry(bar, relief="flat", width=18)
        self.entry.pack(side="left", expand=True, fill="x", padx=10, ipady=6)
        self.entry.bind("<Return>", lambda event: self.search())
        root.bind("<Escape>", lambda event: self.clear())
        self.entry.focus_set()
        tk.Button(bar, text="查詢", command=self.search, bg="#ffcc76",
                  relief="flat", padx=15).pack(side="left")
        tk.Button(bar, text="清除", command=self.clear, bg=GREEN, fg="white",
                  relief="flat", padx=10).pack(side="left")
        self.status = tk.Label(root, text=HINT, anchor="w", bg="#faf8f1",
                               fg=GREEN, wraplength=480, justify="left")
        self.status.pack(fill="x", padx=24, pady=15)
        panel = ttk.Frame(root)
        panel.pack(fill="both", expand=True, padx=24, pady=(0, 24))
        style = ttk.Style(root)
        style.configure("Treeview", font=(FONT, 11), rowheight=38)
        style.configure("Treeview.Heading", font=(FONT, 11, "bold"))
        self.table = ttk.Treeview(panel, columns=("store", "dish"), show="headings", height=7)
        for key, title in (("store", "店家名稱"), ("dish", "餐點名稱")):
            self.table.heading(key, text=title, anchor="w")
            self.table.column(key, width=300)
        scroll = ttk.Scrollbar(panel, command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.table.pack(fill="both", expand=True)
        self.table.tag_configure("stripe", background="#eff6f1")

    def show(self, message, rows):
        self.table.delete(*self.table.get_children())
        self.status.configure(text=message)
        for i, dish in enumerate(rows):
            self.table.insert("", "end", values=(dish.store_name, dish.dish_name),
                              tags=("stripe",) if i % 2 else ())

    def search(self):
        self.show(*lookup(self.entry.get()))

    def clear(self):
        self.entry.delete(0, "end")
        self.show(HINT, [])
        self.entry.focus_set()


if __name__ == "__main__":
    window = tk.Tk()
    DishWindow(window)
    window.mainloop()
