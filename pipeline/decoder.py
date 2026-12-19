import sys, json, math, random
import food as F
from food import *
from additives import chip, stamp, magnifier

SERIES = 2   # Label Decoder episode number
def series_tag(c, a=1.0):
    chip(c, W/2, 175, f"LABEL DECODER  #{SERIES}", ORANGE, size=44, a=a)

def big_lines(c, lines, y, size, col=INK, a=1.0, lh=1.12):
    for i, ln in enumerate(lines): text(c, ln, W/2, y + i*size*lh, size, col, a=a)

def label_strip(c, y, word, t, size=74, ctx=("INGREDIENTS: ... water, salt, enriched", "... soy lecithin, citric acid, salt ...")):
    """a zoomed slice of an ingredient label with the word being scanned"""
    c.save()
    c.set_source_rgba(0, 0, 0, 0.07); rrect(c, 90+8, y-150+10, 900, 300, 26); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, 90, y-150, 900, 300, 26); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(5); rrect(c, 90, y-150, 900, 300, 26); c.stroke()
    c.select_font_face(SANS, 0, 0); c.set_font_size(34); c.set_source_rgba(*INK, 0.35)
    c.move_to(130, y-90); c.show_text(ctx[0])
    c.move_to(130, y+120); c.show_text(ctx[1])
    # word typed + highlight
    n = len(word); k = int(clamp(t/0.6)*n + 0.999)
    c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD)
    s = size
    while True:
        c.set_font_size(s)
        if c.text_extents(word)[4] < 820 or s < 40: break
        s -= 4
    w = c.text_extents(word)[4]
    hp = ease((t-0.5)/0.4)
    c.set_source_rgba(*GREEN, 0.6*hp); rrect(c, W/2-w/2-18, y-s*0.8, (w+36)*hp, s*1.15, 14); c.fill()
    text(c, word[:k], W/2-w/2, y+s*0.22, s, INK, align="l")
    c.restore()
    mx = W/2 - w/2 + (w)*clamp(t/0.9); magnifier(c, mx, y+10, 95)

def arrow_down(c, x, y, p):
    if p <= 0: return
    c.save(); c.set_source_rgba(*ORANGE, p); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y); c.line_to(x, y+110*p); c.stroke()
    c.move_to(x-38, y+70*p); c.line_to(x, y+115*p); c.line_to(x+38, y+70*p); c.stroke(); c.restore()

def translation(c, y, txt, p, size=60):
    if p <= 0: return
    c.save(); c.translate(W/2, y); s = back(p); c.scale(s, s)
    lines = wrap(c, txt, size, 820); h = len(lines)*size*1.2 + 70
    c.set_source_rgb(*ORANGE); rrect(c, -460, -h/2, 920, h, 40); c.fill()
    for i, ln in enumerate(lines): text(c, ln, 0, -h/2 + 35 + size*0.85 + i*size*1.2, size, (1, 1, 1))
    c.restore()

def spike_graph(c, x, y, p):
    c.save(); c.translate(x, y); c.scale(0.75, 0.75)
    c.set_source_rgb(*INK); c.set_line_width(6); c.move_to(-220, -120); c.line_to(-220, 120); c.line_to(220, 120); c.stroke()
    pts = [(-220, 100), (-120, 90), (-60, -100), (0, -120), (60, 40), (220, 80)]
    n = int(p*len(pts))
    if n >= 2:
        c.set_source_rgb(*RED); c.set_line_width(10); c.move_to(*pts[0])
        for q in pts[1:n]: c.line_to(*q)
        c.stroke()
    text(c, "blood sugar", 330, 130, 40, INK, bold=False, a=p); c.restore()

def yoga_mat(c, x, y, p):
    c.save(); c.translate(x, y); c.scale(p, p)
    c.set_source_rgb(0.55, 0.42, 0.85); rrect(c, -220, -30, 330, 60, 12); c.fill()
    c.set_source_rgb(0.45, 0.33, 0.75); c.arc(130, 0, 70, 0, 2*math.pi); c.fill()
    c.set_source_rgb(0.62, 0.5, 0.92); c.arc(130, 0, 40, 0, 2*math.pi); c.fill(); c.restore()

def hidden_bits(c, x, y, t):
    for i, s in enumerate(("solvent?", "preservative?", "emulsifier?")):
        p = ease((t-1.6-i*0.3)/0.3)
        if p <= 0: continue
        chip(c, x + (i-1)*300, y + 20*math.sin(t*2+i), s, (0.75, 0.75, 0.78), INK, size=34, a=p)


