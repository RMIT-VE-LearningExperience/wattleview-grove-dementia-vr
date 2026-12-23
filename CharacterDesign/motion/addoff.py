"""addoff.py OUTDIR W_PRE CL_PRE GARMENTS : weight files with the clearfit offsets added, for clipcheck.py (WDIR=OUTDIR)"""
import json,sys,os,shutil; o,p,c,gs=sys.argv[1:5]; os.makedirs(o,exist_ok=True)
for g in gs.split(','):
    d=json.load(open(p+g+'.json')); f=c+'_'+g+'.json'
    if os.path.exists(f):
        for i,x,y,z in json.load(open(f))['off']: v=d['V'][i]; d['V'][i]=[v[0]+x,v[1]+y,v[2]+z]
    json.dump(d,open(f'{o}/w_{g}.json','w'))
