"""Offline encoding and transport fixtures. Not approved teaching materials."""
from assessment import manifest, plan, emit, load, verify, blank, BASE, Path, TemporaryDirectory
from primary import PROFILES
import json, random, unittest

# Five self-contained associations, queried in three directions.
CASES = {
'zh':'人物 行動 地點|小美 閱讀 圖書館|小傑 跑步 操場|小欣 畫畫 教室|小華 澆花 花園|小玉 打球 球場',
'sci':'材料 放入水中的結果 觀察編號|木塊 浮在水面 A|鐵釘 沉到底部 B|砂糖 攪拌後溶解 C|食用油 漂成油層 D|海綿 吸水後變重 E',
'math':'長方形長(cm) 寬(cm) 面積(cm²)|5 2 10|6 3 18|7 4 28|8 5 40|9 6 54',
'en':'英文單字 中文意思 首字母|cat 貓 c|dog 狗 d|bird 鳥 b|fish 魚 f|rabbit 兔子 r',
'soc':'地點 地圖格號 方位|車站 A1 西北|學校 C1 東北|市場 A3 西南|公園 C3 東南|郵局 B2 中央',
'life':'物品 顏色 放在哪裡|雨傘 紅色 門邊|鉛筆 黑色 筆袋|水壺 藍色 桌上|帽子 黃色 櫃子|書包 綠色 椅背',
'pe':'活動 場地 開始時間|籃球 球場 08:00|跳繩 中庭 09:00|游泳 泳池 10:00|接力 跑道 11:00|體操 禮堂 13:00',
'art':'作品 主色 媒材|海浪 藍 水彩|森林 綠 粉彩|夕陽 橙 油畫|雪地 白 剪紙|夜空 黑 版畫',
'int':'組員 工作 工具|阿文 計時 秒錶|阿芬 攝影 相機|阿和 記錄 筆記本|阿玉 報告 麥克風|阿星 測量 捲尺',
'local':'臺灣台語 漢字 詞卡|tsuí 水 甲|hué 火 乙|suann 山 丙|lâng 人 丁|tshiú 手 戊',
'tsl':'影片段落 起始時間 觀察項目|甲 00:05 手形|乙 00:12 位置|丙 00:18 方向|丁 00:25 動作|戊 00:31 臉部表情',
'new':'越南語 詞義 字卡|nước 水 A|cá 魚 B|mèo 貓 C|sách 書 D|nhà 房屋 E',
'it':'初值 加上 輸出|1 3 4|2 5 7|3 7 10|4 9 13|5 11 16',
'stem':'橋型 承重(g) 成本(元)|A 300 20|B 400 35|C 500 50|D 600 70|E 700 95',
'school':'校園站點 任務 時段|菜園 拔草 09:00|池塘 觀魚 09:20|樹下 寫生 09:40|走廊 展覽 10:00|禮堂 分享 10:20',
'cross':'回收物 重量(kg) 每公斤價格(元)|紙張 12 3|鐵罐 10 5|鋁罐 6 25|塑膠瓶 8 9|銅線 2 100'
}

def fixture(code):
    profile = PROFILES[code]
    labels,*rows = [x.split() for x in CASES[code].split('|')]
    data = dict(title='離線測試 '+profile['領域'],subject=code,grade=int(profile['最高年級']),
                curriculum='離線欄位測試，尚未對照課綱',source_ref='自編對照表，非正式題庫',questions=[])
    if code=='local': data.update(language='臺灣台語',variant='測試用，腔別未審')
    if code=='new': data.update(language='越南語')
    if code=='tsl': data.update(video_url='https://example.invalid/fixture',timecode='00:05–00:35')
    if code=='cross': data.update(second_objective='價格判讀')
    rng=random.Random(code)
    for j in range(3):
        k=(j+1)%3
        table='、'.join(r[j]+'對應'+r[k] for r in rows)
        for i,row in enumerate(rows):
            opts=[rows[(i+n)%5][k] for n in range(4)]
            rng.shuffle(opts)
            data['questions'].append(dict(id=f'{code}_{j}_{i}',type='single',seconds=60,
                stem=f'{labels[j]}對照{labels[k]}：{table}。{row[j]}對應哪一項？',
                options=opts,answer=[opts.index(row[k])+1],objective=profile['命題任務'],
                evidence=data['source_ref'],explanation=f'第{i+1}筆：{row[j]}對應{row[k]}。',
                level='理解',difficulty='易'))
    return data

class Primary(unittest.TestCase):
    def test_fraction(self):
        data=fixture('math')
        q=data['questions'][0]
        q.update(stem='1/3 加 1/6 是多少？',options=['1/2','1/3','1/6','2/9'],answer=[1],
                 calculation=dict(left='1/3',op='+',right='1/6'))
        manifest(data)
        q['answer']=[2]
        with self.assertRaises(ValueError):manifest(data)
        q['answer']=[1]
        q['options'][2]='0.5'
        with self.assertRaises(ValueError):manifest(data)
    def test_limits(self):
        q=fixture('en')['questions'][0]
        self.assertEqual(plan([dict(q,stem='A'*121)],'kahoot')['jobs'][0]['mode'],'hold')
        self.assertEqual(plan([dict(q,options=['A'*76,'B'])],'kahoot')['jobs'][0]['mode'],'hold')
    def test_transport(self):
        self.assertEqual(set(CASES),set(PROFILES))
        with TemporaryDirectory() as d:
            for code in PROFILES:
                src=Path(d)/f'{code}.json'
                src.write_text(json.dumps(fixture(code)),encoding='utf8')
                bank=load(src)
                blind=manifest(bank)
                self.assertTrue(verify(bank,blind,blank(blind)))
                for platform in ('kahoot','wayground'):
                    with self.subTest(code=code,platform=platform):
                        qs=bank['questions']
                        batch=plan(qs,platform)
                        jobs=batch['jobs']
                        if code=='tsl':
                            self.assertEqual([j['mode'] for j in jobs],['web']*15)
                            for item in batch['expected']:
                                self.assertEqual(item['video_url'],bank['video_url'])
                                self.assertEqual(item['timecode'],bank['timecode'])
                            print(code,platform,'15/15 native plan only')
                            continue
                        self.assertEqual([j['mode'] for j in jobs],['excel']*15)
                        path=src.with_suffix('.'+platform+'.xlsx')
                        emit(jobs,platform,path)
                        got=load(path)['questions']
                        self.assertEqual(len(got),15)
                        for a,b in zip(qs,got):
                            for field in ('stem','options','answer','seconds'):
                                self.assertEqual(a[field],b[field])
                        print(code,platform,'15/15 XLSX')
    def test_missing(self):
        for code,field in [('tsl','video_url'),('tsl','timecode'),('local','variant'),('new','language'),('cross','second_objective'),('math','curriculum'),('en','source_ref')]:
            data=fixture(code)
            del data[field]
            with self.assertRaises(ValueError): manifest(data)
    def test_grade(self):
        for code,r in PROFILES.items():
            for grade in range(0,8):
                data=dict(fixture(code),grade=grade)
                if int(r['最低年級'])<=grade<=int(r['最高年級']):manifest(data)
                else:
                    with self.assertRaises(ValueError):manifest(data)

if __name__=='__main__':unittest.main()
