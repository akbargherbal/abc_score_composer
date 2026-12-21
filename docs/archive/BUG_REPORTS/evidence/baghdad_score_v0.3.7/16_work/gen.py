import json,re,sys
# ---- vocal lines: 4 bars each ----
L={}
L['intro.L1']=["1:1 2:1 b3:2","4:1 b3:1 2:1 b3:1","5:1 (4:.5 b3:.5) 4:1 b3:1","b3:.5 2:.5 b3:2 r:1"]
L['intro.L2']=["b3:1 4:1 5:1 4:1","b3:1 4:1 b3:1 2:1","b3:1 (2:.5 b3:.5) 2:1 1:1","2:.5 1:.5 1:2 r:1"]
L['verse_1.L1']=["1:1 2:1 b3:2","4:1 b3:1 2:1 b3:1","5:1 (4:.5 b3:.5) 4:1 b3:1","b3:.5 2:.5 2:2 r:1"]
L['verse_1.L2']=["b3:1 4:1 5:1 4:1","b3:1 4:1 b3:1 2:1","b3:1 (2:.5 b3:.5) 2:1 1:1","(2:.5 b3:.5) 2:.5 1:1.5 r:1"]
L['verse_1.L3']=["5:1 4:1 b3:2","4:1 5:1 b6:1 5:1","5:1 4:1 (5:.5 4:.5) b3:1","b3:.5 4:.5 5:2 r:1"]
L['verse_1.L4']=["5:1 b6:1 5:1 4:1","b3:1 4:1 5:1 4:1","b3:1 (2:.5 b3:.5) 2:1 1:1","2:.5 1:.5 1:2 r:1"]
L['verse_1.L5']=["5:1 5:1 b6:2","5:1 4:1 5:1 b6:1","b7:1 b6:1 5:1 4:1","5:.5 b6:.5 5:2 r:1"]
L['verse_1.L6']=["b6:1 5:1 4:2","5:1 4:1 b3:1 4:1","b3:1 (2:.5 b3:.5) 2:1 b3:1","2:.5 1:.5 1:2 r:1"]
L['verse_1.L7']=["5:1 5:1 b6:2","5:1 4:1 5:1 b6:1","b7:1 b6:1 (5:.5 4:.5) 5:1","b6:.5 5:.5 4:2 r:1"]
L['verse_1.L8']=["5:1 4:1 b3:2","4:1 b3:1 (2:.5 b3:.5) 4:1","5:1 4:1 b3:1 2:1","b3:.5 4:.5 5:2 r:1"]
L['chorus.L1']=["5:1 b7:1 1+:2","2+:1 1+:1 b7:1 1+:1","2+:1 (b3+:.5 2+:.5) 1+:1 b7:1","b7:.5 b6:.5 5:2 r:1"]
L['chorus.L2']=["b6:1 b7:1 1+:1 b7:1","b6:1 b7:1 1+:1 2+:1","b3+:1 4+:1 (b3+:.5 2+:.5) 1+:1","b7:.5 b6:.5 5:2 r:1"]
L['verse_2.L1']=["5:1 5:1 4:1 b3:1","4:1 5:1 b6:1 5:1","4:1 (b3:.5 2:.5) b3:1 4:1","b3:.5 2:.5 b3:1 2:1 r:1"]
L['verse_2.L2']=["b3:1 4:1 5:2","b6:1 5:1 4:2","b3:1 (2:.5 b3:.5) 4:2","2:.5 1:.5 1:2 r:1"]
L['verse_2.L3']=["5:1 5:1 b6:2","5:1 b6:1 b7:1 b6:1","5:1 (b6:.5 5:.5) 4:1 b3:1","4:.5 5:.5 b6:2 r:1"]
L['verse_2.L4']=["5:1 4:1 b3:2","4:1 5:1 4:1 b3:1","2:1 (b3:.5 2:.5) 1:1 2:1","b3:.5 2:.5 1:2 r:1"]
L['verse_2.L5']=["1+:1 b7:1 b6:2","5:1 b6:1 b7:1 1+:1","2+:1 1+:1 (b7:.5 b6:.5) 5:1","b6:.5 5:.5 4:2 r:1"]
L['verse_2.L6']=["b7:1 b6:1 5:1 4:1","5:1 4:1 b3:1 4:1","b3:1 (2:.5 b3:.5) 2:1 b3:1","(2:.5 b3:.5) 2:.5 1:1.5 r:1"]
L['verse_2.L7']=["5:1 5:1 b6:2","b7:1 b6:1 5:2","4:1 5:1 b6:2","5:.5 4:.5 b3:2 r:1"]
L['verse_2.L8']=["b6:1 5:1 4:1 b3:1","4:1 5:1 b6:1 5:1","4:1 b3:1 2:1 b3:1","4:.5 b3:.5 4:1 5:1 r:1"]
L['chorus_2.L1']=L['chorus.L1']
L['chorus_2.L2']=["b6:1 b7:1 1+:1 b7:1","b6:1 b7:1 1+:1 2+:1","b3+:1 2+:1 1+:1.5 b7:.5","b6:.5 5:1 1:1.5 r:1"]
L['outro.L1']=["5-:1 5-:1 b6-:2","b7-:1 b6-:1 5-:2","4-:1 5-:1 b6-:2","5-:.5 4-:.5 b3-:2 r:1"]
L['outro.L2']=["b6-:1 5-:1 4-:1 b3-:1","4-:1 5-:1 b6-:1 5-:1","4-:1 b3-:1 2-:1 b3-:1","4-:.5 b3-:.5 2-:.5 1-:1.5 r:1"]
# ---- validate ----
from fractions import Fraction as F
scan={l['id']:l['syllable_count'] for l in json.load(open('lyrics_scan.json'))['lines']}
def parse(bar):
    groups=0; total=F(0); ing=False
    for tok in bar.replace('(',' ( ').replace(')',' ) ').split():
        if tok=='(': ing=True; groups+=1; continue
        if tok==')': ing=False; continue
        d=tok.split(':')[1]
        total+=F(d) if '/' in d else F(d).limit_denominator(64)
        if not ing and not tok.startswith('r:'): groups+=1
    return groups,total
bad=0
for k,bars in L.items():
    assert len(bars)==4,k
    g=0
    for i,b in enumerate(bars):
        gg,t=parse(b); g+=gg
        if t!=4: print('BAR SUM',k,i+1,t); bad+=1
    if g!=scan[k]: print('SYL',k,g,'!=',scan[k]); bad+=1
print('bad',bad)
json.dump({k:' '.join(v) for k,v in L.items()},open('lines.json','w'),ensure_ascii=False,indent=1)
json.dump(L,open('lines_bars.json','w'),ensure_ascii=False)
