#!/usr/bin/env python3
"""Fetch the official ward index and linked web schedule pages for converter."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin,urlsplit
from urllib.request import urlopen
from lxml import html
import sys
cache=Path(sys.argv[1]);cache.mkdir(parents=True,exist_ok=True)
prefix='https://www.city.niigata.lg.jp/kurashi/gomi/gomishigen/gomidasi/gomi_calemder/'
wards=('kita','higasi','tyuou','kounan','akiha','minami','nisi','nisikan')
links=set()
def fetch(url,path):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_bytes(urlopen(url,timeout=30).read())
for ward in wards:
 p=cache/(ward+'.html');fetch(prefix+ward+'.html',p)
 for a in html.parse(str(p)).xpath('//a[contains(@href,"/schedule/")]'):
  u=urljoin(prefix,a.get('href'))
  if u.endswith('index.html'):continue
  assert urlsplit(u).hostname=='www.city.niigata.lg.jp'
  links.add(u)
  if ward=='tyuou' and u.endswith('21-2.html'):links.add(u.replace('21-2.html','21-1.html'))
def item(u):
 p=Path(urlsplit(u).path);fetch(u,cache/'schedule'/p.parent.name/p.name)
with ThreadPoolExecutor(max_workers=8) as ex:list(ex.map(item,sorted(links)))
print('downloaded',len(links),'official collection rule pages')
