"""Çevrimdışı, salt okunur sentetik öğrenci kataloğu. Yalnızca standart kütüphane."""
from pathlib import Path
import csv
import hashlib
import io
import json
import math
import re

COLUMNS = 'population_id,student_id,class_id,teacher_id,band,k0,b,m0,h_relative'.split(',')


def build(csv_path, output_path, population_id, sha256):
    """Ana CSV'nin sürümünü ve özetini doğrular, çevrimdışı HTML üretir."""
    raw = Path(csv_path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError('Ana CSV özeti uyuşmuyor.')
    text = raw.decode('utf-8')
    base = text.removeprefix('\ufeff')
    source = csv.reader(io.StringIO(base, newline=''), strict=True)
    if next(source, []) != COLUMNS:
        raise ValueError('Beklenen alanlar yok.')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,63}', population_id):
        raise ValueError('Geçersiz population kodu.')
    ids = set()
    for n, row in enumerate(source, 2):
        if (len(row) != 9 or row[0] != population_id or row[1] in ids
                or any(not re.fullmatch(p, s) for s, p in zip(row[1:5], ('S[0-9]+', 'C[0-9]+', 'T[0-9]+', 'A[1-5]')))
                or any(not re.fullmatch(r'[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?', x) for x in row[5:])
                or not all(0 <= float(x) <= 1 for x in row[5:8])
                or not 0 < float(row[8]) < math.inf):
            raise ValueError(f'Geçersiz kayıt, satır {n}.')
        ids.add(row[1])
    if not ids:
        raise ValueError('Boş population.')
    content = json.dumps({'source': text, 'pid': population_id, 'sha': sha256},
                         ensure_ascii=True, separators=(',', ':')).replace('<', r'\u003c')
    out = Path(output_path)
    if out.resolve() == Path(csv_path).resolve():
        raise ValueError('HTML için ana CSV dışında bir hedef seçin.')
    out.write_bytes(PAGE.replace('__INPUT__', content).encode('utf-8'))


