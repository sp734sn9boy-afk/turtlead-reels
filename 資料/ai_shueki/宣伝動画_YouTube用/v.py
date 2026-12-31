import json,urllib.request as u,urllib.parse as p,sys,wave
o=u.build_opener(u.ProxyHandler({}))
L=[("v1","施工写真、ねむっていませんか。",1.1),("v2","工事の写真と、困りごとから、アニメ動画を作ります。",1.18),("v3","工事の前から、できあがりまで、十五秒に。",1.12),("v4","施工事例を動画に。一本、九千八百円。",1.2)]
for n,t,s in L:
  q=json.load(o.open(u.Request("http://localhost:50021/audio_query?"+p.urlencode(dict(text=t,speaker=11)),method="POST")))
  q.update(speedScale=s,intonationScale=1.2,prePhonemeLength=.05,postPhonemeLength=.1,outputSamplingRate=48000)
  open(n+".wav","wb").write(o.open(u.Request("http://localhost:50021/synthesis?speaker=11",data=json.dumps(q).encode(),headers={"Content-Type":"application/json"})).read())
  w=wave.open(n+".wav");print(n,w.getnframes()/w.getframerate(),q["kana"])
