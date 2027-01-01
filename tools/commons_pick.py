"""Add chosen Commons files to <materials>/picked.json from their normal pages (works while the search API is refusing).
usage: python3 -I commons_pick.py <materials> key=File_name.jpg ...   then look at each photo and read the printed description"""
import sys,subprocess,re,html,time,json,os,hashlib,urllib.parse as U
M=sys.argv[1]; P=json.load(open(M+'/picked.json')) if os.path.exists(M+'/picked.json') else {}; os.makedirs(M+'/pics',exist_ok=True)
def curl(u,*a): return subprocess.run(['curl','-s','-m','60','-A','faceless-doc-pipeline/0.1 (python-requests; open-source video pipeline)',*a,u],capture_output=True).stdout
clean=lambda s: re.sub(r'\s+',' ',html.unescape(re.sub(r'<(script|style).*?</\1>|<[^>]+>',' ',s,flags=re.S))).strip()
for a in sys.argv[2:]:
    k,f=a.split('=',1); f=f.replace(' ','_'); page='https://commons.wikimedia.org/wiki/File:'+U.quote(f)
    for t in range(5):
        h=curl(page).decode('utf8','ignore').replace('&#95;','_')
        if 'licensetpl' in h or 'noarticletext' in h: break
        time.sleep(8)
    lic=re.search(r'class="licensetpl_short"[^>]*>(.*?)<',h); au=re.search(r'id="fileinfotpl_aut".*?</td>\s*<td[^>]*>(.*?)</td>',h,re.S); size=re.search(r'([\d,]+) × ([\d,]+) pixels',h)
    txt=clean(h); i=txt.find('Description'); lic=clean(lic[1]) if lic else ''; au=clean(au[1]) if au else ''
    if re.search(r'^CC BY[^N]*$|^CC0|public domain',lic,re.I) is None or re.search(r'N[CD]',lic): print('## SKIP',k,f,'licence:',lic or 'not read'); continue
    d=hashlib.md5(f.encode()).hexdigest(); w=int(size[1].replace(',','')) if size else 0; q=U.quote(f)
    url=f'https://upload.wikimedia.org/wikipedia/commons/{d[0]}/{d[:2]}/{q}'; z=1920 if w>=1920 else 1280; get=url if w<1280 else f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{d[0]}/{d[:2]}/{q}/{z}px-{q}'  # full-size server refuses often
    for t in range(6):
        b=curl(get)
        if b[:3]==b'\xff\xd8\xff' or b[:4]==b'\x89PNG': open(f'{M}/pics/{k}.jpg','wb').write(b); break
        time.sleep(10)
    else: print('## NO FILE',k,f); continue
    ttl=re.sub(r'\.\w+$','',f).replace('_',' ')
    P[k]=dict(source='wikimedia_commons',media_type='image',id='File:'+f.replace('_',' '),title=ttl,download_url=url,page_url=page,author=au,licence=lic,attribution=f'{ttl} by {au}, {lic}, via Wikimedia Commons')
    json.dump(P,open(M+'/picked.json','w'),indent=1,ensure_ascii=False); print('##',k,w,lic,'|',au[:60],'|',txt[i:i+300],flush=True); time.sleep(3)
