#!/usr/bin/env python3
"""Edit IMG_5629 (first 33 s of the Descript 'Bruto') in the style of the reference reel."""
import subprocess, sys, re, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W_DIR = sys.argv[1]
SRC = os.path.join(W_DIR, "src/bruto.mp4")
OUT = os.path.join(W_DIR, sys.argv[2] if len(sys.argv) > 2 else "final.mp4")
PREVIEW = os.environ.get("PREVIEW")  # e.g. "3,8,15" -> write PNGs at these output seconds only

W, H, FPS = 1080, 1920, 30
BW, BH = 1080, 606            # band (footage) size after upscale
FONT_DIR = "/usr/share/fonts/opentype/inter/"
F_BOLD = FONT_DIR + "InterDisplay-ExtraBold.otf"
F_ITAL = FONT_DIR + "InterDisplay-LightItalic.otf"
F_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
RED = (214, 16, 32)
BLACK = (20, 20, 20)
GOLD = (176, 141, 87)

# ---------------- speech segments (source seconds) ----------------
PAD = 0.05
RAW = [(0.0, 3.87), (4.23, 6.81), (7.52, 11.49), (11.90, 16.80), (17.77, 18.97),
       (19.40, 19.89), (20.64, 24.33), (25.06, 28.99), (29.41, 30.33), (30.78, 31.78)]
SEGS = [(max(0, a - PAD), b + PAD) for a, b in RAW]
LAYOUT = ["card", "full", "card", "full", "card", "card", "full", "card", "full", "end"]
END_HOLD = 1.8

offs, o = [], 0.0
for a, b in SEGS:
    offs.append(o); o += b - a
SPEECH_END = o
TOTAL = o + END_HOLD
NFRAMES = int(round(TOTAL * FPS))

def src2out(t):
    for (a, b), off in zip(SEGS, offs):
        if t < a: return off
        if t <= b: return off + (t - a)
    return SPEECH_END

def seg_at(t_out):
    for i, ((a, b), off) in enumerate(zip(SEGS, offs)):
        if t_out < off + (b - a): return i, t_out - off, b - a
    return len(SEGS) - 1, t_out - offs[-1], TOTAL - offs[-1]

# ---------------- transcript (Descript SRT, corrected) ----------------
CUES = [
    (0.014, 2.114, "Tu página web se ve así de simple y quieres cambiarla, te enseño"),
    (2.134, 3.913, "a modificarla en tan solo dos minutos."),
    (4.234, 6.314, "Luego le damos el prompt a Claude y seguimos."),
    (6.394, 6.834, "Paso tres."),
    (7.574, 10.074, "Un prompt con un seguimiento y seguimos al paso cuatro."),
    (10.154, 11.494, "Este es el más importante."),
    (11.873, 14.713, "Especificamos a Claude lo que queremos y a continuación"),
    (14.754, 16.894, "se nos genera esta página web."),
    (17.734, 21.874, "Gracias a Claude, a los prompts que nos ha dado, hemos podido crear esta"),
    (21.994, 27.073, "página web de alta conversión, que hemos tardado tan solo dos minutos."),
    (27.093, 29.894, "Si tú quieres que tu página web se vea así y no como la"),
    (29.913, 31.753, "anterior, escríbeme un mensaje."),
]

def words_with_times():
    out = []
    for a, b, txt in CUES:
        ws = txt.split()
        weights = [len(w) + 2 for w in ws]
        tot = sum(weights); t = a
        for w, wt in zip(ws, weights):
            d = (b - a) * wt / tot
            out.append((t, t + d, w)); t += d
    return out

def chunks():
    ws = words_with_times()
    res, cur = [], []
    for i, (a, b, w) in enumerate(ws):
        cur.append((a, b, w))
        text = " ".join(x[2] for x in cur)
        nxt = ws[i + 1][2] if i + 1 < len(ws) else ""
        brk = (w[-1] in ",.?!" or len(cur) >= 3 or len(text) + len(nxt) + 1 > 15)
        if brk or i == len(ws) - 1:
            res.append([cur[0][0], cur[-1][1], text]); cur = []
    clean = []
    for a, b, t in res:
        t = re.sub(r"[,.!]", "", t).lower()
        clean.append([src2out(a), src2out(b), t])
    for i in range(len(clean) - 1):       # hold until next chunk (no flicker)
        if clean[i + 1][0] - clean[i][1] < 0.6:
            clean[i][1] = clean[i + 1][0]
    return clean

CHUNKS = chunks()

# ---------------- graphics helpers ----------------
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]

def text_img(txt, path, size, color, track=-0.045, shadow=False):
    """Render text with tight tracking (like the reference) into RGBA."""
    f = font(path, size)
    tr = int(size * track)
    xs, x = [], 0
    for ch in txt:
        xs.append(x); x += int(f.getlength(ch)) + tr
    w = max(1, x - tr) + 40; h = int(size * 1.45) + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
        for ch, cx in zip(txt, xs): d.text((20 + cx, 22), ch, font=f, fill=(0, 0, 0, 170))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(im)
    for ch, cx in zip(txt, xs): d.text((20 + cx, 18), ch, font=f, fill=color + (255,))
    return im.crop(im.getbbox() or (0, 0, w, h))

