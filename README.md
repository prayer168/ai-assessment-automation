# AI 智慧評量 v3.0.0 ｜ Kahoot! × Wayground 國小全領域版

一份教材，建立兩個平台的評量。老師用繁體中文交代年級、範圍和題數，Codex 依教材命題、逐項查核、整理教師解析，再依授權操作網站。**沒有 Verify Content 也能使用**。可以只做本機檔案，保留上課前最後確認的機會。

[下載整包 ZIP](https://github.com/prayer168/ai-assessment-automation/archive/refs/heads/main.zip) · [自然 20 題](examples/science.json) · [國語 9 題](examples/mandarin.json) · [回報問題](https://github.com/prayer168/ai-assessment-automation/issues)

## 3.0 的教學應用

支援國語文、英語文、本土語文、新住民語文、臺灣手語、數學、自然科學、社會、生活課程、健康與體育、藝術、綜合活動，另提供資訊與程式設計、科技教育與 STEAM、校訂課程、跨領域議題四種延伸用法。

例如，可以附上校園節水調查表，告訴 Codex：

> 請用 $ai-assessment-automation 依這份五年級調查表，出 3 題讀表、比較和推論題。每題標明資料列，說明錯誤選項反映哪一種誤解。若資料不足以判斷就列出原因。先給我審題表，確認後再製作兩站的匯入檔。

新題庫請提供年級、教材版本、來源及評量目標。語文題需要指定語別，本土語文另註腔別或教材版本。手語需有授權影片、起訖時間及可播放的原生題，不能只用試算表。網頁匯入、影片及題型支援取決於帳號權限。

[領域與年級對照](references/subjects/primary.tsv) · [操作說明](references/primary.md) · [實測範圍及限制](references/validation-v3.md)

## 第一次使用

準備可執行本機指令的 Codex、Python 3.10 以上與可寫入的工作資料夾。製作檔案不必登入教學平台。自動上傳另需可操作 Chrome 的 Computer Use 或 Playwright 工具，以及有編輯權限的教師帳號。各校裝置、方案和題型權限會影響可用功能。

### 方法一 ｜ 讓 Codex 安裝

把以下整段貼到 Codex。

> 請從 https://github.com/prayer168/ai-assessment-automation 安裝 ai-assessment-automation 技能。SKILL.md 在儲存庫根目錄。先檢查是否已有同名技能，保留舊版備份。請在技能目錄建立 Python 虛擬環境，安裝 requirements.txt，使用該環境執行 scripts/selftest.py 和 scripts/assessment.py detect。告訴我安裝路徑和結果，先不要登入或上傳。

完成後開新對話，輸入 `$ai-assessment-automation`。未出現時重新啟動 Codex，檢查下方路徑。既有 Kahoot 單平台技能可保留。

### 方法二 ｜ 自行下載

1. 點上方 ZIP 或 GitHub 的 Code → Download ZIP。解壓縮，將**直接包含 SKILL.md** 的資料夾改名為 `ai-assessment-automation`。保留 scripts、assets、agents、references 和 examples。
2. Windows 在檔案總管輸入 `%USERPROFILE%\.agents\skills`，macOS 或 Linux 使用 `~/.agents/skills`。缺少目錄可自行新增。把整個改名後的資料夾放進去。避免解壓後多包一層。已有同名版本時先移到技能目錄外備份。
3. 在該資料夾開終端機，依系統選一組執行。學校電腦無安裝權限時，可請管理員協助設定 Python。

**Windows PowerShell**

~~~powershell
Set-Location "$HOME\.agents\skills\ai-assessment-automation"
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/selftest.py
.\.venv\Scripts\python.exe scripts/assessment.py detect
~~~

**macOS 或 Linux**

~~~bash
cd ~/.agents/skills/ai-assessment-automation
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/selftest.py
.venv/bin/python scripts/assessment.py detect
~~~

看見 OK 表示本機測試通過。detect 顯示「內建八步」或找到的 Verify Content 版本與路徑。之後請告訴 Codex 使用上述虛擬環境的 Python。更新時保留自己的教材、工作目錄與舊版備份，再重新安裝。移除時將本技能資料夾移出 skills 即可。[Codex 技能說明](https://developers.openai.com/codex/skills/)

## 複製一句就能開始

**先看成果，不上傳**

> 請用 $ai-assessment-automation 讀取隨附的 examples/science.json，保留 20 題，使用內建八步逐題查核，在我的工作區「四年級自然／上學期／光的行進方向」建立雙平台匯入檔、教師解析和報表。遇到證據不足請列出，不上傳。

**從自己的教材開始**

> 請用 $ai-assessment-automation 依我附的四上自然講義，設計 18 題單選和 2 題是非，兼顧觀察、推論與實驗設計。先列雙向細目表和教材頁碼，讓我確認後再命題。

**確認後實際匯入**

> 請將剛才通過審查的同一批題庫匯入 Kahoot 私人測驗與 Wayground 未發布草稿。依清單補建原生題，儲存重開後核對每題、每個選項、答案、時間與解析，交付網址和差異。不要開場、發布或指派。

**追加到舊題組**

> 這是原測驗連結和更新後的完整題庫。先備份並讀回原題，確認前 10 題完全一致後，只在原測驗追加第 11 到 20 題。不一致請停下來列出差異。

**國語多題型**

> 用 $ai-assessment-automation 將 examples/mandarin.json 做成 Wayground 草稿，先查核，再匯入八題並補建第九題分類，整理開放題和繪圖題的評分規準。

## 兩平台如何分工

|內容|Kahoot|Wayground|
|---|---|---|
|單選、複選|符合欄位及秒數時用 Excel，另核對複選設定|Multiple Choice、Checkbox|
|是非|編輯器建原生是非題|以是、否二選一呈現|
|填空、開放、投票、排序|先確認簡答、開放、投票、Puzzle 等權限與限制|可走試算表|
|繪圖、配對、分類|保留原題，另議改寫|繪圖、配對用試算表，分類在網頁補建|
|解析|另附教師 Word|匯入或在編輯器填入並重查|

完整欄位見 [題庫格式](references/legacy-wayground.md)。題型、圖片、配分或時限無法對應時，先查看操作清單。雙平台其中一方有阻擋項目時會暫停整批匯出，可指定單一相容平台另做。改寫需重新審題。匯入檔只含適用 Excel 的題目，請按清單位置補完其餘題型。

## 未安裝 Verify Content 時

不用另找外掛。Codex 依 [八步查核](references/verification.md) 檢查完整性、學科知識、獨立解題、全部選項、答案完整與唯一性、命題品質、平台相容性、修訂後複驗。每個選項都要有判斷依據和信心。自編題應標明自編，缺課本時不可宣稱已核對特定版本頁碼。

Python 檢查紀錄是否齊全、推導是否符合答案、內容有無改版。教師或 AI 仍須查閱來源和解題。找到相容 Verify Content 時會加驗。缺證據、低信心或答案不符時先看報表，修訂後重新建立批次。正式採計成績前請教師預覽並試答。

## 在哪裡找到檔案

|單元資料夾|用途|
|---|---|
|01、02、03|來源備份、雙向細目表、完整母題 JSON|
|04、05|Kahoot 與 Wayground 各自的 Excel、操作計畫和比對結果|
|06、07、08|圖片、教師解析 Word、查核清冊與 Excel 驗證報表|
|09、10|供修訂複驗、舊版歸檔使用|

檔名含臺灣時間。只上傳 04 或 05 中對應本批的 import 或 append 試算表。原始教材和答案報表留在本機。不要將學生資料、登入資訊、未授權教材或私人編輯網址貼到公開 Issue。

## 沒有瀏覽器控制工具

請 Codex 交付檔案與補題清單。自行登入後，Kahoot 從空白內容設私人，選新增 → 匯入 → 匯入試算表。Wayground 從上傳 → 使用模板 → 選擇文件。核對筆數後只匯入一次，按計畫補題，重開檢查。若按鈕或題型不同，先確認教師權限和方案。詳見 [Kahoot](references/platforms/kahoot.md) 和 [Wayground](references/platforms/wayground.md)。

## 進階操作與疑難排解

以下在技能根目錄使用已安裝依賴的 Python。一般老師可直接讓 Codex 執行。

~~~bash
python scripts/assessment.py prepare examples/science.json output
~~~

第一個輸出值是批次。依 [工作流程](references/workflow.md) 完成 08 的 review 檔，再把下列 BATCH 換成實際批次。未填查核的示範題也會被擋下。

~~~bash
python scripts/assessment.py pack output BATCH --platform both --audit
python scripts/assessment.py pack output BATCH --platform both
python scripts/assessment.py pack output BATCH --platform wayground --existing readback.json
python scripts/assessment.py compare plan.json observed.json
~~~

- **只有報表或待補檔**　檢查證據、解析與題型。舊版 Excel 常缺教材來源，補齊副本再 prepare。只需內建模式可加 `--builtin`，仍須完成審查。
- **網路中斷**　先回到原測驗，重新讀回。existing 要求非空 JSON 陣列且與目標前段逐欄相符，完整時不重送。中間缺題要個別核對。compare 的 observed 必須來自實際畫面。
- **找不到 openpyxl 或 docx**　以同一個虛擬環境的 Python 重跑安裝與自測。只有 Python 指令時可整理檔案，網頁操作由具瀏覽器工具的代理執行。
- **使用自備檔案**　只處理可信來源。外部圖片可能失效，請確認授權、可見性和圖片內容。

## v2.0.0 實測範圍

教師端重開自然科測驗，兩平台各 20 題、76 個選項，逐題核對文字、秒數與正解。Kahoot 為 18 題試算表加 2 題原生是非，Wayground 20 題含解析。另測 Wayground 國語八種試算表題型加一題原生分類。自然科沿用已查核題目的證據，國語測試使用內建流程。未啟動學生場次或驗證正式計分。其他進階題型及不同帳號方案需另測。

[版本紀錄](CHANGELOG.md) · [原 Kahoot 技能](https://github.com/prayer168/kahoot-question-bank-automation)
