import sys,re
srt,out,endt=sys.argv[1],sys.argv[2],float(sys.argv[3])
W,H=1080,996
def ts(s):
    h,m,r=s.split(':'); s,ms=r.split(','); return int(h)*3600+int(m)*60+int(s)+int(ms)/1000
segs=[]
for b in open(srt).read().strip().split('\n\n'):
    l=b.split('\n'); a,z=l[1].split(' --> '); segs.append((ts(a),ts(z),' '.join(l[2:])))
chunks=[]
for a,z,t in segs:
    t=re.sub(r'[.,!?¿¡]','',t.lower()).replace('-','')
    w=t.split(); groups=[]; cur=[]
    for x in w:
        if cur and (len(cur)>=4 or len(' '.join(cur+[x]))>18): groups.append(cur); cur=[]
        cur.append(x)
    if cur: groups.append(cur)
    # merge a lone short last word
    if len(groups)>1 and len(groups[-1])==1 and len(' '.join(groups[-2]))<14: last=groups.pop(); groups[-1]=groups[-1]+last
    tot=sum(len(' '.join(g))+3 for g in groups); t0=a
    for g in groups:
        d=(z-a)*(len(' '.join(g))+3)/tot; chunks.append([t0,t0+d,' '.join(g)]); t0+=d
# extend each chunk to the next start (max 0.6s gap fill), cap at endt
for i,c in enumerate(chunks):
    nxt=chunks[i+1][0] if i+1<len(chunks) else c[1]+0.5
    c[1]=min(max(c[1],min(nxt,c[1]+0.6)),endt)
def f(t):
    cs=int(round(t*100)); return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"
hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Inter SemiBold,34,&H00FFFFFF,&H00FFFFFF,&H64000000,&H78000000,0,0,0,0,100,100,0,0,1,0.6,1.2,5,40,40,0,1
Style: R,Inter SemiBold,34,&H002222E6,&H002222E6,&H64000000,&H78000000,0,0,0,0,100,100,0,0,1,0.6,1.2,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
with open(out,'w') as o:
    o.write(hdr)
    for i,(a,z,t) in enumerate(chunks):
        if a>=endt-0.35: continue
        o.write(f"Dialogue: 0,{f(a)},{f(z)},{'W' if i%2==0 else 'R'},,0,0,0,,{{\\pos({W//2},{int(H*0.47)})}}{t}\n")
        print(f"{a:5.2f}-{z:5.2f} {'W' if i%2==0 else 'R'} {t}")
