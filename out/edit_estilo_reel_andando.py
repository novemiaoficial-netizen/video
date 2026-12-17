#!/usr/bin/env python3
"""Reel 3: 5 walking selfie clips (black beanie) -> one reel in the reference style.
Jump-cut talking head + word subtitles + CLAVE pills + inserted 'images' (own web footage card,
animated charts). Gold/white palette, NOVEM IA end card."""
import subprocess, sys, re, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WD = sys.argv[1]
OUT = os.path.join(WD, sys.argv[2] if len(sys.argv) > 2 else "final3.mp4")
CLIPS = [os.path.join(WD, f"src/c{i}.mp4") for i in range(1, 6)]
WEB_SRC = sys.argv[3] if len(sys.argv) > 3 else ""          # bruto.mp4 with the clinic website footage
PREVIEW = os.environ.get("PREVIEW")

W, H, FPS = 1080, 1920, 30
BW, BH = 1080, 606
FD = "/usr/share/fonts/opentype/inter/"
F_BOLD, F_ITAL = FD + "InterDisplay-ExtraBold.otf", FD + "InterDisplay-LightItalic.otf"
F_SEMI = FD + "InterDisplay-SemiBold.otf"
F_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
GOLD, BLACK, WHITE, GREY = (242, 186, 64), (18, 18, 18), (255, 255, 255), (200, 200, 200)
GOLD_DARK = (176, 132, 52)

# speech segments on the concatenated timeline (clip offsets 0, 10.5, 39.1, 54.7667, 63.9333)
RAW = [(0.00, 3.07), (3.77, 10.12),
       (10.50, 13.08), (13.49, 21.20), (22.07, 26.01), (26.63, 31.95), (32.27, 32.80), (33.14, 38.68),
       (39.10, 48.74), (49.22, 49.96), (50.66, 53.77),
       (54.77, 63.15),
       (63.93, 69.65), (70.01, 83.92), (84.30, 86.34), (87.23, 94.20), (94.68, 96.63), (97.19, 97.52),
       (97.86, 102.60)]
PAD = 0.05
SEGS = [(max(0, a - PAD), b + PAD) for a, b in RAW]
END_HOLD = 2.2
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
    (0.534, 3.054, "Estas personas no abandonan porque sean gente vaga."),
    (3.854, 7.434, "Abandonan porque nadie realmente les ha explicado en qué consiste el juego."),
    (7.994, 9.894, "Y yo te lo voy a explicar en tres claves."),
    (10.854, 13.094, "Todo lo que haces hoy da resultados en meses."),
    (13.514, 18.073, "Una web que tarda días y semanas en posicionarse en Google, unos"),
    (18.154, 22.554, "vídeos que publicar en tus redes sociales hasta que despega, un primer"),
    (22.634, 24.254, "cliente que contacta contigo…"),
    (24.394, 26.073, "Eso se llama el valle de la decepción."),
    (27.094, 27.794, "¿Qué quiere decir eso?"),
    (28.214, 30.014, "Que estás trabajando, pero nadie lo ve."),
    (30.274, 32.014, "Y ahí es donde la gente empieza a rendirse."),
    (33.194, 37.834, "A realmente un paso de que su negocio funcione, empiece a escalar y funcione."),
    (39.674, 44.654, "El segundo error, y para mí el más clave, es medir el resultado en vez del proceso."),
    (45.194, 46.734, "Las ventas son estadísticas."),
    (46.934, 51.854, "Es decir, si cada veinte llamadas solo cierras una, cada no, no es un fracaso,"),
    (52.054, 53.694, "es un cinco por ciento de cierre de venta."),
    (55.194, 57.834, "El que no entiende esto se hunde y entonces abandona y"),
    (57.874, 59.034, "decide no seguir con ello."),
    (59.374, 63.134, "Pero el que lo entiende, sigue y ese porcentaje aumenta con el tiempo."),
    (64.374, 65.774, "Y la tercera es biológica."),
    (65.914, 66.174, "¿Por qué?"),
    (66.534, 68.934, "Porque tu cerebro busca una gratificación inmediata."),
    (69.294, 70.974, "Y eso, las redes lo empeoran."),
    (71.114, 71.394, "¿Por qué?"),
    (71.834, 74.894, "Porque te empiezas a comparar con los resultados de otros y crees que tú"),
    (74.934, 78.594, "puedes obtener los mismos resultados en el mismo plazo o en un plazo más corto."),
    (79.034, 79.974, "Y no, eso no es así."),
    (80.114, 84.434, "Tus resultados llegarán según el proceso y el esfuerzo que pongas y la"),
    (84.474, 86.314, "constancia que le des a tu trabajo."),
    (87.494, 90.654, "Las personas que llegan lejos construyen rutinas, sistemas y"),
    (90.694, 96.014, "procesos en los cuales, aunque un día no te apetezca trabajar o realizar"),
    (96.054, 98.354, "las tareas, ellos las realizan."),
    (98.474, 100.854, "Y esas son las personas que realmente llegan lejos, los que"),
    (100.894, 102.600, "ponen el trabajo y el esfuerzo."),
]
KEYWORDS = {"abandonan", "juego", "claves", "meses", "google", "valle", "decepción", "nadie", "rendirse",
            "escalar", "proceso", "estadísticas", "fracaso", "cinco", "ciento", "biológica", "cerebro",
            "inmediata", "gratificación", "redes", "comparar", "constancia", "esfuerzo", "rutinas", "sistemas",
            "procesos", "lejos", "error", "vaga", "tres", "resultado", "abandona", "hunde", "aumenta"}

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
        if w[-1] in ",.?!:…" or len(cur) >= 3 or len(text) + len(nxt) + 1 > 15 or i == len(ws) - 1:
            res.append([s2o(cur[0][0]), s2o(cur[-1][1]), re.sub(r"[,.!:…]", "", text).lower()]); cur = []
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
    f = font(path, size); tr = int(size * track)
    glyphs, x = [], 0
    for wi, word in enumerate(words.split(" ")):
        col = hl if re.sub(r"[¿?¡!%]", "", word.lower()) in KEYWORDS else base
        if wi: x += int(f.getlength(" ")) + tr
        for ch in word:
            glyphs.append((ch, x, col)); x += int(f.getlength(ch)) + tr
    w, h = max(1, x) + 60, int(size * 1.5) + 60
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
        for ch, cx, _ in glyphs: d.text((30 + cx, 33), ch, font=f, fill=(0, 0, 0, 210))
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

