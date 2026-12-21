import re, statistics as st
from collections import Counter
from an import parse, notes, merge_ties
def load(path):
    hdr,data=parse(path); vb=notes(hdr,data['Vocal'])
    seq=merge_ties(vb)   # [sec,on,dur,pitch,tie]  (on is relative stream time; use bar order instead)
    return hdr,vb
def phrases(vb):
    # split into phrases at any full-bar rest or in-bar rest >=2 units
    ph=[];cur=[]
    for sec,t0,items in vb:
        for it in items:
            on,d,p=it[0],it[1],it[2]
            if p is None:
                if (d>=2 or d>=8) and cur: ph.append(cur);cur=[]
                elif cur and d>=2: pass
            else: cur.append((sec,d,p))
        # full-bar rest ends phrase
        if all(i[2] is None for i in items) and cur: ph.append(cur);cur=[]
    if cur: ph.append(cur)
    return ph
for name,path in (('REF','/mnt/user-data/uploads/REF_ABC_SCORE.abc'),('AI','/mnt/user-data/uploads/AI_AGENT_SCORE.abc')):
    hdr,vb=load(path)
    ph=[p for p in phrases(vb) if len(p)>=2]
    L=[len(p) for p in ph]
    span=[max(x[2] for x in p)-min(x[2] for x in p) for p in ph]
    net=[p[-1][2]-p[0][2] for p in ph]
    peakpos=[ [x[2] for x in p].index(max(x[2] for x in p))/(len(p)-1) for p in ph]
    lastlong=sum(1 for p in ph if p[-1][1]>=4)/len(ph)
    firstlong=sum(1 for p in ph if p[0][1]>=4)/len(ph)
    midpeak=sum(1 for q in peakpos if 0.2<=q<=0.8)/len(ph)
    print(f"\n{name}: phrases {len(ph)}  notes/phrase median {st.median(L)} (p10-p90 {sorted(L)[len(L)//10]}-{sorted(L)[9*len(L)//10]})  span median {st.median(span)} semitones")
    print(f"  phrase starts on long note(>=4 units): {firstlong:.0%}   ends on long note: {lastlong:.0%}   peak mid-phrase: {midpeak:.0%}   net rise (end-start) median {st.median(net)}")
    # n-gram novelty on (interval,dur) 6-grams
    seqall=[x for p in ph for x in p]
    ivd=[(b[2]-a[2], a[1]) for a,b in zip(seqall,seqall[1:])]
    for n in (6,10):
        g=[tuple(ivd[i:i+n]) for i in range(len(ivd)-n)]
        c=Counter(g); rep=sum(v for v in c.values() if v>1)/len(g)
        print(f"  {n}-gram (interval,dur): distinct {len(c)}/{len(g)} ; share of positions inside a repeated {n}-gram: {rep:.0%}")
    # sections register (octave-corrected MIDI) 
    occ=[]
    for sec,t0,items in vb:
        for it in items:
            if it[2] is not None:
                if not occ or occ[-1][0]!=sec: occ.append([sec,[]])
                occ[-1][1].append(it[2])
    print("  register by section (median / max, MIDI):  "+"  ".join(f"{s}:{st.median(v):.0f}/{max(v)}" for s,v in occ))
    allp=[p for _,v in occ for p in v]
    print("  overall median",st.median(allp),"= ", ['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'][int(st.median(allp))%12], int(st.median(allp))//12-1, "; top 10% of notes above", sorted(allp)[int(.9*len(allp))])
    tonic = 2 if 'REF' in name else 10
    deg=Counter(((p-tonic)%12) for p in allp)
    print("  semitones above tonic share:",{k:f"{v/len(allp):.0%}" for k,v in sorted(deg.items())})
