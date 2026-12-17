import json,scaffold_fill as m
n=0;first={};peak=None
for sec in m.sk['sections']:
    for bi,b in enumerate(sec['bars']):
        n+=1; k=(sec['id'],bi)
        if k in m.V:
            lid=m.V[k][1][1:].split(':')[0]; first.setdefault(lid,n)
            if lid=='verse_3.L6' and 'b3+' in m.V[k][0]: peak=n
a,b=first['verse_3.L7'],first['outro.L1']
p=json.load(open('plan.json'))
p['climax']={'bar':peak,'prepared_by':'verse_3'}
p['hook']={'bars':list(range(a,a+4)),'statements':[{'bar':a,'change':'none'},{'bar':b,'change':'tail'}]}
for l in p['lines']:
    e=m.P[l['id']][-1][-1]; l.update(cadence='final' if e=='1' else 'open-'+e,end_degree=e)
json.dump(p,open('plan.json','w'),ensure_ascii=False)
s=json.load(open('shape.json'));s['anchors']={'opening':{'bar':first['intro.L1']},'peak':{'bar':peak},'return':{'bar':b,'change':'tail'}};json.dump(s,open('shape.json','w'),ensure_ascii=False)
print(peak,a,b)