def ease(p): p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3

def pill(txt, bg, fg=BLACK, size=46):
    t = text_img(txt, size, track=0.0, base=fg, hl=fg)
    w, h = t.width + 64, t.height + 34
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

def zoom_img(im, z, fx=0.5, fy=0.35):
    if z <= 1.0001: return im
    w, h = im.size; cw, ch = w / z, h / z; x0, y0 = (w - cw) * fx, (h - ch) * fy
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.BILINEAR)

SMALL = {k: text_img(k, 40, path=F_SEMI, track=-0.02, base=c, hl=c) for k, c in
         [("lo que esperas", (150, 150, 150)), ("la realidad", GOLD_DARK), ("tiempo", (150, 150, 150)),
          ("resultados", (150, 150, 150)), ("aquí abandonan", (200, 60, 60))]}

def valley_graphic(p, w=900, h=620):
    """Expected (straight) vs real (flat then exponential) results; the gap = valley of disappointment."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 70, h - 80, w - 30, 40
    d.line([(x0, y1), (x0, y0), (x1, y0)], fill=(120, 120, 120, 255), width=6)
    n = 80
    exp_pts = [(x0 + (x1 - x0) * k / n, y0 - (y0 - y1) * 0.85 * k / n) for k in range(n + 1)]
    real_pts = [(x0 + (x1 - x0) * k / n, y0 - (y0 - y1) * 0.95 * ((k / n) ** 4.2)) for k in range(n + 1)]
    q = ease(p / 0.75)
    m = max(2, int(n * q))
    # shaded valley
    if q > 0.3:
        poly = exp_pts[:m] + real_pts[:m][::-1]
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).polygon(poly, fill=(220, 60, 60, int(60 * min(1, (q - 0.3) / 0.3))))
        im.alpha_composite(sh); d = ImageDraw.Draw(im)
    for k in range(0, m - 1, 2):           # dashed expectation line
        d.line([exp_pts[k], exp_pts[k + 1]], fill=(160, 160, 160, 255), width=8)
    d.line(real_pts[:m], fill=GOLD_DARK + (255,), width=12, joint="curve")
    a = ease((p - 0.55) / 0.3)
    if a > 0:
        for key, (cx, cy) in [("lo que esperas", (x0 + 260, y0 - 330)), ("la realidad", (x1 - 150, y1 + 40)),
                              ("aquí abandonan", (x0 + 470, y0 - 140)), ("tiempo", (x1 - 70, y0 + 40))]:
            paste_c(im, SMALL[key], cx, cy, 1.0, a)
    return im

def dots_graphic(p, w=760, h=640):
    """1 out of 20 calls closes = 5%."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cols, rows, r = 5, 4, 46
    shown = int(20 * ease(p / 0.6))
    for k in range(shown):
        cx = 90 + (k % cols) * 145; cy = 70 + (k // cols) * 125
        if k == 13:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GOLD + (255,))
            d.line([(cx - 20, cy), (cx - 5, cy + 16), (cx + 22, cy - 16)], fill=WHITE + (255,), width=9)
        else:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(215, 215, 215, 255))
            d.line([(cx - 14, cy - 14), (cx + 14, cy + 14)], fill=(170, 170, 170, 255), width=7)
            d.line([(cx - 14, cy + 14), (cx + 14, cy - 14)], fill=(170, 170, 170, 255), width=7)
    return im
