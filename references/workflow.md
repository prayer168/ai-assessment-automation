# 工作指引
建立老師指定的單元目錄，未指定時在工作區使用 AI智慧評量/{年級科目}/{學期}/{版本單元}。使用者指定雲端硬碟時核對磁碟是否可用、不可硬編碼。原始資料備份到 01；02 細目、03 母題、04 Kahoot、05 Wayground、06 媒體、07 教師解析、08 驗證、09 修訂、10 歷史。臺灣時間戳為準。同一秒衝突需另存，勿覆蓋。用 python -m pip install -r requirements.txt 安裝依賴。

## 格式
共用 JSON 沿用 [舊版 Wayground 格式](legacy-wayground.md)，另支援 type=tf（options 是、否；answer 為 [1] 或 [2]）、slider（value、setup）、slide 與 cloud（setup）。設定秒數、來源、難度、level、misconceptions、revision、points_expected。先確定類型和帳號是否支持。受限制題型要先驗證再操作。接受舊 Kahoot JSON 陣列（測驗及是非）、Wayground JSON 與兩平台標準單表 Excel。複雜題請先按規格人工整理，缺解析等欄位的 Excel 只會產生待補草稿，填入副本後重做 prepare。原始文本不可虛構。

## 操作
以下在技能根目錄，參數請用老師檔案的實際絕對路徑。範例中的批次是 prepare 印出的第一個值。
~~~text
python scripts/assessment.py detect
python scripts/assessment.py prepare source.json unit
python scripts/assessment.py pack unit 批次 --platform both
python scripts/assessment.py pack unit 批次 --platform kahoot --existing readback.json
python scripts/assessment.py pack unit 批次 --platform wayground --audit
python scripts/assessment.py compare plan.json observed.json
~~~
prepare 會在 03 建 bank，在 08 建 blind 清冊與 review。代理依八步逐一填 review。derived 單選、複選、是非填一基索引陣列；排序、填空用字串陣列；配對用 pairs，分類用 groups，圖片用 points，開放與繪圖用 rubric 字串，滑桿用 value，無正解用 []。來源字典需能定位證據。--audit 只出報表。--builtin 隔離測試內建模式。審查門檻未過時不得直接呼叫底層匯出。pack 退出 0 表示紀錄通過，1 有待處理項目，2 輸入或環境異常。

## 續作與驗收
每個 plan 包含 expected（核對目標）和 jobs（待做事項）；按 position 插入，題號不得用 Excel 列號代替。每批另存讀回 JSON 陣列，僅填親見的欄位，按 expected 的結構記錄。Wayground 的 ID 前綴需拆開；Kahoot 以題幹精確匹配後找出 ID。不得用預期資料製造假快照。compare 比對目標欄位，不等於已實際作答。若代碼或順序無法辨識，改人工全查。

既有題庫先核對完整 ID 和版本，追加以每平台 --existing 搭配完整目標。只有原題為連續前綴才會自動追加。若中斷於原生補題中間或有其他變更，逐題對照唯一 ID，僅在原題組缺口補建，保留差異報表。已完整時不重送。兩平台同步遇一方失敗也不要重做已成功者。修訂時另存完整新題庫及 revision，重新全查、逐項更新、重開比對。
