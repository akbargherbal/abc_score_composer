import json,re
sk=json.load(open('blueprint_skeleton.json'))
# pitches: one token per syllable; commas = melisma
P={}
def p(i,s): P[i]=[t.split(',') for t in s.split()]
p('intro.L1','4 4 5 b6 b6 5 4,b3 b3 4 b3 b2 b3 4,5,4 b3')
p('intro.L2','4 5,4 b3 4 b3 b2 b3 4,5 4 b3 b2 b3,b2 b3')
p('verse_1.L1','1 1 b3 4 4 5 4,b3 b3 4 b3 b2 b3 4,5,4 b3')
p('verse_1.L2','4 5,4 b3 4 b3 b2 1 b2,b3 b2 1 b7- b2,1,b7- 1')
p('verse_1.L3','b3 4,5 5 5 4 b3 4 5,b6 5 4 4 5 b6,5,4 5')
p('verse_1.L4','5 b6 5 4,5 4 b3 4 5 4 b3 b2 b3 4,b3 b2,b3,b2 1')
p('verse_1.L5','1 b3 4 5 5 4 5,4 b3 4 4 5 b6 5,4 4')
p('verse_1.L6','b3 4 5 5,b6 5 b7,b6 5 4 5,4 b3 b2 b3 4,b3 b2 1')
p('verse_1.L7','1 1 b2 b3 4 b3 b2 b3 4,5 4 b3 4 b3 b2')
p('verse_1.L8','b7- 1 b2,b3 b2 b3 4 b3 b2 b3,4 b3 b2 b2,b3,b2 1 1')
p('verse_2.L1','4 5 5 b6,5 5 4 5 5,b6 b7 b6,5 4 5 b6,b7 5')
p('verse_2.L2','5 b6,b7 b6 5 4 5 b6 5 4 5,4 b3 4,b3,b2 4')
p('verse_2.L3','5 5,b6 b7 b7 1+ b7 b6 b7 1+,b7 b6 5 b6 b7,b6 5')
p('verse_2.L4','b6 b7,1+ b7 b6 5 4 5 b6 b7,b6 5 4 b3 4,5,4 4')
p('verse_2.L5','5 b6 b7 1+ 1+ b7 1+ b7 b6,b7 b6 5 b6 1+,b7 b6')
p('verse_2.L6','b7 1+ b7,b6 5 b6 b7,b6 5 4 b3 4,5 4 b3,4 4')
p('verse_2.L7','4 4 5,b6 5 b6 b7 b6 5 4 5 b6 b7 1+ b7,b6 5 5')
p('verse_2.L8','5 b6,5 4 b3 4 5 4,b3 b2 b3 4,b3 b2 b2,b3,b2,1')
p('verse_3.L1','5 5,b6 b7 1+ b7,1+ 1+ b6 b7 1+ b7 b6,b7 b6 5')
p('verse_3.L2','4 5 b6,b7 b6 b7 1+,b7 b6 b7 b6 5 4 5,b6 5,4 5')
p('verse_3.L3','b7 1+ b7 b6 5,b6 b7 b6 b7 1+,b7 b6 5 b6 b7,b6 5')
p('verse_3.L4','4 5 b6 5 4 5 b6 b7,1+ b7 b6 5 5,4 b3 4 4')
p('verse_3.L5','5 b6 b7 b7 1+ 1+ b7 1+ b7 b6 b7 1+ 1+,b7 b6,b7 1+')
p('verse_3.L6','5 5 b7 1+ 1+ b7 b6 b7 1+ 1+ 1+,b7 b7 1+ 1+ b7 b3+,b2+,1+,b7')
p('verse_3.L7','b6,b7 b7 b6 5 4 5 b6,5 5 4 5,b6,5 5')
p('verse_3.L8','5 b6 5 4,5 4 b3 4 5 4 b3 4,5 b3 b2')
p('outro.L1','1,b2 1 b7- 1 b2 1 b7- b2,1 b2 b7-,1 1')
p('outro.L2','1 b2 b3 b2,b3 b2 1 b7- 1 b2 1 b7- 1,b2,1 1')
LONG=re.compile('[اوى]$|ي[ًٌٍَُِْ]*$|آ')
syl={l['id']:l['syllables'] for l in json.load(open('lyrics_scan.json'))['lines']}
def bare(s): return re.sub('[\u064b-\u0652]','',s)
def heavy(s):
    b=bare(s); return 2 if (len(b)>1) else 1