PCT = text_img("5% cierre", 150, base=BLACK, hl=BLACK)

STACK = [pill(t, c, f, 92) for t, c, f in [("rutinas", BLACK, WHITE), ("sistemas", BLACK, WHITE), ("procesos", GOLD, BLACK)]]
STACK_T = [s for s in (87.95, 88.9, 90.7)]          # when each word is said (source time)

BIG3 = text_img("3", 520, base=GOLD_DARK, hl=GOLD_DARK)
BIG3_SUB = text_img("claves", 130, path=F_ITAL, base=BLACK, hl=BLACK)

BRAIN_LBL = [text_img("lo que quieres: ya", 42, path=F_SEMI, track=-0.02, base=(200, 60, 60), hl=(200, 60, 60)),
             text_img("lo real: con tiempo", 42, path=F_SEMI, track=-0.02, base=GOLD_DARK, hl=GOLD_DARK)]
def brain_graphic(p, w=820, h=320):
    """'instant gratification' loading bar that fills instantly vs slowly."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for row, (label, speed, col) in enumerate([("lo que quieres", 4.0, (200, 60, 60)), ("lo real", 0.6, GOLD_DARK)]):
        y = 70 + row * 150
        lbl = BRAIN_LBL[row]; im.alpha_composite(lbl, (6, y - lbl.height - 14))
        d.rounded_rectangle((0, y, w, y + 56), 28, fill=(225, 225, 225, 255))
        f = min(1.0, p * speed)
        if f > 0.05: d.rounded_rectangle((0, y, int(w * f), y + 56), 28, fill=col + (255,))
    return im

# ---------------- inserts (source times) ----------------
# kind: card | valley | dots | three | brain | stack
INSERTS = [
    (7.99, 10.17, "three", [], None),
    (13.51, 18.10, "card", [("tu web", F_BOLD, 120, BLACK), ("tarda en Google", F_ITAL, 84, BLACK)], "SEO"),
    (24.39, 30.05, "valley", [("el valle de", F_ITAL, 84, BLACK), ("la decepción", F_BOLD, 116, GOLD_DARK)], None),
    (45.19, 53.75, "dots", [("las ventas son", F_ITAL, 80, BLACK), ("estadística", F_BOLD, 120, GOLD_DARK)], None),
    (66.53, 68.98, "brain", [("tu cerebro busca", F_ITAL, 80, BLACK), ("gratificación", F_BOLD, 112, BLACK),
                             ("inmediata", F_BOLD, 112, GOLD_DARK)], None),
    (87.49, 91.80, "stack", [("los que llegan lejos", F_ITAL, 80, BLACK), ("construyen", F_BOLD, 116, BLACK)], None),
]
INS_OUT = [(s2o(a), s2o(b)) for a, b, *_ in INSERTS]
TITLE_IMGS = [[text_img(t, s, path=p, base=c, hl=c) for t, p, s, c in ins[3]] for ins in INSERTS]
CARD_PILLS = {k: pill(ins[4], GOLD) for k, ins in enumerate(INSERTS) if ins[4]}

FACE_PILLS = [(s2o(10.6), s2o(13.4), pill("CLAVE 1", GOLD, BLACK, 52)),
              (s2o(39.2), s2o(44.7), pill("CLAVE 2", GOLD, BLACK, 52)),
              (s2o(63.95), s2o(66.5), pill("CLAVE 3", GOLD, BLACK, 52))]

_g = np.zeros((H, W, 4), np.uint8)
_a = np.clip(1 - np.arange(H) / 700.0, 0, 1) ** 1.6 * 150
_g[..., 3] = _a[:, None].astype(np.uint8)
TOP_GRAD = Image.fromarray(_g, "RGBA")
HOOK = [text_img("por qué la gente", 86, base=WHITE, hl=WHITE, shadow=True),
        text_img("abandona su negocio", 92, path=F_ITAL, base=WHITE, hl=WHITE, shadow=True)]
HOOK_END = s2o(7.4)
END = [text_img("constancia", 140, base=BLACK, hl=BLACK), text_img("> motivación", 104, path=F_ITAL, base=BLACK, hl=BLACK)]
END_LOGO = text_img("N O V E M   I A", 96, path=F_SERIF, track=0.0, base=GOLD_DARK, hl=GOLD_DARK)
END_SUB = text_img("síguenos para más", 54, base=BLACK, hl=BLACK, track=-0.03)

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
    if i >= len(SEGS):
        fr = SILK.copy(); te = ts
        for k, (im, x, y) in enumerate(zip(END, (-40, 80), (720, 860))):
            s, a = pop(te - 0.12 * k, 0.25)
            if a: paste_c(fr, im, W / 2 + x, y, s, a)
        s, a = pop(te - 0.5, 0.35)
        if a: paste_c(fr, END_LOGO, W / 2, 1120, 1.0, a)
        s, a = pop(te - 0.8, 0.25)
        if a: paste_c(fr, END_SUB, W / 2, 1235, s, a)
        return fr
    k = insert_at(t)
    if k is None:
        prog = ts / max(sd, 0.01)
        z = (1.0 if i % 2 == 0 else 1.15) + 0.04 * prog
        fr = zoom_img(face, z).convert("RGBA"); on_silk = False
        fr.alpha_composite(TOP_GRAD)
        if t < HOOK_END:
            for j, (im, x, y) in enumerate(zip(HOOK, (-60, 40), (330, 440))):
                s, a = pop(t - 0.15 * j, 0.25)
                if a: paste_c(fr, im, W / 2 + x, y, s, a)
        for a0, a1, pim in FACE_PILLS:
            if a0 <= t < a1:
                s, a = pop(t - a0, 0.2); paste_c(fr, pim, W / 2, 330, s, a)
        sub_y = 1380
    else:
        kind = INSERTS[k][2]; a0, a1 = INS_OUT[k]; ti = t - a0; prog = ti / max(a1 - a0, 0.01)
        fr = SILK.copy(); on_silk = True; sub_y = 1560
        if kind == "card":
            cy = 900
            card = zoom_img(ins_frames[k], 1.0 + 0.08 * prog, 0.5, 0.5).resize((CW, CH), Image.BILINEAR)
            s, a = pop(ti, 0.22)
            cimg = card.convert("RGBA"); cimg.putalpha(CMASK)
            fr.alpha_composite(CSHADOW, (int(W / 2 - CW / 2 - 60), int(cy - CH / 2 - 70)))
            paste_c(fr, cimg, W / 2, cy + (1 - a) * 80, 0.94 + 0.06 * a, a)
            if k in CARD_PILLS:
                s2, a2 = pop(ti - 0.2, 0.2)
                if a2: paste_c(fr, CARD_PILLS[k], 40 + CARD_PILLS[k].width / 2, cy - CH / 2 - 10, s2, a2)
            sub_y = cy + CH / 2 + 170
        elif kind == "valley":
            paste_c(fr, valley_graphic(ti / 3.2), W / 2, 980)
        elif kind == "dots":
            paste_c(fr, dots_graphic(ti / 3.0), W / 2, 930)
            s, a = pop(ti - 4.6, 0.3)
            if a: paste_c(fr, PCT, W / 2, 1340, s, a)
            sub_y = 1580
        elif kind == "three":
            s, a = pop(ti, 0.3); paste_c(fr, BIG3, W / 2, 820, s, a)
            s, a = pop(ti - 0.25, 0.25)
            if a: paste_c(fr, BIG3_SUB, W / 2 + 40, 1140, s, a)
            sub_y = 1420
        elif kind == "brain":
            paste_c(fr, brain_graphic(ti / 2.2), W / 2, 1060)
            sub_y = 1420
        elif kind == "stack":
            for j, (pim, st) in enumerate(zip(STACK, STACK_T)):
                s, a = pop(t - s2o(st), 0.22)
                if a: paste_c(fr, pim, W / 2, 820 + j * 170, s, a)
            sub_y = 1460
        n_t = len(TITLE_IMGS[k])
        for j, im in enumerate(TITLE_IMGS[k]):
            s, a = pop(ti - 0.12 * j, 0.25)
            ty = (300 if kind in ("card", "valley", "dots") else 340) + j * 120
            if kind == "brain": ty = 520 + j * 130
            if a: paste_c(fr, im, W / 2 + (-50 if j % 2 == 0 else 60) * (1 if n_t > 1 else 0), ty, s, a)
    a0, txt = chunk_at(t)
    if txt:
        s, a = pop(t - a0, 0.12)
        paste_c(fr, sub(txt, on_silk), W / 2, sub_y, s, a)
    return fr

# ---------------- pipeline ----------------
def ff(args): subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, check=True)

def build_concat():
    p = os.path.join(WD, "concat.mp4")
    ins = sum([["-i", c] for c in CLIPS], [])
    fc = "".join(f"[{k}:v]fps={FPS},scale=720:1280,setsar=1[v{k}];" for k in range(5))
    fc += "".join(f"[v{k}][{k}:a]" for k in range(5)) + "concat=n=5:v=1:a=1[v][a]"
    ff(ins + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "12",
              "-preset", "fast", "-c:a", "pcm_s16le", p.replace(".mp4", ".mov")])
    return p.replace(".mp4", ".mov")

def build_face(src):
    p = os.path.join(WD, "face3.mp4")
    parts = "".join(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{k}];" for k, (a, b) in enumerate(SEGS))
    cat = "".join(f"[v{k}]" for k in range(len(SEGS)))
    ff(["-i", src, "-filter_complex", parts + f"{cat}concat=n={len(SEGS)}:v=1:a=0,"
        f"scale=1080:1920:flags=lanczos,eq=contrast=1.06:saturation=1.1:brightness=-0.01,unsharp=5:5:0.4,fps={FPS}[v]",
        "-map", "[v]", "-c:v", "libx264", "-crf", "14", "-preset", "fast", p])
    return p

def build_audio(src):
    p = os.path.join(WD, "audio3.wav")
    parts = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,"
                    f"afade=t=out:st={b - a - 0.02:.3f}:d=0.02[a{k}];" for k, (a, b) in enumerate(SEGS))
    cat = "".join(f"[a{k}]" for k in range(len(SEGS)))
    ff(["-i", src, "-filter_complex", parts + f"{cat}concat=n={len(SEGS)}:v=0:a=1,apad=pad_dur={END_HOLD},"
        "highpass=f=90,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,"
        "loudnorm=I=-14:TP=-1.5:LRA=9[a]", "-map", "[a]", "-ar", "48000", p])
    return p

def load_inserts():
    out = {}
    for k, ins in enumerate(INSERTS):
        if ins[2] != "card" or not WEB_SRC: continue
        a, b = INS_OUT[k]; dur = b - a + 0.2
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "17.8", "-t", f"{dur:.2f}", "-i", WEB_SRC,
                              "-vf", f"crop=720:404:0:439,scale={BW}:{BH}:flags=lanczos,unsharp=5:5:0.6,fps={FPS}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        n = len(raw) // (BW * BH * 3)
        out[k] = [Image.frombuffer("RGB", (BW, BH), raw[j * BW * BH * 3:(j + 1) * BW * BH * 3], "raw", "RGB", 0, 1)
                  for j in range(n)]
    return out

def main():
    src = build_concat()
    fp = build_face(src)
    ins = load_inserts()
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", fp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                          stdout=subprocess.PIPE)
    fs = W * H * 3
    want = {int(float(s) * FPS) for s in PREVIEW.split(",")} if PREVIEW else None
    wr = None
    if want is None:
        au = build_audio(src)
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
            if n in want: compose(face, frames, t).convert("RGB").save(os.path.join(WD, f"p3_{n:04d}.png"))
            if n > max(want): break
            continue
        wr.stdin.write(compose(face, frames, t).convert("RGB").tobytes())
        if n % 300 == 0: print(f"frame {n}/{NFRAMES}", flush=True)
    rd.kill()
    if wr:
        wr.stdin.close(); wr.wait(); print("done", OUT, f"{TOTAL:.2f}s")

if __name__ == "__main__":
    main()
