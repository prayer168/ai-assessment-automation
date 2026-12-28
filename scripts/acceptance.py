"""Generate a private evidence checklist. Never infers success from an export."""
from primary import PROFILES
from pathlib import Path
import csv
import sys

LANGUAGES = {
    'local': ['臺灣台語','客語','原住民族語（依族語拆分）','閩東語'],
    'new': ['越南語','印尼語','泰語','緬甸語','柬埔寨語','菲律賓語','馬來語']
}

def checklist(path):
    with Path(path).open('x',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out)
        writer.writerow('領域 語別 年級 平台 課綱依據 題庫版本 八步審題 私人測驗ID 匯入題數 回讀差異報告 正答證據 錯答證據 計分證據 媒體證據 結論'.split())
        for code,r in PROFILES.items():
            for language in LANGUAGES.get(code,['']):
                for grade in range(int(r['最低年級']),int(r['最高年級'])+1):
                    for platform in ['Kahoot!','Wayground']:
                        writer.writerow([r['領域'],language,grade,platform]+['']*10+['HOLD'])

if __name__=='__main__':
    checklist(sys.argv[1])
