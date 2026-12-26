"""Build a Wayground workbook and interaction plan, with offline checks."""
import argparse, json, re, sys, shutil
from pathlib import Path
from urllib.parse import urlsplit
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

X = dict(single='Multiple Choice', multi='Checkbox', fill='Fill-in-the-Blank',
         open='Open-Ended', poll='Poll', draw='Draw', match='Match', order='Reorder')
UI = dict(category='分類', drag='拖放题', dropdown='下拉選單', label='標籤', hotspot='熱點')
TYPES = dict(single='選擇題',multi='多選',fill='填空',open='開放式',poll='投票題',
             draw='塗鴉',match='配對',order='重新排序',**UI)
HEAD = ['Question Text','Question Type']+['Option '+str(i) for i in range(1,6)]+[
    'Correct Answer','Time in seconds','Image Link','Answer explanation']
NOTES = ['Text of the question (required)','Question Type (default is Multiple Choice)','Match: left | right','Reorder: correct order',
         'Option 3','Option 4','Option 5','Choice indices starting at 1','Seconds','Image URL','Explanation']

def need(ok,msg):
    if not ok: raise ValueError(msg)

def text(v):
    return isinstance(v,str) and bool(v.strip()) and v==v.strip() and len(v)<32000 and not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]',v)

def items(a,lo=1,hi=100):
    need(isinstance(a,list) and lo<=len(a)<=hi and all(map(text,a)),f'請填 {lo} 至 {hi} 個非空字串')
    need(len(set(x for x in a))==len(a),'重複選項或答案')

def check(q,root):
    k=q['type']
    need(k in TYPES,'未知題型')
    for f in ('id','stem','objective','evidence','explanation'):
        need(text(q.get(f)),f+' 缺漏或文字格式錯誤')
    need(re.fullmatch(r'[A-Za-z0-9_-]{1,24}',q['id']),'ID 格式錯誤')
    if 'image' in q:
        u=urlsplit(q['image'])
        need(u.scheme=='https' and u.hostname and not u.username and not u.password and k in X,'Excel 圖片須用 HTTPS 網址')
    a=q.get('answer')
    if k not in ('multi','single','fill','order','drag','dropdown'):
        need(a is None,'本題型不應另填 answer')
    if k in X:
        need(type(q.get('seconds')) is int and q['seconds'] in [5,10,15,20,30,45,60,90,120,180,240],'請用範本秒數')
    if k=='multi':need(any(v in q['stem'].lower() for v in ('複選','多選','select all','multiple answers')),'請標示複選')
    if k in ('single','multi','poll'):
        items(q['options'],2,5)
        if k!='poll':
            need(isinstance(a,list) and all(type(i) is int and 1<=i<=len(q['options']) for i in a)
                 and len(a)==len(set(a)) and (len(a)==1 if k=='single' else len(a)>=2),'正解編號不合法')
    if k in ('open','draw'):need(text(q.get('rubric')),'請填教師評分規準 rubric')
    if k in ('fill','order'):items(a,3 if k=='order' else 1,5)
    if k=='match':
        pairs=q['pairs']
        need(isinstance(pairs,list) and all(isinstance(v,list) and len(v)==2 for v in pairs),'配對須有左右兩欄')
        for i in (0,1):
            side=[v[i] for v in pairs]
            items(side,3,5)
            need(not any('|' in x or '｜' in x for x in side),'配對值不可含分隔符')
    if k=='category':
        g=q['groups']
        need(isinstance(g,dict),'groups 須為分類物件')
        items(list(g),2,4)
        for v in g.values():items(v)
        items(sum(g.values(),[]))
    if k in ('drag','dropdown'):
        items(a)
        need(isinstance(q.get('distractors',[]),list),'distractors 須為陣列')
        need(q['stem'].count('[[ ]]')==len(a) and all(s.strip() for s in q['stem'].split('[[ ]]')[:-1]),'每一空前需有文字，答案數須與空格相同')
        items(a+q.get('distractors',[]))
        need('__' not in q['stem'],'以 [[ ]] 標記空格')
    if k in ('label','hotspot'):
        f=(root/q['file']).resolve()
        need(f.is_relative_to(root.resolve()) and f.is_file() and f.suffix.lower() in ('.png','.jpg','.jpeg','.gif') and 0<f.stat().st_size<=5000000,'請檢查本地圖片路徑、格式及大小')
        points=q['points']
        need(isinstance(points,list) and 2<=len(points)<=20,'請提供 2–20 點')
        items([v['name'] for v in points])
        for v in points:
            need(all(type(v[z]) in (int,float) and 0<v[z]<1 for z in ('x','y')),'座標須介於 0 與 1 之間')
        need(len(set((v['x'],v['y']) for v in points))==len(points),'重複位置')
        if k=='hotspot':
            need(all(type(v['correct']) is bool for v in points) and 0<sum(v['correct'] for v in points)<len(points),'點選題需有正解和干擾點')

def prompt(q):
    return q['id']+'｜'+q['stem']

def row(q):
    k=q['type']
    opts=q.get('options',[]) if k in ('single','multi','poll') else []
    a=None
    if k in ('single','multi'):a=','.join(map(str,q['answer']))
    if k in ('fill','order'):opts=q['answer']
    if k=='match':opts=[' | '.join(v) for v in q['pairs']]
    return [prompt(q),X[k],*opts,*[None]*(5-len(opts)),a,q['seconds'],q.get('image'),q['explanation']]

def validate(data,root):
    qs=data['questions']
    need(text(data['title']) and isinstance(qs,list) and qs,'題庫需有標題和題目')
    errors=[]
    seen=set()
    for i,q in enumerate(qs,1):
        try:
            check(q,root)
            for value in ('id:'+q['id'].casefold(),'stem:'+re.sub(r'\s+','',q['stem'])):
                need(value not in seen,'題號或題幹重複')
                seen.add(value)
        except (ValueError,KeyError,TypeError,AttributeError) as err: errors.append(f'第 {i} 題 {err}')
    need(not errors,'\n'.join(errors))
    return qs
