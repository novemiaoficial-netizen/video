#!/usr/bin/env python3
"""Reel 2: talking-head (WhatsApp 0831, bruto 33.28-76.37) edited in the reference style,
with inserted 'images' (own screen footage in cards + animated graphics). Gold/black palette."""
import subprocess, sys, re, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WD = sys.argv[1]
SRC = os.path.join(WD, "src/bruto.mp4")
OUT = os.path.join(WD, sys.argv[2] if len(sys.argv) > 2 else "final2.mp4")
PREVIEW = os.environ.get("PREVIEW")

W, H, FPS = 1080, 1920, 30
BW, BH = 1080, 606
FD = "/usr/share/fonts/opentype/inter/"
F_BOLD, F_ITAL = FD + "InterDisplay-ExtraBold.otf", FD + "InterDisplay-LightItalic.otf"
F_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
GOLD, BLACK, WHITE = (242, 186, 64), (18, 18, 18), (255, 255, 255)
GOLD_DARK = (176, 132, 52)

RAW = [(33.28, 35.19), (35.48, 37.11), (37.70, 41.85), (42.83, 43.24), (43.88, 47.81), (48.47, 49.78),
       (50.36, 50.72), (51.17, 53.24), (53.58, 56.85), (57.26, 59.31), (60.20, 64.40), (65.04, 67.15),
       (67.48, 69.57), (69.94, 70.54), (71.01, 73.47), (74.00, 75.75)]
PAD = 0.05
SEGS = [(a - PAD, b + PAD) for a, b in RAW]
END_HOLD = 2.0
offs, o = [], 0.0
for a, b in SEGS:
    offs.append(o); o += b - a
SPEECH_END = o; TOTAL = o + END_HOLD; NFRAMES = int(round(TOTAL * FPS))

def s2o(t):
    for (a, b), off in zip(SEGS, offs):
        if t < a: return off
        if t <= b: return off + (t - a)
    return SPEECH_END

def seg_at(t):
    for i, ((a, b), off) in enumerate(zip(SEGS, offs)):
        if t < off + (b - a): return i, t - off, b - a
    return len(SEGS), t - SPEECH_END, END_HOLD

CUES = [
    (33.279, 35.999, "Como líder en automatización y fundador de Novemia, yo y mi equipo"),
    (36.059, 39.899, "tenemos un mensaje claro: usar la tecnología de manera que las"),
    (39.939, 41.899, "empresas sean más eficientes y ágiles."),
    (42.839, 46.059, "Es decir, en cada proyecto que se nos presenta, tenemos que"),
    (46.099, 49.879, "atender las necesidades de cada negocio y saber solucionárselas."),
    (50.319, 50.659, "¿Por qué?"),
    (51.179, 52.819, "Y estar constantemente adaptándonos."),
    (52.879, 53.179, "¿Por qué?"),
    (53.579, 56.819, "Porque esas son las soluciones que van a hacer que tu negocio crezca."),
    (57.279, 59.299, "Eso va a hacer que tu negocio escale."),
    (60.219, 63.019, "Gracias a que nosotros también podemos ayudarte y nosotros"),
    (63.039, 64.379, "vamos a estar de la mano contigo."),
    (65.079, 68.219, "Entonces, si tú también sientes esa llamada a transformar tu"),
    (68.279, 69.700, "negocio, mi consejo es:"),
    (69.940, 70.540, "atrévete."),
    (70.999, 75.739, "Habrá retos, pero la recompensa de ver el impacto real en tu trabajo valdrá la pena."),
]
KEYWORDS = {"novemia", "tecnología", "eficientes", "ágiles", "necesidades", "crezca", "escale",
            "mano", "atrévete", "impacto", "real", "pena", "automatización", "soluciones", "transformar"}

def make_chunks():
    ws = []
    for a, b, txt in CUES:
        parts = txt.split(); wts = [len(w) + 2 for w in parts]; tot = sum(wts); t = a
        for w, wt in zip(parts, wts):
            d = (b - a) * wt / tot; ws.append((t, t + d, w)); t += d
    res, cur = [], []
    for i, (a, b, w) in enumerate(ws):
        cur.append((a, b, w)); text = " ".join(x[2] for x in cur)
        nxt = ws[i + 1][2] if i + 1 < len(ws) else ""
        if w[-1] in ",.?!:" or len(cur) >= 3 or len(text) + len(nxt) + 1 > 15 or i == len(ws) - 1:
            res.append([s2o(cur[0][0]), s2o(cur[-1][1]), re.sub(r"[,.!:]", "", text).lower()]); cur = []
    for i in range(len(res) - 1):
        if res[i + 1][0] - res[i][1] < 0.6: res[i][1] = res[i + 1][0]
    return res
