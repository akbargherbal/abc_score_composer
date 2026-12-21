import json
def w(n,d): json.dump(d,open(n,'w'),ensure_ascii=False,indent=1)
spine="death marches under Al Muhallim's banner, and the rider shares every wound with his horse"
why="28 full hemistichs need about 136 sung bars; no tempo in 90-110 fits the 275 s ceiling"
w('brief.json',{"schema":"brief/1","spine":spine,
"parameters":{"key":"Dm","maqam":"kurd","meter":"4/4","tempo":108},
"duration":{"min_seconds":240,"max_seconds":275,"ceiling_seconds":275,"natural_seconds":206,"bar_budget":152,"allow_long":why},
"assumed":["key","maqam","meter","tempo"],
"assumptions":[{"field":"key","value":"Dm","why":"D Kurd suits a baritone"},{"field":"maqam","value":"kurd","why":"named in the style"},{"field":"meter","value":"4/4","why":"symphonic metal pulse"},{"field":"tempo","value":108,"why":"inside 90-110 and keeps the long text shortest while leaving melisma room"}],
"lines":[{"id":"B1","role":"spine","text":spine}],
"style_terms":[
{"term":"melismatic","status":"kept","target":"melisma"},
{"term":"call and response","status":"adapted","why":"the oud and guitar line answers at every line end and in the gaps"},
{"terms":["backing vocals","rich layered vocal harmonies","massive choir"],"status":"adapted","why":"two voices only; the instrument answer stands for the choir, which the producer adds"},
{"term":"microtonal ornaments","status":"adapted","why":"12-tone score; turns on b2 and grouped melisma"},
{"terms":["classical arabic","tarab","Khaliji","emotive expressive delivery","belting","powerful operatic performance","epic","clear enunciation","crisp consonants","vocal-forward mix","audiophile","symphonic metal","rhythm guitar","electric oud","heroic","tragic","defiant"],"status":"adapted","why":"carried by register rise, long held vowels and syllabic word starts; timbre and mix are production matters"}],
"targets":{"melisma":1.4}})
secs=[("intro","Intro","intro",2,10,1),("verse_1","Verse 1","verse",0,40,2),("verse_2","Verse 2","verse",0,40,2),("verse_3","Verse 3","verse",2,40,1),("outro","Outro","outro",0,10,2)]
w('shape.json',{"schema":"shape/1","spine":spine,"sections":[{"id":i,"name":n,"kind":k,"bars":a+v+b,"vocal_bars":v,"instrumental_before":a,"instrumental_after":b,"copy_from":None,"tag_from_bar":None,"meter_changes":[]} for i,n,k,a,v,b in secs],
"relations":[{"id":"R1","text":"the last bayt of verse 3 returns in the outro, lower and settling on the tonic"}],
"anchors":{"opening":{"bar":3},"peak":{"bar":130},"return":{"bar":141,"change":"tail"}},"cut":["no added chorus: the poem has none"]})
