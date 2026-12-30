#!/usr/bin/env python3
"""新潟市令和8年度区別の公式Web版収集ルールから12月・1月分を再現。
2026年度リンク先の公式PDFも出典に併記。キャッシュから再現する。
"""
from pathlib import Path
from collections import defaultdict, Counter
from datetime import date,timedelta
from urllib.parse import urljoin
import re, json, unicodedata, sys
from lxml import html
BASE='https://www.city.niigata.lg.jp'
PREFIX=BASE+'/kurashi/gomi/gomishigen/gomidasi/gomi_calemder/'
HOLIDAY=BASE+'/kurashi/nenmatsunenshiR8-R9.html'
CHECKED='2026-12-30'
CACHE=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/niigata-waste')
OUTPUT=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/tmp/niigata-holiday/waste.json')
wards={'kita':'北区','higasi':'東区','tyuou':'中央区','kounan':'江南区','akiha':'秋葉区','minami':'南区','nisi':'西区','nisikan':'西蒲区'}
def norm(s):return ' '.join(s.split())
def rules(u):
 p=CACHE/'schedule'/Path(u).parent.name/Path(u).name
 r=html.parse(str(p))
 rows=[]
 for tr in r.xpath('//table//tr'):
  cells=tr.xpath('./td')
  if len(cells)==2: rows.append(tuple(norm(c.text_content()) for c in cells))
 assert len(rows)==10,(p,rows)
 rows=[('特定5品目' if k.startswith('特定5品目') else k,unicodedata.normalize('NFKC',v)) for k,v in rows[:9]]
 assert [k for k,v in rows]==['燃やすごみ','燃やさないごみ','ペットボトル','古紙','プラマーク容器包装','飲食用・化粧品びん','飲食用缶','特定5品目','枝葉・草'],p
 notes=[norm(x.text_content()) for x in r.xpath('//h2[text()="注意事項"]/../../following-sibling::div[1]//li')]
 assert any('1月1日から1月3日' in n for n in notes)
 assert any('12月31日' in n and '特別収集' in n for n in notes)
 h=r.xpath('//h1')[0].text_content().strip()
 return rows, any('1週繰り下げて' in n for n in notes),h
def day_list(y,m):
 cur=date(y,m,1)
 while cur.month==m:
  yield cur;cur+=timedelta(days=1)