def paste_center(base, im, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.LANCZOS)
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def pop(t, dur=0.18):
    """scale/alpha for a pop-in starting at t=0"""
    if t < 0: return 0, 0
    p = min(1.0, t / dur)
    e = 1 - (1 - p) ** 3
    return 0.82 + 0.18 * e + 0.06 * math.sin(p * math.pi) , e

def rounded_mask(w, h, r):
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)

def pill(txt, bg, fg=(255, 255, 255), size=46):
    t = text_img(txt, F_BOLD, size, fg, track=0.0)
    w, h = t.width + 64, t.height + 34
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg + (255,))
    im.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2))
    return im

# white silk background (procedural soft folds)
def make_silk():
    y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
    v = (np.sin((x * 0.9 + y * 0.55) / 210.0) * 0.55 + np.sin((x * -0.4 + y * 1.0) / 330.0 + 1.3) * 0.35
         + np.sin((x * 0.2 + y * 0.3) / 95.0 + 0.4) * 0.12)
    v = (v - v.min()) / (v.max() - v.min())
    v = v ** 1.6
    base = 236 + v * 18
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    img = img.filter(ImageFilter.GaussianBlur(6)).convert("RGBA")
    return img
SILK = make_silk()

CARD_W, CARD_H = 1000, 561
CARD_MASK = rounded_mask(CARD_W, CARD_H, 42)
CARD_SHADOW = Image.new("RGBA", (CARD_W + 120, CARD_H + 120), (0, 0, 0, 0))
ImageDraw.Draw(CARD_SHADOW).rounded_rectangle((60, 70, 60 + CARD_W, 70 + CARD_H), 42, fill=(0, 0, 0, 70))
CARD_SHADOW = CARD_SHADOW.filter(ImageFilter.GaussianBlur(26))

def zoomed(band, z, fx=0.5, fy=0.5):
    if z <= 1.0001: return band
    cw, ch = BW / z, BH / z
    x0 = (BW - cw) * fx; y0 = (BH - ch) * fy
    return band.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((BW, BH), Image.BILINEAR)

# ---------------- overlays (output seconds) ----------------
def out_at(src): return src2out(src)
PILLS = [  # (start_out, end_out, text, bg)
    (0.0, offs[1], "ANTES", BLACK),
    (out_at(6.39), offs[2], "PASO 3", RED),
    (out_at(9.35), offs[3], "PASO 4", RED),
    (offs[4], offs[6], "DESPUÉS", RED),
]
PILL_IMGS = {p[2]: pill(p[2], p[3]) for p in PILLS}

HOOK = [text_img("¿tu web se ve", F_BOLD, 92, BLACK), text_img("así de simple?", F_ITAL, 92, BLACK)]
TITLE_2MIN = [text_img("en solo", F_ITAL, 84, BLACK), text_img("2 minutos", F_BOLD, 120, RED)]
T_2MIN = (out_at(25.7), offs[8])
END_TXT = [text_img("escríbeme", F_BOLD, 120, BLACK), text_img("un mensaje", F_ITAL, 110, BLACK)]
END_LOGO = text_img("N O V E M   I A", F_SERIF, 96, GOLD, track=0.0)
END_SUB = text_img("y transforma tu web", F_BOLD, 54, RED, track=-0.03)

_sub_cache = {}
def sub_img(txt, color, shadow):
    k = (txt, color, shadow)
    if k not in _sub_cache: _sub_cache[k] = text_img(txt, F_BOLD, 78, color, shadow=shadow)
    return _sub_cache[k]

def current_chunk(t):
    for a, b, txt in CHUNKS:
        if a <= t < b: return a, txt
    return None, None

