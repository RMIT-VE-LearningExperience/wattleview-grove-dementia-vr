import json,sys,re
try:
  n={'polo':0,'work':0}
  for p in json.load(sys.stdin)["products"]:
    t=p["title"].lower()
    k='polo' if ('polo' in t and re.search('navy|black|dark|charcoal|forest|olive',t+str(p.get('variants',[{}])[0].get('title','')).lower()) and 'women' not in t) else 'work' if ('chambray' in t or 'denim shirt' in t or 'work shirt' in t) else None
    if k and n[k]<6 and p["images"]:
      n[k]+=1; print(k,"|",p["handle"],"|",p["title"],"|",len(p["images"]))
except Exception as e: print("x",e)
