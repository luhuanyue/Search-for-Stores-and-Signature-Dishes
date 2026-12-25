# 第 16 週｜店家與招牌餐點查詢

依〈Python 智慧生活微型 Capstone（第16週）〉第十八節（第 26–27 頁）整理。展示情境是店家更新菜單後，使用者只記得部分菜名，也能立即查到新餐點。

## 任務一｜系統架構圖

```mermaid
flowchart TB
    subgraph UI["使用者介面"]
        A["app.py 整合選單"]
        B["01 main.py 管理選單"]
        C["02 桌面與網頁查詢"]
        G["desktop_app.py 整合桌面版"]
        A -->|選 2| B
    end
    subgraph Services["應用服務"]
        M["DishManager 管理操作"]
        Q["lookup 查詢流程"]
    end
    subgraph Core["核心功能"]
        N["編號檢查、名稱正規化與防重"]
        S["關鍵字正規化與餐點比對"]
    end
    subgraph Data["資料存取與來源"]
        W["storage.py"]
        R["csv_loader.py"]
        D[("stores_and_dishes.csv")]
    end
    G --> M
    G -->|關鍵字與菜名正規化| S
    B --> M
    M --> N
    M <-->|讀取與儲存| W
    W <--> D
    A -->|選 1| Q
    C --> Q
    D --> R
    R -->|Dish 清單| Q
    Q --> S
    S -->|符合的餐點| Q
```

管理選單先載入資料，檢查編號、空值及重複餐點後才寫檔。回到主選單查詢時，系統重新讀檔，依原順序顯示符合筆數及「店家｜餐點」。原查詢桌面版和網頁版共用預設資料，整合桌面版及整合選單都可各自指定 `--csv` 路徑。

## 任務二｜模組介面表

01 指 [管理程式](01_店家與餐點管理/01_店家與餐點管理/)，02 指 [查詢程式](02_餐點關鍵字查詢/)。

| 模組與介面 | 輸入 | 輸出 | 主要責任 |
| --- | --- | --- | --- |
| [app.py](app.py) · run | CSV 路徑、選項 | 選單、查詢結果、離開碼 0 | 將同一路徑交給管理與查詢 |
| [desktop_app.py](desktop_app.py) · MenuWindow | 路徑、查詢字串、選取列、編輯欄位 | 篩選結果與儲存訊息 | 沿用 DishWindow 表格，以 DishManager 讀寫，使用查詢核心正規化菜名與關鍵字，再由視窗篩選 |
| 01 main.py · run_menu | 路徑、操作、欄位值 | 清單、操作提示、返回碼 | 接收輸入、確認刪除、顯示錯誤 |
| 01 manager.py · DishManager | 路徑、編號、店名、餐名 | 編號清單或寫入結果，輸入不合法時拋出 InputError | 管理增刪改查，檢查編號與重複資料 |
| 01 normalization.py · normalize | 名稱字串 | 正規化字串 | 統一管理端比較方式 |
| 01 storage.py · load / save | 路徑，寫入時另傳欄名與資料列 | 欄名和字典清單或更新檔案，失敗拋出 CsvError | 驗證 CSV，以暫存檔取代原檔 |
| 02 ui_search.py · lookup | 關鍵字、路徑 | 訊息與 Dish 清單 | 先檢查輸入，再載入與比對，轉換錯誤訊息 |
| 02 core_v02/csv_loader.py · load_dishes | CSV 路徑 | Dish 清單 | 驗證表頭、欄數和必填值 |
| 02 core_v02/models.py · Dish | store_name、dish_name | 不可變的餐點物件 | 保存顯示名稱 |
| 02 core_v02/search.py · normalize_keyword / match_dishes | 原始字串，或餐點清單與處理後的關鍵字 | 正規化字串或符合清單 | 統一全半形和大小寫，依菜名做部分比對 |
| 02 desktop_ui.py / web_ui.py | 使用者輸入 | 表格或 HTML | 提供其他查詢介面 |

## 任務三｜整合桌面版與命令列介面

### 桌面版

在根目錄執行 `python -X utf8 desktop_app.py`，需要 Tkinter。若使用下方示範副本，可執行 `python -X utf8 desktop_app.py --csv $demo.FullName`。

輸入菜名後按 Enter 查詢，按 Esc 或「顯示全部」恢復完整清單。按「新增餐點」輸入店名與餐名。選取結果後可雙擊修改，刪除前會再次確認。儲存成功後回到全部清單。若發現檔案內容已變更，會取消這次寫入並重新載入。

### 命令列版

在專案根目錄用 Python 3.9 以上執行，只需標準函式庫。直接執行 `python -X utf8 app.py` 會讀寫根目錄的共用 CSV。課堂示範可先建立獨立副本。

```powershell
$demo = New-TemporaryFile
Copy-Item -LiteralPath .\stores_and_dishes.csv -Destination $demo.FullName
python -X utf8 app.py --csv $demo.FullName
```