PAGE = r'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Sentetik öğrenci kataloğu · Ortaokul</title>
<style>
*{box-sizing:border-box}
:root{--ink:#102f42;--muted:#4b6170;--teal:#006b61;--paper:#f3f6f5;--rule:#d4dfe0;--light:#e5f5f0;--white:#fff}
body{margin:0;background:var(--paper);font:15px/1.52 -apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif;color:var(--ink);font-variant-numeric:tabular-nums}
main{max-width:1160px;padding:26px 28px;margin:auto}
header,.row,.downloads,.meter,.summary,.foot,.page,.tag,.key,.search{display:flex;align-items:center;justify-content:space-between}
header{border-bottom:1px solid var(--rule);padding-bottom:15px;font-weight:700;font-size:12px;letter-spacing:.09em;color:var(--teal);gap:7px}
.tag{gap:9px}.state{color:var(--muted);letter-spacing:.03em;font-family:ui-monospace,monospace;font-size:12px}
h1{font:700 40px/1.15 Georgia,serif;letter-spacing:-.025em;margin:24px 0 9px}h2{font-size:18px;line-height:1.3;margin:0}
p{margin:0;color:var(--muted)}.lead{max-width:820px;margin-bottom:22px}
.summary{padding:22px 26px;color:var(--white);background:var(--ink);border-radius:15px;gap:14px}
.stat{flex:1;min-width:0;border-right:1px solid #436073}.stat:nth-last-of-type(2){border:0}
.stat strong{font-size:29px;line-height:1.1;display:block}.stat span{color:#d2e6e9;font-size:13px}
.stat:first-child strong{color:#9aedd7}.downloads{gap:10px;flex-wrap:wrap}
button,select,input{font:inherit;color:inherit;background:white;border-radius:7px;border:1px solid #b6caca;min-height:40px;max-width:100%}
button{font-weight:650;cursor:pointer;font-size:14px;line-height:1.3;padding:8px 14px;display:inline-flex;align-items:center;justify-content:center;gap:6px}
button:disabled{opacity:.45;cursor:default}button:not(:disabled):hover{background:#e0f0ec}
button:focus-visible,select:focus-visible,input:focus-visible,a:focus-visible,.scroll:focus-visible{outline:3px solid #bf5e18;outline-offset:3px}
button.primary{background:#a4f0d8;color:#0b433e;border:1px solid #a4f0d8}button.secondary{color:white;background:transparent;border-color:#8da8b3}
button.secondary:not(:disabled):hover{background:#2f4d5b}.link{background:none;color:var(--teal);border:none;min-height:32px;padding:5px 8px}
.layout{display:grid;grid-template-columns:256px 1fr;gap:18px;align-items:start;margin-top:18px}
.card{border:1px solid var(--rule);background:white;min-width:0;border-radius:14px}
aside{padding:16px 18px}
label,legend{font-size:14px;font-weight:650;display:block}
aside>label{margin:14px 0 5px}
select,input[type=search]{padding:7px 10px;font-size:15px;width:100%;min-width:0}
.search{position:relative}.search svg{position:absolute;left:11px;color:var(--muted)}.search input{padding-left:34px}
fieldset{padding:13px 0 0;border:0;border-top:1px solid var(--rule);margin:18px 0 0;min-width:0}
legend{float:left;width:100%;margin-bottom:6px;padding:0}
.bands{clear:both}.meter{min-height:39px;gap:8px;padding:3px 0;cursor:pointer}
input[type=checkbox]{margin:0;min-height:0;flex:0 0 auto;width:18px;height:18px;accent-color:var(--teal)}
.track{display:block;height:8px;border-radius:9px;background:#edf1f2;flex:1;overflow:hidden}
.fill{background:#65b8a5;height:100%;display:block;border-radius:9px}
input:not(:checked)~.track .fill{background:#bacaCF}
.count{min-width:44px;text-align:right;font-size:13px;font-weight:500;color:var(--muted)}
.hint{font-size:13px;color:var(--muted);line-height:1.45}
aside .hint{margin-top:10px}
.panel{overflow:hidden}.title{padding:20px 18px 14px;gap:9px;flex-wrap:wrap}
.title h2 span{display:inline-block;border-radius:5px;padding:3px 8px;font-size:14px;margin-left:5px;background:var(--light);color:var(--teal);vertical-align:middle}
.rows{display:flex;align-items:center;gap:7px;font-weight:400;color:var(--muted);font-size:13px}
.rows select{font-size:14px;padding:4px 6px;min-height:32px;width:66px}
.scroll{overflow:auto;max-height:650px}
table{width:100%;border-collapse:separate;border-spacing:0;white-space:nowrap;font-size:14px;text-align:right}
th,td{padding:8px 10px;border-bottom:1px solid #e6ecec}
thead th{position:sticky;top:0;background:#eaf0f1;color:#355061;font-size:13px;padding-top:11px;padding-bottom:11px;z-index:1}
td:first-child,th:first-child{padding-left:18px;text-align:left}
td:last-child,th:last-child{padding-right:18px}
tbody th{font-weight:600}tbody tr:nth-child(even){background:#f8faf9}tbody tr:hover{background:#e8f7f1}
td b{font-size:12px;color:var(--teal);background:#dcf0ea;border-radius:5px;padding:3px 6px}
.page{padding:12px 18px;gap:8px;flex-wrap:wrap}.page .row{gap:7px}.page button{padding:6px 10px;min-height:34px}
.page input{width:65px;min-height:33px;font-size:14px;padding:4px 3px;text-align:center}
.page label{display:inline;font-size:13px;font-weight:400}
.empty{text-align:center;padding:46px 16px;color:var(--muted)}
[hidden]{display:none!important}
.dictionary,.repro{margin-top:18px;padding:20px}
dl{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin:14px 0}
dl>div{padding-left:12px;border-left:3px solid #a5d8cb}dt{font-weight:700;color:var(--teal)}dd{margin:3px 0 0;font-size:14px;color:var(--muted)}
.repro h2{margin-bottom:8px}.key{gap:10px;margin:12px 0;padding:10px;background:var(--paper);border-radius:8px}
.key code{font-size:13px;overflow-wrap:anywhere;word-break:break-all;user-select:all}
.key button{flex-shrink:0}
.foot{gap:10px;font-size:13px;color:var(--muted);margin:20px 0 14px}
#notice{color:var(--teal);text-align:right}
@media(max-width:970px){
.summary{flex-wrap:wrap}.stat:nth-child(3){border:0}.downloads{width:100%;margin-top:4px}.downloads button{flex:1}
.layout{grid-template-columns:1fr}
aside{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px 14px}
aside .row,fieldset,aside .hint{grid-column:1/-1}
aside>label{grid-row:2}aside>select,.search{grid-row:3}
.bands{display:grid;grid-template-columns:repeat(5,1fr);gap:12px}
}
@media(max-width:700px){
main{padding:19px 14px}
h1{font-size:32px}header{font-size:10px;letter-spacing:.05em}.state{font-size:11px}
.lead{font-size:14px}.summary{padding:17px 14px;gap:9px}
.stat strong{font-size:23px}.stat span{font-size:12px}
.downloads button{font-size:13px;padding:8px;min-height:45px}.downloads{gap:8px}
aside{padding:12px 14px;grid-template-columns:repeat(2,minmax(0,1fr))}
aside>label:first-of-type,.search{grid-column:1/-1}
aside>label:nth-of-type(n+2){grid-row:4}aside>select{grid-row:5}
select,input[type=search]{font-size:16px}
.bands{gap:5px}.meter{display:flex;flex-direction:column;gap:3px;align-items:center;border-radius:7px;background:var(--paper);padding:8px 0 6px}
.meter .track{display:none}.meter .count{min-width:0;text-align:center;font-size:12px}
.title,.page{padding:14px 12px}
.title h2{font-size:16px}
th,td{padding:7px 8px}.scroll{max-height:425px}
table{font-size:13px}
tbody th:first-child,thead th:first-child{position:sticky;left:0;background:#eef4f3;padding:0 9px;z-index:1}thead th:first-child{z-index:2;background:#dfeae8}
.page .row{justify-content:space-between;flex:1 1 100%}
.page button{min-height:40px}.page input{width:58px}
dl{grid-template-columns:1fr 1fr}
.dictionary,.repro{padding:16px}
.foot,.key{flex-wrap:wrap}.key code{font-size:12px}.foot{align-items:start;flex-direction:column}
}
@media(max-width:370px){.rows{width:100%}.page .row{flex-wrap:wrap}.stat span{font-size:11px}.downloads svg{display:none}}
</style>
</head>
<body><main>
<header><div class="tag"><svg aria-hidden="true" viewBox="0 0 28 24" width="26" height="24" fill="currentColor"><rect x="1" y="2" width="7" height="8" rx="2"/><rect x="11" y="2" width="16" height="8" rx="2" opacity=".5"/><rect x="1" y="13" width="16" height="8" rx="2" opacity=".5"/><rect x="20" y="13" width="7" height="8" rx="2"/></svg>ARAŞTIRMA VERİSİ</div><span class="state" id="version"></span></header>
<h1>Sentetik öğrenci kataloğu</h1>
<p class="lead">Ortaokul araştırmaları için aynı başlangıç profillerini kullanın. Öğrencileri inceleyin ve seçtiğiniz kayıtları kimlikleriyle birlikte CSV dosyasına aktarın.</p>
<noscript>Bu dosyayı JavaScript etkin bir tarayıcıda açın.</noscript>
<section class="summary" aria-label="Ana population">
<div class="stat"><strong id="total">—</strong><span>Sanal öğrenci</span></div>
<div class="stat"><strong id="classes">—</strong><span>Sınıf</span></div>
<div class="stat"><strong id="teachers">—</strong><span>Öğretmen</span></div>
<div class="downloads">
<button class="secondary" id="all">Tüm veriyi indir</button>
<button class="primary" id="subset"><svg width="17" height="17" viewBox="0 0 20 20" stroke-width="1.8" stroke="currentColor" fill="none" aria-hidden="true"><path d="M10 2v11M5 8l5 5 5-5M3 13v4h14v-4"/></svg>Seçimi indir</button>
</div></section>
<div class="layout">
<aside class="card" aria-labelledby="criteria">
<div class="row"><h2 id="criteria">Filtreler</h2><button class="link" id="clear">Sıfırla</button></div>
<label for="sid">Öğrenci kodu</label><div class="search">
<svg width="16" height="16" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="7.5" cy="7.5" r="5.7"/><path d="M12 12l4 4"/></svg><input id="sid" type="search" placeholder="Örn. S00001" autocomplete="off" spellcheck="false"></div>
<label for="class_id">Sınıf</label><select id="class_id"></select>
<label for="teacher_id">Öğretmen</label><select id="teacher_id"></select>
<fieldset><legend>Başlangıç bilgi dilimi</legend><div class="bands" id="bands"></div></fieldset>
<p class="hint">A1–A5, K₀ değerinin kuramsal dağılımından türetilmiştir. Sayılar, dilim seçimi dışındaki filtrelere göre güncellenir.</p>
</aside>
<section class="card panel" aria-labelledby="tableLabel">
<div class="row title"><h2 id="tableLabel">Seçilen profiller <span id="selected" aria-live="polite"></span></h2>
<label class="rows" for="size">Satır sayısı<select id="size"><option>12</option><option>25</option><option>50</option></select></label></div>
<div class="scroll" id="frame" tabindex="0" role="region" aria-label="Öğrenci tablosu, yatay kaydırılabilir">
<table aria-label="Seçilen sentetik öğrenci profilleri">
<thead><tr><th scope="col">Öğrenci</th><th scope="col">Sınıf</th><th scope="col">Öğretmen</th><th scope="col">Dilim</th><th scope="col">K₀</th><th scope="col">b</th><th scope="col">M₀</th><th scope="col">H çarpanı</th></tr></thead><tbody id="data"></tbody></table>
<p class="empty" id="empty" hidden>Bu filtrelerle eşleşen öğrenci yok. Bir dilimi seçin veya filtreleri sıfırlayın.</p>
</div>
<div class="page"><span class="hint" id="range"></span>
<div class="row"><button type="button" id="prev">Önceki</button><label for="page">Sayfa</label><input id="page" min="1" type="number" value="1"><span class="hint" id="pages"></span><button type="button" id="next">Sonraki</button></div></div></section>
</div>
<section class="card dictionary"><h2>Profil alanları</h2>
<dl><div><dt>K₀</dt><dd>Başlangıç bilgi indeksi</dd></div><div><dt>b</dt><dd>Bileşik öğrenme katsayısı</dd></div><div><dt>M₀</dt><dd>Başlangıç motivasyon değeri</dd></div><div><dt>H çarpanı</dt><dd>Göreli unutma yarı ömrü. Gün cinsinden süre için çalışmaya özgü ölçek gerekir.</dd></div></dl>
<p class="hint">Ekranda dört ondalık gösterilir. CSV, kaynaktaki tam değerleri ve population sürümünü korur. Seçimi indir düğmesi, tüm sayfalarda filtreye uyan kayıtları içerir.</p>
</section>
<section class="card repro"><h2>Çalışmalar arasında eşleştirme</h2>
<p>Aynı profili izlemek için <b>population_id</b> ve <b>student_id</b> alanlarını birlikte saklayın. Aşağıdaki SHA-256 özeti yalnızca ana CSV dosyasına aittir.</p>
<div class="key"><code id="sha"></code><button id="copy">Özeti kopyala</button></div>
<p class="hint">Bu population tamamen sentetiktir. Sınıf ve öğretmen kodları sanal bağlamları gösterir. Profillerde deney koşulu veya sonuç puanı bulunmaz. Her yeni araştırmada model varsayımlarının uygunluğunu ayrıca değerlendirin. Filtreler rastgele örnekleme yapmaz.</p>
</section>
<div class="foot"><span>Çevrimdışı catalog · CSV · UTF-8</span><span id="notice" aria-live="polite"></span></div>
</main>
<script>
"use strict";
const D=__INPUT__;
const el=id=>document.getElementById(id);
const count=x=>x.toLocaleString('tr-TR');
const num=x=>Number(x).toFixed(4).replace('.',',');
const eol=D.source.includes('\r\n')?'\r\n':D.source.includes('\n')?'\n':'\r';
const lines=D.source.split(/\r\n|\n|\r/),header=lines.shift();
if(!lines[lines.length-1])lines.pop();
const records=lines.map(line=>({line,cols:line.replace(/"/g,'').split(',')}));
const bands=['A1','A2','A3','A4','A5'];
let chosen=[],page=1;
function menu(key,i){
 const sel=el(key),options=[...new Set(records.map(r=>r.cols[i]))].sort();
 sel.appendChild(new Option('Tümü',''));
 options.forEach(code=>sel.appendChild(new Option(code,code)));
 return count(options.length)
}
el('version').textContent=D.pid;el('sha').textContent=D.sha;el('total').textContent=count(records.length);
el('classes').textContent=menu('class_id',2);el('teachers').textContent=menu('teacher_id',3);
for(const band of bands){
 let label=document.createElement('label');label.className='meter';
 label.innerHTML='<input class="band" type="checkbox" checked value="'+band+'"><span>'+band+'</span><span class="track"><span class="fill" id="bar'+band+'"></span></span><span class="count" id="count'+band+'"></span>';
 el('bands').appendChild(label);
}
function show(){
 const limit=Number(el('size').value),n=chosen.length,np=Math.ceil(n/limit);
 page=Math.min(Math.max(1,Math.floor(page)||1),Math.max(np,1));
 const from=(page-1)*limit,to=Math.min(n,from+limit);
 el('range').textContent=n?count(from+1)+'–'+count(to)+' / '+count(n)+' öğrenci':'0 öğrenci';
 el('page').max=Math.max(np,1);el('page').value=page;el('page').disabled=!n;
 el('pages').textContent='/ '+count(np||1);
 el('selected').textContent=count(n);
 el('empty').hidden=n>0;el('prev').disabled=page<=1;el('next').disabled=page>=np;el('subset').disabled=!n;
 const frag=document.createDocumentFragment();
 chosen.slice(from,to).forEach(r=>{
   const tr=document.createElement('tr');
   for(let i=1;i<9;i++){
      const c=document.createElement(i===1?'th':'td');
      if(i===1)c.scope='row';
      if(i===4){const label=document.createElement('b');label.textContent=r.cols[i];c.appendChild(label)}
      else c.textContent=i>4?num(r.cols[i]):r.cols[i];
      tr.appendChild(c)
   }
   frag.appendChild(tr);
 });
 el('data').textContent='';el('data').appendChild(frag);el('frame').scrollTop=0
}
function filter(){
 const sid=el('sid').value.trim().toUpperCase(),cl=el('class_id').value,teacher=el('teacher_id').value;
 const active=new Set(Array.from(document.querySelectorAll('.band:checked'),b=>b.value));
 const partial=records.filter(({cols:c})=>(!sid||c[1].includes(sid))&&(!cl||cl===c[2])&&(!teacher||teacher===c[3]));
 const sizes=bands.map(b=>partial.reduce((n,r)=>n+(r.cols[4]===b),0)),max=Math.max(1,...sizes);
 bands.forEach((b,i)=>{el('bar'+b).style.width=(100*sizes[i]/max)+'%';el('count'+b).textContent=count(sizes[i])});
 chosen=partial.filter(r=>active.has(r.cols[4]));page=1;show();
}
function csvText(all){
 return all||chosen.length===records.length?D.source:[header,...chosen.map(r=>r.line)].join(eol)+eol
}
function download(all){
 if(!all&&!chosen.length)return;
 const label=all||chosen.length===records.length?'ana':'secim_'+chosen.length;
 const link=document.createElement('a');
 const url=URL.createObjectURL(new Blob([csvText(all)],{type:'text/csv;charset=utf-8'}));
 link.href=url;link.download=D.pid+'_'+label+'.csv';document.body.appendChild(link);link.click();link.remove();
 setTimeout(()=>URL.revokeObjectURL(url),60000);
 el('notice').textContent=count(all?records.length:chosen.length)+' satırlık CSV hazırlandı.';
}
async function copy(){
 let done=false;
 try{await navigator.clipboard.writeText(D.sha);done=true}catch(e){
   const range=document.createRange(),selection=window.getSelection();range.selectNodeContents(el('sha'));selection.removeAllRanges();selection.addRange(range);
   try{done=document.execCommand('copy')}catch(e){}
   if(done)selection.removeAllRanges();
 }
 el('copy').textContent=done?'Kopyalandı':'Özet seçildi';
 setTimeout(()=>{el('copy').textContent='Özeti kopyala'},2400)
}
el('copy').onclick=copy;
el('all').onclick=()=>download(true);el('subset').onclick=()=>download(false);
el('prev').onclick=()=>{page--;show()};el('next').onclick=()=>{page++;show()};
el('size').onchange=()=>{page=1;show()};el('page').onchange=()=>{page=Number(el('page').value);show()};
el('page').onkeydown=e=>{if(e.key==='Enter')e.target.blur()};
el('sid').oninput=filter;el('class_id').onchange=filter;el('teacher_id').onchange=filter;el('bands').onchange=filter;
el('clear').onclick=()=>{
 ['sid','class_id','teacher_id'].forEach(k=>el(k).value='');
 document.querySelectorAll('.band').forEach(b=>b.checked=true);
 el('size').value='12';filter()
};
window.addEventListener('pageshow',filter);
filter()
</script>
</body></html>
'''
