"""Build src/data.json from the parsed budget, the sc.gov agency directory and SCDOT's public road layers."""
import json,re,sys,difflib
raw,agf,roads1,roads2,out=sys.argv[1:6]
S=json.load(open(raw));AG=json.load(open(agf))
ROM=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII','XXIII','XXIV','XXV','XXVI','XXVII','XXVIII','XXIX','XXX']
KEEP={'SC','USC','EIA','EEDA','EAA','SCDOT','IT','II','III','IV','DNA','K-12','HIV','AIDS','SLED','DMV','STEM','ADA','EMS','TERI','PORS','SCRS','JSRS','OPEB','CDC','WIC','TANF','SNAP','ETV','CPIP','SFAA','SIB','MUSC','AHEC','FTE','GSSM','DSS','DHEC','DDSN','DOT','DJJ','PSA','LEAP','ANG','VR','HOPE','LIFE','SREB','NBC','ERP','PRT','SCEIS','CDDN','CDL','CTC','VA','US','IDD','RTF','FMAP','BPI','TEFRA','PACE','MMA','DAODAS','SCGSAH','AP','IB','CDEPP','CERDEP','SCAHEC','ARPA','SCDE','FFA','CERRA','GED','EIA','SCHSL','ABC','DUI','CHIP','GPS','RIA','LEAD','HVAC','CDBG','HOME','ESRD','ICF/IID','CRNA','HASCI','SCIRF','NG','SCVRD','VOCA','ADEPT','APS','CPS','CJIS','CLTC','ECAC','EPSDT','MMIS','OCTC','ORS','OSCAP','OSHA','PTAP','PTSD','IMD','SDE','SIMT','SCBIO','SCCB','CWP','WTC','P360'}
LOW={'of','and','the','for','to','in','on','at','or','with','by','from'}
def tc(t):
    t=re.sub(r',(?=[A-Z])',', ',t)
    w=[]
    for i,x in enumerate(t.split()):
        def one(y):
            b=re.sub(r"[^A-Z0-9'-]",'',y)
            if b in KEEP: return y
            if y.lower() in LOW and i: return y.lower()
            m=re.match(r"([^A-Za-z]*)([A-Za-z])(.*)",y)
            return m[1]+m[2].upper()+m[3].lower() if m else y
        w.append('/'.join('-'.join(one(z) for z in y.split('-')) if y not in KEEP else y for y in x.split('/')))
    w=' '.join(w)
    for a,b in((r'^Alloc ','Allocation: '),(r'^Perm Impr ','Construction: '),(r'^Permanent Improvement Bridges','Construction: Bridges'),(r'\bSch District','School District'),(r'\bSchool Dist\b','School Districts'),(r'\bDrv\b','Driver'),(r'\bCnty\b','County'),(r'\bInst\b','Institutions'),(r'\bEngr\b','Engineering'),(r'\bAdmin\b','Administration'),(r'\bMgmt\b','Management'),(r'\bProj\b','Project'),(r'\bProg\b','Program')): w=re.sub(a,b,w)
    w=[w]
    return re.sub(r'\s+',' ',' '.join(w)).replace("Schl Dist","School Districts").replace("Virtualsc","VirtualSC").replace("Mcentire","McEntire").replace("Teachsc","TeachSC").replace("Cerdep","CERDEP").replace("Leg Dept -","Legislature:").replace("- the Senate","the Senate").replace("Governor's Off-State","Governor's Office -").replace("Office -","Office:").strip()
AREAS=[('edu','Education'),('health','Health & Social Services'),('safety','Courts & Public Safety'),('roads','Roads & Transportation'),('land','Land, Water & Recreation'),('biz','Business & Regulation'),('culture','Arts, History & Culture'),('gov','Running the Government'),('debt','Debt, Reserves & Local Aid')]
def area(i):
    n=int(re.match(r'\d+',i)[0])
    if n in(8,26,27,28,29,30,52): return 'culture'
    if n<=25 or n==24: return 'edu'
    if 31<=n<=42 or n==101: return 'health'
    if 43<=n<=49 or n in(53,55): return 'land'
    if 57<=n<=67 or n==100: return 'safety'
    if n in(50,51,54) or 70<=n<=81 or n==83: return 'biz'
    if n in(82,84,85,86,87): return 'roads'
    if n in(107,112,113): return 'debt'
    return 'gov'
def lvl(tok,stack,expect):
    if re.fullmatch(r'\d+',tok): return 3
    if len(tok)>1 or tok=='I' and expect!='I': 
        return 1 if tok in ROM else 2
    if tok in ROM and len(tok)==1:
        last=next((g['tok'] for g in reversed(stack) if g['lv']==1),None)
        if expect==tok: return 2
        return 1
    return 2
