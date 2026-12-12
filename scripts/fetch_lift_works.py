"""每日抓港鐵官方升降機維修公布頁，生成 lift-works.json。
來源：https://www.mtr.com.hk/en/customer/services/lift_replacement.html
抓唔到或者解析唔到就保留舊檔，唔會清空警告。"""
import html
import json
import os
import re
import sys
import urllib.request

os.chdir(os.path.join(os.path.dirname(__file__), '..'))
URL = 'https://www.mtr.com.hk/en/customer/services/lift_replacement.html'
en2zh = {'Disneyland Resort': '迪士尼', 'Yau Tong': '油塘'}
try:
    for s in json.load(open('data.json'))['stations']:
        en2zh[s['en']] = s['zh']
except Exception:
    pass

def desc_zh(en):
    m = re.match(r'Entrance/Exit\s+(\S+)\s*<-->\s*Ground floor', en)
    if m:
        return f"{m.group(1)} 出口 ↔ 地面升降機停用"
    if 'Concourse' in en and 'Platform' in en:
        return '大堂 ↔ 月台升降機停用'
    return en.replace('<-->', '↔') + ' 升降機停用'

def done_zh(en):
    m = re.match(r'(First|Second|Third|Fourth) quarter of (\d{4})', en)
    if m:
        q = {'First': '第一季', 'Second': '第二季', 'Third': '第三季', 'Fourth': '第四季'}[m.group(1)]
        return f"{m.group(2)} 年{q}"
    return en

def main():
    req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'})
    page = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'ignore')
    page = re.sub(r'<script.*?</script>|<style.*?</style>', '', page, flags=re.S)
    text = re.sub(r'<[^>]+>', '\n', page)
    lines = [html.unescape(l).strip() for l in text.splitlines() if l.strip()]
    works = {}
    i = 0
    while i < len(lines):
        if re.fullmatch(r'\d{4} \d{4}', lines[i]) and i >= 4:
            station_en, lift, completion = lines[i-4], lines[i-3], lines[i-1]
            zh = en2zh.get(station_en)
            if zh:
                works[zh] = {'desc': desc_zh(lift), 'done': done_zh(completion),
                             'tel': lines[i].replace(' ', ''), 'telText': lines[i]}
        i += 1
    if not works and 'not in use' in ' '.join(lines):
        print('解析唔到維修表，保留舊 lift-works.json', file=sys.stderr)
        return 1
    json.dump(works, open('lift-works.json', 'w'), ensure_ascii=False, indent=1)
    print('lift works:', list(works))
    return 0

if __name__ == '__main__':
    sys.exit(main())
