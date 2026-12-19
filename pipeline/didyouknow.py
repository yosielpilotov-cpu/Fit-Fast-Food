"""DID YOU KNOW? series - animated characters (presenter with lip-sync to the narration).
Usage: python3 didyouknow.py stills 0:3 1:2 ...   |   python3 didyouknow.py video 0 1 2 ...
Needs tl_en.json + voice_en.wav from tl.py (mouth follows the voice loudness)."""
import sys, json, math, random, os, subprocess
import numpy as np
import food as F
from food import *
from additives import chip

SERIES = 1
SKIN = (0.78, 0.56, 0.42); SKIN_D = (0.66, 0.45, 0.33)
HAIR = (0.18, 0.12, 0.10)
SHIRT = GREEN; SHIRT_D = ORANGE
GRAY = (0.80, 0.80, 0.83)

# ---------- voice envelope for lip-sync ----------
ENV = None; ENV_FPS = 60
def load_env():
    global ENV
    if ENV is not None or not os.path.exists("voice_en.wav"): return
    import soundfile as sf
    a, sr = sf.read("voice_en.wav"); a = a.mean(1) if a.ndim > 1 else a
    hop = sr // ENV_FPS; n = len(a) // hop
    e = np.sqrt((a[:n*hop].reshape(n, hop)**2).mean(1)); e = e / (np.percentile(e, 98) + 1e-9)
    ENV = np.clip(np.convolve(e, np.ones(3)/3, mode="same"), 0, 1)
def mouth_at(tg):
    if ENV is None: return 0.5 + 0.5*math.sin(tg*18) if tg >= 0 else 0
    i = int(tg*ENV_FPS); return float(ENV[i]) if 0 <= i < len(ENV) else 0.0

# ---------- characters ----------
def arm(c, sx, sy, ang, length, col, hand=True, wave=0):
    ex = sx + math.cos(ang)*length*0.55; ey = sy + math.sin(ang)*length*0.55
    a2 = ang + wave
    hx = ex + math.cos(a2)*length*0.5; hy = ey + math.sin(a2)*length*0.5
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgb(*col); c.set_line_width(52); c.move_to(sx, sy); c.line_to(ex, ey); c.stroke()
    c.set_source_rgb(*SKIN); c.set_line_width(40); c.move_to(ex, ey); c.line_to(hx, hy); c.stroke()
    if hand: c.arc(hx, hy, 30, 0, 2*math.pi); c.fill()
    return hx, hy

