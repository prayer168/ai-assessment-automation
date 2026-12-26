"""Local preparation and comparison. Live actions use the agent's Chrome tools."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import argparse, json, hashlib, re, sys, subprocess, unicodedata, os
from collections import Counter
from openpyxl import load_workbook, Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter
from docx import Document

BASE=Path(__file__).resolve().parents[1]
STEPS='完整性 學科知識 獨立解題 全選項查證 答案唯一性與完整性 命題品質 平台相容性 修正後複驗'.split()
TF='是非題'
QUIZ='測驗'
def need(cond,msg):
    if not cond: raise ValueError(msg)
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,obj):
    with path.open('x',encoding='utf-8') as f:json.dump(obj,f,ensure_ascii=False,indent=2)
def norm(x):return unicodedata.normalize("NFC",x).strip()
def size(x):return len(x.encode('utf-16-le'))//2
def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def now():return datetime.now(timezone(timedelta(hours=8))).strftime('%Y%m%d_%H%M%S')
def detect(offline=False):
    if offline:return None
    home=Path.home()
    paths=[Path(os.environ.get('CODEX_HOME',home/'.codex'))/'skills/verify-content', home/'.agents/skills/verify-content']
    paths+=list((home/'.codex/plugins/cache').glob('*/*/*/skills/verify-content'))
    hits=[]
    for path in paths:
        doc=path/'SKILL.md'
        if not doc.exists():continue
        m=re.search(r'(?im)^\s*(?:>\s*)?version:\s*["\x27]?v?(\d+\.\d+\.\d+)',doc.read_text(encoding='utf-8-sig'))
        if m:hits.append((tuple(map(int,m[1].split('.'))),path))
    if hits:
        ver,path=max(hits,key=lambda a:a[0])
        return '.'.join(map(str,ver)),path
def blank(b):
    return dict(version=b['version'],digest=hashlib.sha256(json.dumps(b,sort_keys=True).encode()).hexdigest(),sources={},items={q['id']:dict(derived=None,steps={s:dict(state='pending',note='') for s in STEPS},checks={a:dict(state='pending',note='',evidence='',confidence='') for a in q['checks']}) for q in b['items']})
def export(items,path):
    rows=[[x['question'],*x['answers'],*([None]*(4-len(x['answers']))),x['seconds'],','.join(map(str,x['correct']))] for x in items if x['type']==QUIZ]
    if not rows:return
    need(len(rows)<=200,'超過範本容量，請分批')
    w=load_workbook(BASE/'assets/KahootQuizTemplate.xlsx');s=w.active
    need(s['B8'].value.startswith('Question') and s['H8'].value.startswith('Correct'),'範本已變更')
    for i,row in enumerate(rows,9):
        for j,v in enumerate(row,2):
            c=s.cell(i,j);c.value=v
            if isinstance(v,str):c.data_type='s'
    import io
    buf=io.BytesIO();w.save(buf)
    actual=[list(row) for row in load_workbook(buf).active.iter_rows(min_row=9,max_row=208,min_col=2,max_col=8,values_only=True) if any(row)]
    need(actual==rows and len(buf.getvalue())<=1000000,'匯出回讀不一致或過大')
    with path.open('xb') as fp:fp.write(buf.getvalue())


def sheets(path,tables):
    wb=Workbook();wb.remove(wb.active)
    for name,heads,rows,widths in tables:
        s=wb.create_sheet(name);s.append(heads.split('|'))
        for row in rows:s.append(row)
        for i,width in enumerate(widths,1):s.column_dimensions[get_column_letter(i)].width=width
        for n,row in enumerate(s,1):
            height=1
            for c,width in zip(row,widths):
                if isinstance(c.value,str):c.data_type='s'
                height=max(height,sum(1+int(len(line)*2.25/(width-3)) for line in str(c.value).splitlines()))
                c.font=Font(name='Microsoft JhengHei',size=11,bold=n==1,color='FFFFFF' if n==1 else '17304A')
                c.fill=PatternFill('solid',fgColor='086763' if n==1 else 'EFF6FA' if n%2 else 'FFFFFF')
                c.alignment=Alignment(wrap_text=True,vertical='center')
            s.row_dimensions[n].height=32 if n==1 else min(405,18*height+12)
        s.freeze_panes='B2';s.auto_filter.ref=s.dimensions
    wb.save(path);need(len(load_workbook(path).sheetnames)==len(tables),'報表回讀失敗')
