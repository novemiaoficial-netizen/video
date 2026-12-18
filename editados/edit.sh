#!/bin/bash
# usage: edit.sh input output
in="$1"; out="$2"
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$in")
end=$(echo "$d - 0.85" | bc -l)
A='(0.30*sin(2*PI*t/5.2)+0.12*sin(2*PI*t/1.9+1))'
H="2*trunc((1080*abs(sin($A))+996*cos($A)+70)/2)"
VF="trim=0:$end,setpts=PTS-STARTPTS,crop=698:384:78:0,\
scale=2472:1360:flags=lanczos,setsar=1,\
rotate='$A':ow=1080:oh=996:c=black,\
tmix=frames=3,fps=30,\
eq=contrast=1.12:saturation=1.18:brightness=-0.02,\
colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.04:bm=-0.04,\
unsharp=5:5:0.6,vignette=PI/5,\
fade=t=in:st=0:d=1.3"
ffmpeg -v error -y -i "$in" -vf "$VF" -an -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart "$out"
