import json,urllib.request as u,urllib.parse as p,wave
o=u.build_opener(u.ProxyHandler({}))
L=["工務店、リフォーム会社さんへ。施工事例を、アニメ動画にしませんか。",
"送っていただくのは、工事の写真と、このくらいの短いメモです。写真がなくても作れます。",
"こちらで台本を作り、先にメールでお送りします。違う所は、制作の前に直せます。",
"できあがりは、十五秒のたて長動画。工事の前から、できあがりまでを見せます。",
"一本、九千八百円、税込みです。くわしくは、説明文のリンクからどうぞ。"]
for i,t in enumerate(L,1):
  q=json.load(o.open(u.Request("http://localhost:50021/audio_query?"+p.urlencode(dict(text=t,speaker=11)),method="POST")))
  q.update(speedScale=1.08,intonationScale=1.2,prePhonemeLength=.05,postPhonemeLength=.1,outputSamplingRate=48000)
  open(f"v{i}.wav","wb").write(o.open(u.Request("http://localhost:50021/synthesis?speaker=11",data=json.dumps(q).encode(),headers={"Content-Type":"application/json"})).read())
  w=wave.open(f"v{i}.wav");print(i,round(w.getnframes()/w.getframerate(),2),q["kana"])
