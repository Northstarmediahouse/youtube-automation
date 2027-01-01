"""usage: commons_find.py <out.json> <search>...: freely licensed photos on Wikimedia Commons for each search."""
import json,sys,time,re,requests
UA={'User-Agent':'faceless-doc-pipeline/0.1 (python-requests; open-source video pipeline)'}; out={}
todo=sys.argv[2:]; tries={}
while todo:
    q=todo.pop(0)
    r=requests.get('https://commons.wikimedia.org/w/api.php',headers=UA,timeout=30,params=dict(action='query',format='json',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=10,prop='imageinfo',iiprop='url|size|extmetadata'))
    if not r.ok or 'error' in r.json():   # "search is too busy" comes back as HTTP 200 with an error body
        tries[q]=tries.get(q,0)+1
        if tries[q]<60: todo.append(q)
        else: print('GAVE UP (not "no photos"):',q,flush=True)
        time.sleep(int(r.headers.get("retry-after",30))+5); continue
    for p in (r.json().get('query') or {}).get('pages',{}).values():
        i=p['imageinfo'][0]; m=i['extmetadata']; g=lambda k: re.sub('<[^>]+>','',m.get(k,{}).get('value','')).strip()
        if i['width']<700: continue
        out[p['title']]=dict(q=q,url=i['url'],size=(i['width'],i['height']),lic=g('LicenseShortName'),by=g('Artist')[:60],page=i['descriptionurl'],about=g('ImageDescription')[:110])
    time.sleep(30)
json.dump(out,open(sys.argv[1],'w'),indent=1)
for t,v in out.items(): print(v['q'],'|',t[5:75],'|',v['lic'],'|',v['about'][:70].replace('\n',' '))
