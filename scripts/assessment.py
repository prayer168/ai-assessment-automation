"""AI Assessment 3.0: prepare, gate, export, resume, compare."""
from core import *
from primary import review_items
from convert import load,checks,key,route,wg
from shutil import copyfile
from tempfile import TemporaryDirectory

PLATFORMS=['kahoot','wayground']
DIRS='01_原始教材 02_命題規劃 03_共用完整題庫 04_Kahoot 05_Wayground 06_圖片素材 07_教師解析 08_驗證報表 09_修正與複驗 10_歷史版本'.split()
def folder(root,i):return root/DIRS[i-1]
def file(root,i,name,t,ext='json'):return folder(root,i)/f'{name}_{t}.{ext}'
def manifest(data):
    rows=[dict(id=q['id'],stem=q['stem'],checks=[f'{i} {s}' for i,s in enumerate([*checks(q), *review_items(data,q)],1)]) for q in data['questions']]
    return dict(version=sha(data),complete=True,total=len(rows),units=sum(len(r['checks']) for r in rows),items=rows)

def prepare(src,root):
    data=load(src);t=now()
    for i in range(1,11):folder(root,i).mkdir(parents=True,exist_ok=True)
    backup=file(root,1,'source',t,src.suffix[1:])
    with backup.open('xb') as f:f.write(src.read_bytes())
    for q in data['questions']:
        if q.get('file'):
            source=src.parent/q['file']
            target=file(root,6,q['id'],t,source.suffix[1:])
            need(not target.exists(),'同秒衝突');copyfile(source,target)
            q['file']=str(target.relative_to(root));q['media_sha']=hashlib.sha256(target.read_bytes()).hexdigest()
    b=manifest(data);r=blank(b)
    write(file(root,3,'bank',t),data)
    write(file(root,8,'blind',t),b);write(file(root,8,'review',t),r)
    print(t,b['total'],b['units'])

def verify(data,b,r):
    need(b==manifest(data),'原始題庫異動，請重新 prepare')
    tmp=blank(b);err=[]
    for n in ('version','digest'):need(tmp[n]==r[n],'查核版本不同')
    need(tmp['items'].keys()==r['items'].keys(),'漏題或多題')
    need(isinstance(r['sources'],dict),'來源索引格式錯誤')
    if not any(isinstance(v,str) and v.strip() for v in r['sources'].values()):err.append('無來源')
    for q in data['questions']:
        i=q['id'];v=r['items'][i]
        if sha(v.get('derived'))!=sha(key(q)):err.append(i+' 推導未填或與答案不符')
        if any(str(q.get(f,'')).startswith('待補') for f in ('objective','evidence','explanation','rubric')):err.append(i+' 缺教材資訊或規準')
        for g in ('steps','checks'):
            need(v[g].keys()==tmp['items'][i][g].keys(),i+' 未逐項列出')
            for label,w in v[g].items():
                ok=w['state']=='pass' and w['note'].strip()
                if g=='checks':ok=ok and w['confidence'] in ('High','Medium') and w['evidence'].strip()
                if not ok:err.append(i+' '+label)
    return err

def expected(q,p):
    mode,desc=route(q,p)
    fields=('id','type','stem','options','answer','pairs','groups','seconds','value','setup','image','file','points','points_expected','distractors')
    x={f:q[f] for f in fields if f in q}
    if 'video_url' in q:
        x.update(video_url=q['video_url'],timecode=q['timecode'])
    if p=='wayground':
        x['explanation']=q['explanation']
        if q['type']=='tf':x['type']='single'
    elif q['type']=='tf':x['options']=['是','否']
    return x

def compare(exp,obs):
    errors=[]
    if len(exp)!=len(obs):errors.append('題數不符')
    for x,y in zip(exp,obs):
        for field,v in x.items():
            if sha(v)!=sha(y.get(field)):errors.append(x['id']+' '+field)
    return errors

def plan(qs,p,observed=...):
    done=[] if observed is ... else observed
    need(isinstance(done,list),'既有讀回須是 JSON 陣列')
    exp=[expected(q,p) for q in qs]
    diffs=compare(exp[:len(done)],done)
    need(not diffs,'已存內容不同，暫停追加 '+str(diffs))
    jobs=[];row=8 if p=='kahoot' else 2
    for i,q in enumerate(qs[len(done):],len(done)+1):
        mode,name=route(q,p)
        if mode=='excel':row+=1
        jobs.append(dict(position=i,id=q['id'],mode=mode,detail=name,row=row if mode=='excel' else None,source=q))
    return dict(platform=p,existing=len(done),expected=exp,jobs=jobs)