1. 選 **2 → 3**，輸入「示範店」與「BBQ 豆腐堡」。看到新增成功後按 **0** 返回主選單。
2. 選 **1**，輸入「ｂｂｑ」，核對結果包含「示範店｜BBQ 豆腐堡」。既有豬肋排也可能符合。
3. 選 **2 → 2** 看清單編號，再選 **4** 輸入該編號。店名按 Enter 保留，餐點改成「椒鹽豆腐堡」。返回主選單查「椒鹽」。
4. 進入管理選單，選 **5**，確認編號及畫面上的店家和菜名，輸入 **y** 才會刪除。返回後查「椒鹽豆腐堡」，確認示範資料消失。主選單按 **0** 離開。

編號依目前列順序產生，刪除後請重新確認。一次由一人編輯，避免同時寫入覆蓋資料。

## 任務四｜整合、異常與回歸測試

[整合測試](test_integration.py) 以子程序啟動入口，送出選單輸入並核對輸出。每個案例都使用獨立的 UTF-8 BOM 暫存檔。

| 類別與案例 | 操作及預期 | 實測 |
| --- | --- | --- |
| 正常 test_order | 查雞腿，甲店炸雞腿飯在乙店滷雞腿之前 | 通過，2 筆且順序正確 |
| 正常 test_add_and_lookup | 新增 BBQ飯，查帶空白的全形小寫 ｂｂｑ | 通過，找到丙店 |
| 正常 test_update_and_reload | 修改餐名後重啟，查排骨並核對價格 | 通過，甲店排骨飯，price 保留 90 |
| 異常 test_blank_then_retry | 送出全形空格，接著查滷 | 通過，提示不能留白，重試找到乙店 |
| 異常 test_bad_csv | 第 2 行餐名空白，分別查詢及列出 | 通過，兩端報錯，檔案未改 |
| 完整 test_full_session | 新增豆花、查詢、改紅茶、查新舊名稱、確認刪除、再查、退出 | 通過，舊名與刪除後的名稱均查無結果，檔案還原至原始內容 |

從根目錄重跑（Windows PowerShell，專案虛擬環境 Python 3.11.9）。

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -B -X utf8 -m unittest -v test_integration
Push-Location '01_店家與餐點管理/01_店家與餐點管理'
& $py -B -X utf8 -m unittest discover -s tests
Pop-Location
Push-Location '02_餐點關鍵字查詢'
& $py -B -X utf8 -m unittest discover -s tests
Pop-Location
```

| 測試 | 實際執行結果 |
| --- | --- |
| 整合入口 | Ran 6 tests in 2.047s · OK |
| 01 既有測試 | Ran 13 tests in 0.213s · OK |
| 02 既有測試 | Ran 40 tests in 3.999s · OK |

另以預設資料查「雞腿」，依序得到虎尾阿嬤便當、老街排骨大王、池上木片便當。共用檔未進行寫入測試。

### 補充測試｜整合桌面版

執行 `python -B -X utf8 -m unittest -v test_desktop_app test_integration`，桌面 4 項與命令列整合 6 項均通過。[桌面測試](test_desktop_app.py) 使用 Tk 視窗與暫存檔，涵蓋空白查詢與重設、篩選後修改及新增、取消再刪除、外部異動保護。測試替代了彈窗操作，另以真實 Tk 編輯視窗自動驗證空欄提示與新增存檔。

## 任務五｜AI 協作除錯紀錄

| 紀錄項目 | 本次整合資料路徑的經驗 |
| --- | --- |
| 問題描述 | 管理端新增成功後，查詢端可能看不到新餐點。兩份 CSV 初始內容相同，一般查詢不容易發現問題。 |
| No-AI 分析 | 可自行重現的檢查方式是分別列出 main.DEFAULT_CSV 和 ui_search.DATA，再用 Path.samefile 判斷。前者位於 01 資料夾，後者位於根目錄，實測為 False。此處整理可獨立操作的步驟，本次檢查由 AI 協助。 |
| AI Pair | 使用者要求「參考該篇部落格中『十八、第16週課堂實作任務』，完成專題的五項任務」。AI 檢查兩端的預設路徑後，建議由新入口指定共同資料檔。 |
| 修改內容 | 新增 app.py 的 run(path)，把同一路徑傳給 run_menu 和 lookup。保留兩份作業原有的獨立啟動方式。 |
| Challenge AI | 改從暫存資料夾啟動，指定含獨有資料的 CSV。若任一端偷偷使用原本預設檔，就無法在另一端查到新增的丙店餐點。再重啟程式檢查修改是否真正存檔。 |
| 測試結果 | 6 項整合與 53 項既有測試均通過。原 02 純查詢視窗和瀏覽器未手動驗證，也未測試多人同時寫檔。 |
| 學習反思 | 兩份檔案內容相同，只能證明當下資料一致。下次遇到更新後查不到的情況，可先核對讀寫路徑，再用獨有餐名做跨模組測試，最後重啟確認資料仍存在。 |
