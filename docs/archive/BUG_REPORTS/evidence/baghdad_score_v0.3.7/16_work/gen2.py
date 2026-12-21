import json,re,itertools
from fractions import Fraction as F
SEM={'1':0,'2':2,'b3':3,'4':5,'5':7,'b6':8,'b7':10}
NAME={v:k for k,v in SEM.items()}
SCALE=[0,2,3,5,7,8,10]
def pitch(tok):
    m=re.match(r'([b#]?\d)([+-]*)$',tok); d,o=m.groups()
    return SEM[d]+12*(o.count('+')-o.count('-'))
def tok(p):
    o,s=divmod(p,12); n=NAME[s]
    return n+('+'*o if o>0 else '-'*(-o))
def step(p,k):
    o,s=divmod(p,12); i=SCALE.index(s)+k
    o2,i2=divmod(i,7); return SCALE[i2]+12*(o+o2)
# lines: id -> (bars of pitch lists, answer_bar?)
P={}
def line(i,bars,ans=False): P[i]=(bars,ans)
S=lambda s:s.split()
line('intro.L1',[S('1 2 b3'),S('4 b3 2 b3'),S('5 4 4 b3'),S('b3 2 b3')])
line('intro.L2',[S('b3 4 5 4 b3'),S('4 b3 2 b3 2'),S('b3 2 b3 2 1')],True)
line('verse_1.L1',[S('1 2 b3'),S('4 b3 2 b3'),S('5 4 4 b3'),S('b3 2 2')])
line('verse_1.L2',[S('b3 4 5 4 b3'),S('4 b3 2 b3 2'),S('2 b3 2 1 1')],True)
line('verse_1.L3',[S('5 4 b3'),S('4 5 b6 5'),S('5 4 5 b3'),S('b3 4 5')])
line('verse_1.L4',[S('5 b6 5 4 b3'),S('4 5 4 b3 2'),S('b3 2 b3 2 1')],True)
line('verse_1.L5',[S('5 5 b6'),S('5 4 5 b6'),S('b7 b6 5 4'),S('5 b6 5')])
line('verse_1.L6',[S('b6 5 4 5 4'),S('b3 4 b3 2 b3'),S('2 b3 2 1')],True)
line('verse_1.L7',[S('5 5 b6'),S('5 4 5 b6'),S('b7 b6 5 5'),S('b6 5 4')])
line('verse_1.L8',[S('5 4 b3 2 b3'),S('4 b3 2 b3 4'),S('b3 4 5 5')],True)
line('chorus.L1',[S('5 b7 1+'),S('2+ 1+ b7 1+'),S('2+ b3+ 1+ b7'),S('b7 b6 5')])
line('chorus.L2',[S('b6 b7 1+ b7 1+'),S('b6 b7 1+ 2+ b3+'),S('4+ b3+ 2+ 1+ b7')],True)
line('verse_2.L1',[S('5 5 4 b3'),S('4 5 b6 5'),S('4 b3 b3 4'),S('b3 2 b3 2')])
line('verse_2.L2',[S('b3 4 5 b6'),S('5 4 b3 4'),S('b3 2 2 1')],True)
line('verse_2.L3',[S('5 5 b6'),S('5 b6 b7 b6'),S('5 b6 4 b3'),S('4 5 b6')])
line('verse_2.L4',[S('5 4 b3 4 5'),S('4 b3 2 b3 2'),S('2 b3 2 1')],True)
line('verse_2.L5',[S('1+ b7 b6'),S('5 b6 b7 1+'),S('2+ 1+ b7 b6'),S('b6 5 4')])
line('verse_2.L6',[S('b7 b6 5 4 5'),S('4 b3 4 5 4'),S('b3 2 b3 2 1')],True)
line('verse_2.L7',[S('5 5 b6'),S('b7 b6 5'),S('4 5 b6'),S('5 4 b3')])
line('verse_2.L8',[S('b6 5 4 b3'),S('4 5 b6 5'),S('4 b3 2 b3'),S('4 b3 4 5')])
line('chorus_2.L1',None)
line('chorus_2.L2',[S('b6 b7 1+ b7 1+'),S('b6 b7 1+ 2+ b3+'),S('b3+ 2+ 1+ 5 1')],True)
line('outro.L1',[S('5- 5- b6- b7-'),S('b6- 5- 4- 5-'),S('b6- 5- 4- b3-')],True)
line('outro.L2',[S('b6- 5- 4- b3-'),S('4- 5- b6- 5-'),S('4- b3- 2- b3-'),S('4- b3- 2- 1-')])
# rhythm palettes
R={3:[(1,1,2),(2,1,1),(1,2,1),(1.5,.5,2),(.5,1.5,2),(2,.5,1.5),(1,.5,2.5),(.5,.5,3)],
4:[(1,1,1,1),(1.5,.5,1,1),(.5,.5,1,2),(1,.5,.5,2),(2,1,.5,.5),(1,1,.5,1.5),(.5,1,.5,2),(1,1.5,.5,1),(.5,.5,2,1),(1.5,.5,.5,1.5),(1,.5,1.5,1),(.5,1.5,1,1),(2,.5,.5,1)],
5:[(1,1,1,.5,.5),(.5,.5,1,1,1),(1,.5,.5,1,1),(1.5,.5,.5,.5,1),(.5,1,.5,1,1),(1,1,.5,.5,1),(1,.5,1,.5,1),(.5,.5,.5,.5,2),(2,.5,.5,.5,.5),(.5,.5,1,.5,1.5),(1.5,.5,1,.5,.5),(.5,1,1,.5,1),(1,.5,.5,.5,1.5)]}
RF={3:[(.5,.5,2),(1,.5,1.5),(.5,1,1.5),(1,1,1),(.5,.5,2)],   # sadr final: sum 3 then r:1
4:[(.5,.5,1,1),(.5,.5,.5,1.5),(1,.5,.5,1),(.5,1,.5,1)],
5:[]}
RA={4:[(1,.5,.5,2),(.5,.5,1,2),(1,1,.5,1.5),(.5,1,.5,2)],5:[(.5,.5,.5,.5,2),(1,.5,.5,.5,1.5),(.5,1,.5,.5,1.5),(1,.5,.5,1,1),(1,1,.5,.5,1)],3:[(1,1,2)]}
cnt={}
def pick(table,n,offs=0):
    lst=table[n]
    c=cnt.get((id(table),n),offs); cnt[(id(table),n)]=c+1
    return lst[c%len(lst)]