def dates(rule,y,m):
 if '※1月・2月は収集休み' in rule:
  if m in (1,2):return []
  rule=rule.split('※')[0]
 out=[]
 dows='月火水木金土日'
 if rule.startswith('毎週 '):
  assert re.fullmatch(r'毎週 [月火水木金土日]曜(?:・[月火水木金土日]曜)*',rule),rule
  weekdays={dows.index(c) for c in re.findall(r'([月火水木金土日])曜',rule)}
  return [d for d in day_list(y,m) if d.weekday() in weekdays]
 assert rule.startswith('毎月 '),rule
 for clause in rule[3:].split('/'):
  match=re.fullmatch(r'(第[1-5](?:・第[1-5])*)([月火水木金土日])曜',clause)
  assert match,rule
  numbers={int(n) for n in re.findall(r'第([1-5])',match[1])}
  day=dows.index(match[2])
  out.extend(d for d in day_list(y,m) if d.weekday()==day and (d.day-1)//7+1 in numbers)
 return out
shift_categories={'燃やさないごみ','ペットボトル','古紙','飲食用・化粧品びん','飲食用缶','特定5品目'}
holiday_dates={date(2027,1,1),date(2027,1,2),date(2027,1,3)}
special_date=date(2026,12,31)
def dates_for(rows,shift):
 jan={k:dates(v,2027,1) for k,v in rows}
 # Official page requires all six to shift one week if any six-category date falls on Jan1-3.
 # All 83 pages with this instruction have common weekday among those six.
 days={d.weekday() for k,ds in jan.items() if k in shift_categories for d in ds}
 if shift: assert len(days)==1,rows
 triggered=shift and any(d in holiday_dates for k,ds in jan.items() if k in shift_categories for d in ds)
 out={(d,k) for k,v in rows for d in dates(v,2026,12) if d!=special_date}
 out.add((special_date,'燃やすごみ（特別収集）'))
 for k,ds in jan.items():
  for d in ds:
   if triggered and k in shift_categories: d+=timedelta(days=7)
   if d.month==1 and d not in holiday_dates:out.add((d,k))
 assert not any(d in holiday_dates for d,k in out)
 return [dict(date=d.isoformat(),type=k) for d,k in sorted(out)],triggered
out=[]
for ward,ward_name in wards.items():
 root=html.parse(str(CACHE/(ward+'.html')))
 groups=defaultdict(list)
 info={}
 for tr in root.xpath('//table//tr'):
  cells=tr.xpath('./td')
  for i,c in enumerate(cells):
   pdfs=c.xpath('.//a[contains(@href,".pdf")]')
   if not pdfs:continue
   assert i>0
   area=norm(cells[i-1].text_content())
   heading=norm(tr.xpath('preceding::h2[1]')[0].text_content())
   if ward in ('kounan','nisikan','nisi','kita','akiha') and 'から探す' in heading and ('自治' in heading or ward=='nisikan'):
    area=heading.replace('から探す','')+'：'+area
   ws=[a for a in tr.xpath('.//a[contains(@href,"/schedule/")]') if not a.get('href').endswith('index.html')]
   assert len(ws)==len(pdfs)
   for pdf,w in zip(pdfs,ws):
    code=norm(w.text_content())
    url=urljoin(PREFIX,pdf.get('href'))
    web=w.get('href')
    row,shift,h=rules(web)
    if h.replace("ー","")!=code:
     assert ward=='tyuou' and code=='21-1' and h=='21-2',(ward,code,h)
     correct=web.replace('21-2.html','21-1.html')
     row2,shift2,h2=rules(correct)
     assert row==row2 and shift==shift2 and h2==code
     web=correct
    key=(code,url,web)
    groups[key].append(area+('（複数番号あり・公式地図で確認）' if len(ws)>1 else ''))
    info[key]=(row,shift)
 for (code,pdf,web),areas in sorted(groups.items(),key=lambda a:a[0][0]):
  row,shift=info[(code,pdf,web)]
  col,triggered=dates_for(row,shift)
  out.append(dict(name=f'{ward_name} {code}',areas='／'.join(dict.fromkeys(areas)),collections=col,source=dict(title=f'新潟市 令和8年度家庭ごみ収集カレンダー {ward_name} {code}',url=pdf,checked=CHECKED,ruleUrl=BASE+web),note='公式Web版の収集ルールと年末年始特別日から展開。'+('1月の対象6分類は公式規則により1週繰下げ。' if triggered else '')+'複数コード・集積所のごみ出し時刻（8時または地域により正午）は公式地図・PDFで確認してください。'))
assert len(out)==156,(len(out),Counter(x['name'].split()[0] for x in out))
assert len({d['name'] for d in out})==156
# Two spot-check calendars confirmed with 2026 printed PDF screenshots.
by_name={d['name']:d['collections'] for d in out}
assert {'date':'2027-01-08','type':'燃やさないごみ'} in by_name['北区 15-1']
assert {'date':'2027-01-29','type':'飲食用缶'} in by_name['北区 15-1']
assert {'date':'2027-01-15','type':'飲食用・化粧品びん'} in by_name['西蒲区 巻1']
assert {'date':'2027-01-08','type':'飲食用・化粧品びん'} not in by_name['西蒲区 巻1']
assert {'date':'2027-01-05','type':'飲食用缶'} in by_name['西蒲区 巻1']
links=[dict(name='年末年始の業務案内（ごみ収集）',url=HOLIDAY,note='12/31全市で燃やすごみ特別収集、1/1〜3は収集なし。粗大ごみは12/29〜1/3収集なし。')]
links += [dict(name=f'{ward_name}　公式地区別収集カレンダー',url=PREFIX+ward+'.html',note='町名・自治会名・地図から収集区分を確認できます。') for ward,ward_name in wards.items()]
links += [dict(name='新潟市 収集カレンダーの地区コード地図',url='https://niigata.e-map.geogeo.jp/maps?mode=theme&lid=0&mid=2'),dict(name='年末年始のごみの自己搬入',url=BASE+'/kurashi/gomi/oshirase/nenmatsujikohan.html')]
data=dict(districts=out,links=links,note='収録期間：2026年12月1日から2027年1月31日。令和8年度各区公式ページからリンクされたWeb版の収集曜日・回数と公式年末年始注意事項を日付に展開。12/31は全市燃やすごみ特別収集のみ、1/1〜1/3は収集なし。戸別粗大ごみ・集団資源回収は対象外。同じ町名でも複数コードがあるため、必ず公式地区表・地図で収集区分・時刻を確認してください。')
OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('districts',len(out),'collections',sum(len(d['collections']) for d in out),'groups',Counter(d['name'].split()[0] for d in out))
