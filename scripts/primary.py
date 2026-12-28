"""Taiwan elementary curriculum profiles. No automatic factual approval."""
import csv
from fractions import Fraction
import operator
from core import BASE, need

with (BASE/'references/subjects/primary.tsv').open(encoding='utf8') as f:
    PROFILES = {r['代碼']:r for r in csv.DictReader(f,delimiter='|')}

def review_items(bank, q):
    meta = {**bank, **q}
    if not {'subject','grade'} & meta.keys():
        return []  # legacy bank
    code = meta.get('subject')
    profile = PROFILES.get(code)
    need(profile, '請指定 primary.tsv 的科目代碼')
    grade = meta.get('grade')
    need(type(grade) is int and int(profile['最低年級']) <= grade <= int(profile['最高年級']),
         f"{q['id']} 年級與領域不符")
    fields = ['curriculum','source_ref']
    if code == 'math' and 'calculation' in q:
        calc=q['calculation']
        operations={'+':operator.add,'-':operator.sub,'*':operator.mul,'/':operator.truediv}
        need(calc['op'] in operations and q['type']=='single','限四則單選')
        left,right=Fraction(str(calc['left'])),Fraction(str(calc['right']))
        need(calc['op']!='/' or right!=0,'除數不可為零')
        result=operations[calc['op']](left,right)
        matches=[i for i,v in enumerate(q['options'],1) if Fraction(v)==result]
        need(len(matches)==1 and matches==q['answer'],q['id']+' 算式不符或有等值選項')
    if code in ('local','new'):
        fields.append('language')
    if code == 'local':
        fields.append('variant')
    if code == 'tsl':
        fields.extend(['video_url','timecode'])
        need(str(meta.get('video_url','')).startswith('https://'), '缺手語影片')
    if code == 'cross':
        fields.append('second_objective')
    items = [f"{profile['領域']} {grade}年級：{profile['審題及反例']}"]
    for field in fields:
        value = meta.get(field)
        need(isinstance(value,str) and value.strip() and not value.startswith('待補'),
             f"{q['id']} 缺 {field}，須提供{profile['必要資料']}")
        items.append(f'{field}：{value}')
    if code=='math' and 'calculation' in q:
        items.append(f"核對題意、單位與算式 {left} {calc['op']} {right}")
    return items
