#!/bin/bash
# usage: edit_letra.sh input subs.ass output
in="$1"; ass="$2"; out="$3"
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$in")
end=$(echo "$d - 0.85" | bc -l)
VF="trim=0:$end,setpts=PTS-STARTPTS,crop=720:404:0:439,scale=2420:1358:flags=lanczos,setsar=1,\
rotate='0.30*sin(2*PI*t/5.2)+0.12*sin(2*PI*t/1.9+1)':ow=1080:oh=996:c=black,\
tmix=frames=3,fps=30,\
eq=contrast=1.12:saturation=1.18:brightness=-0.02,\
colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.04:bm=-0.04,\
unsharp=5:5:0.6,vignette=PI/5,\
fade=t=in:st=0:d=1.3,ass='$ass'"
AF="atrim=0:$end,asetpts=PTS-STARTPTS,afade=t=out:st=$(echo "$end-0.3"|bc -l):d=0.3"
ffmpeg -v error -y -i "$in" -vf "$VF" -af "$AF" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$out"
