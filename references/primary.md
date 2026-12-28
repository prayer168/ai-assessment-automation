# 國小領域操作
先確認年級、語別與教材版本。以 [國教院課綱](https://www.naer.edu.tw/PageSyllabus?fid=52) 對照學習階段（一二、三四、五六），記錄學習表現、學習內容及原文位置。延伸模式使用校本計畫或對應領域依據，不自行編造代碼。

新國小 JSON 在最外層填 subject（primary.tsv 代碼）、grade（整數）、curriculum（課綱目標及出處）、source_ref（教材頁次或自編依據）。逐題同名欄位優先。跨域另填 second_objective。語文 local、new 填 language，local 另填 variant。臺灣手語填 video_url 與 timecode，教師先核對影片授權、動作與語意，目前禁止直接打包。既有無科目資料先用副本補齊，不以相容模式替新題跳過審查。

prepare 後逐題依新增的查核欄位審查，教材不足、語別不明或影像未驗一律 pending。口說、聽辨、實作、表演及反思另附規準，不從選擇題推論實作能力。查核紀錄不可複製通過。按 workflow.md 打包後分別核對 [Kahoot](https://support.kahoot.com/hc/en-us/articles/115002812547) 與 [Wayground](https://help.wayground.com/support/solutions/articles/158000405095) 當日範本。特殊符號、跨語文字與媒體須實機核對。

驗收按領域、語別、年級及平台分開。保留私有草稿 ID、版本、重新開啟的逐題讀回、compare 結果、測試學生正誤作答回饋及分數。任何差異記 FAIL，缺件記 HOLD，全部核實後才可發布。不得上傳學生資料或私人證據。
