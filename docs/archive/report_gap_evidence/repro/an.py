import re, sys, json, statistics as st
from collections import Counter, defaultdict
def parse(path):
    txt=open(path,encoding='utf8').read().replace('\r','')
    lines=txt.split('\n')
    hdr={}; sec='?'; cur=None
    data={'Vocal':[], 'Ins':[]}  # list of (section, bar_tokens list) per bar
    sig=None; tonic=None
    for ln in lines:
        if ln.startswith('K:'):
            hdr['K']=ln[2:].strip()
        elif ln.startswith('Q:'): hdr['bpm']=int(re.search(r'=(\d+)',ln).group(1))
        elif ln.startswith('% '): sec=ln[2:].strip()
        elif ln.startswith('V:'):
            m=re.match(r'V:\s*(\w+)',ln)
            if m and m.group(1) in data: cur=m.group(1)
        elif cur and ln and not re.match(r'^[A-Z]:',ln):
            data[cur].append((sec,ln))
    return hdr,data
KEYSIG={'Dm':{'B':-1},'Bb':{'B':-1,'E':-1}}
BASE={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def notes(hdr,lines):
    sig=KEYSIG[hdr['K']]
    out=[]; t=0; bars=[]  # bars: list of (sec,start,[(on,dur,midi or None)])
    for sec,ln in lines:
        for barstr in re.split(r'\|',ln):
            barstr=barstr.strip()
            if not barstr: continue
            acc={}; items=[]; pos=0
            # multi-bar rest
            for m in re.finditer(r"(\^{1,2}|_{1,2}|=)?([A-Ga-gzZ])([,']*)(\d*)(-?)",barstr):
                a,l,o,d,tie=m.groups()
                if l=='Z':
                    n=int(d) if d else 1
                    bars.append((sec,t,[(t,16,None)]))
                    t+=16
                    for _ in range(n-1):
                        bars.append((sec,t,[(t,16,None)])); t+=16
                    items=None; continue
                dur=int(d) if d else 1
                if l=='z': items.append((t+pos,dur,None,False)); pos+=dur; continue
                L=l.upper(); base=BASE[L]+12*(6 if l.islower() else 5)
                base+=12*o.count("'")-12*o.count(',')
                if a: acc[L]={'^':1,'^^':2,'_':-1,'__':-2,'=':0}[a]
                alt=acc.get(L,sig.get(L,0))
                items.append((t+pos,dur,base+alt,tie=='-')); pos+=dur
            if items is not None:
                bars.append((sec,t,items)); t+=pos if pos else 16
    return bars
def merge_ties(bars):
    flat=[]
    for sec,t0,items in bars:
        for on,d,p,tie in [(i+(False,))[:4] if len(i)==3 else i for i in items]:
            flat.append([sec,on,d,p,tie])
    res=[]
    for e in flat:
        if res and res[-1][4] and res[-1][3]==e[3] and e[3] is not None:
            res[-1][2]+=e[2]; res[-1][4]=e[4]
        else: res.append(e)
    return res
def analyse(path,name):
    hdr,data=parse(path)
    bpm=hdr['bpm']; barsec=2*60/bpm
    vb=notes(hdr,data['Vocal']); ib=notes(hdr,data['Ins'])
    print(f"\n===== {name}  K:{hdr['K']} {bpm}BPM bars(vocal stream)={len(vb)} ({len(vb)*barsec/60:.1f} min)")
    sung=[b for b in vb if any(i[2] is not None for i in b[2])]
    notes_=[(s,on,d,p) for s,on,d,p,_ in merge_ties(vb) if p is not None]
    # fix tuple unpack
    print(f"sung bars {len(sung)}  notes {len(notes_)}  notes/sung bar {len(notes_)/len(sung):.2f}  notes/sec {len(notes_)/(len(sung)*barsec):.2f}")
    durs=[d for _,_,d,_ in notes_]
    c=Counter('<=2(8th-)' if d<=2 else '3-4' if d<=4 else '5-8' if d<=8 else '>8' for d in durs)
    print("duration share (16ths):",{k:f"{v/len(durs):.0%}" for k,v in c.items()}, " mean",round(st.mean(durs),2))
    ps=[p for *_,p in notes_]
    print("range MIDI",min(ps),max(ps),"span",max(ps)-min(ps),"median",st.median(ps))
    iv=[abs(b-a) for a,b in zip(ps,ps[1:])]
    ci=Counter('repeat' if i==0 else 'step(1-2)' if i<=2 else 'third(3-4)' if i<=4 else 'leap(5+)' for i in iv)
    print("intervals:",{k:f"{v/len(iv):.0%}" for k,v in ci.items()})
    # rhythm fingerprints
    fp=[]
    for sec,t0,items in sung:
        fp.append(tuple((d if p is not None else -d) for on,d,p,*_ in [(i[0],i[1],i[2]) for i in items]))
    uniq=len(set(fp)); same_prev=sum(1 for a,b in zip(fp,fp[1:]) if a==b)
    print(f"distinct bar rhythms {uniq}/{len(fp)} ({uniq/len(fp):.0%}); same-as-previous-bar {same_prev/(len(fp)-1):.0%}")
    top=Counter(fp).most_common(3)
    print("top bar rhythms:",[(list(k),v) for k,v in top])
    # per section register
    bysec=defaultdict(list)
    for s,on,d,p in notes_: bysec[s].append(p)
    print("per-section median pitch (order of appearance):")
    seen=[]; 
    for s,on,d,p in notes_:
        if not seen or seen[-1]!=s: seen.append(s)
    # aggregate by occurrence
    occ=[]; 
    for s,on,d,p in notes_:
        if not occ or occ[-1][0]!=s: occ.append([s,[]])
        occ[-1][1].append(p)
    print("  "+"  ".join(f"{s}:{st.median(v):.0f}({min(v)}-{max(v)})" for s,v in occ))
    # pitch class hist rel to tonic
    print("pitch-class share:",{k:f"{v/len(ps):.0%}" for k,v in sorted(Counter(p%12 for p in ps).items())})
    # ins
    ibars=[b for b in ib]
    ifp=[tuple((i[1] if i[2] is not None else -i[1], i[2]) for i in b[2]) for b in ibars]
    act=[f for f,b in zip(ifp,ibars) if any(x[1] is not None for x in f)]
    print(f"INS bars {len(ibars)} active {len(act)} distinct active {len(set(act))}  most repeated bar share {Counter(act).most_common(1)[0][1]/len(act):.0%}")
    return notes_
if __name__=='__main__':
    analyse('/mnt/user-data/uploads/REF_ABC_SCORE.abc','REF')
    analyse('/mnt/user-data/uploads/AI_AGENT_SCORE.abc','AI')
