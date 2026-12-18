import sys, json, math, random
import food as F
from food import *
from additives import chip, stamp, magnifier

def series_tag(c, a=1.0):
    chip(c, W/2, 175, "LABEL DECODER  #1", ORANGE, size=44, a=a)

def big_lines(c, lines, y, size, col=INK, a=1.0, lh=1.12):
    for i, ln in enumerate(lines): text(c, ln, W/2, y + i*size*lh, size, col, a=a)

def label_strip(c, y, word, t, size=74):
    """a zoomed slice of an ingredient label with the word being scanned"""
    c.save()
    c.set_source_rgba(0, 0, 0, 0.07); rrect(c, 90+8, y-150+10, 900, 300, 26); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, 90, y-150, 900, 300, 26); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(5); rrect(c, 90, y-150, 900, 300, 26); c.stroke()
    c.select_font_face(SANS, 0, 0); c.set_font_size(34); c.set_source_rgba(*INK, 0.35)
    c.move_to(130, y-90); c.show_text("INGREDIENTS: ... water, salt, enriched")
    c.move_to(130, y+120); c.show_text("... soy lecithin, citric acid, salt ...")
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

def S_hook(c, t, d, dur, L):
    background(c, t); series_tag(c, ease(t/0.3))
    c.save(); c.set_source_rgb(1, 1, 1); rrect(c, 110, 330, 860, 560, 26); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(5); rrect(c, 110, 330, 860, 560, 26); c.stroke()
    text(c, "INGREDIENTS", W/2, 410, 50, INK)
    words = ["maltodextrin", "natural flavors", "azodicarbonamide", "dextrose", "soy lecithin", "rice syrup", "cane juice"]
    for i, w_ in enumerate(words):
        text(c, w_, W/2, 490 + i*58, 42, INK, bold=False, a=ease((t-0.1-i*0.07)/0.2))
    c.restore()
    p = back((t-0.7)/0.35)
    if t > 0.7:
        c.save(); c.translate(W/2, 1000); c.rotate(-0.05); c.scale(p, p)
        c.set_source_rgb(*RED); rrect(c, -430, -85, 860, 150, 30); c.fill()
        text(c, "CAN'T PRONOUNCE IT?", 0, 22, 66, (1, 1, 1)); c.restore()

def make_decode(word, trans, extra=None):
    def S(c, t, d, dur, L):
        background(c, t); series_tag(c)
        label_strip(c, 470, word, t)
        arrow_down(c, W/2, 650, ease((t-1.2)/0.3))
        translation(c, 870, trans, (t-1.4)/0.35)
        if extra: extra(c, t)
    return S

S_malto = make_decode("Maltodextrin", "= can spike blood sugar faster than table sugar",
                      lambda c, t: spike_graph(c, W/2, 1170, ease((t-2.2)/1.2)) if False else None)
S_flav = make_decode("Natural flavors", "= hidden extras that don't have to be listed",
                     lambda c, t: hidden_bits(c, W/2, 1080, t) if False else None)
def _ada_extra(c, t):
    yoga_mat(c, W/2-260, 1090, back((t-2.0)/0.35) if t > 2.0 else 0)
S_ada = make_decode("Azodicarbonamide", "= the \"yoga mat\" chemical", None)

def S_sugar(c, t, d, dur, L):
    background(c, t); series_tag(c)
    for i, nm in enumerate(("Dextrose", "Rice syrup", "Cane juice")):
        st = (0.3, 1.4, 2.35)[i]; p = back((t-st)/0.3)
        if t < st: continue
        c.save(); c.translate(W/2, 420 + i*150); c.scale(p, p)
        c.set_source_rgb(1, 1, 1); rrect(c, -330, -60, 660, 110, 24); c.fill()
        c.set_source_rgb(*INK); c.set_line_width(5); rrect(c, -330, -60, 660, 110, 24); c.stroke()
        text(c, nm, 0, 18, 58, INK); c.restore()
    arrow_down(c, W/2, 860, ease((t-3.6)/0.3))
    translation(c, 1080, "= SUGAR", (t-4.9)/0.35, size=90)

def S_rule(c, t, d, dur, L):
    c.set_source_rgb(*ORANGE); c.paint(); series_tag(c)
    c.set_source_rgb(*ORANGE); c.paint()
    a = ease((t-1.5)/0.3); b = back((t-3.3)/0.35)
    big_lines(c, ["DON'T KNOW", "WHAT IT IS?"], 640, 110, (1, 1, 1), a=a)
    if t > 3.3:
        c.save(); c.translate(W/2, 1000); c.scale(b, b)
        c.set_source_rgb(1, 1, 1); rrect(c, -400, -95, 800, 170, 40); c.fill()
        text(c, "DON'T EAT IT.", 0, 30, 100, RED); c.restore()

# extras drawn as separate layers (keep code simple)
def with_extra(S, ex):
    def T(c, t, d, dur, L): S(c, t, d, dur, L); ex(c, t)
    return T
S_malto = with_extra(S_malto, lambda c, t: spike_graph(c, W/2, 1110, ease((t-2.2)/1.0)) if t > 2.2 else None)
S_flav = with_extra(S_flav, lambda c, t: hidden_bits(c, W/2, 1130, t))
def ada_extra(c, t):
    if t > 2.0: yoga_mat(c, W/2-250, 1140, back((t-2.0)/0.35))
    if t > 5.3: chip(c, W/2+170, 1100, "BANNED IN EU BREAD", RED, size=36, a=ease((t-5.3)/0.3))
    if t > 7.0: chip(c, W/2+170, 1190, "UNDER FDA REVIEW", (0.85, 0.5, 0.1), size=36, a=ease((t-7.0)/0.3))
S_ada = with_extra(S_ada, ada_extra)

F.SCENES[:] = [S_hook, S_malto, S_flav, S_ada, S_sugar, S_rule, F.S_meal, F.S_end]
F.LANG["en"]["benefits"] = ["Ingredients you can read", "Balanced for your goals", "We don't cook with oil"]
F.LANG["en"]["caps"] = ["If you can't pronounce it... should you be eating it?",
    "Maltodextrin: can spike blood sugar faster than table sugar.",
    "\"Natural flavors\" can hide solvents and additives you'll never see listed.",
    "Azodicarbonamide: banned in European bread, now under FDA review.",
    "Dextrose. Rice syrup. Cane juice. Same thing: sugar.",
    "", "", ""]
F.LANG["en"]["keys"] = ["PRONOUNCE", "MALTODEXTRIN:", "SPIKE", "SUGAR.", "SUGAR", "\"NATURAL", "FLAVORS\"", "HIDE", "AZODICARBONAMIDE:", "BANNED", "FDA", "SUGAR."]

if __name__ == "__main__":
    import food
    # captions sit lower in this format
    if sys.argv[1] == "stills":
        for a in sys.argv[2:]:
            i, t = a.split(":"); F.still("en", int(i), float(t), f"dc_{i}.png")
    else:
        tl = json.load(open("tl_en.json"))
        for i in map(int, sys.argv[2:]): F.render("en", tl, i, f"dc_s{i}.mp4")
