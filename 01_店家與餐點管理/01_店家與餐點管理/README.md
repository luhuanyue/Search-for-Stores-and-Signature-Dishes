# 店家與餐點管理

查看、查詢、新增、修改、刪除店家與餐點。資料直接讀寫根目錄的 `stores_and_dishes.csv`，與餐點關鍵字查詢共用。

需要 Python 3.9 以上版本，只用標準函式庫。

## 執行

在本資料夾執行：

```powershell
python -X utf8 main.py                  # 選單
python -X utf8 main.py list
python -X utf8 main.py search 雞腿
python -X utf8 main.py add 店家 餐點
python -X utf8 main.py update 編號 店家 餐點
python -X utf8 main.py delete 編號
```

`--csv 路徑` 可指定其他資料檔，需寫在指令前面。

VS Code：開啟專案根目錄，在「執行與偵錯」選「店家與餐點管理」後按 F5。

## 測試

```powershell
python -B -X utf8 -m unittest discover -s tests -v
```