secs=[];bad=[]
for s in S:
    root={'n':s['name'],'c':[],'lv':0,'tok':''};st=[root];tot=None;lastL=None
    for e in s['ents']:
        if e['k']=='h':
            m=re.match(r'([IVXL]+|[A-Z]|\d+)\. ?(.*)',e['t'])
            if not m: continue
            expect='A' if lastL is None else chr(ord(lastL)+1)
            L=lvl(m[1],st,expect)
            while len(st)>1 and st[-1]['lv']>=L: st.pop()
            if L==1: lastL=None
            if L==2: lastL=m[1]
            g={'n':m[2],'c':[],'lv':L,'tok':m[1]};st[-1]['c'].append(g);st.append(g)
        elif e['t'].startswith('TOTAL'):
            m=re.match(r'TOTAL ([IVXL]+|[A-Z]|\d+)\.(?: |$)',e['t'])
            if m:
                k=next((j for j in range(len(st)-1,0,-1) if st[j]['tok']==m[1]),None)
                if k is None: bad.append((s['id'],'unmatched',e['t']));continue
                g=st[k];del st[k:]
                g['chk']=(e['a'],e['g'],e['f'])
            else: tot=e;del st[1:]
        else:
            x={'n':e['t'],'a':e['a'],'g':e['g'],'f':e['f']}
            if e.get('v'): x['v']=1
            st[-1]['c'].append(x)
    def fin(n,pid):
        o={'n':tc(n['n'])}
        if 'c' in n:
            cs=[fin(c,0) for c in n['c']];cs=[c for c in cs if c]
            if not cs: return None
            o['c']=cs
            for k in 'agf': o[k]=round(sum(c.get(k,0) for c in cs),2)
            if 'chk' in n and (o['a'],o['g'])!=n['chk'][:2]: bad.append((s['id'],o['n'],o['a'],n['chk']))
            if 'chk' in n and abs(o['f']-n['chk'][2])>.02: bad.append((s['id'],'FTE',o['n'],o['f'],n['chk'][2]))
        else:
            if not n['a'] and not n['f']: return None
            o.update({k:n[k] for k in 'agf'})
            if n.get('v'): o['v']=1
        for k in 'gf':
            if not o[k]: del o[k]
        return o
    r=fin(root,0);r['id']=s['id'];r['ar']=area(s['id'])
    if tot and tot['a']!=r['a']: bad.append((s['id'],'DEPT',r['a'],tot['a']))
    secs.append(r)
norm=lambda t:set(re.sub(r"[^a-z ]",' ',t.lower().replace("&",' ')).split())-{'the','of','and','for','on','department','office','commission','south','carolina','sc','state','s','board'}
hits=0
for r in secs:
    a=norm(r['n']);best=max(AG,key=lambda x:len(a&norm(x['t']))/max(1,len(a|norm(x['t']))));sc=len(a&norm(best['t']))/max(1,len(a|norm(best['t'])))
    if sc>=.74 and best.get('d'): r['d']=re.sub(r'<[^>]+>','',best['d']).strip();r['u']=best['u'];hits+=1
R=[];P=[]
for f in(roads2,roads1):
    d=json.load(open(f))['data']['alexandria'][0]['data']['stdout']
    for ln in d.strip().split('\n'):
        x=json.loads(ln);a=x['a']
        if 'OBJECTID' in a: R.append((a,x['g']))
        else: P.append(a)
print('segments',len(R),'unique',len({a['OBJECTID'] for a,_ in R}),'project rows',len(P))
pj={}
for p in P: pj.setdefault(p['RouteLRS'],[]).append(p)
seg=[];used={}
for a,g in sorted(R,key=lambda z:(z[0]['STREET_NAM'],z[0]['ROUTE_LRS'],z[0]['BEG_MILEPO'])):
    ids=[]
    for p in pj.get(a['ROUTE_LRS'],[]):
        if p['SegmentBeg']<a['END_MILEPO'] and p['SegmentEnd']>a['BEG_MILEPO']:
            used[p['ProjectID']]={'n':p['ProjectNam'].strip(),'t':p['ProjectTyp'],'s':p['ProjectAct'],'y':p['CON_Year']}
            if p['ProjectID'] not in ids: ids.append(p['ProjectID'])
    nums=[a[k] for k in('LADD1','LADD2','RADD1','RADD2') if a[k]]
    seg.append([a['OBJECTID'],tc(a['STREET_NAM'] or 'Unnamed road'),{'S-':'S-','US':'US ','SC':'SC ','I-':'I-'}.get(a['ROUTE_TYPE'],a['ROUTE_TYPE']+' ')+str(a['ROUTE_NUMB']),round(a['END_MILEPO']-a['BEG_MILEPO'],3),min(nums) if nums else 0,max(nums) if nums else 0,[[round(x,5),round(y,5)] for x,y in g] if not isinstance(g[0][0],list) else [[round(x,5),round(y,5)] for q in g for x,y in q],ids])
T=sum(r['a'] for r in secs)
json.dump({'total':T,'general':sum(r.get('g',0) for r in secs),'areas':AREAS,'secs':secs,'segs':seg,'proj':used},open(out,'w'),separators=(',',':'))
print('total',T,'directory matches',hits,'projects on map',len(used),'missing desc',[r['n'] for r in secs if 'd' not in r])
print(len(bad),*bad[:40],sep='\n')
