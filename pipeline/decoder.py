import sys, json, math, random
import food as F
from food import *
from additives import chip, stamp, magnifier, drop

SERIES = 4   # Label Decoder episode number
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
    mx = W/2 - w/2 + (w)*clamp(t/0.9)
    q = ease((t-1.0)/0.35)   # after the scan the glass parks below the word so it stays readable
    magnifier(c, mx + (840-mx)*q, y+10 + 115*q, 95 - 20*q)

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

# ---------- Label Decoder #4: coffee creamer ----------
# (older scenes live in git history: LD#2 deli turkey = commit a439603, LD#3 protein bar = b2c7eb6)
CTX = ("INGREDIENTS: water, sugar, vegetable oil,", "... (a milk derivative), natural flavor, ...")
COFFEE, LATTE = (0.30, 0.17, 0.10), (0.76, 0.57, 0.40)
def mixc(a, b, p): return tuple(x+(y-x)*p for x, y in zip(a, b))

def mug(c, x, y, sc, milk=0.0, curds=0.0, t=0.0):
    """mug seen slightly from above; milk 0..1 lightens the coffee, curds 0..1 shows floating clumps"""
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_source_rgb(*GREEN); c.set_line_width(34); c.new_path(); c.arc(180, 40, 85, -1.8, 2.2); c.stroke()
    c.move_to(-190, -90); c.line_to(190, -90); c.curve_to(190, 120, 150, 190, 90, 190); c.line_to(-90, 190); c.curve_to(-150, 190, -190, 120, -190, -90); c.close_path(); c.fill()
    def oval(rx, ry): c.save(); c.translate(0, -90); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2*math.pi); c.restore()
    c.set_source_rgb(0.97, 0.88, 0.89); oval(190, 62); c.fill()
    c.set_source_rgb(*mixc(COFFEE, LATTE, milk)); oval(168, 50); c.fill()
    if curds > 0:
        r = random.Random(4)
        for i in range(17):
            a, q = r.uniform(0, 6.28), math.sqrt(r.random())*0.82
            c.set_source_rgba(0.98, 0.95, 0.88, curds)
            for k in range(3): c.arc(168*q*math.cos(a)+r.uniform(-9, 9), -90+50*q*math.sin(a)+r.uniform(-4, 4), r.uniform(6, 13), 0, 2*math.pi); c.fill()
    c.restore()

def creamer_bottle(c, x, y, rot, sc=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.set_source_rgb(*DKGREEN); rrect(c, -52, -330, 104, 80, 16); c.fill()
    c.set_source_rgb(0.99, 0.95, 0.88)
    c.move_to(-50, -255); c.line_to(50, -255); c.curve_to(60, -190, 140, -180, 140, -90); c.line_to(140, 230); c.curve_to(140, 265, 120, 275, 95, 275)
    c.line_to(-95, 275); c.curve_to(-120, 275, -140, 265, -140, 230); c.line_to(-140, -90); c.curve_to(-140, -180, -60, -190, -50, -255); c.close_path()
    c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.set_source_rgb(*ORANGE); c.rectangle(-137, -70, 274, 230); c.fill()
    text(c, "COFFEE", 0, 5, 50, (1, 1, 1)); text(c, "CREAMER", 0, 62, 50, (1, 1, 1)); text(c, "vanilla", 0, 115, 36, (1, 1, 1), bold=False)
    c.restore()

def S_hook(c, t, d, dur, L):
    background(c, t); series_tag(c)
    s = 0.94 + 0.06*back(t/0.35); p = ease(t/2.4)
    mx, my = 650, 1010
    # pour stream from the cap to the coffee
    rot = 2.15 + 0.03*math.sin(t*3); bx, by = 350, 500
    tipx, tipy = bx + 330*s*math.sin(rot), by - 330*s*math.cos(rot)
    mug(c, mx, my, 1.15, milk=p, t=t)
    top = my - 90*1.15
    c.set_source_rgb(0.99, 0.95, 0.88); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(tipx, tipy-10); c.curve_to(tipx+22, tipy+60, tipx+20+5*math.sin(t*14), top-80, tipx+20, top); c.stroke()
    c.save(); c.translate(tipx+20, top); c.scale(1, 0.32)
    for k in range(3):
        q = (t*0.9 + k/3) % 1
        c.set_source_rgba(0.99, 0.95, 0.88, 0.8*(1-q)); c.set_line_width(9); c.new_sub_path(); c.arc(0, 0, 20+75*q, 0, 2*math.pi); c.stroke()
    c.restore()
    creamer_bottle(c, bx, by, rot, s)
    if t > 2.1: stamp(c, 800, 400, "CREAM?", ease((t-2.1)/0.25), RED, 88, -0.10)

def S_none(c, t, d, dur, L):
    background(c, t); series_tag(c)
    # "CREAM" gets crossed out on "None."
    c.save(); c.translate(W/2, 390); s = back((t+0.1)/0.35); c.scale(s, s)
    c.set_source_rgb(1, 1, 1); rrect(c, -330, -105, 660, 210, 40); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    text(c, "CREAM", 0, 46, 130, INK, a=1-0.55*ease((t-1.2)/0.3)); c.restore()
    p = ease((t-1.15)/0.25)
    if p > 0:
        c.set_source_rgb(*RED); c.set_line_width(24); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(W/2-290, 430); c.line_to(W/2-290+580*p, 430-80*p); c.stroke()
    if t > 2.25: text(c, "Mostly:", W/2, 620, 56, INK, a=ease((t-2.25)/0.25))
    for i, (st, x, s) in enumerate(((3.05, 210, "WATER"), (3.68, 540, "SUGAR"), (4.4, 870, "VEG. OIL"))):
        if t < st: continue
        q = back((t-st)/0.3); c.save(); c.translate(x, 810); c.scale(q, q)
        c.set_source_rgb(1, 1, 1); rrect(c, -150, -145, 300, 330, 36); c.fill_preserve(); c.set_source_rgb(*GREEN); c.set_line_width(6); c.stroke()
        if i == 0: drop(c, 0, -15, 0.75, (0.45, 0.72, 0.93))
        elif i == 1:
            for dx, dy in ((-42, 20), (42, 20), (0, -58)): sugar_cube(c, dx, dy, 76)
        else: drop(c, 0, -15, 0.75, (0.96, 0.78, 0.25))
        text(c, s, 0, 145, 46, INK); c.restore()
    if t > 3.95:
        a = ease((t-3.95)/0.3)
        chip(c, W/2, 1110, "about 1 tsp added sugar per tbsp", RED, size=46, a=a)
        text(c, "typical flavored liquid creamer", W/2, 1180, 34, INK, bold=False, a=a)

def nondairy_extra(c, t):
    if t > 6.4: badge(c, W/2, 1125, 'LABEL SAYS "NON-DAIRY"', (t-6.4)/0.3, -0.04, size=54)

def curdle_extra(c, t):
    if t < 4.2: return
    a = back((t-4.2)/0.3); b = back((t-4.9)/0.3) if t > 4.9 else 0
    if a > 0:
        mug(c, 290, 1130, 0.62*a, milk=0.55, curds=1)
        text(c, "without", 290, 1015, 36, INK, a=clamp(a))
    if b > 0:
        mug(c, 770, 1130, 0.62*b, milk=1); text(c, "with", 770, 1015, 36, INK, a=clamp(b))
        check(c, 940, 1050, ease((t-5.0)/0.3), 34, (0.30, 0.62, 0.34))

def badge(c, x, y, s, p, rot, col=None, size=50):
    if p <= 0: return
    col = col or (0.30, 0.62, 0.34)
    c.save(); c.translate(x, y); c.rotate(rot); sc = back(p); c.scale(sc, sc)
    c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size); w = c.text_extents(s)[4]
    c.set_source_rgb(*col); rrect(c, -w/2-40, -size*1.2, w+80, size*1.9, size*0.95); c.fill()
    text(c, s, 0, size*0.12, size, (1, 1, 1)); c.restore()

