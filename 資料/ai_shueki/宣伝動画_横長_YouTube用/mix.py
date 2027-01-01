# 実行する場所に w1〜5.png・v1〜5.wav、../vid/raw.mp4 を置く
import subprocess,wave
d=[]
for i in range(1,6):
    w=wave.open(f"v{i}.wav");d.append(round((w.getnframes()/w.getframerate()+(1.9 if i==5 else .75))*24)/24)
st=[(7,12.5,1),(0,3.05,2.1),None,(3.6,9.9,1),(11,15,1.9)]   # 元映像の開始・終わり・遅くする倍率
c=["ffmpeg","-nostdin","-v","error","-y","-i","../vid/raw.mp4"]
M="/home/user/turtlead-reels/lp/jirei/media/mihon-kitchen.mp4"   # 場面4は完成版の見本
for i in range(5):c+=["-loop","1","-framerate","24","-t",str(d[i]),"-i",f"w{i+1}.png"]
for i in range(5):c+=["-i",f"v{i+1}.wav"]
c+=["-i",M]
f="[0:v]fps=24,scale=560:980:flags=lanczos,setsar=1,split=3[r0][r1][r4];[11:v]fps=24,scale=560:980:flags=lanczos,setsar=1[r3];"
t=0;a=""
for i,x in enumerate(st):
    if x is None:f+=f"[{i+1}:v]setsar=1,trim=0:{d[i]},setpts=PTS-STARTPTS[s{i}];"   # 場面3は表だけ
    else:
     s,e,k=x;f+=f"[r{i}]trim={s}:{e},setpts=(PTS-STARTPTS)*{k},fps=24,tpad=stop_mode=clone:stop_duration=6[q{i}];[{i+1}:v][q{i}]overlay=1260:10:shortest=0,trim=0:{d[i]},setpts=PTS-STARTPTS[s{i}];"
    a+=f"[{i+6}:a]adelay={int((t+.3)*1000)}:all=1[x{i}];";t+=d[i]
f+="".join(f"[s{i}]" for i in range(5))+"concat=5,format=yuv420p[v];"+a+"".join(f"[x{i}]" for i in range(5))+f"amix=5:normalize=0,aresample=48000,aformat=channel_layouts=stereo,volume=1.5,apad=whole_dur={t},asplit[n][k];[0:a]aresample=48000,aformat=channel_layouts=stereo,afade=in:d=0.5,afade=out:st=14:d=1,aloop=loop=3:size=720000,volume=0.3[m];[m][k]sidechaincompress=threshold=0.03:ratio=5:release=400[m2];[m2][n]amix=2:normalize=0,loudnorm=I=-15:TP=-1.5,atrim=0:{t},afade=out:st={t-.8}:d=0.8[o]"
print(d,t);subprocess.run(c+["-filter_complex",f,"-map","[v]","-map","[o]","-r","24","-c:v","libx264","-crf","20","-preset","veryfast","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart","-t",str(t),"wide.mp4"],check=True)
