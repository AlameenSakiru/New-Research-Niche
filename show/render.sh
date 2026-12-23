#!/bin/bash
# ./render.sh sample.js out.mp4 [voice_folder]  -> draws the frames on all CPU cores, makes the sound, joins them
set -e; ep=$1; out=$2; tmp=$(mktemp -d); n=${JOBS:-$(nproc)}
if [ -n "$3" ]; then export VOICE=$(realpath "$3")
  if [ -f "$VOICE/../step 2 - script.md" ]; then python3 lips.py "$VOICE/.."; else python3 - "$VOICE" <<'P'
import sys,os,re,json,subprocess
d={}
for f in os.listdir(sys.argv[1]):
    m=re.fullmatch(r"(\d+)\.(flac|wav|mp3|m4a)",f)
    if m: d[m[1]]=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",os.path.join(sys.argv[1],f)],capture_output=True,text=True).stdout)
json.dump(d,open(os.path.join(sys.argv[1],"durations.json"),"w")); print(len(d),"recorded lines found")
P
  fi
fi
node lib/frames.js "$ep" events "$tmp/events.json"
mixer=sound.py; grep -q '"score":true' "$tmp/events.json" && mixer=mix.py
for i in $(seq 0 $((n-1))); do node lib/frames.js "$ep" part $i $n "$tmp/$i.mp4" & done; python3 $mixer "$tmp/events.json" "$tmp/a.wav" ${VOICE:+"$VOICE"} & wait
for i in $(seq 0 $((n-1))); do echo "file '$tmp/$i.mp4'"; done > "$tmp/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$tmp/l.txt" -i "$tmp/a.wav" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$out"; rm -r "$tmp"
