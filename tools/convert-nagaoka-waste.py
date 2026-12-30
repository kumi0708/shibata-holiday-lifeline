#!/usr/bin/env python3
"""Rebuild Nagaoka municipal waste data using official UTF-8 CSVs and town association table.
Usage: python tools/convert-nagaoka-waste.py /tmp/nagaoka-csv
"""
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv, io, sys, json, unicodedata, urllib.request
BASE='https://www.city.nagaoka.niigata.jp/shisei/cate10/kankyo/file/'
PAGE='https://www.city.nagaoka.niigata.jp/shisei/cate10/kankyo/19.html'
cache=Path(sys.argv[1]);cache.mkdir(parents=True, exist_ok=True)
target=Path(__file__).resolve().parent.parent/'data/2026-2027/nagaoka/waste.json'
def fetch(code,enc):
 p=cache/(code+'.csv')
 if not p.exists(): p.write_bytes(urllib.request.urlopen(BASE+code+'.csv',timeout=25).read())
 return list(csv.reader(io.StringIO(p.read_bytes().decode(enc))))
area=defaultdict(list)
for r in fetch('19-00','cp932')[1:]:
 if len(r)>=3 and r[2]: area[unicodedata.normalize('NFKC',r[2])].append(r[1])
def convert(code):
 rows=fetch(code,'utf-8-sig'); name=rows[1][0]
 assert len(rows)==366 and all(r[0]==name for r in rows[1:])
 key=name.replace('地域','')
 assert key in area,key
 entries=[]
 for r in rows[1:]:
  date=datetime.strptime(r[1],'%Y/%m/%d').date().isoformat()
  if '2026-12-01'<=date<='2027-01-31':
   for i,v in enumerate(r[5:],5):
    assert v in ('','○'),(code,date,v)
    if v=='○': entries.append({'date':date,'type':rows[0][i]})
 assert len({(x['date'],x['type']) for x in entries})==len(entries)
 assert all(not '2026-12-31'<=x['date']<='2027-01-03' for x in entries)
 return {'name':name,'areas':'・'.join(area[key]),'collections':entries,'source':{'title':'長岡市 令和8年度ごみ収集日カレンダー（CSV）','url':BASE+code+'.csv','checked':'2026-12-30'},'note':'町内会名と収集カレンダー番号は市の対応表で確認してください。'}
codes=[f'19-{n:02d}u' for n in range(1,31) if n!=9]
with ThreadPoolExecutor(max_workers=8) as ex: districts=list(ex.map(convert,codes))
assert len(districts)==29 and len(area)==29
data={'districts':districts,'note':'長岡市オープンデータ「ごみ収集日カレンダー」から2026年12月1日〜2027年1月31日を収録（全29区分）。町内会によって区分が異なる場合があります。公式の対応表でご確認ください。年末年始の収集休止は12/31〜1/3。','links':[{'name':'長岡市：令和8年度 ごみ収集日カレンダー・町内会対応表','url':PAGE,'note':'CC BY。町内会ごとの収集区分と最新データを確認できます。'},{'name':'町内会別カレンダー番号対応表 CSV','url':BASE+'19-00.csv'}]}
target.parent.mkdir(exist_ok=True,parents=True);target.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print(len(districts),sum(len(r['collections']) for r in districts),'collection records;',sum(len(x) for x in area.values()),'district table entries')