# ---------------- frame composer ----------------
def compose(band, t):
    i, ts, segdur = seg_at(t)
    lay = LAYOUT[i] if t < SPEECH_END else "end"
    if lay == "end" and i == len(SEGS) - 1 and t < SPEECH_END:
        lay = "end"
    prog = ts / max(segdur, 0.01)
    zdir = 1 if i % 2 == 0 else -1
    z = 1.0 + 0.07 * (prog if zdir > 0 else 1 - prog)

    if lay == "full":
        small = band.resize((192, 108), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
        cw = 108 * W / H
        bg = small.crop((int(96 - cw / 2), 0, int(96 + cw / 2), 108)).resize((W, H), Image.BILINEAR)
        bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.45).convert("RGBA")
        fg = zoomed(band, 1.04 + 0.10 * prog)
        bg.paste(fg, (0, int(H / 2 - BH / 2) - 60))
        frame = bg
        sub_color, sub_shadow, sub_y = (255, 255, 255), True, 1330
    elif lay == "card":
        frame = SILK.copy()
        cy = 820 if i != 0 else 900
        card = zoomed(band, z).resize((CARD_W, CARD_H), Image.BILINEAR)
        frame.alpha_composite(CARD_SHADOW, (int(W / 2 - CARD_W / 2 - 60), int(cy - CARD_H / 2 - 70)))
        frame.paste(card, (int(W / 2 - CARD_W / 2), int(cy - CARD_H / 2)), CARD_MASK)
        sub_color, sub_shadow, sub_y = RED, False, cy + CARD_H / 2 + 170
    else:  # end card
        frame = SILK.copy()
        te = t - offs[-1]
        for k, (im, y) in enumerate(zip(END_TXT, (720, 850))):
            s, a = pop(te - 0.12 * k, 0.25)
            if a: paste_center(frame, im, W / 2 + (-70 if k == 0 else 80), y, s, a)
        s, a = pop(te - 0.55, 0.35)
        if a: paste_center(frame, END_LOGO, W / 2, 1120, 1.0, a)
        s, a = pop(te - 0.85, 0.25)
        if a: paste_center(frame, END_SUB, W / 2, 1240, s, a)
        return frame

    # hook title (segment 0)
    if i == 0:
        for k, (im, x, y) in enumerate(zip(HOOK, (-60, 70), (300, 410))):
            s, a = pop(ts - 0.15 * k, 0.25)
            if a: paste_center(frame, im, W / 2 + x, y, s, a)
    # "2 minutos" title
    if T_2MIN[0] <= t < T_2MIN[1] and lay == "card":
        tt = t - T_2MIN[0]
        for k, (im, x, y) in enumerate(zip(TITLE_2MIN, (-120, 60), (300, 410))):
            s, a = pop(tt - 0.15 * k, 0.25)
            if a: paste_center(frame, im, W / 2 + x, y, s, a)
    # step pills
    for a0, a1, txt, _ in PILLS:
        if a0 <= t < a1:
            s, a = pop(t - a0, 0.2)
            if lay == "card":
                cy = 820 if i != 0 else 900
                px, py = 40 + PILL_IMGS[txt].width / 2, cy - CARD_H / 2 - 20
            else:
                px, py = W / 2, H / 2 - BH / 2 - 160
            paste_center(frame, PILL_IMGS[txt], px, py, s, a)
    # word-by-word subtitles
    a0, txt = current_chunk(t)
    if txt and t < SPEECH_END:
        s, a = pop(t - a0, 0.12)
        paste_center(frame, sub_img(txt, sub_color, sub_shadow), W / 2, sub_y, s, a)
    return frame

# ---------------- pipeline ----------------
def build_band():
    path = os.path.join(W_DIR, "band.mp4")
    parts = "".join(
        f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{k}];" for k, (a, b) in enumerate(SEGS))
    cat = "".join(f"[v{k}]" for k in range(len(SEGS)))
    fc = (parts + f"{cat}concat=n={len(SEGS)}:v=1:a=0,crop=720:404:0:439,"
          f"scale={BW}:{BH}:flags=lanczos,unsharp=5:5:0.6,fps={FPS}[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[v]",
                    "-c:v", "libx264", "-crf", "12", "-preset", "fast", path], check=True)
    return path

def build_audio():
    path = os.path.join(W_DIR, "audio.wav")
    parts = "".join(
        f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,"
        f"afade=t=out:st={b - a - 0.02:.3f}:d=0.02[a{k}];" for k, (a, b) in enumerate(SEGS))
    cat = "".join(f"[a{k}]" for k in range(len(SEGS)))
    fc = (parts + f"{cat}concat=n={len(SEGS)}:v=0:a=1,apad=pad_dur={END_HOLD},"
          f"highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,"
          f"loudnorm=I=-14:TP=-1.5:LRA=9[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[a]",
                    "-ar", "48000", path], check=True)
    return path

def main():
    band_path = build_band()
    reader = subprocess.Popen(["ffmpeg", "-v", "error", "-i", band_path, "-f", "rawvideo",
                               "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    fsize = BW * BH * 3
    want = None
    if PREVIEW:
        want = {int(float(s) * FPS) for s in PREVIEW.split(",")}
        writer = None
    else:
        audio = build_audio()
        writer = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
             "-r", str(FPS), "-i", "-", "-i", audio, "-map", "0:v", "-map", "1:a",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT],
            stdin=subprocess.PIPE)
    band = Image.new("RGB", (BW, BH), (0, 0, 0))
    for n in range(NFRAMES):
        buf = reader.stdout.read(fsize)
        if len(buf) == fsize:
            band = Image.frombuffer("RGB", (BW, BH), buf, "raw", "RGB", 0, 1)
        t = n / FPS
        if want is not None:
            if n in want:
                compose(band, t).convert("RGB").save(os.path.join(W_DIR, f"prev_{n:04d}.png"))
            if n > max(want): break
            continue
        writer.stdin.write(compose(band, t).convert("RGB").tobytes())
        if n % 150 == 0: print(f"frame {n}/{NFRAMES}", flush=True)
    reader.kill()
    if writer:
        writer.stdin.close(); writer.wait()
        print("done", OUT, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
