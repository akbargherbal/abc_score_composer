import json,subprocess,sys
SKILL='/mnt/skills/plugins/abc-score-writer'
LB=json.load(open('lines_bars.json'))
sk=json.load(open('blueprint_skeleton.json'))
def groups(bar):
    g=0;ing=False
    for tok in bar.replace('(',' ( ').replace(')',' ) ').split():
        if tok=='(':ing=True;g+=1;continue
        if tok==')':ing=False;continue
        if not ing and not tok.startswith('r:'):g+=1
    return g
for sec in sk['sections']:
    sid=sec['id']; ids=sorted([k for k in LB if k.split('.')[0]==sid],key=lambda k:int(k.split('.L')[1]))
    refs=[]
    for k in ids:
        pos=1
        for b in LB[k]:
            n=groups(b); refs.append(f'@{k}:{pos}-{pos+n-1}'); pos+=n
        if len(LB[k])==3: refs.append('')
    assert len(refs)==len(sec['bars']),(sid,len(refs))
    for b,r in zip(sec['bars'],refs): b['syl']=r
json.dump(sk,open('blueprint_skeleton.json','w'),ensure_ascii=False,indent=1)
subprocess.run(['python3',SKILL+'/scripts/author_fill.py','--skeleton','blueprint_skeleton.json','--lines','lines.json','--out','fill.json','--derive-syl','--intake','intake.json'],check=True)
f=json.load(open('fill.json'))
f['meta']={"vocal_range":[48,91]}
ANS=["b3:1 2:.5 1:.5 2:1 1:1","4:1 b3:1 2:1 1:1","5:1 4:.5 b3:.5 2:2","2:.5 b3:.5 4:1 b3:1 1:1","b3:.5 4:.5 5:1 4:1 b3:1","4:1 b3:.5 2:.5 b3:1 1:1"]
UP="5:1 b6:1 b7:1 1+:1"
CH_UP="b6:1 b7:1 1+:1 2+:1"
DR=["1-:4","1-:.5 1-:.5 1-:.5 1-:.5 1-:2","b6-:.5 b6-:.5 b6-:.5 b6-:.5 b6-:2"]
ai=0
for sid,rows in f['fill'].items():
    for i,row in enumerate(rows):
        pos=i%4; ln=i//4; ajuz=ln%2==1
        voc_rest = row[0]=='rest'
        if sid in('chorus','chorus_2'):
            if voc_rest: row[1]=CH_UP
            elif pos==3: row[1]="r:3 b3:.5 1:.5" if ajuz else "r:3 2:.5 b3:.5"
            else: row[1]=DR[pos]
        else:
            if voc_rest:
                row[1]= UP if (sid=='verse_1' and ln==7) else ANS[ai%len(ANS)]; ai+=1
            elif pos==3: row[1]="r:3 b3:.5 1:.5" if ajuz else "r:3 2:.5 b3:.5"
            else: row[1]='rest'
json.dump(f,open('fill.json','w'),ensure_ascii=False,indent=1)
