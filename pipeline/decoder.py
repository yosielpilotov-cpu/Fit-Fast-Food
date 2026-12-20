import sys, json, math, random
import food as F
from food import *
from additives import chip, stamp, magnifier

SERIES = 3   # Label Decoder episode number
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

# ---------- Label Decoder #3: "low sugar" protein bar ----------
# (LD#2 deli-turkey scenes live in git history: commit a439603)
CTX = ("INGREDIENTS: protein blend (milk protein,", "... almonds, cocoa butter, salt, ...")

def protein_bar(c, x, y, sc=1.0, rot=-0.06):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.set_source_rgba(0, 0, 0, 0.10); rrect(c, -400, -125, 820, 270, 40); c.fill()
    # crimped foil ends
    for sx in (-1, 1):
        c.set_source_rgb(0.80, 0.81, 0.84); c.move_to(sx*360, -120)
        for k in range(9): c.line_to(sx*(420 if k % 2 == 0 else 395), -120 + k*30)
        c.line_to(sx*360, 120); c.close_path(); c.fill()
    c.set_source_rgb(0.25, 0.22, 0.24); rrect(c, -370, -125, 740, 250, 30); c.fill()
    c.set_source_rgba(1, 1, 1, 0.10); rrect(c, -350, -110, 700, 60, 24); c.fill()   # shine
    c.set_source_rgb(*GREEN); rrect(c, -370, -30, 740, 26, 0); c.fill()
    text(c, "PROTEIN", -40, -55, 78, (1, 1, 1)); text(c, "BAR", -40, 75, 70, GREEN)
    text(c, "chocolate crunch", -40, 112, 30, (1, 1, 1), bold=False, a=0.7)
    c.restore()

def badge(c, x, y, s, p, rot, col=None, size=50):
    if p <= 0: return
    col = col or (0.30, 0.62, 0.34)
    c.save(); c.translate(x, y); c.rotate(rot); sc = back(p); c.scale(sc, sc)
    c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size); w = c.text_extents(s)[4]
    c.set_source_rgb(*col); rrect(c, -w/2-40, -size*1.2, w+80, size*1.9, size*0.95); c.fill()
    text(c, s, 0, size*0.12, size, (1, 1, 1)); c.restore()

def S_hook(c, t, d, dur, L):
    background(c, t); series_tag(c, ease(t/0.3))
    protein_bar(c, W/2, 680, back(t/0.35))
    badge(c, W/2-170, 420, "LOW SUGAR", (t-0.3)/0.35, -0.08)
    badge(c, W/2+200, 950, "20g PROTEIN", (t-1.2)/0.35, 0.06, ORANGE)
    if t > 3.4: stamp(c, W/2+270, 1150, "HEALTHY?", ease((t-3.4)/0.3), RED, 62, -0.12)

def maltitol_extra(c, t):
    if t > 3.9: chip(c, W/2-210, 1130, "sweet like sugar", (0.88, 0.88, 0.9), INK, size=42, a=ease((t-3.9)/0.3))
    if t > 5.1: chip(c, W/2+230, 1130, "fewer calories", (0.88, 0.88, 0.9), INK, size=42, a=ease((t-5.1)/0.3))

def belly(c, x, y, t, swell):
    """cartoon stomach that puffs up and rumbles"""
    c.save(); c.translate(x, y)
    s = 1 + 0.12*swell*(1 + 0.2*math.sin(t*10)); c.scale(s, s)
    def shape():
        c.move_to(-40, -230); c.curve_to(-50, -150, -170, -150, -190, -10)
        c.curve_to(-210, 140, -60, 230, 80, 190); c.curve_to(170, 165, 215, 90, 230, 140)
        c.line_to(250, 90); c.curve_to(220, 20, 160, 70, 120, 60)
        c.curve_to(40, 40, 50, -120, 40, -230); c.close_path()
    shape(); c.set_source_rgb(0.96, 0.70, 0.72); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    # face
    c.set_source_rgb(*INK); c.arc(-90, 40, 12, 0, 2*math.pi); c.fill(); c.arc(-20, 40, 12, 0, 2*math.pi); c.fill()
    c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if swell > 0.3: c.arc_negative(-55, 115, 30, -0.3, math.pi+0.3)   # frown
    else: c.arc(-55, 75, 30, 0.3, math.pi-0.3)
    c.stroke(); c.restore()
    if swell > 0.2:   # rumble lines
        c.save(); c.set_source_rgba(*INK, swell); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for sx in (-1, 1):
            for k in range(3):
                r = 270 + k*28
                c.arc(x, y, r, -0.35 + (0 if sx > 0 else math.pi), 0.35 + (0 if sx > 0 else math.pi)); c.new_sub_path()
            c.stroke()
        c.restore()

