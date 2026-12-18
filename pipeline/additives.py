import sys, json, math, random
import food as F
from food import *

def chip(c, x, y, s, col, txtcol=(1, 1, 1), size=40, a=1.0):
    c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size); w = c.text_extents(s)[4]
    c.set_source_rgba(*col, a); rrect(c, x-w/2-26, y-size*0.95, w+52, size*1.45, size*0.72); c.fill()
    text(c, s, x, y, size, txtcol, a=a)

def stamp(c, x, y, s, p, col=RED, size=64, rot=-0.18):
    if p <= 0: return
    sc = 1 + 1.2*(1-back(p))
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size); w = c.text_extents(s)[4]
    c.set_source_rgba(*col, clamp(p*2)); c.set_line_width(8); rrect(c, -w/2-30, -size*1.05, w+60, size*1.5, 16); c.stroke()
    text(c, s, 0, size*0.05, size, col, a=clamp(p*2)); c.restore()

LABEL = ["Enriched flour", "Sugar", "Palm oil", "Red 40", "Yellow 5", "Yellow 6",
         "Potassium bromate", "Titanium dioxide", "BHA (preservative)", "Natural flavor", "Salt"]
BAD = {"Red 40", "Yellow 5", "Yellow 6", "Potassium bromate", "Titanium dioxide", "BHA (preservative)"}

def ingredient_label(c, x, y, t, hl=0.0, strike=0.0):
    c.save(); c.translate(x, y)
    c.set_source_rgba(0, 0, 0, 0.08); rrect(c, -330+10, -420+14, 660, 840, 28); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -330, -420, 660, 840, 28); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(6); rrect(c, -330, -420, 660, 840, 28); c.stroke()
    text(c, "INGREDIENTS", 0, -340, 56, INK)
    c.set_source_rgb(*INK); c.rectangle(-290, -310, 580, 6); c.fill()
    k = 0
    for i, ing in enumerate(LABEL):
        yy = -240 + i*62
        bad = ing in BAD
        if bad and hl > 0:
            p = clamp(hl*len(BAD) - k)
            c.set_source_rgba(*GREEN, 0.55*p); rrect(c, -295, yy-42, 590, 56, 12); c.fill()
        c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD if bad else 0); c.set_font_size(40)
        c.set_source_rgb(*INK); c.move_to(-280, yy); c.show_text(ing)
        if bad and strike > 0:
            p = clamp(strike*len(BAD) - k); w = c.text_extents(ing)[4]
            c.set_source_rgba(*RED, 1); c.set_line_width(7); c.move_to(-285, yy-13); c.line_to(-285+(w+10)*p, yy-13); c.stroke()
        if bad: k += 1
    c.restore()

def magnifier(c, x, y, r=115):
    c.save(); c.set_source_rgba(1, 1, 1, 0.25); c.arc(x, y, r, 0, 2*math.pi); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(20); c.arc(x, y, r, 0, 2*math.pi); c.stroke()
    c.set_line_width(28); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(x+r*0.72, y+r*0.72); c.line_to(x+r*1.5, y+r*1.5); c.stroke(); c.restore()

def S_hook(c, t, d, dur, L):
    background(c, t)
    ingredient_label(c, W/2, 720, t, hl=ease((t-1.0)/1.5))
    mx = W/2 - 120 + 220*math.sin(t*1.6); my = 560 + 300*ease(t/2.5)
    magnifier(c, mx, my)

def drop(c, x, y, s, col):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*col); c.move_to(0, -110); c.curve_to(60, -30, 90, 20, 90, 50); c.arc(0, 50, 90, 0, math.pi); c.curve_to(-90, 20, -60, -30, 0, -110); c.fill()
    c.set_source_rgba(1, 1, 1, 0.35); c.arc(-35, 40, 18, 0, 2*math.pi); c.fill(); c.restore()

def S_dyes(c, t, d, dur, L):
    background(c, t, RED)
    for i, (nm, col) in enumerate((("RED 40", (0.86, 0.15, 0.2)), ("YELLOW 5", (0.98, 0.82, 0.1)), ("YELLOW 6", (0.98, 0.55, 0.1)))):
        st = 0.3 + i*1.35; p = back((t-st)/0.35)
        if t < st: continue
        x = W/2 + (i-1)*300
        drop(c, x, 560, p, col); chip(c, x, 800, nm, INK, size=38)
    stamp(c, W/2, 1000, "PHASE-OUT", ease((t-6.2)/0.35), size=70)

def bun(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.85, 0.6, 0.3); c.arc(0, 0, 230, math.pi, 2*math.pi); c.close_path(); c.fill()
    c.set_source_rgb(0.93, 0.78, 0.5); rrect(c, -235, 0, 470, 70, 25); c.fill()
    c.set_source_rgb(1, 0.97, 0.85)
    for i in range(14): c.save(); r = random.Random(i); c.translate(r.uniform(-170, 170), r.uniform(-180, -60)); c.rotate(r.uniform(0, 3)); rrect(c, -10, -4, 20, 8, 4); c.fill(); c.restore()
    c.restore()

