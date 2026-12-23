"""Materials of each clothes set: slot -> (kind, texture set, (repeat U,V), tint, roughness)"""
def lin(r,g,b): return tuple(((c/255+.055)/1.055)**2.4 if c>10 else c/255/12.92 for c in (r,g,b))
W=(1,1,1)
def women(card,top,trou,btn,upper,sole,ro): return {
 'M_cardigan':('fabric','Rose',(.080,.064),card,0),'M_rib':('fabric','Rib',(.066,.0594),card,0),
 'M_btn_c':('plain',None,None,btn,.35),'M_btn_hole':('plain',None,None,tuple(x*.2 for x in btn),.8),
 'M_blouse':('fabric','Ivory',(.039,.039),top,0),'M_collar':('fabric','Ivory',(.039,.039),top,0),'M_btn_b':('plain',None,None,(.72,.70,.64),.25),
 'M_trousers':('fabric','Charcoal',(.061,.061),trou,0),'M_waistband':('fabric','Charcoal',(.061,.061),trou,0),
 'M_slipper':('plain',None,None,upper,ro),'M_sole':('plain',None,None,sole,.75),'M_sock':('plain',None,None,lin(222,214,198),.9)}
SETS={'S82':women(W,W,W,(.17,.045,.055),lin(94,78,74),lin(60,48,46),.95),
      'S40':women((1.30,1.62,.52),W,(2.2,1.6,1.15),lin(120,72,30),lin(98,56,34),lin(50,34,26),.5)}

SETS['S82b']=SETS['S82']; SETS['S40b']=SETS['S40']
SETS['S82c']=SETS['S82']; SETS['S40c']=SETS['S40']
SETS['S82d']=SETS['S82']; SETS['S40d']=SETS['S40']
for _k in 'efghijkmnpqr': SETS['S82'+_k]=SETS['S82']

# 22 December: each garment shows its own fabric. Maps from fabrics2.py; UV units per metre differ for the slippers (1.44) and the socks (3.05)
d_=lambda c,m: tuple(x/m for x in lin(*c))
WOOL82=dict(SETS['S82']); WOOL82.update({'M_blouse':('fabric','Jersey',(.036,.036),d_((238,230,212),.71),dict(Cloth=.35)),'M_collar':('fabric','Jersey',(.030,.030),d_((238,230,212),.71),dict(Cloth=.35)),
 'M_trousers':('fabric','Twill',(.050,.050),d_((66,69,88),.48),dict(Cloth=.40)),'M_waistband':('fabric','Twill',(.050,.050),d_((66,69,88),.48),dict(Cloth=.40)),
 'M_slipper':('fabric','Felt',(.075,.075),d_((112,88,80),.54),dict(Cloth=.65)),'M_sock':('fabric','Sock',(.125,.125),d_((222,214,198),.33),dict(Cloth=.4))})
SETS['S82p']=WOOL82
FAB82=dict(WOOL82); TW=lambda c,r=.040,**k:('fabric','Twill2',(r,r),d_(c,.48),dict(Cloth=.30,**k))
FAB82.update({'M_blouse':('fabric','Jersey',(.050,.050),d_((240,229,209),.71),dict(Cloth=.35,NormalStrength=1.5)),'M_collar':('fabric','Jersey',(.040,.040),d_((240,229,209),.71),dict(Cloth=.35,NormalStrength=1.5)),
 'M_trousers':TW((71,72,82)),'M_waistband':TW((71,72,82)),'M_slipper':('fabric','Felt2',(.075,.075),d_((112,88,80),.54),dict(Cloth=.75))})
