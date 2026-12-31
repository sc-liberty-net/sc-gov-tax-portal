"""Parse FY2026-27 Part IA (H.5126, ratified) markdown into a line-item tree and reconcile every total."""
import re,json,sys
src,out=sys.argv[1:3]
m=open(src).read().replace('\\','').replace('**_','@V@').replace('_**','')
cut=m.index('RECAPITULATION')
body,recap=m[:cut],m[cut:]
num=lambda s:int(re.sub(r'[^\d-]','',s.replace('(','-') if s.startswith('(') else s)) if re.search(r'\d',s) else None
fte=lambda s:re.fullmatch(r'\([\d,]*\.\d+\)',s)
money=lambda s:re.fullmatch(r'-?[\d,]+',s) or re.fullmatch(r'\([\d,]+\)',s)
secs=[];cur=None
for ln in body.split('\n'):
    if not ln.startswith('|'): continue
    c=[x.strip() for x in ln.strip()[1:-1].split('|')]
    s=re.fullmatch(r'Sec\. (\S+)',c[0])
    if s:
        if not cur or cur['id']!=s[1]: cur={'id':s[1],'name':c[1],'rows':[]};secs.append(cur)
        continue
    veto=any('@V@' in x for x in c);c=[x.replace('@V@','') for x in c]
    if c[0].startswith('>'): continue
    if cur is None or not any(c) or c[0].startswith('---') or 'TOTAL FUNDS' in c: continue
    cur['rows'].append((['HEAD'] if len(c)==2 else [])+c[1:]+['']*(4-len(c))+(['VETO'] if veto else []))
warn=[]
for s in secs:
    ents=[];last=None
    for r in s['rows']:
        v='VETO' in r;hd=r[0]=='HEAD';r=[x for x in r if x not in('VETO','HEAD')]
        t,a,b=(r+['','',''])[:3]
        if hd and t: ents.append({'k':'h','t':t});last=None;continue
        am=money(a) or money(b)
        if am: last={'k':'v','t':t,'a':num(a) if money(a) else 0,'g':num(b) if money(b) else 0,'f':0.0,**({'v':1} if v else {})};ents.append(last)
        elif fte(a) or fte(b):
            if t.endswith('POSITIONS') and last is None: last={'k':'v','t':t,'a':0,'g':0,'f':0.0};ents.append(last)
            if last is None: warn.append((s['id'],'orphan fte',r));continue
            if t: last['t']+=' '+t
            if fte(a): last['f']+=float(re.sub('[(),]','',a))
        elif t and re.match(r'(NEW|UN)?CLASSIFIED POS|NEW POSITIONS',t): last={'k':'v','t':t,'a':0,'g':0,'f':0.0};ents.append(last)
        elif t:
            if last: last['t']+=' '+t
            else: ents.append({'k':'h','t':t})
    s['ents']=ents
json.dump(secs,open(out,'w'))
print(len(secs),'sections')
rc=[]
for ln in recap.split('\n'):
    if not ln.startswith('|'): continue
    c=[x.strip() for x in ln.strip()[1:-1].split('|')]
    if len(c)>=4 and re.fullmatch(r'\d+[A-Z]?',c[0]): rc.append([c[0],c[1],num(c[2]) or 0,num(c[3]) or 0])
    elif rc and len(c)>1 and c[1] and 'GRAND' not in c[1] and not (len(c)>2 and c[2]): rc[-1][1]+=' '+c[1]
    if 'GRAND TOTAL' in c: break
R={r[0]:r for r in rc}
tot=0;bad=0
for s in secs:
    leaf=sum(e['a'] for e in s['ents'] if e['k']=='v' and not e['t'].startswith('TOTAL'))
    gl=sum(e['g'] for e in s['ents'] if e['k']=='v' and not e['t'].startswith('TOTAL'))
    tot+=leaf;r=R.get(s['id'])
    if not r or r[2]!=leaf or r[3]!=gl: bad+=1;print('MISMATCH',s['id'],s['name'],leaf,gl,r)
print('lines',sum(e['k']=='v' and not e['t'].startswith('TOTAL') for s in secs for e in s['ents']),'sum',tot,'bad',bad,'missing',set(R)-{s['id'] for s in secs},warn[:10])