def banned_row(c, t, st, y, places):
    for i, pl in enumerate(places):
        p = back((t-st-i*0.25)/0.3)
        if t < st+i*0.25: continue
        c.save(); x = W/2 + (i-(len(places)-1)/2)*290; c.translate(x, y); c.scale(p, p); chip(c, 0, 0, "🚫 "+pl if False else pl, RED, size=44); c.restore()

def S_bromate(c, t, d, dur, L):
    background(c, t, ORANGE)
    bun(c, W/2, 560, back(t/0.35))
    chip(c, W/2, 780, "POTASSIUM BROMATE", INK, size=48, a=ease((t-0.4)/0.3))
    text(c, "BANNED IN", W/2, 940, 44, INK, a=ease((t-3.4)/0.3))
    banned_row(c, t, 3.6, 1050, ["EU", "UK", "CANADA"])

def S_tio2(c, t, d, dur, L):
    background(c, t)
    # white candies / frosting
    for i in range(7):
        p = back((t-0.1-i*0.08)/0.3)
        if p <= 0: continue
        r = random.Random(i); x = W/2 + (i-3)*120; y = 560 + r.uniform(-40, 40)
        c.save(); c.translate(x, y); c.scale(p, p); c.set_source_rgb(1, 1, 1); c.arc(0, 0, 60, 0, 2*math.pi); c.fill()
        c.set_source_rgb(0.82, 0.82, 0.86); c.set_line_width(5); c.arc(0, 0, 60, 0, 2*math.pi); c.stroke(); c.restore()
    chip(c, W/2, 780, "TITANIUM DIOXIDE · E171", INK, size=46, a=ease((t-0.4)/0.3))
    stamp(c, W/2, 990, "BANNED IN EU · 2022", ease((t-2.0)/0.35), size=58)
    text(c, "still allowed in the US", W/2, 1130, 44, INK, bold=False, a=ease((t-5.0)/0.3))

def snack_bag(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(0.25, 0.45, 0.85); c.move_to(-170, -260); c.line_to(170, -260); c.line_to(190, 260); c.line_to(-190, 260); c.close_path(); c.fill()
    c.set_source_rgb(0.15, 0.3, 0.65); c.rectangle(-175, -260, 350, 40); c.fill(); c.rectangle(-192, 220, 384, 40); c.fill()
    c.set_source_rgb(0.98, 0.8, 0.2); c.arc(0, 0, 110, 0, 2*math.pi); c.fill()
    text(c, "SNACK", 0, 18, 56, (0.15, 0.3, 0.65)); c.restore()

def S_bha(c, t, d, dur, L):
    background(c, t, (0.25, 0.45, 0.85))
    snack_bag(c, W/2, 520, back(t/0.35)*0.9)
    chip(c, W/2, 830, "BHA · preservative", INK, size=46, a=ease((t-0.4)/0.3))
    stamp(c, W/2, 1030, "UNDER FDA REVIEW", ease((t-2.6)/0.35), col=(0.85, 0.5, 0.1), size=60)

def S_real(c, t, d, dur, L):
    background(c, t)
    ingredient_label(c, W/2, 700, t, hl=1.0, strike=ease((t-0.2)/1.3))

def S_meal(c, t, d, dur, L):
    F.S_meal(c, t, d, dur, L)

SC = [S_hook, S_dyes, S_bromate, S_tio2, S_bha, S_real, S_meal, F.S_end]
F.SCENES[:] = SC
F.LANG["en"]["benefits"] = ["Balanced for your goals", "Real ingredients", "Zero additives"]
F.LANG["en"]["caps"] = ["Your food label might be hiding something. Let's read it.",
    "Red 40. Yellow 5. Yellow 6. Petroleum-based dyes the FDA wants phased out.",
    "Potassium bromate: in some breads and buns. Banned in Europe, the UK and Canada.",
    "Titanium dioxide: a whitener banned in the EU since 2022.",
    "BHA: a preservative the FDA is re-reviewing over cancer concerns from animal studies.",
    "Real food doesn't need any of them.", "", ""]
F.LANG["en"]["keys"] = ["RED", "YELLOW", "BROMATE:", "BANNED", "TITANIUM", "DIOXIDE:", "BHA:", "FDA", "REAL", "HIDING"]

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for a in sys.argv[2:]:
            i, t = a.split(":"); F.still("en", int(i), float(t), f"ad_{i}.png")
    else:
        tl = json.load(open("tl_en.json"))
        for i in map(int, sys.argv[2:]): F.render("en", tl, i, f"ad_s{i}.mp4")