S_casein = make_decode("Sodium caseinate", "= a milk protein", nondairy_extra, t0=1.45, t_tr=3.55, ctx=CTX)
S_phos = make_decode("Dipotassium phosphate", "= a mineral salt", curdle_extra, t0=0.7, t_tr=2.65, ctx=("... sodium caseinate (a milk derivative),", "... natural and artificial flavors ..."))
def S_rule4(c, t, d, dur, L): S_rule(c, t, d, dur, L, t1=0.3, t2=1.5)

# owner 2026-12-20: inform first, promote later -> no meal-prep payoff scene; rule -> logo end card
F.SCENES[:] = [S_hook, S_none, S_casein, S_phos, S_rule4, F.S_end]
F.LANG["en"]["question"] = "What should we decode next?"
F.LANG["en"]["follow"] = "Follow for more Label Decoders"
F.LANG["en"]["caps"] = [""]*6
F.LANG["en"]["keys"] = ["CREAMER", "CREAM", "NONE", "WATER", "SUGAR", "VEGETABLE", "OIL", "SODIUM", "CASEINATE", "MILK", "PROTEIN", "NON-DAIRY",
                        "DIPOTASSIUM", "PHOSPHATE", "MINERAL", "SALT", "CURDLING"]
# word-synced captions: word start times in narration seconds (ElevenLabs result); shift = scene start in the narration
def pages(shift, *pp): return [(s, [x-shift for x in ts]) for s, ts in pp]
F.CAP_PAGES.update({
    0: pages(-0.14, ("Your coffee creamer.", [-0.14, .32, .72]), ("Is there any cream in it?", [1.52, 1.76, 1.96, 2.16, 2.44, 2.56])),
    1: pages(2.79, ("Often? None.", [3.2, 4.0]), ("Many are mostly water, sugar, and vegetable oil.", [4.9, 5.28, 5.5, 5.84, 6.48, 6.88, 7.15, 7.6])),
    2: pages(7.89, ("Now find this one: sodium caseinate.", [8.24, 8.5, 8.72, 8.96, 9.45, 10.0]), ("That's a milk protein.", [11.1, 11.36, 11.5, 11.9]),
             ("Yes, even in creamers labeled non-dairy!", [12.6, 13.2, 13.44, 13.6, 14.0, 14.4])),
    3: pages(15.13, ("And dipotassium phosphate?", [15.5, 15.85, 16.75]), ("A mineral salt", [17.7, 17.82, 18.2]), ("that helps keep it from curdling in hot coffee.",
             [18.56, 18.72, 19.04, 19.2, 19.4, 19.6, 20.0, 20.14, 20.3])),
})

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for a in sys.argv[2:]:
            i, t = a.split(":"); F.still("en", int(i), float(t), f"dc_{i}.png")
    else:
        tl = json.load(open("tl_en.json"))
        for i in map(int, sys.argv[2:]): F.render("en", tl, i, f"dc_s{i}.mp4")
