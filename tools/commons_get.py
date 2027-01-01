"""usage: commons_get.py <picked.json> <out dir>: standard-size copies from Wikimedia Commons, one every 20 s; a refusal waits as long as the server asks, then retries."""
import json,os,sys,time,re,requests
L=json.load(open(sys.argv[1])); out=sys.argv[2]
UA={'User-Agent':'faceless-doc-pipeline/0.1 (python-requests; open-source video pipeline)'}
def url(u,w):
    u=u.split('?')[0]
    m=re.match(r'https://upload\.wikimedia\.org/wikipedia/commons/(\w/\w\w)/([^/]+)$',u)
    if not m: return u
    tif=re.search(r'\.tiff?$',m[2],re.I)  # Commons serves a TIFF only as a JPEG of its first page
    return f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{m[1]}/{m[2]}/{'lossy-page1-' if tif else ''}{w}px-{m[2]}{'.jpg' if tif else ''}"
todo=[n for n in L if not os.path.exists(f'{out}/{n}.jpg')]; tries={}
while todo:
    n=todo.pop(0); r=requests.get(url(L[n]['download_url'],(1920,1280,960)[min(tries.get(n,0),2)]),headers=UA,timeout=60)
    print(n,r.status_code,len(r.content),flush=True)
    if r.ok and r.headers.get('content-type','').startswith('image'): open(f'{out}/{n}.jpg','wb').write(r.content)
    else:
        tries[n]=tries.get(n,0)+(r.status_code!=429)
        if tries[n]<4: todo.append(n)
        if r.status_code==429: time.sleep(int(r.headers.get('retry-after',600)))
    time.sleep(20)
print('done')
