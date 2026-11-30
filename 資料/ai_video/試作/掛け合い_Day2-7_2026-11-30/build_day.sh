set -e
cd /home/user/kakeai; D=$1
NF=$(python3 day_engine.py $D info | awk '{print $1}')
q=$((NF/4+1)); pids=""
for k in 0 1 2 3; do a=$((k*q)); b=$(( (k+1)*q < NF ? (k+1)*q : NF )); python3 day_engine.py $D seg $a $b out/dseg_${D}_$k.mp4 & pids="$pids $!"; done
python3 day_engine.py $D audio out/dmix_$D.wav
wait $pids
printf "file 'dseg_${D}_%s.mp4'\n" 0 1 2 3 > out/dlist_$D.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i out/dlist_$D.txt -i out/dmix_$D.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:v copy -c:a aac -b:a 192k -shortest out/kakeai_day$D.mp4
echo "day$D done $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/kakeai_day$D.mp4)"
