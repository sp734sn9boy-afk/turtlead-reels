set -e
cd /home/user/kakeai; V=$1
NF=$(python3 render.py $V info | awk '{print $1}')
q=$((NF/4+1)); pids=""
for k in 0 1 2 3; do a=$((k*q)); b=$(( (k+1)*q < NF ? (k+1)*q : NF )); python3 render.py $V seg $a $b out/seg_${V}_$k.mp4 & pids="$pids $!"; done
wait $pids
python3 audio.py $V
printf "file 'seg_${V}_%s.mp4'\n" 0 1 2 3 > out/list_$V.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i out/list_$V.txt -i out/mix_$V.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:v copy -c:a aac -b:a 192k -shortest out/kakeai_day1_$V.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 out/kakeai_day1_$V.mp4