# ---------- generic Label Decoder scenes ----------
def make_decode(word, trans, extra=None, t0=0.0, t_tr=1.4, ctx=None):
    """t0: when the word starts typing; t_tr: when the '= meaning' card pops (scene seconds)"""
    def S(c, t, d, dur, L):
        background(c, t); series_tag(c)
        tt = max(0, t-t0)
        if ctx: label_strip(c, 470, word, tt, ctx=ctx)
        else: label_strip(c, 470, word, tt)
        arrow_down(c, W/2, 650, ease((t-t_tr+0.2)/0.3))
        translation(c, 870, trans, (t-t_tr)/0.35)
        if extra: extra(c, t)
    return S

def S_rule(c, t, d, dur, L, t1=0.3, t2=1.9):
    c.set_source_rgb(*ORANGE); c.paint(); series_tag(c)
    c.set_source_rgb(*ORANGE); c.paint()
    a = ease((t-t1)/0.3); b = back((t-t2)/0.35)
    big_lines(c, ["DON'T KNOW", "WHAT IT IS?"], 640, 110, (1, 1, 1), a=a)
    if t > t2:
        c.save(); c.translate(W/2, 1000); c.scale(b, b)
        c.set_source_rgb(1, 1, 1); rrect(c, -400, -95, 800, 170, 40); c.fill()
        text(c, "DON'T EAT IT.", 0, 30, 100, RED); c.restore()

# ---------- Label Decoder #2: "uncured" deli turkey ----------
LEAF = (0.30, 0.62, 0.34)
CTX = ("INGREDIENTS: turkey breast, water, salt,", "... sugar, vinegar, sea salt ...")

def deli_pack(c, x, y, sc=1.0):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_source_rgba(0, 0, 0, 0.10); rrect(c, -372, -222, 760, 470, 48); c.fill()
    c.set_source_rgb(0.93, 0.94, 0.95); rrect(c, -380, -235, 760, 470, 48); c.fill()
    c.set_source_rgb(0.75, 0.77, 0.8); c.set_line_width(6); rrect(c, -380, -235, 760, 470, 48); c.stroke()
    # folded slices under the clear lid
    for i in range(6):
        sx = -270 + i*108; sy = -95 + 18*math.sin(i*1.7)
        c.set_source_rgb(0.95, 0.83, 0.74); c.arc(sx, sy, 120, 0, 2*math.pi); c.fill()
        c.set_source_rgb(0.88, 0.72, 0.62); c.set_line_width(4); c.arc(sx, sy, 120, 0, 2*math.pi); c.stroke()
    # label band
    c.set_source_rgb(1, 1, 1); rrect(c, -330, 40, 660, 160, 26); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(4); rrect(c, -330, 40, 660, 160, 26); c.stroke()
    text(c, "OVEN ROASTED", 0, 105, 50, INK); text(c, "TURKEY BREAST", 0, 168, 56, DKGREEN)
    c.restore()

def leaf_badge(c, x, y, s, p, rot):
    if p <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); sc = back(p); c.scale(sc, sc)
    c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(52); w = c.text_extents(s)[4]
    c.set_source_rgb(*LEAF); rrect(c, -w/2-40, -62, w+80, 98, 49); c.fill()
    text(c, s, 0, 6, 52, (1, 1, 1)); c.restore()

def S_hook(c, t, d, dur, L):
    background(c, t); series_tag(c, ease(t/0.3))
    deli_pack(c, W/2, 640, back(t/0.35))
    leaf_badge(c, W/2-150, 330, "UNCURED", (t-0.2)/0.35, -0.08)
    leaf_badge(c, W/2+120, 960, "NO NITRATES ADDED*", (t-2.1)/0.35, 0.05)
    if t > 3.5: stamp(c, W/2+300, 470, "CLEAN?", ease((t-3.5)/0.3), RED, 60, 0.15)

def celery(c, x, y, p):
    if p <= 0: return
    c.save(); c.translate(x, y); c.scale(p, p)
    for i, dx in enumerate((-28, 0, 28)):
        c.set_source_rgb(0.55, 0.78, 0.38) if i != 1 else c.set_source_rgb(0.47, 0.72, 0.32)
        rrect(c, dx-16, -40, 32, 190, 16); c.fill()
    for dx in (-40, 0, 40):
        c.set_source_rgb(*LEAF); c.arc(dx, -55, 34, 0, 2*math.pi); c.fill()
    c.restore()

def celery_extra(c, t):
    celery(c, W/2-300, 1110, back((t-3.4)/0.35) if t > 3.4 else 0)
    if t > 3.8:
        a = ease((t-3.8)/0.3)
        c.save(); c.set_source_rgba(*INK, a); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(W/2-200, 1120); c.line_to(W/2-80, 1120); c.move_to(W/2-110, 1095); c.line_to(W/2-80, 1120); c.line_to(W/2-110, 1145); c.stroke(); c.restore()
        chip(c, W/2+120, 1135, "NITRITE", INK, size=50, a=a)
    if t > 6.3: stamp(c, W/2+170, 1235, "STILL CURED", ease((t-6.3)/0.3), RED, 52, -0.1)