def presenter(c, x, y, s, t, mouth=0.0, expr="smile", arm_l=None, arm_r=None, look=0.0):
    """x,y = center of the head. arm angles in radians (None = resting). expr: smile | wow | wink"""
    c.save(); c.translate(x, y + 6*math.sin(t*2.2)); c.scale(s, s)
    # ponytail behind
    c.set_source_rgb(*HAIR); c.save(); c.translate(105, -40); c.rotate(0.35 + 0.08*math.sin(t*3))
    c.move_to(0, 0); c.curve_to(70, 40, 60, 170, 10, 210); c.curve_to(-10, 150, -20, 60, 0, 0); c.fill(); c.restore()
    # torso
    c.set_source_rgb(*SHIRT); c.move_to(-175, 330); c.curve_to(-175, 175, -120, 150, 0, 150); c.curve_to(120, 150, 175, 175, 175, 330)
    c.line_to(185, 520); c.line_to(-185, 520); c.close_path(); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -70, 250, 140, 70, 20); c.fill()
    text(c, "FFF", 0, 300, 44, SHIRT_D)
    # neck
    c.set_source_rgb(*SKIN_D); rrect(c, -36, 90, 72, 80, 20); c.fill()
    # arms
    hands = {}
    for side, ang in (("l", arm_l), ("r", arm_r)):
        sx = -150 if side == "l" else 150
        if ang is None: ang = math.radians(100 if side == "l" else 80)
        hands[side] = arm(c, sx, 210, ang, 300, SHIRT)
    # head
    c.set_source_rgb(*SKIN); c.arc(0, 0, 120, 0, 2*math.pi); c.fill()
    c.arc(-118, 10, 22, 0, 2*math.pi); c.fill(); c.arc(118, 10, 22, 0, 2*math.pi); c.fill()
    # hair top
    c.set_source_rgb(*HAIR); c.move_to(-125, 10); c.curve_to(-140, -150, 140, -160, 126, 5)
    c.curve_to(90, -70, -30, -95, -125, 10); c.fill()
    # eyes (blink every ~3.1 s)
    bl = 1 - clamp(1 - abs(((t + 0.4) % 3.1) - 0.08)/0.08)
    ex_ = 8*look
    for sx in (-45, 45):
        if expr == "wink" and sx == 45:
            c.set_source_rgb(*INK); c.set_line_width(7); c.arc(sx+ex_, 0, 16, math.pi*1.1, math.pi*1.9); c.stroke(); continue
        h = (26 if expr == "wow" else 20)*max(0.08, bl)
        c.save(); c.translate(sx+ex_, 0); c.scale(1, h/14); c.set_source_rgb(*INK); c.arc(0, 0, 14, 0, 2*math.pi); c.fill(); c.restore()
        if bl > 0.5: c.set_source_rgb(1, 1, 1); c.arc(sx+ex_+5, -5, 4, 0, 2*math.pi); c.fill()
    # brows
    by = -48 if expr == "wow" else -38
    c.set_source_rgb(*HAIR); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-45, 45): c.move_to(sx-20, by+3); c.line_to(sx+20, by-3 if sx > 0 else by+3); c.stroke()
    # cheeks
    c.set_source_rgba(0.95, 0.45, 0.5, 0.35); c.arc(-72, 38, 18, 0, 2*math.pi); c.fill(); c.arc(72, 38, 18, 0, 2*math.pi); c.fill()
    # mouth: open ellipse driven by the voice, smile when closed
    m = clamp(mouth)
    if expr == "wow" and m < 0.2: m = 0.45
    if m > 0.08:
        c.save(); c.translate(0, 58); c.scale(1, (8 + 30*m)/22)
        c.set_source_rgb(0.45, 0.12, 0.15); c.arc(0, 0, 22 + 6*m, 0, 2*math.pi); c.fill(); c.restore()
        c.set_source_rgb(0.95, 0.5, 0.55); c.arc(0, 58 + (8+30*m)*0.45, 12, 0, 2*math.pi); c.fill()
    else:
        c.set_source_rgb(0.45, 0.12, 0.15); c.set_line_width(8); c.arc(0, 40, 32, math.pi*0.2, math.pi*0.8); c.stroke()
    c.restore()
    return {k: (x + v[0]*s, y + v[1]*s) for k, v in hands.items()}