SC=['1-','b2-','b3-','4-','5-','b6-','b7-','1','b2','b3','4','5','b6','b7','1+','b2+']
added=0
for l in json.load(open('lyrics_scan.json'))['lines']:
    k=0
    for s,ps in zip(l['syllables'],P[l['id']]):
        if added<125 and k<6 and len(ps)==1 and len(re.sub('[\u064b-\u0652]','',s))>1:
            i=SC.index(ps[0]); ps.append(SC[i+1] if i<SC.index('b6') else SC[i-1]); added+=1; k+=1
# bars owned by each line
own={}
for si,sec in enumerate(sk['sections']):
    for bi,b in enumerate(sec['bars']):
        m=re.findall(r'@([a-z0-9_]+\.L\d+)',b.get('syl') or '')
        if m: own.setdefault(m[0],[]).append((sec['id'],bi))
def fmt(x): return ('%g'%x)
def mel(ps,d):
    n=len(ps)
    if n==1: return f'{ps[0]}:{fmt(d)}'
    q=0.25 if d<n*0.5 else 0.5
    parts=[q]*(n-1)+[d-q*(n-1)]
    return '('+' '.join(f'{a}:{fmt(x)}' for a,x in zip(ps,parts))+')'
def durations(ws,total):
    # half-beat units, weighted, longest absorbs
    u=int(total*2); d=[1]*len(ws)
    for _ in range(u-len(ws)):
        i=max(range(len(ws)),key=lambda k:(ws[k]/d[k],k)); d[i]+=1
    return [x/2 for x in d]
V={}
for lid,bars in own.items():
    s=syl[lid]; ps=P[lid]; assert len(s)==len(ps),(lid,len(s),len(ps))
    nb=len(bars); n=len(s); head=n-1; k=nb-1
    sizes=[head//k+(1 if i<head%k else 0) for i in range(k)]
    j=0
    for i,sz in enumerate(sizes):
        w=[heavy(s[j+t])+len(ps[j+t])-1 for t in range(sz)]
        rest=1 if i==1 else 0
        if i==k-1: w[-1]+=1
        d=durations(w,4-rest)
        v=' '.join(mel(ps[j+t],d[t]) for t in range(sz))
        if rest: v+=' r:1'
        V[bars[i]]=(v,f'@{lid}:{j+1}-{j+sz}'); j+=sz
    V[bars[-1]]=(mel(ps[-1],2 if lid=='outro.L2' else 3)+(' r:2' if lid=='outro.L2' else ' r:1'),f'@{lid}:{n}-{n}')
# oud / guitar line
RIFF=['1-:.5 1-:.25 1-:.25 b2-:.5 1-:.5 b3-:.5 b2-:.5 1-:1','1-:.5 1-:.25 1-:.25 4-:.5 b3-:.5 b2-:.5 1-:.5 b7--:1']
ANS=['r:1 1:.25 b2:.25 b3:.5 b2:.5 1:.5 b7-:1','r:1 5:.5 4:.25 b3:.25 4:.5 b3:.5 b2:1','r:1 4:.25 5:.25 b6:.5 5:.5 4:.5 5:1','r:1 1+:.5 b7:.25 b6:.25 b7:.5 b6:.5 5:1']
INTR=['1:1 b2:.25 1:.25 b7-:.5 1:2','4:.5 b3:.5 b2:.25 b3:.25 b2:.5 1:2']
fill={}
for sec in sk['sections']:
    rows=[];sid=sec['id'];free=0;cnt=0
    for bi,b in enumerate(sec['bars']):
        key=(sid,bi)
        if key in V:
            v,y=V[key]; lid=y[1:].split(':')[0]; last=own[lid][-1]==key; L=int(lid.split('L')[1])
            if last: ins=ANS[{'intro':0,'outro':0,'verse_1':(L//2)%2,'verse_2':2+L%2,'verse_3':3-L%2}[sid]]
            elif sid in('verse_2','verse_3'): ins=RIFF[(bi//2)%2]
            elif sid=='verse_1': ins='1-:2 b2-:2' if bi%2 else '1-:2 5-:2'
            else: ins='rest'
            rows.append({'voc':v,'ins':ins,'syl':y})
        else:
            free+=1
            ins=INTR[free%2] if sid in('intro','outro') else ANS[free%4].replace('r:1','1:1') if free%2 else RIFF[free%2]
            if sid=='outro' and bi==len(sec['bars'])-1: ins='b2:1 1:3'
            rows.append({'voc':'rest','ins':ins,'syl':''})
    fill[sid]=rows
json.dump({'meta':{},'fill':fill},open('fill.json','w'),ensure_ascii=False)