for _k in [*'qrstuvwxyz','za','zb','zc','zd','ze','zf']: SETS['S82'+_k]=FAB82
def men():
    """from men/materials.json: slot -> the same form as above; the maps of men/fabrics are T_M<name>_*"""
    import json; J=json.load(open('/path/to/CharacterDesign/garments/men/materials.json')); R={}
    for s,q in J.items():
        if s[0]=='_': continue
        t=q.get('set'); n=t and ('M' if t.startswith('fabrics/') else '')+t.split('/')[-1]
        k='plain' if not t else 'masked' if q.get('masked') else 'leather' if 'Leather' in t else 'fabric'; R[s]=(k,n,tuple(q['repeat_m']) if t else None,tuple(q['tint']),q['roughness'])
    # 22 December: each garment shows its own fabric. Polo = cotton pique, trousers = wool twill, shirt = brushed flannel, socks = rib knit, shoes = leather
    R['M_trousers']=('fabric','Twill2',(.040,.040),d_((62,63,68),.48),dict(Cloth=.30)); R['M_trousers_dark']=('fabric','Twill2',(.044,.044),d_((66,56,48),.48),dict(Cloth=.30))
    for s in('M_polo','M_shirt'): R[s]=(*R[s][:4],dict(Cloth=.35 if s=='M_polo' else .55,NormalStrength=1.5 if s=='M_polo' else 1.3))
    R['M_polo']=(*R['M_polo'][:3],(.80,.62,.52),R['M_polo'][4])   # the first tint was almost black in the studio light
    R['M_polo_rib']=(*R['M_polo_rib'][:3],(.040,.046,.078),R['M_polo_rib'][4])   # collar = the same navy as the polo
    R['M_sock']=('fabric','Sock',(.125,.125),d_((38,39,44),.33),dict(Cloth=.4))
    return R
for _w in('SD','SE'):
    for _k in 'abcdefghijklmnopqrstuvw': SETS[_w+_k]=men()
# 23 December: the gardener (own work folder garments/gardener). Canvas .42 m and Chambray .24 m tiles from gardener/tex.py; mean colour .54 and (.47,.53,.59)
def gardener():
    m3=lambda c,m: tuple(x/y for x,y in zip(lin(*c),m)); mc=lin(138,138,138); mb=lin(120,135,150); R=men(); st=lambda c:('masked','MStitch',(.0032,.0009),lin(*c),.75)
    cv=lambda c,**k:('fabric','Canvas2',(.42,.42),m3(c,mc),dict(Cloth=.25,**k))
    R.update({'M_shirt':('fabric','Chambray2',(.24,.24),m3((90,99,110),mb),dict(Cloth=.30)),'M_shirt_stitch':st((140,148,158)),'M_shirt_button':('plain',None,None,lin(120,112,98),.3),
     'M_trousers_dark':cv((110,102,90)),'M_trousers_stitch':st((128,116,98)),'M_apron':cv((138,121,96)),'M_apron_strap':cv((88,69,52)),'M_apron_stitch':st((172,148,110)),'M_rag':cv((122,122,114)),
     'M_Metal':('metal',None,None,lin(170,160,140),.36),'M_wood':('plain',None,None,lin(112,72,46),.55),'M_pen':('plain',None,None,lin(28,30,36),.3),
     'M_hat':cv((138,126,101)),'M_hat_in':cv((112,99,76)),'M_hat_band':cv((84,72,52)),'M_hat_stitch':st((164,148,116)),'M_hat_metal':('metal',None,None,lin(120,104,72),.45),'M_hat_hole':('plain',None,None,(.01,.01,.01),.9),
     'M_glove':('fabric','Felt2',(.075,.075),d_((140,123,99),.54),dict(Cloth=.45)),'M_glove_stitch':st((186,166,132)),
     'M_leather':('leather','MLeather',(.04,.04),lin(92,62,42),.58),'M_leather_dark':('leather','MLeather',(.04,.04),lin(66,46,32),.60)}); return R
