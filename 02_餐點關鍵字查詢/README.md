# 餐點關鍵字查詢

輸入餐點名稱的一部分，即可依 CSV 原順序查看供應該餐點的店家及餐點。V0.1 保留第 13 週原型，V0.2 提供可獨立匯入的核心和命令列入口。

```text
02_餐點關鍵字查詢/
├── README.md
├── docs/             需求、兩張設計圖、測試規格、分工與開發紀錄
├── prototype_v01/    第 13 週原型與試跑資料快照
├── core_v02/         V0.2 核心、命令列入口和試跑資料
├── desktop_ui.py、web_ui.py、search.html、ui_search.py    桌面與網頁查詢
└── tests/            各版測試程式及第 14 週測試紀錄
```

## 人機介面設計

參考〈Python 使用者介面設計實戰〉第 49 頁的介面選擇流程。使用者只記得部分菜名，想快速比較哪些店有賣。兩版都讓使用者輸入關鍵字、按 Enter 或「查詢」、查看筆數與店家，再按「清除」重新查詢。

從專案根目錄進入以下資料夾後，選擇其中一種啟動方式。使用 Python 3.9 以上的標準函式庫，桌面版需要 Tkinter。

```powershell
cd '02_餐點關鍵字查詢'
```

| 介面 | 啟動指令 | 使用情境與設計 |
| --- | --- | --- |
| [Tkinter 桌面版](desktop_ui.py) | `python -X utf8 desktop_ui.py` | 適合在電腦上連續查詢。表格並排顯示店家和餐點，可捲動瀏覽，按 Esc 清除。 |
| [本機網頁版](web_ui.py) | `python -X utf8 web_ui.py` | 適合用瀏覽器展示。開啟 [查詢頁](http://127.0.0.1:8000/)，點範例關鍵字或自行輸入。窄視窗下餐點與店家分行顯示。回到終端機按 Ctrl+C 停止。 |

兩版透過 [共用查詢流程](ui_search.py) 呼叫 V0.2 核心，每次送出有效關鍵字都重新讀取 [共用 CSV](../stores_and_dishes.csv)。網頁使用 [HTML 範本](search.html)，僅在本機提供服務。原命令列版預設使用自己的範例檔。

### 展示步驟

1. 查詢「雞腿」，目前共用資料依序顯示虎尾阿嬤便當、老街排骨大王、池上木片便當，共 3 筆。
2. 改查「ｂｂｑ」，可找到「美式BBQ豬肋排」，示範全半形與大小寫比對。
3. 查詢「松露披薩」，確認舊結果消失，並看到縮短關鍵字的建議。
4. 送出空白，確認出現輸入提示。按「清除」回到初始狀態。

## 原型與命令列執行方式

需要 Python 3.9 以上版本。從專案根目錄執行以下指令。

```powershell
cd '02_餐點關鍵字查詢'
python -B -X utf8 prototype_v01/prototype.py 雞腿
python -B -X utf8 -m core_v02 雞腿
python -B -X utf8 -m core_v02
python -B -X utf8 -m core_v02 --data '../stores_and_dishes.csv' 雞腿
```

兩版各自讀取程式旁的 `sample_data.csv`，V0.1 的檔案是第 13 週的資料快照。省略關鍵字時，程式會提示互動輸入。`--data` 可指定另一份同格式的 UTF-8 CSV。

其他 Python 程式可在此資料夾匯入 V0.2 核心。

```python
from pathlib import Path

from core_v02.csv_loader import load_dishes
from core_v02.search import search_dishes

matches = search_dishes(load_dishes(Path("core_v02/sample_data.csv")), "雞腿")
```

## 測試方式

在 `02_餐點關鍵字查詢` 資料夾執行。

```powershell
python -B -X utf8 -m unittest -v tests.test_prototype
python -B -X utf8 -m unittest -v tests.test_core_v02
python -B -X utf8 -m unittest discover -s tests -v
```

## 第 14 週繳交內容

| 成果 | 檔案 |
| --- | --- |
| 核心功能與模組介面 | [需求與設計](docs/requirements.md) |
| UML 類別圖 | [類別圖](docs/class_diagram.png) |
| 模組架構圖 | [模組圖](docs/module_diagram.png) |
| Python 原始程式 | [V0.1 原型](prototype_v01/prototype.py)、[V0.2 核心](core_v02/)、[V0.2 命令列](core_v02/__main__.py) |
| 測試規格、程式和實際結果 | [測試規格](docs/test_plan.md)、[V0.1 測試](tests/test_prototype.py)、[V0.2 測試](tests/test_core_v02.py)、[結果圖](tests/test_result.png)、[完整執行紀錄](tests/test_results.txt) |
| 分工與開發紀錄 | [AI 使用與分工](docs/teamwork.md#第-14-週分工與開發紀錄) |
