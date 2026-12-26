from core import *
from convert import key,route,checks

def report(root,t,data,r,engine,errors,plans):
    def path(prefix,title,suffix):
        f=next(p for p in root.iterdir() if p.is_dir() and p.name.startswith(prefix+'_'))/f'{title}_{t}.{suffix}'
        need(not f.exists(),'同秒重跑，請稍後再試')
        return f
    questions=[];steps=[];options=[];diff=[];goals=[];mis=[];changes=[]
    doc=Document();doc.add_heading(data['title'],0)
    for q in data['questions']:
        i=q['id']; v=r['items'][i]
        def label(obj):return json.dumps(obj,ensure_ascii=False)
        questions.append([i,q['type'],q['stem'],'\n'.join(checks(q)),label(key(q)),label(v['derived']),q.get('seconds'),q['explanation']])
        goals.append([i,q['objective'],q.get('level','未指定'),q.get('difficulty','未指定'),q['evidence']])
        steps.extend([[i,n,a['state'],a['note']] for n,a in v['steps'].items()])
        options.extend([[i,n,a['state'],a['note'],a['evidence'],a['confidence']] for n,a in v['checks'].items()])
        mis.append([i,label(q.get('misconceptions',q.get('distractors','詳見全選項')))])
        if q.get('revision'):changes.append([i,label(q['revision'])])
        diff.append([i,q['type'],*route(q,'kahoot'),*route(q,'wayground'),'圖片須核對' if 'image' in q or 'file' in q else '純文字','Kahoot 解析另存，Wayground 需讀回'])
        doc.add_heading(i+'  '+q['stem'],2)
        doc.add_paragraph('選項或評分單元\n'+'\n'.join(v['checks']))
        doc.add_paragraph('解答或規準　'+label(key(q)) if key(q)!=[] else '未設標準答案')
        doc.add_paragraph(q['explanation'])
    doc.save(path('07','教師解析','docx'))
    summary=[['名稱',data['title']],['題數',len(questions)],['選項或單元',len(options)],['驗證引擎',engine],['本機狀態','暫停匯出' if errors else '查核紀錄完整，網站另驗'],*([['問題',e] for e in errors])]
    tables=[('01總覽','項目|結果',summary,[25,84]),('02雙向細目表','題號|目標|層次|難度|證據',goals,[12,32,20,16,48]),
            ('03完整題庫','題號|題型|題幹|選項或單元|原答|推導|秒|解析',questions,[12,15,42,40,26,26,9,46]),
            ('04逐題查證','題號|步驟|狀態|理由',steps,[12,24,14,80]),
            ('05全選項查核','題號|檢核單元|狀態|論證|證據|信心',options,[12,35,14,48,42,16]),
            ('06迷思概念','題號|可能迷思或干擾項',mis,[12,75])]
    for n,p in enumerate(['kahoot','wayground'],7):
        rows=[[j['id'],j['position'],j['mode'],j['row'],j['detail'],'待讀回'] for j in plans.get(p,{}).get('jobs',[])]
        tables.append(('0'+str(n)+p,'題號|順序|途徑|列號|題型或限制|網站狀態',rows or [['—',None,None,None,'無新增或未指定','未執行']],[14,12,13,10,44,22]))
    tables.extend([('09跨平台差異','題號|原型|K 路徑|Kahoot|W 路徑|Wayground|媒體|解析',diff,[12,16,15,28,15,32,20,42]),
                   ('10修正紀錄','題號|內容',changes or [['—','未提供修訂紀錄']],[12,80]),
                   ('11來源索引','代號|位置',[[k,str(v)] for k,v in r['sources'].items()],[16,90]),
                   ('12執行紀錄','項目|值',[['批次',t],['指紋',r['version']],['平台',', '.join(plans)],['範圍','本機檢核，不含學生端計分。網站驗收見各平台 compare 檔。']],[20,84])])
    sheets(path('02','雙向細目','xlsx'),tables[1:2])
    sheets(path('08','驗證報表','xlsx'),tables)
