"""Loss-aware platform mapping. No websites or credentials."""
from copy import deepcopy
from openpyxl import load_workbook
from core import need,norm,size,read
import wayground as wg

def load(src):
    raw=read(src) if src.suffix.lower()=='.json' else spreadsheet(src)
    if isinstance(raw,list):
        out=[]
        for i,x in enumerate(raw,1):
            typ={'測驗':'multi' if x.get('multi') else 'single','是非題':'tf'}.get(x['type'])
            need(typ,'舊版原生互動題請按規格保留 setup 並人工轉寫')
            q=dict(id=x.get('id',f'Q{i:02}'),type=typ,stem=x['question'],options=x['answers'],
                answer=x['correct'],seconds=x['seconds'],objective=x.get('goal') or '待補目標',
                evidence=x.get('source') or '待補證據',explanation=x.get('why') or '待補解析',original=x)
            for field in ('level','difficulty','image','misconceptions','points_expected','distractors'):
                if field in x:q[field]=x[field]
            if 'points' in x:q['points_expected']=x['points']
            if typ=='multi' and not any(v in q['stem'] for v in ('複選','多選')):q['stem']='（複選）'+q['stem']
            out.append(q)
        raw={'title':src.stem,'questions':out}
    qs=raw['questions']
    need(qs and isinstance(qs,list) and wg.text(raw['title']),'缺標題或題目')
    ids=set(); stems=set()
    for q in qs:
        if q.get('subject',raw.get('subject'))=='tsl':
            for field in ('video_url','timecode'):
                if field in raw:q.setdefault(field,raw[field])
        k=q['type'];v=deepcopy(q)
        if k=='tf':
            need(q.get('options') in (['是','否'],['是','非'],['True','False']),'是非順序錯誤')
            v['type']='single'
        if k in ('slider','cloud','slide'):
            need(wg.text(q.get('setup')),'缺原生規準')
            if k=='slider':need(type(q.get('value')) in (float,int),'缺數值')
            v['type']='open';v['rubric']=q['setup'];v.setdefault('seconds',30)
        if 'image' in v and not v['image'].startswith('https://'):
            raise ValueError('image 只接受 HTTPS，請將本機圖片改用 file 檔案欄')
        if k in wg.UI:
            q.setdefault('seconds',180)
            need(type(q['seconds'])==int and 1<=q['seconds']<=900,'秒數錯誤')
        wg.check(v,src.parent)
        if 'file' in q:
            f=(src.parent/q['file']).resolve()
            need(f.is_relative_to(src.parent.resolve()) and f.is_file() and f.suffix.lower() in ('.png','.jpg','.jpeg','.gif'),'無法存取素材')
        need(q['id'].casefold() not in ids and norm(q['stem']) not in stems,'重複 ID 或題幹')
        ids.add(q['id'].casefold());stems.add(norm(q['stem']))
    return raw

