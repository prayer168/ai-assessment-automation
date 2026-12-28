---
name: ai-assessment-automation
description: 國小全領域智慧評量。依教材用繁體中文命題、審題，支援本土語文、新住民語文、臺灣手語影片題和跨域任務。可為 Kahoot! 和 Wayground（Quizizz）轉換題庫、協助匯入、追加、驗證及歸檔。未安裝 Verify Content 時使用內建查核。
metadata:
  version: 3.0.0
---

# AI 智慧評量
國小命題先查 [領域規則](references/subjects/primary.tsv) 與 [使用及驗收](references/primary.md)。[代表題實測範圍](references/validation-v3.md)不代表新題庫已驗收。不得用離線測試代替真實匯入。
執行 Python 時優先用技能目錄 .venv 的直譯器，輸出放在老師工作目錄。依使用者指定選擇平台和終點。只要求計畫、命題、審查或本機檔案就停在該階段。雙平台預設同文、同解、同目標，記錄作答方式與解析差異。要求最佳化時另建兩份資料，保留共同 origin_id，分開 prepare、查核、匯出。不要未經授權改寫、刪除、公開、開場、指派或購買功能。
1. 讀 [流程](references/workflow.md)。國語讀 [國語](references/subjects/mandarin.md)，自然讀 [自然](references/subjects/science.md)。辨識教材來源、對象及目標。未取得教材請標記自編。先列雙向細目表，逐題設計。舊題庫保留原始內容、順序與來源。
2. 依 [八步驗證](references/verification.md) 執行 detect 與 prepare，未裝其他技能也要逐題查核。若使用現有 Verify Content，先讀最高相容版本說明。保留來源和推導，錯誤或缺件時提供報表，依授權另存修訂版後全卷再驗。
3. 依流程執行 pack。逐項檢視兩平台差異，無法等效時先列選擇及影響；不要靜默降級或把查核失敗的資料送上網。
4. 依授權使用 Computer Use 的 Playwright 操作登入的瀏覽器，先讀 [Kahoot](references/platforms/kahoot.md) 或 [Wayground](references/platforms/wayground.md)；無控制工具則交付檔案、操作清單與限制。新建預設私人或未發布草稿；原有測驗核對 ID、備份、不改可見性。先讀回再續作，不覆寫教師其他編輯。
5. 重新開啟教師端核對每題與全部選項，輸出差異及未驗項目。教師畫面不代表正式計分或學生端通過。回報各平台題數、網址、引擎、報表、留存位置與風險。
