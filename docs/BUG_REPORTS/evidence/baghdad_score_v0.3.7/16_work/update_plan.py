import json,re,collections
exec(open('gen2.py').read().split('# lines: id')[0])
LB=json.load(open('lines_bars.json'))
sec=collections.defaultdict(list); end={}
for k,bars in LB.items():
    s=k.split('.')[0]
    for b in bars:
        for t in b.replace('(',' ').replace(')',' ').split():
            if not t.startswith('r:'): sec[s].append(62+pitch(t.split(':')[0]))
    last=[t for t in bars[-1].replace('(',' ').replace(')',' ').split() if not t.startswith('r:')][-1]
    end[k]=last.split(':')[0]
means={s:round(sum(v)/len(v)) for s,v in sec.items()}
print(means)
p=json.load(open('plan.json'))
for s in p['sections']: s['mean_pitch']=means[s['id']]
for l in p['lines']: l['end_degree']=end[l['id']]
json.dump(p,open('plan.json','w'),ensure_ascii=False,indent=1)
print(end)