def mini_person(c, x, y, s, col, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(*col, a); c.arc(0, -70, 34, 0, 2*math.pi); c.fill()
    c.move_to(-50, 60); c.curve_to(-50, -20, -30, -28, 0, -28); c.curve_to(30, -28, 50, -20, 50, 60); c.close_path(); c.fill()
    c.restore()

def customer(c, x, y, s, t, mouth=0.0):
    """second character: guy holding a meal prep"""
    c.save(); c.translate(x, y + 5*math.sin(t*2.5+1)); c.scale(s, s)
    sk = (0.93, 0.76, 0.62)
    c.set_source_rgb(0.25, 0.45, 0.65); c.move_to(-170, 330); c.curve_to(-170, 175, -120, 150, 0, 150); c.curve_to(120, 150, 170, 175, 170, 330)
    c.line_to(180, 520); c.line_to(-180, 520); c.close_path(); c.fill()
    c.set_source_rgb(*sk); rrect(c, -34, 90, 68, 80, 20); c.fill(); c.arc(0, 0, 115, 0, 2*math.pi); c.fill()
    c.set_source_rgb(0.42, 0.26, 0.14); c.move_to(-118, -5); c.curve_to(-120, -150, 120, -150, 118, -5); c.curve_to(80, -80, -60, -90, -118, -5); c.fill()
    bl = 1 - clamp(1 - abs(((t + 1.7) % 3.4) - 0.08)/0.08)
    for sx in (-42, 42):
        c.save(); c.translate(sx, 0); c.scale(1, max(0.08, bl)*1.4); c.set_source_rgb(*INK); c.arc(0, 0, 13, 0, 2*math.pi); c.fill(); c.restore()
    c.set_source_rgb(0.45, 0.12, 0.15); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(0, 38, 34, math.pi*0.15, math.pi*0.85); c.stroke()
    c.restore()

# ---------- props ----------
def broccoli(c, x, y, s, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(0.55, 0.75, 0.35, a); rrect(c, -22, 0, 44, 120, 18); c.fill()
    for dx, dy, r in ((-50, -10, 50), (50, -10, 50), (0, -45, 58), (-25, 15, 40), (28, 15, 40)):
        c.set_source_rgba(0.27, 0.58, 0.28, a); c.arc(dx, dy, r, 0, 2*math.pi); c.fill()
    c.restore()

def oats(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.98, 0.95, 0.88); c.arc(0, 0, 95, 0, math.pi); c.close_path(); c.fill()
    r = random.Random(4)
    for i in range(18):
        c.set_source_rgb(0.86, 0.74, 0.52); c.save(); c.translate(r.uniform(-75, 75), r.uniform(-8, 10)); c.rotate(r.uniform(0, 3))
        c.scale(1, 0.55); c.arc(0, 0, 14, 0, 2*math.pi); c.fill(); c.restore()
    c.set_source_rgb(*GREEN); c.arc(0, 0, 100, 0, math.pi); c.line_to(-100, 0); c.close_path(); c.set_line_width(0)
    c.move_to(-100, 0); c.arc_negative(0, 0, 100, math.pi, 0); c.fill()
    c.set_source_rgb(*SHIRT_D); c.move_to(-100, 0); c.arc_negative(0, 0, 100, math.pi, 0); c.close_path(); c.set_line_width(6); c.stroke()
    c.restore()

def beans(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s); r = random.Random(8)
    for i in range(9):
        c.save(); c.translate(r.uniform(-70, 70), r.uniform(-40, 40)); c.rotate(r.uniform(0, 3)); c.scale(1, 0.62)
        c.set_source_rgb(*r.choice([(0.55, 0.2, 0.2), (0.45, 0.16, 0.16), (0.2, 0.15, 0.13)])); c.arc(0, 0, 30, 0, 2*math.pi); c.fill(); c.restore()
    c.restore()

def berries(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    for dx, dy, col in ((-40, 10, (0.3, 0.35, 0.7)), (25, 25, (0.25, 0.3, 0.62)), (0, -30, (0.85, 0.2, 0.3)), (55, -20, (0.33, 0.38, 0.75)), (-60, -35, (0.85, 0.22, 0.32))):
        c.set_source_rgb(*col); c.arc(dx, dy, 34, 0, 2*math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 0.35); c.arc(dx-10, dy-10, 8, 0, 2*math.pi); c.fill()
    c.restore()

def belly_icon(c, x, y, p):
    c.save(); c.translate(x, y); c.scale(p, p)
    c.set_source_rgb(1, 1, 1); c.arc(0, 0, 95, 0, 2*math.pi); c.fill()
    c.set_source_rgb(*SHIRT_D); c.set_line_width(8); c.arc(0, 0, 95, 0, 2*math.pi); c.stroke()
    text(c, "FULL", 0, 18, 52, SHIRT_D); c.restore()

def heart_icon(c, x, y, p):
    c.save(); c.translate(x, y); c.scale(p, p)
    c.set_source_rgb(1, 1, 1); c.arc(0, 0, 95, 0, 2*math.pi); c.fill()
    c.set_source_rgb(*SHIRT_D); c.set_line_width(8); c.arc(0, 0, 95, 0, 2*math.pi); c.stroke()
    c.set_source_rgb(*RED); c.move_to(0, 45); c.curve_to(-90, -10, -40, -70, 0, -30); c.curve_to(40, -70, 90, -10, 0, 45); c.fill()
    c.restore()

def loop_icon(c, x, y, p, t):
    c.save(); c.translate(x, y); c.scale(p, p)
    c.set_source_rgb(1, 1, 1); c.arc(0, 0, 95, 0, 2*math.pi); c.fill()
    c.set_source_rgb(*SHIRT_D); c.set_line_width(8); c.arc(0, 0, 95, 0, 2*math.pi); c.stroke()
    c.rotate(t*2); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.arc(0, 0, 45, 0.3, 5.6); c.stroke()
    c.move_to(45*math.cos(5.6)+18, 45*math.sin(5.6)-4); c.line_to(45*math.cos(5.6), 45*math.sin(5.6)); c.line_to(45*math.cos(5.6)-6, 45*math.sin(5.6)-22); c.stroke()
    c.restore()

def series_tag(c, a=1.0):
    chip(c, W/2, 175, "DID YOU KNOW?", ORANGE, size=48, a=a)

def bubble(c, x, y, lines, p, size=58, col=INK):
    if p <= 0: return
    c.save(); c.translate(x, y); s = back(p); c.scale(s, s)
    c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    w = max(c.text_extents(l)[4] for l in lines) + 70; h = len(lines)*size*1.2 + 50
    c.set_source_rgb(1, 1, 1); rrect(c, -w/2, -h/2, w, h, 36); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(6); rrect(c, -w/2, -h/2, w, h, 36); c.stroke()
    for i, l in enumerate(lines): text(c, l, 0, -h/2 + 25 + size*0.9 + i*size*1.2, size, col)
    c.restore()

# ---------- scenes (t = scene time; G = global time for lip-sync) ----------
G0 = [0.0]
def talk(t): return mouth_at(G0[0] + t)

def S_hook(c, t, d, dur, L):
    background(c, t); series_tag(c, ease(t/0.3))
    presenter(c, 300, 560, 0.85, t, talk(t), "wow" if t < 0.8 else "smile", arm_r=math.radians(-60 + 10*math.sin(t*5)) if t > 2.6 else None)
    # 10 people, only 1 colored
    for i in range(10):
        st = 1.2 + i*0.08
        if t < st: continue
        p = back((t-st)/0.25); col = GREEN if i == 9 else GRAY
        mini_person(c, 600 + (i % 5)*100, 470 + (i // 5)*190, 0.75*p, col)
    if t > 2.4: chip(c, 800, 900, "ONLY 1 IN 10", RED, size=48, a=ease((t-2.4)/0.3))
    if t > 3.9: bubble(c, 800, 1080, ["eats enough", "FIBER"], (t-3.9)/0.35, 52)

def S_what(c, t, d, dur, L):
    background(c, t); series_tag(c)
    presenter(c, 300, 600, 0.85, t, talk(t), "smile", arm_r=math.radians(-25), look=1)
    broccoli(c, 770, 560, 1.4*back((t-1.2)/0.35)) if t > 1.2 else None
    bubble(c, 760, 900, ["FIBER = the part", "of plants your body", "can't digest"], (t-0.8)/0.35, 46)
    if t > 3.4: chip(c, 760, 1110, "...that's why it works", ORANGE, size=44, a=ease((t-3.4)/0.3))

def S_why(c, t, d, dur, L):
    background(c, t); series_tag(c)
    presenter(c, W/2, 520, 0.8, t, talk(t), "smile", arm_l=math.radians(200 + 15*math.sin(t*4)), arm_r=math.radians(-20 - 15*math.sin(t*4)))
    items = ((belly_icon, "Full longer", 0.8), (loop_icon, "Keeps things moving", 2.2), (heart_icon, "Can help lower cholesterol", 3.3))
    for i, (fn, lab, st) in enumerate(items):
        if t < st: continue
        p = back((t-st)/0.3); x = W/2 + (i-1)*330; y = 1020
        if fn is loop_icon: fn(c, x, y, p, t)
        else: fn(c, x, y, p)
        lines = wrap(c, lab, 34, 300)
        for k, ln in enumerate(lines): text(c, ln, x, y + 145 + k*40, 34, INK, a=ease((t-st)/0.3))

def S_grams(c, t, d, dur, L):
    background(c, t); series_tag(c)
    presenter(c, 260, 640, 0.8, t, talk(t), "smile", arm_r=math.radians(-40))
    p = back((t-1.3)/0.35)
    if t > 1.3:
        c.save(); c.translate(720, 620); c.scale(p, p)
        c.set_source_rgb(*ORANGE); rrect(c, -290, -170, 580, 340, 50); c.fill()
        n = int(21 + 17*ease((t-1.9)/0.6))
        text(c, f"21–{n} g", 0, 20, 120, (1, 1, 1)); text(c, "fiber / day", 0, 110, 56, (1, 1, 1)); c.restore()
    if t > 0.4: chip(c, 720, 380, "most adults need", INK, size=44, a=ease((t-0.4)/0.3))

def S_foods(c, t, d, dur, L):
    background(c, t); series_tag(c)
    presenter(c, W/2, 470, 0.72, t, talk(t), "smile", arm_l=math.radians(215), arm_r=math.radians(-35))
    foods = ((oats, "OATS", 1.2), (beans, "BEANS", 1.9), (berries, "BERRIES", 2.5), (broccoli, "VEGGIES", 3.2))
    for i, (fn, lab, st) in enumerate(foods):
        if t < st: continue
        p = back((t-st)/0.3); x = 180 + i*240; y = 1060
        fn(c, x, y - (20 if fn is broccoli else 0), 1.15*p)
        chip(c, x, y + 150, lab, ORANGE, size=36, a=ease((t-st)/0.3))

def S_meal(c, t, d, dur, L):
    background(c, t); series_tag(c)
    customer(c, 230, 560, 0.7, t)
    presenter(c, 820, 560, 0.7, t, talk(t), "wink" if t > 4.2 else "smile", arm_l=math.radians(200))
    meal_prep(c, W/2, 980, t, 0.95)
    for (tx, ty, word, st) in ((W/2-190, 790, "VEGGIES", 2.3), (W/2+190, 790, "PROTEIN", 3.1), (W/2+190, 1210, "CARBS", 3.7)):
        if t < st: continue
        p = back((t-st)/0.3); c.save(); c.translate(tx, ty); c.scale(p, p)
        c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(38); w = c.text_extents(word)[4]
        c.set_source_rgb(*ORANGE); rrect(c, -w/2-22, -34, w+44, 58, 29); c.fill(); text(c, word, 0, 10, 38, (1, 1, 1)); c.restore()

SCENES = [S_hook, S_what, S_why, S_grams, S_foods, S_meal, F.S_end]
L = dict(F.LANG["en"])
L["question"] = "What should we explain next?"
L["follow"] = "Follow for more Did You Know"
L["caps"] = ["Did you know fewer than 1 in 10 American adults eat enough fiber?",
             "Fiber is the part of plants your body can't digest... that's why it works.",
             "It keeps you full longer, keeps things moving, and can help lower cholesterol.",
             "Most adults need about 21 to 38 grams a day.",
             "Easy wins: oats, beans, berries, and veggies on your plate.",
             "That's why our meal preps are balanced: veggies, protein, and carbs.",
             ""]
L["keys"] = ["FIBER?", "FIBER", "DIGEST...", "FULL", "MOVING,", "CHOLESTEROL.", "OATS,", "BEANS,", "BERRIES,", "VEGGIES", "BALANCED:", "PROTEIN,", "CARBS."]

def frame(idx, t, tl):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    lead = tl["lead"][idx] if tl else 0; dur = tl["spoken"][idx] if tl else 3; d = tl["scenes"][idx] if tl else 4
    G0[0] = tl["offsets"][idx] if tl else 0
    SCENES[idx](c, t, d, dur, L)
    if L["caps"][idx]: caption(c, L["caps"][idx], max(0, t-lead) if tl else t, dur, y=1500)
    return s, c

def render(tl, idx, out):
    F.KEYWORDS.clear(); F.KEYWORDS.update(L["keys"]); load_env()
    n = int(round(tl["scenes"][idx]*FPS)); tmp = out + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        t = i/FPS; s, c = frame(idx, t, tl)
        if t < 0.12: c.set_source_rgba(1, 1, 1, 1-t/0.12); c.paint()
        s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

if __name__ == "__main__":
    tl = json.load(open("tl_en.json")) if os.path.exists("tl_en.json") else None
    F.KEYWORDS.clear(); F.KEYWORDS.update(L["keys"]); load_env()
    if sys.argv[1] == "stills":
        for a in sys.argv[2:]:
            i, t = a.split(":"); s, c = frame(int(i), float(t), tl); s.write_to_png(f"dyk_{i}.png")
    else:
        for i in map(int, sys.argv[2:]): render(tl, i, f"dyk_s{i}.mp4")
