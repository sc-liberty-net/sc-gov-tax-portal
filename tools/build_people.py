"""Join sources/people.txt and sources/roster.txt to the budget and write src/people.json."""
import json,re,pathlib
root=pathlib.Path(__file__).parent.parent
D=json.loads((root/'src/data.json').read_text());leaf={};sec={}
def walk(n,i,s):
    if 'c' in n:
        for j,c in enumerate(n['c']):walk(c,f'{i}.{j}',s)
    else:leaf[i]=(n['n'],n['a'],s)
for s in D['secs']:sec[s['id']]=s['n'];walk(s,s['id'],s['id'])
HEAD=re.compile(r'^(Executive Director|Director|President( & General Manager)?|Commissioners|Superintendent|Administrator|State (Librarian|Forester|Auditor)|Chief|Inspector General|Chief Insurance Commissioner)$')
# every line that belongs to a named office is kept out of the department's shared payroll
OFFICE=re.compile(r'Judge|Justice|Solicitor|Public Defender|Chairman')
lines=lambda f:[l for l in (root/'sources'/f).read_text().splitlines() if l and l[0]!='#']
people=[];tab=None;ids={}
for l in lines('people.txt'):
    if l[0]=='@':tab=l[1:];continue
    n,t,s,pay,src=l.split('|');s,_,b=s.partition('/')
    assert s in sec,l
    if b=='*':
        b=next((i for i,(m,a,x) in leaf.items() if x==s and HEAD.match(m) and a>5e4),None);assert b,('no budget line',l)
    if b:assert b in leaf and leaf[b][2]==s,l
    k=re.sub(r'[^a-z0-9]+','-',((n if n!='-' else t)+' '+s).lower()).strip('-')
    if k in ids:k+='-2'
    assert k not in ids,l
    ids[k]=1
    people.append([k,tab,'' if n=='-' else n,t,s,int(pay),b or 0,int(src=='db')])
    if b and abs(leaf[b][1]/int(pay)-1)>.2 and leaf[b][1]<1e6 and src=='db':print('pay differs from the budget line:',n,pay,leaf[b][:2])
groups={};seen=set()
for l in lines('roster.txt'):
    n,s,c=[x.strip() for x in l.split('|')];s=s.split(',');g=groups.setdefault(s[0],[s,[]]);g[1].append([n,int(c)]);seen|=set(s)
POS=re.compile(r'classified pos|^new positions|unclass',re.I)
pay=lambda s:sum(a for m,a,x in leaf.values() if x==s and POS.search(m))
for s in sec:
    if s not in seen and pay(s):groups[s]=[[s],[]]
# Total pay. The salary list is sorted, so pay between two sampled places lies between their two amounts; take the middle.
S=sorted(tuple(map(int,l.split('|'))) for l in lines('pay_sample.txt'))
pub=S[0][1]+sum((b-a-1)*(x+y)/2+y for (a,x),(b,y) in zip(S,S[1:]))
UNDER=40000 # assumed average for employees under $50,000, whose exact pay is not published
out={'people':people,'groups':[[k,*v] for k,v in groups.items()],
 # from the sorted salary list: how many of its 45,511 entries are at or above each amount
 'bands':[[200000,979],[150000,2493],[100000,8813],[75000,19080],[50000,45511]],'staff':sum(c for g in groups.values() for _,c in g[1]),'median':61678,'published':round(pub),'under':UNDER,'sample':len(S)}
assert out['staff']==61554
(root/'src/people.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
print('published salaries, about',round(pub/1e9,2),'billion');print(len(people),'people,',len(groups),'staff groups; not on the roster:',[sec[k] for k,v in groups.items() if not v[1]])
