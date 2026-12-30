'use strict';
// Update this season identifier when verified annual files are published.
const SEASON = '2026-2027';
const PERIOD_START = '2026-12-28', PERIOD_END = '2027-01-05';
const $ = id => document.getElementById(id), list = x => Array.isArray(x) ? x : [];
const clean = x => typeof x === 'string' ? x.trim() : '';
const CITIES = {
  shibata:{label:'新発田市', title:'新発田', code:'SHIBATA', site:'https://www.city.shibata.lg.jp/', path:'',datasets:['facilities','waste','services']},
  niigata:{label:'新潟市', title:'新潟', code:'NIIGATA CITY', site:'https://www.city.niigata.lg.jp/', path:'niigata/',datasets:['facilities','waste','services']}
};
let prefectureServicesPromise;
const state = { facilities:null, waste:null, services:null, facilityLimit:8, city:'shibata', loading:false, generation:0 };
function cityInfo(){return CITIES[state.city];}
function officialFallback(el,key){const c=cityInfo(),p=textNode('p',undefined,'source');const link=safeLink(c[key+'Url']||c.site,c.label+'公式案内 ↗');if(link)p.append(link);if(c.checkedAt)p.append(' / 確認：'+c.checkedAt);el.append(p);if(key==='waste'&&c.wasteHolidayUrl&&c.wasteHolidayUrl!==c.wasteUrl){const l=safeLink(c.wasteHolidayUrl,'年末年始の公式案内 ↗');if(l)el.append(l);}}
async function loadMunicipalities(){
  try{
    const r=await fetch('data/'+SEASON+'/municipalities.json?v=20261230-prefecture-1');
    if(!r.ok)throw new Error('HTTP '+r.status);
    const raw=await r.json(),rows=Array.isArray(raw)?raw:list(raw.municipalities||raw.items);
    for(const m of rows){if(!m||!/^[-a-z0-9]+$/.test(m.id)||!clean(m.name)||!safeLink(m.url,m.name))continue;
      CITIES[m.id]={...m,label:m.name,title:m.name.replace(/(市|町|村)$/,''),code:m.id.toUpperCase(),site:m.url,path:m.id==='shibata'?'':m.id+'/',datasets:list(m.datasets)};
    }
  }catch(e){console.warn('Municipality list unavailable',e);}
  $('city').replaceChildren();
  for(const [id,c] of Object.entries(CITIES))$('city').add(new Option(c.label,id));
}
function jstDate(now = new Date()) {
  const parts = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone:'Asia/Tokyo',year:'numeric',month:'2-digit',day:'2-digit' }).formatToParts(now).map(p=>[p.type,p.value]));
  return parts.year+'-'+parts.month+'-'+parts.day;
}
function isoDate(s) { if (!/^\d{4}-\d{2}-\d{2}$/.test(s||'')) return null; const d = new Date(s+'T00:00:00Z'); return Number.isFinite(+d)&&d.toISOString().slice(0,10)===s ? d : null; }
function shift(s,n){const d=isoDate(s); if(!d)return jstDate(); d.setUTCDate(d.getUTCDate()+n); return d.toISOString().slice(0,10);}
function difference(a,b){const x=isoDate(a),y=isoDate(b);return x&&y?Math.round((+y-+x)/86400000):null;}
function jpDate(s){const d=isoDate(s);return d?new Intl.DateTimeFormat('ja-JP',{timeZone:'UTC',month:'long',day:'numeric',weekday:'short'}).format(d):'日付不明';}
function textNode(tag,text,cls){const e=document.createElement(tag); if(cls)e.className=cls;if(text!==undefined&&text!==null)e.textContent=String(text);return e;}
function safeLink(url,title){let u;try{u=new URL(url);}catch{return null;}if(!['http:','https:'].includes(u.protocol))return null;const a=textNode('a',title||'公式情報 ↗');a.href=u.href;a.target='_blank';a.rel='noopener noreferrer';return a;}
function paragraph(parent,s,cls){if(clean(s))parent.append(textNode('p',s,cls));}
function source(parent,s){if(!s||typeof s!=='object')return;const a=safeLink(s.url,s.title||'公式出典 ↗');if(!a)return;const p=textNode('p',undefined,'source');p.append('出典：',a);if(s.checked)p.append(' / 確認：'+s.checked);parent.append(p);}
function renderLinks(el, links){el.replaceChildren();const ul=textNode('ul');for(const o of list(links)){if(!o)continue;const a=safeLink(o.url,o.name||o.title||'公式情報');if(!a)continue;const li=textNode('li');li.append(a);if(o.note)li.append(' – '+o.note);ul.append(li);}if(ul.childElementCount)el.append(textNode('b','公式案内・詳細'),ul);}
function getDate(){return isoDate($('viewDate').value)?$('viewDate').value:jstDate();}
const STATUS={open:'開館予定',closed:'休み',unknown:'未確認'};
function facilities(){
  const el=$('facilityList'),stats=$('facilityStats'); el.replaceChildren();stats.replaceChildren();
  if(!state.facilities){paragraph(el,state.loading?'施設情報を読み込み中…':'この市町村の確認済み日別施設データはありません。公式案内をご確認ください。','empty');if(!state.loading)officialFallback(el,'facilities');return;}
  const rows=list(state.facilities.items).filter(Boolean),day=getDate(),counts={open:0,closed:0,unknown:0};
  const cat=$('facilityCategory').value,query=$('facilitySearch').value.trim().toLocaleLowerCase('ja'),matching=rows.filter(r=>(!cat||cat===r.category)&&(!query||String(r.name||'').toLocaleLowerCase('ja').includes(query)));
  let shown=0;
  for(const r of rows){if(!r)continue;const d=r.dates?.[day]||{},v=Object.hasOwn(STATUS,d.status)?d.status:'unknown';counts[v]++; if(!matching.includes(r)||shown>=state.facilityLimit)continue;shown++;
    const record=textNode('article',undefined,'record');record.dataset.status=v;
    const top=textNode('div',undefined,'record-top'),title=textNode('div');paragraph(title,r.category,'category');title.append(textNode('h3',r.name||'施設'));top.append(title,textNode('span',STATUS[v],'badge '+v));record.append(top);
    paragraph(record,d.hours);paragraph(record,d.note);paragraph(record,r.note,'muted');if(v==='unknown')paragraph(record,'この日付の開館・休業予定は確認できていません。','muted');source(record,r.source);for(const extra of list(r.additionalSources))source(record,extra);el.append(record);
  }
  for(const [k,v] of Object.entries(counts)){const block=textNode('div',undefined,'stat '+k);block.append(textNode('strong',v),textNode('span',STATUS[k]));stats.append(block);}
  $('facilitySummary').textContent=matching.length+'件中 '+shown+'件表示（上の集計は収録施設）';
  $('facilityMore').hidden=matching.length<=shown;
  $('facilityMore').textContent='さらに表示（残り '+(matching.length-shown)+'件）';
  if(!matching.length)paragraph(el,rows.length?'条件に一致する施設はありません。公式案内をご覧ください。':'確認済みの施設情報はありません。公式案内をご覧ください。','empty');
  renderLinks($('facilityLinks'),state.facilities.links);if(!rows.length&&!$('facilityLinks').childElementCount)officialFallback($('facilityLinks'),'facilities');
}
function chooseDistrict(){let index=$('district').value;return index===''?null:list(state.waste?.districts)[Number(index)]||null;}
function collectionRows(d){return list(d?.collections).filter(x=>x&&isoDate(x.date)&&clean(x.type)).sort((a,b)=>a.date.localeCompare(b.date)||a.type.localeCompare(b.type,'ja'));}
function populateWaste(){
  const district=$('district');district.replaceChildren(new Option('地区を選択してください',''));
  $('wasteNote').textContent=state.waste?.note||cityInfo().wasteNote||'公式の収集日程と地区区分に基づきます。地区名が分からない場合は下の公式資料をご確認ください。';
  const query=$('districtSearch').value.trim().normalize('NFKC').toLowerCase();$('districtSearch').disabled=!list(state.waste?.districts).length;
  if(state.waste)for(const [i,d] of list(state.waste.districts).entries()){if(!d)continue;if(query&&!String(d.name+' '+(Array.isArray(d.areas)?d.areas.join(' '):d.areas||'')).normalize('NFKC').toLowerCase().includes(query))continue;district.add(new Option(d.name||'地区 '+(i+1),String(i)));}
  district.disabled=district.options.length===1;renderLinks($('wasteLinks'),state.waste?.links);if(!state.loading&&district.disabled&&!$('wasteLinks').childElementCount)officialFallback($('wasteLinks'),'waste');populateTypes();renderWaste();
}
function populateTypes(){const select=$('wasteType'),old=select.value,types=[...new Set(collectionRows(chooseDistrict()).map(x=>x.type))];select.replaceChildren(new Option('すべての種類',''));for(const t of types)select.add(new Option(t,t));select.disabled=!types.length;if(types.includes(old))select.value=old;}
function renderWaste(){
  const el=$('wasteNext'),elList=$('wasteList'),d=chooseDistrict(),day=getDate(),type=$('wasteType').value;
  el.replaceChildren(textNode('span','NEXT COLLECTION / 予定','code'));elList.replaceChildren();
  if(!d){const notice=list(cityInfo().wasteNotices).find(n=>list(n.dates).includes(day));if(notice&&!state.loading){el.append(textNode('strong',notice.title));paragraph(el,notice.note);source(el,notice.source);if(state.waste&&!$('district').disabled)paragraph(el,'地区を選択すると収録済み日程を確認できます。');return;}el.append(textNode('strong',state.waste && !$('district').disabled?'地区を選択':'日程は公式案内へ'));paragraph(el,state.loading?'地区情報を読み込み中…':state.waste?($('district').disabled?'該当する収集区分が見つかりません。公式案内をご確認ください。':'該当する地区・収集区分を選択してください。町名が複数コードに該当する場合は公式地図で確認してください。'):'確認済みの地区別日程はありません。公式案内をご確認ください。');return;}
  const rows=collectionRows(d), filtered=rows.filter(x=>(!type||x.type===type)&&x.date>=day),next=filtered[0];
  if(next){const n=difference(day,next.date);el.append(textNode('strong',n===0?'今日の収集予定':n+'日後'));paragraph(el,jpDate(next.date)+' ／ '+filtered.filter(x=>x.date===next.date).map(x=>x.type).join('・'));if(n===0){paragraph(el,state.city==='shibata'?'収集済みかどうかは確認できません（朝8時30分までに排出）。':'収集済みかどうかは確認できません。排出時刻は公式案内でご確認ください。');const later=filtered.find(x=>x.date>day);if(later)paragraph(el,'次回：'+jpDate(later.date)+'（'+difference(day,later.date)+'日後）／ '+filtered.filter(x=>x.date===later.date).map(x=>x.type).join('・'));}}
  else {el.append(textNode('strong','日程未確認'));paragraph(el,'選択日以降の掲載日程がありません。公式カレンダーをご確認ください。');}
  if(rows.length)paragraph(el,'掲載範囲：'+rows[0].date+' ～ '+rows.at(-1).date);
  const area = Array.isArray(d.areas)?d.areas.join('、'):clean(d.areas);paragraph(elList,area?'対象地区：'+area:'','muted');paragraph(elList,d.note,'muted');source(elList,d.source);if(d.source?.ruleUrl){const a=safeLink(d.source.ruleUrl,'収集曜日・特別ルール（公式） ↗');if(a)elList.append(a);}
  for(const row of filtered.slice(0,10)){const record=textNode('div',undefined,'record');const top=textNode('div',undefined,'record-top');top.append(textNode('b',jpDate(row.date)),textNode('span',row.type,'badge open'));record.append(top);elList.append(record);}
}
function medical(){
  const el=$('medicalList');el.replaceChildren();const m=state.services?.medical,day=getDate();$('medicalNotice').textContent=m?.notice||'休日診療は予約・受付時間等が変更される場合があります。';
  const dated=list(m?.items).filter(x=>x&&list(x.dates).includes(day)),undated=list(m?.items).filter(x=>x&&(!Array.isArray(x.dates)||!x.dates.length));
  if(!dated.some(x=>!String(x.name).includes('電話相談')))paragraph(el,state.loading?'医療案内を読み込み中…':'選択日の当番医は確認済みデータがありません。公式案内で確認してください。','empty');
  for(const x of [...dated,...undated]){const r=textNode('article',undefined,'record');r.dataset.dated=String(dated.includes(x));r.append(textNode('p',dated.includes(x)?jpDate(day)+(x.status==='closed'?' 休診':x.name?.includes('電話相談')?' 相談受付予定':' 診療予定'):'医療案内・日付未確認','category'),textNode('h3',x.name||'医療機関'));if(x.status==='closed')r.append(textNode('span','休診','badge closed'));else{if(x.consultationHours)paragraph(r,'診療時間：'+x.consultationHours);if(x.receptionHours)paragraph(r,'受付時間：'+x.receptionHours);paragraph(r,x.hours);}paragraph(r,x.address);paragraph(r,x.note,'muted');if(x.phone){const p=textNode('p');p.append('電話：');const raw=String(x.phone);if(raw.startsWith('#')){p.append(raw);const alt=String(x.note||'').match(/0\d{2}-\d{3}-\d{4}/)?.[0];if(alt){const a=textNode('a',alt);a.href='tel:'+alt.replace(/-/g,'');p.append(' ／ ',a);}}else{const tel=raw.replace(/[^0-9+]/g,'');if(tel){const a=textNode('a',raw);a.href='tel:'+tel;p.append(a);}else p.append(raw);}r.append(p);}source(r,x.source);for(const extra of list(x.additionalSources))source(r,extra);el.append(r);}
  renderLinks($('medicalLinks'),m?.links);if(!state.loading&&!$('medicalLinks').childElementCount)officialFallback($('medicalLinks'),'medical');
}
function linkSection(key,el){el.replaceChildren();for(const x of list(state.services?.[key])){if(!x)continue;const r=textNode('article',undefined,'record');r.append(textNode('h3',x.name||'公式情報'));paragraph(r,x.address);paragraph(r,x.note);const a=safeLink(x.url,'公式案内 ↗');if(a){const p=textNode('p',undefined,'source');p.append(a);if(x.checked)p.append(' / 確認：'+x.checked);r.append(p);}if(key==='shrines'&&x.address){const a=safeLink('https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(x.name+' '+x.address),'地図で探す ↗');if(a)r.append(a);}el.append(r);}if(!el.childElementCount){paragraph(el,state.loading?'公式案内を読み込み中…':'確認済みのデータがありません。公式サイトをご確認ください。','empty');if(!state.loading)officialFallback(el,key);}}
function renderDate(){const d=getDate(),actual=jstDate(),obj=isoDate(d);$('dayBig').textContent=d.slice(5).replace('-','.');$('dayWeek').textContent=obj?new Intl.DateTimeFormat('ja-JP',{timeZone:'UTC',weekday:'long'}).format(obj):'';$('dateMode').textContent=(d===actual?'今日 / ':'日付プレビュー / ')+d.slice(0,4)+'年';$('today').disabled=d===actual;const w=$('periodWarning');w.hidden=d>=PERIOD_START&&d<=PERIOD_END;w.textContent=cityInfo().label+'：この日付は2026–2027年末年始の主な対象期間外です。状況は公式案内をご確認ください。';facilities();renderWaste();medical();}
function setDate(s){$('viewDate').value=isoDate(s)?s:jstDate();renderDate();}
async function load(key,city){
  if(!CITIES[city].datasets.includes(key))return null;
  try{if(key==='services'&&city!=='shibata'){if(!prefectureServicesPromise)prefectureServicesPromise=fetch('data/'+SEASON+'/prefecture-services.json?v=20261230-prefecture-1').then(async r=>{if(!r.ok)throw Error('HTTP '+r.status);return r.json();}).catch(e=>{prefectureServicesPromise=null;throw e;});return (await prefectureServicesPromise)[city]||null;}const r=await fetch('data/'+SEASON+'/'+CITIES[city].path+key+'.json'+(city==='shibata'&&['services','facilities'].includes(key)?'?v=20261231-verified-1':''));if(!r.ok)throw new Error('HTTP '+r.status);const o=await r.json();if(!o||typeof o!=='object')throw new Error('Invalid data');if(key==='waste'&&Array.isArray(o.districtFiles)){const batches=await Promise.all(o.districtFiles.map(async f=>{if(!/^waste-[0-9]+-[0-9]+\.json$/.test(f))throw Error('Invalid shard');const q=await fetch('data/'+SEASON+'/'+CITIES[city].path+f);if(!q.ok)throw Error('HTTP '+q.status);const data=await q.json();if(!Array.isArray(data))throw Error('Invalid district list');return data;}));o.districts=batches.flat();}return o;}catch(e){console.warn('Data unavailable:',city,key,e);return null;}
}
async function selectCity(value,updateUrl=true){
  const city=Object.hasOwn(CITIES,value)?value:'shibata',generation=++state.generation;
  Object.assign(state,{city,facilities:null,waste:null,services:null,facilityLimit:8,loading:true});
  const c=cityInfo();
  document.body.dataset.ready='false';document.body.dataset.city=city;
  $('city').value=city;$('cityLabel').textContent=c.label;$('cityTitle').textContent=c.title;$('cityBrand').textContent=c.code+' / WINTER CIVIC GUIDE';
  document.title=c.title+' 年末年始ライフライン';
  $('cityOfficial').href=c.site;$('cityOfficial').textContent=c.label+'公式サイト ↗';
  $('cityMessage').textContent=c.label+'の生活情報を読み込み中…';
  if(updateUrl){try{const url=new URL(location.href);if(city==='shibata')url.searchParams.delete('city');else url.searchParams.set('city',city);history.replaceState(null,'',url);}catch{}}
  $('facilityCategory').replaceChildren(new Option('すべての施設',''));$('facilityCategory').disabled=true;
  $('facilitySearch').value='';$('facilitySearch').disabled=true;$('facilitySummary').textContent='';$('facilityMore').hidden=true;
  $('facilityLinks').replaceChildren();$('medicalLinks').replaceChildren();
  $('districtSearch').value='';populateWaste();renderDate();linkSection('transit',$('transitList'));linkSection('shrines',$('shrineList'));
  const results=await Promise.all(['facilities','waste','services'].map(key=>load(key,city)));
  if(generation!==state.generation)return;
  [state.facilities,state.waste,state.services]=results;state.loading=false;
  for(const cat of new Set(list(state.facilities?.items).map(r=>r?.category).filter(Boolean)))$('facilityCategory').add(new Option(cat,cat));
  $('facilityCategory').disabled=!list(state.facilities?.items).length;$('facilitySearch').disabled=!list(state.facilities?.items).length;
  populateWaste();renderDate();linkSection('transit',$('transitList'));linkSection('shrines',$('shrineList'));
  $('cityMessage').textContent=c.label+'の生活情報'+(city==='shibata'?'': ' ｜ 公式資料で確認できた項目のみ。未確認は公式案内へ。');
  document.body.dataset.ready='true';
}
async function init(){
  let preview=new URL(location.href).searchParams.get('date');setDate(preview||jstDate());
  $('viewDate').addEventListener('change',()=>{if(!isoDate($('viewDate').value))$('viewDate').value=jstDate();renderDate();});
  $('datePrev').addEventListener('click',()=>setDate(shift(getDate(),-1)));$('dateNext').addEventListener('click',()=>setDate(shift(getDate(),1)));$('today').addEventListener('click',()=>setDate(jstDate()));
  $('districtSearch').addEventListener('input',populateWaste);$('district').addEventListener('change',()=>{populateTypes();renderWaste();});$('wasteType').addEventListener('change',renderWaste);
  $('facilityCategory').addEventListener('change',()=>{state.facilityLimit=8;facilities();});
  $('facilitySearch').addEventListener('input',()=>{state.facilityLimit=8;facilities();});
  $('facilityMore').addEventListener('click',()=>{state.facilityLimit+=12;facilities();});
  $('city').disabled=true;await loadMunicipalities();$('city').disabled=false;
  $('city').addEventListener('change',()=>selectCity($('city').value));
  await selectCity(new URL(location.href).searchParams.get('city'),false);
  let lastToday=jstDate();setInterval(()=>{const current=jstDate();if(current!==lastToday){if(getDate()===lastToday)setDate(current);else renderDate();lastToday=current;}},30000);
}
init();
