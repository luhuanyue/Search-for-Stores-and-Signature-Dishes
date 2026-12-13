# 餐點關鍵字查詢｜第 14 週

輸入餐點名稱的一部分，即可依 CSV 原順序查看供應該餐點的店家及餐點。V0.1 保留第 13 週原型，V0.2 提供可獨立匯入的核心和命令列入口。

```text
02_餐點關鍵字查詢/
├── README.md
├── docs/             需求、兩張設計圖、測試規格、分工與開發紀錄
├── prototype_v01/    第 13 週原型與試跑資料快照
├── core_v02/         V0.2 核心、命令列入口和試跑資料
└── tests/            兩版測試程式、結果圖與完整執行紀錄
```

## 執行方式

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

## 繳交內容

| 成果 | 檔案 |
| --- | --- |
| 核心功能與模組介面 | [需求與設計](docs/requirements.md) |
| UML 類別圖 | [類別圖](docs/class_diagram.png) |
| 模組架構圖 | [模組圖](docs/module_diagram.png) |
| Python 原始程式 | [V0.1 原型](prototype_v01/prototype.py)、[V0.2 核心](core_v02/)、[V0.2 命令列](core_v02/__main__.py) |
| 測試規格、程式和實際結果 | [測試規格](docs/test_plan.md)、[V0.1 測試](tests/test_prototype.py)、[V0.2 測試](tests/test_core_v02.py)、[結果圖](tests/test_result.png)、[完整執行紀錄](tests/test_results.txt) |
| 分工與開發紀錄 | [AI 使用與分工](docs/teamwork.md#第-14-週分工與開發紀錄) |