def S_gut(c, t, d, dur, L):
    background(c, t); series_tag(c)
    a = back(t/0.3)
    c.save(); c.translate(W/2, 360); c.scale(a, a)
    c.set_source_rgb(*ORANGE); rrect(c, -330, -70, 660, 120, 60); c.fill()
    text(c, "TOO MUCH MALTITOL", 0, 12, 52, (1, 1, 1)); c.restore()
    if t > 0.6: chip(c, W/2, 500, "in some people", (0.88, 0.88, 0.9), INK, size=40, a=ease((t-0.6)/0.3))
    sw = ease((t-2.4)/1.2)
    belly(c, W/2, 830, t, sw)
    # gas bubbles once "gas" is said
    if t > 2.5:
        r = random.Random(5)
        for i in range(10):
            st = 2.5 + i*0.12; p = clamp((t-st)/1.4)
            if p <= 0: continue
            bx = W/2 + r.uniform(-200, 200); by = 830 - 230 - 120*p
            c.set_source_rgba(0.6, 0.75, 0.55, 0.6*(1-p)); c.arc(bx, by, 16 + 20*r.random(), 0, 2*math.pi); c.fill()
    for i, (s, st, x) in enumerate((("GAS", 2.5, W/2-360), ("BLOATING", 3.15, W/2+330), ("LAXATIVE EFFECT", 4.25, W/2))):
        if t > st:
            y = 1170 if i == 2 else 700
            chip(c, x, y, s, RED, size=48, a=ease((t-st)/0.25))

def bubbles_extra(c, t):
    if t < 3.3: return
    r = random.Random(9)
    for i in range(12):
        st = 3.3 + i*0.07; p = clamp((t-st)/1.2)
        if p <= 0: continue
        bx = W/2 - 330 + i*60; by = 1260 - 200*p
        c.set_source_rgba(0.6, 0.75, 0.55, 0.7*(1-p*0.6)); c.arc(bx, by, 14 + 16*r.random(), 0, 2*math.pi); c.fill()
    chip(c, W/2+300, 1150, "GAS", RED, size=46, a=ease((t-3.4)/0.25))

def root(c, x, y, p):
    if p <= 0: return
    c.save(); c.translate(x, y); c.scale(p, p)
    c.set_source_rgb(0.72, 0.56, 0.38); c.move_to(-40, -60); c.curve_to(-30, 40, -10, 110, 0, 160); c.curve_to(10, 110, 30, 40, 40, -60); c.close_path(); c.fill()
    c.set_source_rgb(0.30, 0.62, 0.34)
    for dx, rot in ((-30, -0.5), (0, 0), (30, 0.5)):
        c.save(); c.translate(dx, -70); c.rotate(rot); c.scale(0.45, 1); c.arc(0, -55, 50, 0, 2*math.pi); c.fill(); c.restore()
    c.restore()

def chicory_extra(c, t):
    root(c, W/2-330, 1160, back((t-2.2)/0.35) if t > 2.2 else 0)
    bubbles_extra(c, t)

S_malt = make_decode("Maltitol", "= a sugar alcohol", maltitol_extra, t0=1.5, t_tr=2.8, ctx=CTX)
S_chic = make_decode("Chicory root fiber", "= added fiber", chicory_extra, t0=0.6, t_tr=2.1, ctx=CTX)
def S_rule3(c, t, d, dur, L): S_rule(c, t, d, dur, L, t1=0.3, t2=1.5)

# owner 2026-12-20: inform first, promote later -> no meal-prep payoff scene; rule -> logo end card
F.SCENES[:] = [S_hook, S_malt, S_gut, S_chic, S_rule3, F.S_end]
F.BEN_T0, F.BEN_DT = 1.4, 1.55
F.LANG["en"]["benefits"] = ["Ingredients you can read", "Balanced for your goals", "We don't cook with oil"]
F.LANG["en"]["question"] = "What should we decode next?"
F.LANG["en"]["follow"] = "Follow for more Label Decoders"
F.LANG["en"]["caps"] = ["A \"low sugar\" protein bar. The perfect snack, right?",
    "Flip it over. Maltitol. A sugar alcohol: sweet like sugar, with fewer calories.",
    "But in some people, too much can mean gas, bloating... even a laxative effect.",
    "And chicory root fiber? Added fiber that can cause gas too.",
    "",
    ""]
F.LANG["en"]["keys"] = ["LOW", "SUGAR", "SNACK", "MALTITOL", "SUGAR ALCOHOL:", "ALCOHOL:", "CALORIES", "GAS", "BLOATING", "LAXATIVE",
                        "CHICORY", "FIBER", "READ", "BALANCED", "GOALS"]

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for a in sys.argv[2:]:
            i, t = a.split(":"); F.still("en", int(i), float(t), f"dc_{i}.png")
    else:
        tl = json.load(open("tl_en.json"))
        for i in map(int, sys.argv[2:]): F.render("en", tl, i, f"dc_s{i}.mp4")