CHUNKS = make_chunks()

# ---------------- graphics helpers ----------------
_fc = {}
def font(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

def text_img(words, size, path=F_BOLD, track=-0.045, shadow=False, base=WHITE, hl=GOLD):
    """words: str; keywords coloured hl. Tight tracking like the reference."""
    f = font(path, size); tr = int(size * track)
    glyphs, x = [], 0
    for wi, word in enumerate(words.split(" ")):
        col = hl if re.sub(r"[¿?¡!]", "", word.lower()) in KEYWORDS else base
        if wi: x += int(f.getlength(" ")) + tr
        for ch in word:
            glyphs.append((ch, x, col)); x += int(f.getlength(ch)) + tr
    w, h = max(1, x) + 60, int(size * 1.5) + 60
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
        for ch, cx, _ in glyphs: d.text((30 + cx, 33), ch, font=f, fill=(0, 0, 0, 200))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    for ch, cx, col in glyphs: d.text((30 + cx, 28), ch, font=f, fill=col + (255,))
    return im.crop(im.getbbox())

def paste_c(base, im, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 1.0:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pop(t, dur=0.18):
    if t < 0: return 0, 0
    p = min(1.0, t / dur); e = 1 - (1 - p) ** 3
    return 0.82 + 0.18 * e + 0.06 * math.sin(p * math.pi), e

def pill(txt, bg, fg=BLACK, size=44):
    t = text_img(txt, size, track=0.0, base=fg, hl=fg)
    w, h = t.width + 60, t.height + 32
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg + (255,))
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2)); return im

def make_silk():
    y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
    v = (np.sin((x * 0.9 + y * 0.55) / 210.0) * 0.55 + np.sin((x * -0.4 + y * 1.0) / 330.0 + 1.3) * 0.35
         + np.sin((x * 0.2 + y * 0.3) / 95.0 + 0.4) * 0.12)
    v = ((v - v.min()) / (v.max() - v.min())) ** 1.6
    img = Image.fromarray(np.clip(238 + v * 17, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    return img.filter(ImageFilter.GaussianBlur(6)).convert("RGBA")
SILK = make_silk()

CW, CH = 1000, 561
def rmask(w, h, r):
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)
CMASK = rmask(CW, CH, 42)
CSHADOW = Image.new("RGBA", (CW + 120, CH + 120), (0, 0, 0, 0))
ImageDraw.Draw(CSHADOW).rounded_rectangle((60, 70, 60 + CW, 70 + CH), 42, fill=(0, 0, 0, 70))
CSHADOW = CSHADOW.filter(ImageFilter.GaussianBlur(26))

def zoom_img(im, z, fx=0.5, fy=0.42):
    if z <= 1.0001: return im
    w, h = im.size; cw, ch = w / z, h / z; x0, y0 = (w - cw) * fx, (h - ch) * fy
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.BILINEAR)

