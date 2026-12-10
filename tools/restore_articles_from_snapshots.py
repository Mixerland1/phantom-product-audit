#!/usr/bin/env python3
"""Restore article content from pinned official source snapshots; no network or publication."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
from bs4 import BeautifulSoup, Comment, NavigableString, Tag

NAMES = ['sales-70','marketing','hotel-business','customer-disputes','corporate-security','crm','ip-telephony','employee-errors','energy','dispatcher','more-customers','remote-workers','staff-management','service-quality','sales-department','sales-efficiency','training']
SOURCE_HASHES = '''56ca400956c6bda0c4faa87aa3f6e24ffd74f80b96f25994b30dce153b6a4391
98346ea844208e62646be160ff8d41bea7aba2aac7a0589fcdcd59dafd895923
b93b768546d5a95deb29724f10a947c297888795bede80f7d7bd386eb3c01f43
043ad89a3a8540e4c4229e8935a4a5ad1f01afe53120c68cded21a70a491d1dd
008bfad86664b87df82884fd5ac2538c8d8393487c83e9039d26a46d264113ca
8c258df49277c0864d0bab32b503ffcc8eca6fa2fcc0800bfbdf61fc2dee8f6f
51d93b7e135557ac65e56cfdc0aedd8753509aaf18e0f56a0d1db23a72d9f90e
dcebe2807ddd01ce431cef2bcff8cb33e4f46e1e8ff6ff4648699ed322a77ece
83735afc00d3265c8ac23b1c5c6ceab744c6d0219f6602ab6556b13e6146657a
ab70e63760e5e127172683de3144d99076d3bb6d4a537538fcdc497f8cb2a488
844ead022cc2a049fd636b89bc5bce50d9068023cae3bc7a9f8d2a9c666650c2
da6c4a79c643e351ab20c76825cc693ac0b7f8a87f624c97f3a055db705ffbb5
398c6bff7710792731e03bb44ead7bb32442afc30c82d4afe5d3a230eb08c89a
48020fe67b353716103a055ca0cbec7014b71b9c53c9ba865176d6a2bf9c5368
dc4210b3867b624888a247c3df0277f560d6c0e869f1a1cfc12ccb9582d753dc
0e253f39524b43a32151b9e1f460a110c334210372467f0880cfefa34ef12a0c
15d5193bdba0b12137b4dcdd6314e9e58a8cd5436e23c955a40812dc8e2d194c'''.splitlines()
CTA = re.compile(r'^(?:Хотите заказать систему записи (?:переговоров|IP-телефонии)\?|Заказывайте систему записи (?:телефонных |диспетчерских )?переговоров «Фантом»(?: и решайте спорные ситуации уже сейчас)?(?: (?:по тел\.|Звоните нам) \+7 \(495\) 78-333-\s?79)?|(?:Звоните (?:нам:?|по тел\.) |по тел\. )?\+7 \(495\) 78-333-\s?79)$')
DUP = {12:'Применение системы "Фантом" для работы с удалённо работающими сотрудниками и фрилансерами',13:'Система записи "Фантом" для управления персоналом',14:'Применение системы записи телефонных переговоров "Фантом" для повышения уровня сервиса',15:'Применение системы записи телефонных переговоров в отделе продаж',16:'Эффективность использования системы "Фантом" в отделе продаж'}
BLOCK = {'p','h2','ul','ol','blockquote'}
INLINE = {'b','strong','i','em','a','span','u','sup','sub','br'}
ALLOWED = BLOCK | INLINE | {'li','h3','h4','div'}

def norm(s): return re.sub(r'\s+',' ',s).strip()
def tokens(s): return re.findall(r'\w+|[^\w\s]', s, re.UNICODE)
def sha(data): return hashlib.sha256(data).hexdigest()
def extract(raw, n):
    if sha(raw)!=SOURCE_HASHES[n-1]: raise ValueError(f'{n}: source hash mismatch')
    soup=BeautifulSoup(raw,'html.parser')
    boxes=soup.select('.page-content .text-container')
    if len(boxes)!=1: raise ValueError(f'{n}: source wrapper mismatch')
    box=boxes[0]; shares=box.select('.share-block')
    if len(shares)!=1: raise ValueError(f'{n}: share wrapper mismatch')
    shares[0].decompose()
    initial=norm(box.get_text(' ',strip=True)); removed=[]
    if n in DUP:
        h=box.find(['h2','h3'])
        if not h or norm(h.get_text(' ',strip=True))!=DUP[n]: raise ValueError(f'{n}: heading mismatch')
        removed.append(norm(h.get_text(' ',strip=True))); h.decompose()
    for tag in list(box.find_all(recursive=False)):
        t=norm(tag.get_text(' ',strip=True))
        if CTA.fullmatch(t): removed.append(t); tag.decompose()
    expected=tokens(box.get_text(' ',strip=True))
    links=[a.get('href') for a in box.find_all('a')]
    for comment in box.find_all(string=lambda x:isinstance(x,Comment)): comment.extract()
    for tag in list(box.find_all(True)):
        if tag.name not in ALLOWED: raise ValueError(f'{n}: unexpected tag {tag.name}')
        if tag.name=='a':
            href=tag.get('href','')
            if href not in ('mailto:sales@mdis.ru','mailto:support@mdis.ru'): raise ValueError(f'{n}: unexpected link {href}')
            tag.attrs={'href':href}
        else: tag.attrs={}
        if tag.name=='div': tag.unwrap()
        elif tag.name=='h3': tag.name='h2'
        elif tag.name=='h4': tag.name='p'
        elif tag.name=='b': tag.name='strong'
        elif tag.name=='i': tag.name='em'
        elif tag.name=='span': tag.unwrap()
    result=soup.new_tag('div'); p=None
    for node in list(box.children):
        if isinstance(node,Tag) and node.name in BLOCK:
            p=None
            if node.get_text(strip=True): result.append(node.extract())
        elif isinstance(node,Tag) and node.name=='br':
            p=None; node.extract()
        else:
            if isinstance(node,NavigableString) and not str(node).strip() and p is None: continue
            if p is None: p=soup.new_tag('p');result.append(p)
            p.append(node.extract())
    for tag in result.find_all(['p','strong','em','li','h2']):
        if not tag.get_text(strip=True) and not tag.find('a'): tag.decompose()
    actual=tokens(result.get_text(' ',strip=True))
    if expected!=actual: raise ValueError(f'{n}: text changed in layout conversion: {len(expected)} vs {len(actual)}')
    if [a.get('href') for a in result.find_all('a')]!=links: raise ValueError(f'{n}: source link lost')
    body=re.sub(r'[ \t]+\r?\n','\n',''.join(str(x) for x in result.children)).replace('\r\n','\n').strip()
    return body, {'number':n,'local':f'news-article-{NAMES[n-1]}.html','source_sha256':sha(raw),'original_chars':len(initial),'retained_chars':len(norm(result.get_text(' ',strip=True))),'retained_tokens':len(actual),'removed_exact':removed,'body_links':links,'content_sha256':sha(body.encode())}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--sources',type=Path,required=True);ap.add_argument('--root',type=Path);ap.add_argument('--report',type=Path,required=True);args=ap.parse_args()
    rows=[]; outputs={}
    for n,name in enumerate(NAMES,1):
        body,row=extract((args.sources/f'{n:02}.html').read_bytes(),n);rows.append(row)
        if args.root:
            path=args.root/row['local']; text=path.read_text(encoding='utf-8');pattern=r'(<div class="publication-copy">)[\s\S]*?(</div></div></article></main>)'
            if len(re.findall(pattern,text))!=1: raise ValueError(f'{n}: candidate wrapper mismatch')
            new=re.sub(pattern,lambda m:m.group(1)+body+m.group(2),text,count=1);outputs[path]=new
    for path,new in outputs.items(): path.write_text(new,encoding='utf-8')
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps({'source_run':48490289171,'source_artifact':16373553750,'source_pages':17,'articles':rows},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('ARTICLE SOURCE CONTENT 17/17; retained tokens match source after explicitly recorded removals')
if __name__=='__main__': main()