def emit(jobs,p,path):
    qs=[j['source'] for j in jobs if j['mode']=='excel']
    if not qs:return
    if p=='kahoot':
        export([dict(type=QUIZ,question=q['stem'],answers=q['options'],correct=q['answer'],seconds=q['seconds']) for q in qs],path)
    else:
        rows=[wg.HEAD,wg.NOTES]
        for q in qs:
            x=dict(q)
            if x['type']=='tf':x['type']='single'
            rows.append(wg.row(x))
        wb=load_workbook(BASE/'assets/WaygroundQuizTemplate.xlsx');ws=wb.active
        need(list(ws.values)==[tuple(row) for row in rows[:2]],'Wayground 範本不同')
        for i,row in enumerate(rows[2:],3):
            ws.row_dimensions[i].height=90
            for j,v in enumerate(row,1):
                c=ws.cell(i,j,v)
                if isinstance(v,str):c.data_type='s'
                c.alignment=Alignment(wrap_text=True,vertical='center')
        import io
        buf=io.BytesIO();wb.save(buf)
        need(list(load_workbook(buf).active.values)==[tuple(row) for row in rows],'Wayground 回讀差異')
        with path.open('xb') as f:f.write(buf.getvalue())

def pack(a):
    root=a.root;t=a.batch;stamp=now()
    need(re.fullmatch(r'\d{8}_\d{6}',t),'批次錯誤')
    data=read(file(root,3,'bank',t));qs=data['questions']
    for q in qs:
        if 'media_sha' in q:need(hashlib.sha256((root/q['file']).read_bytes()).hexdigest()==q['media_sha'],'圖片已改版')
    bpath=file(root,8,'blind',t);rpath=file(root,8,'review',t)
    b=read(bpath);r=read(rpath);errors=verify(data,b,r)
    vc=detect(a.builtin);engine='內建八步'
    if vc and (vc[1]/'scripts/bank_check.py').is_file():
        engine+=' + Verify Content '+vc[0]
        proc=subprocess.run([sys.executable,str(vc[1]/'scripts/bank_check.py'),str(bpath),str(rpath)],capture_output=True,encoding='utf8',errors='replace',env=dict(os.environ,PYTHONUTF8='1'))
        if proc.returncode:errors.append('外部查核 '+(proc.stdout+proc.stderr)[:250])
    targets=PLATFORMS if a.platform=='both' else [a.platform]
    need(not a.existing or len(targets)==1,'追加請分平台執行')
    observed=read(a.existing) if a.existing is not None else []
    if a.existing is not None:need(isinstance(observed,list) and observed,'追加須提供非空讀回陣列，空卷請確認後使用新建模式')
    plans={p:plan(qs,p,observed) for p in targets}
    holds=[p+' '+j['id']+' '+j['detail'] for p,z in plans.items() for j in z['jobs'] if j['mode']=='hold']
    errors+=holds
    from report import report
    run=t+'_'+stamp
    report(root,run,data,r,engine,errors,plans)
    print(engine,'異常',len(errors),errors[:6])
    if errors:return 1
    if a.audit:return 0
    for p,z in plans.items():
        if not z['jobs']:print(p,'無須追加');continue
        folderid=4+PLATFORMS.index(p)
        z.update(version=b['version'],title=data['title'])
        write(file(root,folderid,'plan',run),z)
        emit(z['jobs'],p,file(root,folderid,'append' if z['existing'] else 'import',run,'xlsx'))
        print(p,Counter(j['mode'] for j in z['jobs']))
    return 0

def main():
    cli=argparse.ArgumentParser();sp=cli.add_subparsers(dest='cmd',required=True)
    sp.add_parser('detect')
    c=sp.add_parser('prepare');c.add_argument('src',type=Path);c.add_argument('root',type=Path)
    c=sp.add_parser('pack');c.add_argument('root',type=Path);c.add_argument('batch')
    c.add_argument('--platform',choices=['both',*PLATFORMS],default='both')
    c.add_argument('--existing');c.add_argument('--audit',action='store_true');c.add_argument('--builtin',action='store_true')
    c=sp.add_parser('compare');c.add_argument('plan',type=Path);c.add_argument('observed',type=Path)
    a=cli.parse_args()
    if a.cmd=='prepare':prepare(a.src,a.root)
    elif a.cmd=='detect':print(detect() or '內建八步')
    elif a.cmd=='pack':return pack(a)
    else:
        z=read(a.plan);obs=read(a.observed);diff=compare(z['expected'],obs)
        write(a.plan.parent/f'compare_{now()}.json',dict(platform=z['platform'],version=z['version'],count=len(obs),errors=diff,observed=sha(obs)))
        print(len(obs),diff);return int(bool(diff))
if __name__=='__main__':
    try:sys.exit(main())
    except (OSError,ValueError,TypeError,IndexError,AttributeError,KeyError) as e:print('停止',e);sys.exit(2)