def growth_graphic(p, w=760, h=520):
    """Animated bar chart + arrow drawing in (p: 0..1)."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    n = 5; bw = w // (n * 2)
    for k in range(n):
        q = max(0.0, min(1.0, p * 1.6 - k * 0.15)); q = 1 - (1 - q) ** 3
        bh = int((0.25 + 0.15 * k) * h * q)
        x = int(k * w / n + bw * 0.4)
        d.rounded_rectangle((x, h - bh, x + bw, h), 14, fill=(220, 220, 220, 255) if k < n - 1 else GOLD + (255,))
    pts = [(int(k * w / n + bw * 0.9), int(h - (0.32 + 0.15 * k) * h - 40)) for k in range(n)]
    seg_p = max(0.0, min(1.0, (p - 0.25) / 0.6)) * (n - 1)
    drawn = [pts[0]]
    for k in range(1, n):
        if seg_p >= k: drawn.append(pts[k])
        elif seg_p > k - 1:
            f = seg_p - (k - 1); a, b = pts[k - 1], pts[k]
            drawn.append((int(a[0] + (b[0] - a[0]) * f), int(a[1] + (b[1] - a[1]) * f))); break
    if len(drawn) > 1: d.line(drawn, fill=GOLD_DARK + (255,), width=16, joint="curve")
    if seg_p >= n - 1:
        ex, ey = pts[-1]
        d.polygon([(ex + 46, ey - 46), (ex - 18, ey - 30), (ex + 30, ey + 18)], fill=GOLD_DARK + (255,))
    return im

# ---------------- inserts ----------------
# (start_src, end_src, kind, footage_src_start, title_lines, pill)
INSERTS = [
    (37.70, 39.90, "card", 11.95, [("usar la", F_ITAL, 84, BLACK), ("tecnología", F_BOLD, 120, GOLD_DARK)], "CLAUDE + IA"),
    (39.90, 41.90, "graph", None, [("más eficientes", F_BOLD, 104, BLACK), ("y ágiles", F_ITAL, 96, BLACK)], None),
    (46.10, 47.86, "card", 0.40, [("cada", F_ITAL, 84, BLACK), ("negocio", F_BOLD, 120, BLACK)], "ANTES"),
    (53.58, 56.90, "card", 17.80, [("soluciones", F_BOLD, 112, BLACK), ("reales", F_ITAL, 96, GOLD_DARK)], "DESPUÉS"),
    (57.26, 59.36, "graph", None, [("que tu negocio", F_ITAL, 84, BLACK), ("escale", F_BOLD, 150, GOLD_DARK)], None),
    (71.01, 73.52, "card", 25.10, [("el impacto", F_BOLD, 104, BLACK), ("real", F_ITAL, 110, GOLD_DARK)], None),
]
INS_OUT = [(s2o(a), s2o(b)) for a, b, *_ in INSERTS]
TITLE_IMGS = [[text_img(t, s, path=p, base=c, hl=c) for t, p, s, c in ins[4]] for ins in INSERTS]
PILLS = {k: pill(ins[5], GOLD) for k, ins in enumerate(INSERTS) if ins[5]}

HOOK = [text_img("¿quieres que tu", 88, base=WHITE, hl=WHITE, shadow=True),
        text_img("negocio escale?", 96, path=F_ITAL, base=WHITE, hl=WHITE, shadow=True)]
ATREVETE = (s2o(69.94), s2o(70.60))
ATR_IMG = text_img("atrévete", 190, base=GOLD, hl=GOLD, shadow=True)
END = [text_img("síguenos", 140, base=BLACK, hl=BLACK), text_img("para más", 110, path=F_ITAL, base=BLACK, hl=BLACK)]
END_LOGO = text_img("N O V E M   I A", 96, path=F_SERIF, track=0.0, base=GOLD_DARK, hl=GOLD_DARK)
END_SUB = text_img("automatiza tu negocio", 54, base=BLACK, hl=BLACK, track=-0.03)

_sc = {}
def sub(txt, on_silk):
    k = (txt, on_silk)
    if k not in _sc:
        _sc[k] = text_img(txt, 80, base=BLACK if on_silk else WHITE, hl=GOLD_DARK if on_silk else GOLD,
                          shadow=not on_silk)
    return _sc[k]

def chunk_at(t):
    for a, b, txt in CHUNKS:
        if a <= t < b: return a, txt
    return None, None

def insert_at(t):
    for k, (a, b) in enumerate(INS_OUT):
        if a <= t < b: return k
    return None

# ---------------- compose ----------------
def compose(face, ins_frames, t):
    i, ts, sd = seg_at(t)
    if i >= len(SEGS):                      # end card
        fr = SILK.copy(); te = ts
        for k, (im, x, y) in enumerate(zip(END, (-60, 90), (720, 860))):
            s, a = pop(te - 0.12 * k, 0.25)
            if a: paste_c(fr, im, W / 2 + x, y, s, a)
        s, a = pop(te - 0.5, 0.35)
        if a: paste_c(fr, END_LOGO, W / 2, 1120, 1.0, a)
        s, a = pop(te - 0.8, 0.25)
        if a: paste_c(fr, END_SUB, W / 2, 1235, s, a)
        return fr
    k = insert_at(t)
    if k is None:                           # talking head, jump-cut zoom
        prog = ts / max(sd, 0.01)
        z = (1.0 if i % 2 == 0 else 1.14) + 0.04 * prog
        fr = zoom_img(face, z).convert("RGBA")
        on_silk = False
        if i == 0:
            for j, (im, x, y) in enumerate(zip(HOOK, (-70, 60), (360, 470))):
                s, a = pop(ts - 0.15 * j, 0.25)
                if a: paste_c(fr, im, W / 2 + x, y, s, a)
        if ATREVETE[0] <= t < ATREVETE[1]:
            s, a = pop(t - ATREVETE[0], 0.15)
            paste_c(fr, ATR_IMG, W / 2, 1300, s * 1.05, a)
            return fr
        sub_y = 1330
    else:                                   # inserted image
        kind = INSERTS[k][2]; a0, a1 = INS_OUT[k]; ti = t - a0; prog = ti / max(a1 - a0, 0.01)
        fr = SILK.copy(); on_silk = True
        if kind == "card":
            cy = 900
            band = ins_frames[k]
            card = zoom_img(band, 1.0 + 0.08 * prog, 0.5, 0.5).resize((CW, CH), Image.BILINEAR)
            s, a = pop(ti, 0.22)
            cimg = card.convert("RGBA"); cimg.putalpha(CMASK)
            fr.alpha_composite(CSHADOW, (int(W / 2 - CW / 2 - 60), int(cy - CH / 2 - 70)))
            paste_c(fr, cimg, W / 2, cy + (1 - a) * 80, 0.94 + 0.06 * a, a)
            if k in PILLS:
                s2, a2 = pop(ti - 0.2, 0.2)
                if a2: paste_c(fr, PILLS[k], 40 + PILLS[k].width / 2, cy - CH / 2 - 10, s2, a2)
            sub_y = cy + CH / 2 + 170
        else:
            g = growth_graphic(min(1.0, prog * 1.3))
            paste_c(fr, g, W / 2, 1060)
            sub_y = None
        for j, im in enumerate(TITLE_IMGS[k]):
            s, a = pop(ti - 0.12 * j, 0.25)
            if a: paste_c(fr, im, W / 2 + (-60 if j == 0 else 70), (330 if kind == "card" else 400) + j * 125, s, a)
        if sub_y is None: return fr
    a0, txt = chunk_at(t)
    if txt:
        s, a = pop(t - a0, 0.12)
        paste_c(fr, sub(txt, on_silk), W / 2, sub_y, s, a)
    return fr

# ---------------- pipeline ----------------
def ff(args): subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, check=True)

def build_face():
    p = os.path.join(WD, "face.mp4")
    parts = "".join(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{k}];" for k, (a, b) in enumerate(SEGS))
    cat = "".join(f"[v{k}]" for k in range(len(SEGS)))
    ff(["-i", SRC, "-filter_complex", parts + f"{cat}concat=n={len(SEGS)}:v=1:a=0,crop=720:1160:0:0,"
        f"scale=1192:1920:flags=lanczos,crop=1080:1920,eq=contrast=1.05:saturation=1.08,unsharp=5:5:0.4,fps={FPS}[v]",
        "-map", "[v]", "-c:v", "libx264", "-crf", "14", "-preset", "fast", p])
    return p

def build_audio():
    p = os.path.join(WD, "audio2.wav")
    parts = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,"
                    f"afade=t=out:st={b - a - 0.02:.3f}:d=0.02[a{k}];" for k, (a, b) in enumerate(SEGS))
    cat = "".join(f"[a{k}]" for k in range(len(SEGS)))
    ff(["-i", SRC, "-filter_complex", parts + f"{cat}concat=n={len(SEGS)}:v=0:a=1,apad=pad_dur={END_HOLD},"
        "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5:LRA=9[a]",
        "-map", "[a]", "-ar", "48000", p])
    return p

def load_inserts():
    """Return per-insert list of PIL frames from the screen footage (band)."""
    out = {}
    for k, ins in enumerate(INSERTS):
        if ins[2] != "card": continue
        a, b = INS_OUT[k]; dur = b - a + 0.2
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ins[3]:.2f}", "-t", f"{dur:.2f}", "-i", SRC,
                              "-vf", f"crop=720:404:0:439,scale={BW}:{BH}:flags=lanczos,unsharp=5:5:0.6,fps={FPS}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        n = len(raw) // (BW * BH * 3)
        out[k] = [Image.frombuffer("RGB", (BW, BH), raw[j * BW * BH * 3:(j + 1) * BW * BH * 3], "raw", "RGB", 0, 1)
                  for j in range(n)]
    return out

def main():
    fp = build_face()
    ins = load_inserts()
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", fp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    fs = W * H * 3
    want = {int(float(s) * FPS) for s in PREVIEW.split(",")} if PREVIEW else None
    wr = None
    if want is None:
        au = build_audio()
        wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", str(FPS), "-i", "-", "-i", au, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                               "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                               "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
    face = Image.new("RGB", (W, H))
    for n in range(NFRAMES):
        buf = rd.stdout.read(fs)
        if len(buf) == fs: face = Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1)
        t = n / FPS
        k = insert_at(t); frames = {}
        if k is not None and k in ins:
            j = min(int((t - INS_OUT[k][0]) * FPS), len(ins[k]) - 1); frames[k] = ins[k][j]
        if want is not None:
            if n in want: compose(face, frames, t).convert("RGB").save(os.path.join(WD, f"p2_{n:04d}.png"))
            if n > max(want): break
            continue
        wr.stdin.write(compose(face, frames, t).convert("RGB").tobytes())
        if n % 200 == 0: print(f"frame {n}/{NFRAMES}", flush=True)
    rd.kill()
    if wr:
        wr.stdin.close(); wr.wait(); print("done", OUT, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