def fmt(x): 
    return ('%g'%x)
order=list(P.keys())
OUT={}  # line -> list of bar strings
RHY={}  # (line,barindex)->rhythm tuple
for lid in order:
    bars,ans=P[lid]
    if bars is None: continue
    sadr=int(lid.split('.L')[1])%2==1
    res=[]
    for bi,b in enumerate(bars):
        n=len(b); last=(bi==len(bars)-1)
        if last and not ans: rh=pick(RF,n); tr=True       # sung final with trailing rest
        elif last and ans: rh=pick(RA,n); tr=False
        else: rh=pick(R,n,bi); tr=False
        RHY[(lid,bi)]=rh
        res.append((b,rh,tr))
    OUT[lid]=res
# cell returns: verse_1 head = intro head rhythm
for bi in range(3): 
    b,_,tr=OUT['verse_1.L1'][bi]; OUT['verse_1.L1'][bi]=(b,OUT['intro.L1'][bi][1],tr)
for bi in range(2):
    b,_,tr=OUT['verse_1.L2'][bi]; OUT['verse_1.L2'][bi]=(b,OUT['intro.L2'][bi][1],tr)
for bi in range(2):
    b,_,tr=OUT['chorus_2.L2'][bi]; OUT['chorus_2.L2'][bi]=(b,OUT['chorus.L2'][bi][1],tr)
# ornaments
ORN=set()
def orn_ok(lid,bi,ni,p,d):
    return d>=1.5
def render(lid,res,orn_budget):
    out=[]
    for bi,(b,rh,tr) in enumerate(res):
        toks=[];  
        for ni,(t,d) in enumerate(zip(b,rh)):
            p=pitch(t)
            if d>=1.5 and (lid,bi,ni) in ORN:
                q=step(p,-1) if p>52 else step(p,1)
                toks.append('(%s:%s %s:.25 %s:.25)'%(t,fmt(d-.5),tok(q),t))
            elif d>=2 and (lid,bi,ni) in ORN2:
                q=step(p,-1) if p>52 else step(p,1)
                toks.append('(%s:%s %s:.5 %s:%s)'%(t,fmt(d-1.5),tok(q),t,'1')) if d-1.5>0 else toks.append('%s:%s'%(t,fmt(d)))
            else: toks.append('%s:%s'%(t,fmt(d)))
        if tr: toks.append('r:1')
        out.append(' '.join(toks))
    return out
ORN2=set()
import sys
rate=float(sys.argv[1]) if len(sys.argv)>1 else 1.0
# choose ornament sites: every note with d>=1.5 gets ornament
for lid,res in OUT.items():
    for bi,(b,rh,tr) in enumerate(res):
        for ni,d in enumerate(rh):
            if d>=2: ORN.add((lid,bi,ni))
LB={}
for lid,res in OUT.items(): LB[lid]=render(lid,res,0)
LB['chorus_2.L1']=LB['chorus.L1']
# chorus_2.L1 follows chorus.L1 exactly
json.dump({k:' '.join(v) for k,v in LB.items()},open('lines.json','w'),ensure_ascii=False,indent=1)
json.dump(LB,open('lines_bars.json','w'),ensure_ascii=False)
# validate
scan={l['id']:l['syllable_count'] for l in json.load(open('lyrics_scan.json'))['lines']}
def parse(bar):
    g=0;t=F(0);ing=False;notes=0
    for tk in bar.replace('(',' ( ').replace(')',' ) ').split():
        if tk=='(':ing=True;g+=1;continue
        if tk==')':ing=False;continue
        d=tk.split(':')[1]; t+=F(d).limit_denominator(64)
        if not tk.startswith('r:'): notes+=1
        if not ing and not tk.startswith('r:'):g+=1
    return g,t,notes
bad=0;tn=0
for k,bars in LB.items():
    g=0
    for i,b in enumerate(bars):
        gg,t,nn=parse(b);g+=gg;tn+=nn
        if t!=4:print('SUM',k,i+1,t);bad+=1
    if g!=scan[k]:print('SYL',k,g,scan[k]);bad+=1
print('bad',bad,'notes',tn,'rate',round(tn/342,3))
