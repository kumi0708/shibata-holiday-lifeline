#!/usr/bin/env python3
"""Rebuild Shibata 2026–2027 Dec/Jan household collection dates from official PDFs.
Run: python tools/convert-waste.py [cache-dir] (requires curl and pdftotext).
"""
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = 'https://www.city.shibata.lg.jp'
PAGES = [
    BASE + '/kurashi/gomi/gomi/nittei/1015349.html',
    BASE + '/kurashi/gomi/gomi/nittei/1015351.html',
]
CHECKED = '2026-12-30'
KOHO = BASE + '/_res/projects/default_project/_page_/001/033/081/20261201-all.pdf'
ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / '.cache-waste'
CACHE.mkdir(parents=True, exist_ok=True)

def download(url, file):
    if not file.exists():
        subprocess.run(['curl', '-fLsS', '--retry', '2', '--max-time', '50', url, '-o', str(file)], check=True)
    return file

def pdf_text(url, code):
    pdf = download(url, CACHE / (code.lower()+'.pdf'))
    return subprocess.check_output(['pdftotext','-f','2','-l','2','-layout',str(pdf),'-']).decode(), hashlib.sha256(pdf.read_bytes()).hexdigest()

districts_raw = []
for idx, page in enumerate(PAGES):
    html = download(page, CACHE / ('old.html' if idx == 0 else 'other.html')).read_text()
    urls = {u.split('/')[-1].split('.')[0].upper():u for u in re.findall(r'https://www\.city\.shibata\.lg\.jp/[^\'"]+?\.pdf',html)}
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', html, re.S):
        cells = re.findall(r'<td[^>]*>(.*?)</td>',row,re.S)
        if not cells or not re.fullmatch(r'[A-Z]-\d+(?:-\d+)?',cells[0]):
            continue
        code = cells[0]
        areas = cells[-2]
        name = cells[1] if idx else (areas.split('・')[0]+'ほか' if len(areas)>32 else areas)
        districts_raw.append((code, name, areas, cells[-1], urls[code]))

assert len(districts_raw) == 21
old_rows = ['燃えないごみ','空き缶類等','空き缶類等','発泡スチロール','古布','新聞・段ボール・雑誌チラシ','新聞・段ボール・雑誌チラシ','空きびん']
other_rows = ['燃えないごみ','空き缶類等','空き缶類等','発泡スチロール','古布','新聞・段ボール・雑誌チラシ','空きびん']
shiu_rows = {
    'S-17':['燃えないごみ','空き缶類等','空き缶類等','雑誌類','段ボール','空きびん・発泡スチロール・新聞','古布'],
    'S-18':['燃えないごみ','空き缶類等','空き缶類等','雑誌類','段ボール・空きびん・発泡スチロール','新聞','古布'],
}
days = '月火水木金土日'
exceptions = {dt.date(2026,12,31), dt.date(2027,1,1), dt.date(2027,1,2),dt.date(2027,1,3)}
def convert(item):
    code, name, areas, weekday, pdf_url = item
    txt, digest = pdf_text(pdf_url,code)
    rows = []
    # Date rows contain exactly 6 printed dates, Oct through Mar in left-to-right order.
    for line in txt.splitlines():
        dates = re.findall(r'(\d{1,2})（([月火水木金土日])）', line)
        if len(dates) == 6:
            for n,(day, dow) in enumerate(dates):
                m = 10+n if n<3 else n-2
                y = 2026 if n<3 else 2027
                assert days[dt.date(y,m,int(day)).weekday()] == dow, (code,line)
            rows.append(dates[2:4])
    types = shiu_rows[code] if code in shiu_rows else other_rows if code.startswith('T-') else old_rows
    assert len(rows) == len(types), (code,len(rows))
    dates = set()
    for dateset, typ in zip(rows,types):
        for (year,month),(day,dow) in zip([(2026,12),(2027,1)],dateset):
            dates.add((dt.date(year,month,int(day)),typ))
    # The weekly rule is printed on the municipal HTML and the PDF, and the
    # official December Koho p.8 confirms final/first collection dates.
    rule = {days.index(d) for d in re.findall(r'([月火水木金土日])曜日',weekday)}
    assert rule in ({0,2,4},{1,3,5},{1,4})
    assert ('12/30(水)収集あり' in txt) == (rule=={0,2,4})
    assert ('12/29(火)収集あり' in txt) == (rule!= {0,2,4})
    d=dt.date(2026,12,1)
    burn=[]
    while d <= dt.date(2027,1,31):
        if d.weekday() in rule and d not in exceptions:
            dates.add((d,'燃えるごみ'))
            burn.append(d)
        d+=dt.timedelta(days=1)
    assert max(x for x in burn if x.year==2026) == (dt.date(2026,12,30) if rule=={0,2,4} else dt.date(2026,12,29))
    assert min(x for x in burn if x.year==2027) == (dt.date(2027,1,4) if rule=={0,2,4} else dt.date(2027,1,5))
    assert not any(x in exceptions for x,_ in dates)
    note = '燃えるごみ：'+weekday+'。'
    if code in ('A-1','A-2','C-5','E-7'):
        note += '同じ町名でも区分が異なる場合があります。自治会・町内会の収集区分を確認してください。'
    if code=='K-15':
        note += '館野小路を除く。'
    return dict(name=code+' '+name, areas=areas, collections=[dict(date=d.isoformat(),type=t) for d,t in sorted(dates)],source=dict(title='新発田市 令和8年度家庭ごみ収集日程表 '+code,url=pdf_url,checked=CHECKED,sha256=digest),note=note)

with ThreadPoolExecutor(max_workers=6) as pool:
    districts = list(pool.map(convert,districts_raw))
result = dict(districts=districts,links=[
    dict(name='旧新発田地区　収集区分一覧',url=PAGES[0]),
    dict(name='豊浦・加治川・紫雲寺地区　収集区分一覧',url=PAGES[1]),
    dict(name='広報しばた2026年12月1日号（8ページ）',url=KOHO,note='年末年始の燃えるごみ最終日・開始日'),
    dict(name='ごみの分け方と出し方',url=BASE+'/kurashi/gomi/gomi/dashikata/1001150.html')
],note='収録範囲：2026年12月1日〜2027年1月31日。家庭ごみは収集日の朝8時30分までに指定ステーションへ。生ごみ分別収集・粗大ごみ・拠点回収などは対象外。自治会・町内会で実際の収集区分を確認してください。12/31〜1/3は収集なし。')
out=ROOT/'data/2026-2027/waste.json'
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(len(districts),sum(len(d['collections']) for d in districts),out)
