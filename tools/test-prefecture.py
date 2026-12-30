#!/usr/bin/env python3
"""Validate the 30 municipality manifest, date records and distinct collection calendars."""
from pathlib import Path
import json,datetime
root=Path(__file__).resolve().parent.parent/'data/2026-2027'
load=lambda p:json.loads(p.read_text())
cities=load(root/'municipalities.json')
assert len(cities)==len({c['id'] for c in cities})==30 and cities[0]['id']=='shibata'
services=load(root/'prefecture-services.json')
assert set(services)=={c['id'] for c in cities}-{ 'shibata' }
counts={}
for c in cities:
 city=c['id']; folder=root if city=='shibata' else root/city
 assert c['url'].startswith('https://') and c.get('checkedAt')
 items=load(folder/'facilities.json')['items']
 assert len(items)>0
 for row in items:
  assert row['source']['url'].startswith('https://') and row['source']['checked']
  for day,r in row['dates'].items():
   datetime.date.fromisoformat(day); assert r['status'] in ('open','closed','unknown')
 m=(load(root/'services.json') if city=='shibata' else services[city])['medical']['items']
 assert {'#7119','#8000'} <= {str(x.get('phone')) for x in m}
 for row in m:
  assert row['source']['url'].startswith('https://')
 if 'waste' not in c['datasets']:continue
 d=load(folder/'waste.json')
 districts=d.get('districts',[]) or sum([load(folder/p) for p in d.get('districtFiles',[])],[])
 assert len(districts)==len({r['name'] for r in districts})
 for district in districts:
  r=district['collections']
  assert len(r)==len({(e['date'],e['type']) for e in r})
  assert all('2026-12-01'<=e['date']<='2027-01-31' for e in r)
  assert not any('2027-01-01'<=e['date']<='2027-01-03' for e in r)
  if city=='niigata': assert [e['type'] for e in r if e['date']=='2026-12-31']==['燃やすごみ（特別収集）']
 counts[city]=(len(districts),sum(len(r['collections']) for r in districts))
assert counts['shibata']==(21,829) and counts['niigata']==(156,9147) and counts['nagaoka']==(29,1686) and counts['awashimaura']==(1,32) and counts['sekikawa']==(2,66)
print('30 municipalities, all facility sources and medical consultation, collection records:', counts)