def drops_extra(c, t):
    if t < 3.4: return
    r = random.Random(11)
    for i in range(9):
        st = 3.4 + i*0.09; p = ease((t-st)/0.4)
        if p <= 0: continue
        x = W/2 - 330 + i*82; y = 1240 - 130*p + 12*math.sin(t*3+i)
        c.save(); c.translate(x, y); s = 0.45 + 0.15*r.random(); c.scale(s, s)
        c.set_source_rgba(0.35, 0.62, 0.9, p); c.move_to(0, -70); c.curve_to(40, -20, 60, 10, 60, 30); c.arc(0, 30, 60, 0, math.pi); c.curve_to(-60, 10, -40, -20, 0, -70); c.fill()
        c.restore()


def S_who(c, t, d, dur, L):
    background(c, t); series_tag(c)
    # cured -> processed meat
    p = back(t/0.35)
    c.save(); c.translate(W/2, 420); c.scale(p, p)
    c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD)
    text(c, "CURED", -250, 20, 70, INK)
    c.set_source_rgb(*ORANGE); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-90, 0); c.line_to(0, 0); c.move_to(-25, -25); c.line_to(0, 0); c.line_to(-25, 25); c.stroke()
    c.restore()
    q = back((t-1.6)/0.35)
    if t > 1.6:
        c.save(); c.translate(W/2+230, 420); c.scale(q, q)
        c.set_source_rgb(*ORANGE); rrect(c, -230, -110, 460, 190, 36); c.fill()
        text(c, "PROCESSED", 0, -20, 60, (1, 1, 1)); text(c, "MEAT", 0, 50, 60, (1, 1, 1)); c.restore()
    # examples row
    for i, s in enumerate(("deli meats", "ham", "hot dogs", "bacon")):
        st = 2.1 + i*0.15
        if t > st: chip(c, W/2 + (i-1.5)*235, 640, s, (0.88, 0.88, 0.9), INK, size=38, a=ease((t-st)/0.3))
    # WHO card
    r = back((t-3.0)/0.35)
    if t > 3.0:
        c.save(); c.translate(W/2, 930); c.scale(r, r)
        c.set_source_rgb(1, 1, 1); rrect(c, -430, -180, 860, 330, 36); c.fill()
        c.set_source_rgb(*INK); c.set_line_width(6); rrect(c, -430, -180, 860, 330, 36); c.stroke()
        text(c, "World Health Organization", 0, -100, 46, INK, bold=False)
        text(c, "LINKED TO", 0, -10, 64, INK)
        text(c, "COLORECTAL CANCER", 0, 80, 64, RED); c.restore()
    if t > 5.0: chip(c, W/2, 1205, "IARC GROUP 1", RED, size=44, a=ease((t-5.0)/0.3))

S_celery = make_decode("Cultured celery powder", "= a natural source of nitrites", celery_extra, t0=1.4, t_tr=3.6, ctx=CTX)
S_carra = make_decode("Carrageenan", "= seaweed thickener that helps hold added water", drops_extra, t0=0.3, t_tr=1.9, ctx=CTX)

F.SCENES[:] = [S_hook, S_celery, S_carra, S_who, S_rule, F.S_meal, F.S_end]
F.BEN_T0, F.BEN_DT = 4.4, 1.0
F.LANG["en"]["benefits"] = ["Ingredients you can read", "Spices for flavor", "We don't cook with oil"]
F.LANG["en"]["question"] = "What should we decode next?"
F.LANG["en"]["follow"] = "Follow for more Label Decoders"
F.LANG["en"]["caps"] = ["\"Uncured\" deli turkey. \"No nitrates added.\" Sounds clean, right?",
    "Flip it over. Cultured celery powder: a natural source of nitrites. Still cured.",
    "Carrageenan: a seaweed thickener that helps the meat hold added water.",
    "Cured meats = processed meat, linked to colorectal cancer by the WHO.",
    "",
    "Our meal preps: real chicken off the griddle, seasoned with spices.",
    ""]
F.LANG["en"]["keys"] = ["UNCURED", "NITRATES", "CLEAN", "CELERY", "NITRITES.", "CURED.", "CARRAGEENAN:", "SEAWEED", "WATER.",
                        "PROCESSED", "COLORECTAL", "CANCER", "CHICKEN", "SPICES."]

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for a in sys.argv[2:]:
            i, t = a.split(":"); F.still("en", int(i), float(t), f"dc_{i}.png")
    else:
        tl = json.load(open("tl_en.json"))
        for i in map(int, sys.argv[2:]): F.render("en", tl, i, f"dc_s{i}.mp4")