for _k in 'abcdefghijklmnop': SETS['SG'+_k]=gardener()
# star 11: David's belt after reference photos (belt2.py)
BELT={'M_belt':('leather','BeltB',(.30,.04),(1,1,1),.42),'M_belt_edge':('plain',None,None,(.020,.0105,.007),.42),'M_belt_stitch':('plain',None,None,(.26,.115,.05),.65),'M_buckle':('metal',None,None,(.60,.585,.555),.28)}
for _k in 'wxyz': SETS['SD'+_k]=dict(men(),**BELT)

# star 12: David's natural leather shoes (men2_c/shoes2.py, shoe_tex.py). 'atlas' = own .64 m texture tile with a roughness map (M_Detail2)
_s=('masked','MStitch',(.0032,.0009)); SHOE={'M_shoe':('atlas','Shoe',(.64,.64),(1,1,1),1.),'M_shoe_edge':('plain',None,None,(.0231,.0072,.0029),.6),'M_shoe_stitch':(*_s,(.3112,.139,.0511),.7),'M_eyelet':('metal',None,None,(.1166,.0781,.0385),.38),
 'M_lace':('plain',None,None,(.0303,.0127,.006),.72),'M_lining':('plain',None,None,(.20,.12,.07),.75),'M_welt':('plain',None,None,(.1636,.0658,.0231),.55),'M_welt_stitch':(*_s,(.68,.4995,.2758),.7),
 'M_midsole':('plain',None,None,(.0658,.0242,.0097),.55),'M_sole':('plain',None,None,(.0119,.009,.0078),.78),'M_heel':('plain',None,None,(.0511,.0189,.0084),.5)}
for _k in ('z','za','zb','zc','zd','ra','rb','rc','rd','re','rf','rg','rh','ri','rj','rk','rl','rm','rn','ro','rp','rq','sa','sb','sc','sd','se','sf','sg','sh','si'): SETS['SD'+_k]=dict(men(),**BELT,**SHOE,M_badge_photo=('atlas','DavidID',(.032,.032),(1,1,1),1.))
for _k in ('ra','rb','rc','rd','re','rf','rg','rh','ri','rj','rk','rl','rm','rn','ro','rp','rq','sa','sb','sc','sd','se','sf','sg','sh','si'): SETS['SD'+_k]['M_belt']=('leather','BeltB',(.30,.04),(.42,.36,.33),.42); SETS['SD'+_k]['M_belt_stitch']=('plain',None,None,(.09,.045,.025),.65)   # David: darker belt as in the concept art
# star 13: Maria's trousers cut to her body (shape82.py); the cardigan is a muted dusty mauve as in the concept art
for _k in ('zg','zh','zi','zj','zk','zl','zm','zn','zo','zp','zq','zr','zs','zt','zu','zv','zw'):
    SETS['S82'+_k]=dict(FAB82); 
    for _m in('M_cardigan','M_rib'): SETS['S82'+_k][_m]=(*FAB82[_m][:3],(.60,.72,.86) if _k=='zg' else (.68,.86,.90),*FAB82[_m][4:])

# star 13: Enzo: shirt tucked in, belt as David (darker brown), brown trousers, smaller tartan (men2_c/plaid3.py)
for _k in ('ra','rb','rc','rd','re','rf','rg','rh'):
    q=SETS['SE'+_k]=dict(men(),**BELT,**SHOE); q['M_shirt']=('fabric','MPlaid3',(.084,.084),(1,1,1) if _k=='ra' else (.74,.70,.64),dict(Cloth=.5,NormalStrength=1.2)); q['M_trousers']=q['M_trousers_dark']
    q['M_belt']=('leather','BeltB',(.30,.04),(.42,.36,.33),.42); q['M_belt_stitch']=('plain',None,None,(.09,.045,.025),.65)
SETS['SDsb'].update(M_trousers=SETS['SDsb']['M_trousers'][:4]+(dict(Cloth=.10),))   # star 15: less sheen; SDsb = with fly, more ease, worn folds (cloth.sh w6)
SETS['S40dr']={'M_dress':('fabric','FloralDress',(.30,.30),(1,1,1),dict(Cloth=.30))}   # young Maria, photograph