def spreadsheet(src):
    need(src.suffix.lower()=='.xlsx','只支援 JSON、XLSX')
    wb=load_workbook(src)
    need(len(wb.worksheets)==1,'多工作表請逐表核對再分開處理')
    s=wb.active;rows=list(s.values)
    isw=list(rows[0][:11])==wg.HEAD
    need(isw or (len(rows)>7 and str(s['B8'].value).startswith('Question') and s['H8'].value=='Correct answer(s)'),'無法辨識範本')
    start=3 if isw else 9
    if isw:need(rows[1][1] not in wg.X.values(),'第 2 列含題目，勿跳過，請先補說明列')
    need(not any(c.data_type=='f' for row in s.iter_rows(min_row=start) for c in row),'公式須先人工檢查')
    need(not any(getattr(getattr(im.anchor,'_from',None),'row',start)>=start-1 for im in s._images),'另存嵌入圖並註記題號後再處理')
    out=[]
    for i,row in enumerate(rows[start-1:],start):
        vals=list(row[:11] if isw else row[1:8])
        if all(v is None for v in vals):continue
        need(not s.row_dimensions[i].hidden and vals[0] is not None,f'R{i} 隱藏或缺題幹')
        stem=str(vals[0]);id_=f'Q{len(out)+1:02}'
        if isw:
            _,kind,*rest=vals
            typ={v:k for k,v in wg.X.items()}[kind]
            opts=rest[:5];ans,t,img,why=rest[5:]
            if '｜' in stem and wg.re.fullmatch('[A-Za-z0-9_-]{1,24}',stem.split('｜')[0]):id_,stem=stem.split('｜',1)
        else:
            opts=vals[1:5];t,ans=vals[5:];img=why=None
            typ='multi' if ',' in str(ans) else 'single'
        while opts and opts[-1] is None:opts.pop()
        need(None not in opts,f'R{i} 選項中間有空白，不可重排索引')
        opts=list(map(str,opts))
        q=dict(id=id_,type=typ,stem=stem,objective='待補目標',evidence='待補證據',explanation=why or '待補解析',seconds=t,location=f'{s.title}!R{i}')
        if img:q['image']=img
        if typ in ('single','multi','poll'):q['options']=opts
        if typ in ('single','multi'):
            q['answer']=[int(n) for n in str(ans).split(',')]
            if typ=='multi' and not any(a in stem for a in ['複選','多選']):q['stem']='（複選）'+stem
        else:need(ans is None,f'R{i} 有非預期答案欄，請人工對照')
        if typ in ('order','fill'):q['answer']=opts
        if typ=='match':q['pairs']=[[a.strip() for a in p.split('|')] for p in opts]
        if typ in ('open','draw'):q['rubric']='待補規準'
        out.append(q)
    return {'title':src.stem,'questions':out}

def checks(q):
    k=q['type']
    if k in ('single','multi','tf','poll'):return q['options']
    if k=='match':return [' ↔ '.join(x) for x in q['pairs']]
    if k=='category':return [a+' → '+g for g,v in q['groups'].items() for a in v]
    if k in ('label','hotspot'):return [p['name'] for p in q['points']]
    if k in ('open','draw'):return [q['rubric']]
    if k in ('slider','slide','cloud'):return [q['setup']]
    return q['answer']+q.get('distractors',[])

def key(q):
    for f in ('answer','groups','pairs','points','rubric','value'):
        if f in q:return q[f]
    return []

def route(q,p):
    k=q['type']
    if 'video_url' in q:
        if k!='single' or not q.get('timecode'):return 'hold','影片題需單選及時間碼'
        if p=='kahoot' and (size(q['stem'])>120 or len(q['options'])>4 or max(map(size,q['options']))>75):
            return 'hold','影片題超出測驗限制'
        return 'web','手動嵌入影片並核對時間碼、播放與授權，無法播放停用本題'
    if p=='wayground':
        if k in ('slider','slide','cloud'):return 'hold','無直接對應，另案重審'
        if k in wg.UI or 'file' in q:return 'web',wg.TYPES.get(k,k)
        return 'excel',('Multiple Choice（是非二選一）' if k=='tf' else wg.X[k])
    if k not in ('single','multi','tf','open','poll','fill','order','hotspot','slider','cloud','slide'):return 'hold','無直接對應，保留原題'
    if size(q['stem'])>120:return 'hold','題幹超長，不截斷'
    if k in ('single','multi'):
        if max(map(size,q['options']))>75:return 'hold','選項超長'
        if len(q['options'])<=4 and q['seconds'] in (5,10,20,30,60,120):return 'excel','Quiz'
        return 'web','先查可選秒數與選項上限'
    if k=='order' and len(q['answer'])>4:return 'hold','排序超過四項'
    if k=='fill' and (len(q['answer'])>4 or max(map(size,q['answer']))>20):return 'hold','簡答超出限制'
    if k=='hotspot':return 'hold','熱點與區域不同，先重設正確範圍'
    return 'web',{'tf':'True or False','open':'Open-ended','poll':'Poll','fill':'Type Answer','order':'Puzzle','slider':'Slider','cloud':'Word cloud','slide':'Slide'}[k]
