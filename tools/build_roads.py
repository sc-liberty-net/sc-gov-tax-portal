"""Turn the downloaded road pages into one file per county (roads/NN.js), a street index, and src/map.json.
usage: build_roads.py <folder from fetch_roads.py> <counties-10m.json from the us-atlas npm package>"""
import json,math,pathlib,re,sys
raw=pathlib.Path(sys.argv[1]);repo=pathlib.Path(__file__).resolve().parent.parent
# ---- county outlines (U.S. Census Bureau, by way of us-atlas)
T=json.load(open(sys.argv[2]));(sx,sy),(tx,ty)=T['transform']['scale'],T['transform']['translate']
def arc(i):
    x=y=0;o=[]
    for dx,dy in T['arcs'][~i if i<0 else i]: x+=dx;y+=dy;o.append([round(x*sx+tx,4),round(y*sy+ty,4)])
    return o[::-1] if i<0 else o
def ring(ids):
    o=[]
    for i in ids: o+=arc(i)[1 if o else 0:]
    return o
CO={}
for g in T['objects']['counties']['geometries']:
    if g['id'].startswith('45'):
        ps=g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]
        CO[(int(g['id'][2:])+1)//2]={'n':g['properties']['name'],'g':[ring(p[0]) for p in ps]}
assert len(CO)==46
# ---- helpers
MAC=re.compile(r'\bMc([a-z])')
def tc(s):
    s=' '.join((s or '').split())
    if s=='NO NAME': return ''
    s=' '.join(w if re.match(r'^(NE|NW|SE|SW|US|SC|I|II|III|IV)$',w) else '-'.join(p[:1].upper()+p[1:].lower() for p in w.split('-')) for w in s.split())
    return MAC.sub(lambda m:'Mc'+m[1].upper(),s).replace(' And ',' & ')
def enc(path):
    o=[];px=py=0
    for x,y in path:
        X,Y=round(x*1e5),round(y*1e5)
        for v in(X-px,Y-py):
            v=~(v<<1) if v<0 else v<<1
            while v>=32: o.append(chr((32|v&31)+63));v>>=5
            o.append(chr(v+63))
        px,py=X,Y
    return ''.join(o)
AUX={'ALT':'Alternate','BUS':'Business','BU1':'Business','BU2':'Business','BYP':'Bypass','CON':'Connector','SPR':'Spur'}
def route(a):
    t,n,c=a['ROUTE_TYPE'],int(a['ROUTE_NUMB'] or 0),int(a['COUNTY_ID'])
    s={'I-':f'I-{n}','US':f'US {n}','SC':f'SC {n}','S-':f'S-{c}-{n}'}.get(t)
    if s: return s+(' '+AUX[a['ROUTE_AUX']] if a['ROUTE_AUX'] in AUX else '')
    return {'R-':'Ramp','RS':'Ramp','CD':'Collector Road'}.get(t,'State Road')
# ---- projects, matched by route and milepost
pj={};proj={}
for p in json.load(open(raw/'projects.json')): pj.setdefault(p['RouteLRS'],[]).append(p)
by={c:[] for c in CO};routes={};skip={};lines={};streets={};place={};zips={};zbox={}
for f in sorted(raw.glob('roads-*.json')):
    for r in json.load(open(f)):
        a=r['a'];c=int(a['COUNTY_ID'] or 0);ty=(a['FEATURE_TY'] or '').strip()
        why='turn lane piece with no name or route' if ty=='Directional' else 'not built yet' if ty=='Proposed' or a['ROUTE_AUX']=='PRO' else 'county road' if ty.endswith('CoRd') else 'no county or line' if c not in CO or not r['g'] else None
        if why: skip[why]=skip.get(why,0)+1;continue
        by[c].append((a,r['g']))
miles=0;feet0=0
(repo/'roads').mkdir(exist_ok=True);art=[];sizes=[]
for c,L in by.items():
    nm={};rt={};ids=[];out=[];pr={}
    box=[999,99,-999,-99]
    for a,g in sorted(L,key=lambda z:(z[0]['STREET_NAM'] or '',z[0]['ROUTE_LRS'],z[0]['BEG_MILEPO'])):
        R=route(a)
        if a['ROUTE_TYPE'] in('I-','US','SC'): routes.setdefault(R,set()).add(c)
        name=tc(a['STREET_NAM']) or (R if R[0] in'IUS' and R!='State Road' else 'Unnamed '+R)
        mi=round(a['END_MILEPO']-a['BEG_MILEPO'],3)
        if mi<=0: # a few rows have no usable mileposts: measure the line instead
            mi=round(sum(math.hypot((x2-x1)*math.cos(math.radians(y1))*69.17,(y2-y1)*68.9) for q in g for (x1,y1),(x2,y2) in zip(q,q[1:])),3);feet0+=1
        miles+=mi
        P=[]
        for p in pj.get(a['ROUTE_LRS'],[]):
            if p['SegmentBeg']<a['END_MILEPO'] and p['SegmentEnd']>a['BEG_MILEPO'] and p['ProjectID'] not in P:
                P.append(p['ProjectID']);pr[p['ProjectID']]=[' '.join((p['ProjectNam'] or 'Unnamed project').split()),p['ProjectTyp'],p['ProjectAct'],p['CON_Year'] or 0]
        no=[a[k] for k in('LADD1','LADD2','RADD1','RADD2') if a[k]]
        z=a['ZIPL'] or a['ZIPR'] or 0
        cls=0 if a['ROUTE_TYPE']=='I-' else 1 if a['ROUTE_TYPE'] in('US','SC') else 2
        row=[a['OBJECTID'],nm.setdefault(name,len(nm)),rt.setdefault(R,len(rt)),cls,round(mi*1000),min(no) if no else 0,max(no) if no else 0,z,' '.join(enc(q) for q in g)]
        if P: row.append(P)
        out.append(row)
        for q in g:
            for x,y in q: box=[min(box[0],x),min(box[1],y),max(box[2],x),max(box[3],y)]
        if name!=R and not name.startswith('Unnamed'): streets.setdefault(name,set()).add(c)
        for k in{z} if 29000<=z<30000 else(): zips.setdefault(k,{}).setdefault(c,0);zips[k][c]+=1
        for k in{tc(a['COMMUNEL']),tc(a['COMMUNER'])}-{''}: place.setdefault(k,{}).setdefault(c,0);place[k][c]+=1
        if z==29201 and c==40: art+=[[cls,1 if P else 0,enc(q)] for q in g]
        if cls<2 and a['ROUTE_TYPE'] in('I-','US','SC') and a['ROUTE_LRS'][-1:] in'EN':
            lines.setdefault((a['ROUTE_LRS'],cls),[]).append((a['BEG_MILEPO'],g))
    t=f'ROADS({c},'+json.dumps({'n':list(nm),'r':list(rt),'p':pr,'s':out},separators=(',',':'),ensure_ascii=False)+')'
    (repo/f'roads/{c:02}.js').write_text(t);sizes.append(len(t));CO[c]|={'k':len(out),'b':[round(v,3) for v in box]};proj.update(pr)
# The state's file leaves town names blank in ten counties, so their main towns are listed by hand.
for c,t in {3:'Allendale,Fairfax',6:'Barnwell,Blackville,Williston',7:'Beaufort,Bluffton,Hilton Head Island,Hilton Head,Port Royal',13:'Cheraw,Chesterfield,Pageland',16:'Darlington,Hartsville,Lamar',25:'Hampton,Varnville,Estill',31:'Bishopville,Lynchburg',38:'Orangeburg,Santee,Holly Hill,Elloree',41:'Saluda'}.items():
    for n in t.split(','): place[n]={c:1}
# It leaves ZIP codes blank in five counties; these are their main ones.
for c,t in {5:'29003 29042 29081',7:'29902 29906 29907 29909 29910 29920 29926 29928 29935',25:'29918 29924 29944',38:'29047 29059 29112 29115 29118 29142',45:'29056 29554 29556'}.items():
    for z in t.split(): zips[int(z)]={c:10**6}|zips.get(int(z),{})
# ---- statewide overview: main routes, joined and thinned to about 300 m
def thin(p,e=.003):
    if len(p)<3: return p
    (x1,y1),(x2,y2)=p[0],p[-1];d=math.hypot(x2-x1,y2-y1) or 1e-9
    i,m=max(((i,abs((x2-x1)*(y1-y)-(x1-x)*(y2-y1))/d if d>1e-8 else math.hypot(x-x1,y-y1)) for i,(x,y) in enumerate(p[1:-1],1)),key=lambda z:z[1])
    return thin(p[:i+1],e)[:-1]+thin(p[i:],e) if m>e else [p[0],p[-1]]
ov=[[],[]]
for (l,cls),S in lines.items():
    cur=[]
    for _,g in sorted(S,key=lambda z:z[0]):
        for q in g:
            if cur and math.hypot(cur[-1][0]-q[0][0],cur[-1][1]-q[0][1])<.002: cur+=q[1:]
            else:
                if len(cur)>1: ov[cls].append(enc(thin(cur)))
                cur=list(q)
    if len(cur)>1: ov[cls].append(enc(thin(cur)))
top=lambda d,m:[c for c,n in sorted(d.items(),key=lambda z:-z[1]) if n>=m*sum(d.values())]
(repo/'src/map.json').write_text(json.dumps({'co':{c:v|{'g':[enc(p) for p in v['g']]} for c,v in CO.items()},'ov':ov,'art':art,'zip':{k:top(v,.02) for k,v in sorted(zips.items())},'miles':round(miles),'segs':sum(map(len,by.values()))},separators=(',',':'),ensure_ascii=False))
low={}
for k,v in streets.items(): low[k]=sorted(v)
(repo/'roads/index.js').write_text('STREETS('+json.dumps({'r':{k:sorted(v) for k,v in sorted(routes.items())},'s':low,'p':{k:top(v,.02) for k,v in sorted(place.items())}},separators=(',',':'),ensure_ascii=False)+')')
print('kept',sum(map(len,by.values())),'left out',skip,'miles',round(miles),'no mileposts',feet0,'projects',len(proj),'streets',len(streets),'zips',len(zips),'places',len(place))
print('county files KB',min(sizes)//1000,max(sizes)//1000,sum(sizes)//1000,'map.json KB',(repo/'src/map.json').stat().st_size//1000,'index KB',(repo/'roads/index.js').stat().st_size//1000,'art',len(art))
for c,v in CO.items(): # county numbers must match the outlines
    xs=[x for p in v['g'] for x,_ in p];ys=[y for p in v['g'] for _,y in p];b=v['b']
    if max(abs(b[0]-min(xs)),abs(b[2]-max(xs)),abs(b[1]-min(ys)),abs(b[3]-max(ys)))>.12: print('check',c,v['n'],b,[min(xs),min(ys),max(xs),max(ys)])
