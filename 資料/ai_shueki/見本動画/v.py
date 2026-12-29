import json,urllib.request as u,urllib.parse as p,sys,wave
o=u.build_opener(u.ProxyHandler({}))
L=[("v1","くらくて、せまかったキッチン。",1.08),("v2","壁をなくすと、庭の光が、はいってきた。",1.1),("v3","家族の顔が見える、あかるい場所に。",1.1),("v4","その施工事例、動画にしませんか。",1.12)]
for n,t,s in L:
  q=json.load(o.open(u.Request("http://localhost:50021/audio_query?"+p.urlencode(dict(text=t,speaker=11)),method="POST")))
  q.update(speedScale=s,intonationScale=1.2,prePhonemeLength=.05,postPhonemeLength=.1,outputSamplingRate=48000)
  open(n+".wav","wb").write(o.open(u.Request("http://localhost:50021/synthesis?speaker=11",data=json.dumps(q).encode(),headers={"Content-Type":"application/json"})).read())
  w=wave.open(n+".wav");print(n,w.getnframes()/w.getframerate(),q["kana"])
