import cairocffi as cairo, math, random, json, sys, subprocess, os

W, H, FPS = 1080, 1920, 30
SANS = "Poppins"
CREAM = (1.0, 0.985, 0.98)
GREEN = (229/255, 159/255, 162/255)  # brand pink
DKGREEN = (0.70, 0.38, 0.41)
ORANGE = (0.86, 0.52, 0.56)  # deeper pink for pills
RED = (0.88, 0.22, 0.20)
INK = (0.22, 0.20, 0.21)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = clamp(x); return x*x*(3-2*x)
def back(x):  # overshoot pop
    x = clamp(x); c = 1.7; return 1 + (c+1)*(x-1)**3 + c*(x-1)**2
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def text(c, s, x, y, size, col=INK, bold=True, align="c", a=1.0):
    c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD if bold else 0); c.set_font_size(size)
    w = c.text_extents(s)[4]; xx = x - w/2 if align == "c" else x
    c.set_source_rgba(*col, a); c.move_to(xx, y); c.show_text(s); return w
def wrap(c, s, size, maxw):
    c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
    out, cur = [], ""
    for w_ in s.split():
        t = (cur+" "+w_).strip()
        if c.text_extents(t)[4] > maxw and cur: out.append(cur); cur = w_
        else: cur = t
    if cur: out.append(cur)
    return out

def background(c, t, tint=GREEN):
    c.set_source_rgb(*CREAM); c.paint()
    # soft blobs
    for i, (bx, by, r) in enumerate(((150, 300, 380), (950, 600, 300), (200, 1500, 340), (900, 1750, 380))):
        dx = 20*math.sin(t*0.6+i); dy = 20*math.cos(t*0.5+i)
        g = cairo.RadialGradient(bx+dx, by+dy, 0, bx+dx, by+dy, r)
        g.add_color_stop_rgba(0, *tint, 0.10); g.add_color_stop_rgba(1, *tint, 0)
        c.set_source(g); c.arc(bx+dx, by+dy, r, 0, 2*math.pi); c.fill()

def caption(c, s, t, dur, y=1460, size=64):
    """word-by-word pop captions, paced over the spoken duration"""
    lines = wrap(c, s, size, 920); words = s.split(); n = len(words)
    shown = int(clamp(t/(max(0.4, dur*0.9)))*n + 0.999)
    lh = size*1.25; y0 = y - (len(lines)-1)*lh/2; k = 0
    for i, ln in enumerate(lines):
        lw = ln.split(); c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        full = c.text_extents(ln)[4]; x = W/2 - full/2
        for wd in lw:
            ww = c.text_extents(wd+" ")[4]
            if k < shown:
                age = t - (k/n)*dur*0.9; p = back(age/0.18)
                c.save(); c.translate(x+ww/2, y0+i*lh-size*0.35); c.scale(p, p); c.translate(-(x+ww/2), -(y0+i*lh-size*0.35))
                key = any(ch.isdigit() for ch in wd) or wd.strip('?¿.,"!').upper() in KEYWORDS
                # pill behind keywords
                if key:
                    c.set_source_rgba(*ORANGE, 1); rrect(c, x-10, y0+i*lh-size*0.95, c.text_extents(wd)[4]+20, size*1.2, 14); c.fill()
                c.set_source_rgba(0, 0, 0, 0.12); c.move_to(x+3, y0+i*lh+4); c.show_text(wd)
                c.set_source_rgb(*((1, 1, 1) if key else INK)); c.move_to(x, y0+i*lh); c.show_text(wd)
                c.restore()
            x += ww; k += 1
KEYWORDS = set()

# optional word-synced captions: CAP_PAGES[scene] = [(page_text, [start second of each word, scene time]), ...]
# only the current page is on screen, so the type can be bigger (see decoder.py: pages())
CAP_PAGES = {}
def caption_pages(c, pages, t, y=1430, size=78):
    cur = None
    for s, ts in pages:
        if t >= ts[0]: cur = (s, ts)
    if not cur: return
    s, ts = cur; lines = wrap(c, s, size, 980); lh = size*1.28; y0 = y - (len(lines)-1)*lh/2; k = 0
    for i, ln in enumerate(lines):
        c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size)
        x = W/2 - c.text_extents(ln)[4]/2; yy = y0 + i*lh
        for wd in ln.split():
            ww = c.text_extents(wd+" ")[4]; w = c.text_extents(wd)[4]
            if t >= ts[k]:
                p = 0.6 + 0.4*back((t-ts[k]+0.03)/0.15); cx, cy = x+w/2, yy-size*0.35
                key = any(ch.isdigit() for ch in wd) or wd.strip('?¿.,"!:').upper() in KEYWORDS
                c.save(); c.translate(cx, cy); c.scale(p, p); c.translate(-cx, -cy)
                if key: c.set_source_rgb(*ORANGE); rrect(c, x-9, yy-size*0.93, w+18, size*1.2, 16); c.fill()
                c.set_source_rgb(*((1, 1, 1) if key else INK)); c.move_to(x, yy); c.show_text(wd); c.restore()
            x += ww; k += 1

# ---------- illustrations ----------
def sugar_cube(c, x, y, s=60, a=1):
    c.save(); c.translate(x, y)
    c.set_source_rgba(1, 1, 1, a); rrect(c, -s/2, -s/2, s, s, s*0.12); c.fill()
    c.set_source_rgba(0.55, 0.55, 0.6, a); c.set_line_width(4); rrect(c, -s/2, -s/2, s, s, s*0.12); c.stroke()
    c.set_source_rgba(0.85, 0.85, 0.88, a)
    for i in range(6): c.arc(-s/4+(i%3)*s/4, -s/6+(i//3)*s/3, 3, 0, 2*math.pi); c.fill()
    c.restore()

def cubes_falling(c, t, t0, n, x0, x1, ytop, ybot, s=56):
    r = random.Random(7)
    for i in range(n):
        st = t0 + i*0.12
        if t < st: continue
        p = ease((t-st)/0.45)
        x = r.uniform(x0, x1); yend = ybot - (i % 4)*s*0.9 - (i//4)*0
        sugar_cube(c, x, ytop + (yend-ytop)*p, s*1.4)

def granola_bar(c, x, y, sc=1):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_source_rgb(0.80, 0.62, 0.36); rrect(c, -230, -70, 460, 140, 30); c.fill()
    r = random.Random(3)
    for i in range(45):
        c.set_source_rgb(*r.choice([(0.62, 0.43, 0.22), (0.92, 0.78, 0.5), (0.45, 0.28, 0.15)]))
        c.arc(r.uniform(-210, 210), r.uniform(-55, 55), r.uniform(6, 14), 0, 2*math.pi); c.fill()
    c.restore()

def candy_bar(c, x, y, sc=1):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_source_rgb(0.35, 0.18, 0.10); rrect(c, -200, -60, 400, 120, 16); c.fill()
    c.set_source_rgb(0.45, 0.25, 0.14)
    for i in range(4): rrect(c, -190+i*97, -50, 85, 100, 10); c.fill()
    c.restore()

def yogurt(c, x, y, fill_sugar=0):
    c.save(); c.translate(x, y)
    c.set_source_rgb(1, 1, 1); c.move_to(-170, -200); c.line_to(170, -200); c.line_to(130, 200); c.line_to(-130, 200); c.close_path(); c.fill_preserve()
    c.set_source_rgb(0.85, 0.85, 0.85); c.set_line_width(5); c.stroke()
    c.set_source_rgb(0.95, 0.45, 0.55); c.move_to(-160, -60); c.line_to(160, -60); c.line_to(145, 40); c.line_to(-145, 40); c.close_path(); c.fill()
    text(c, "FRUIT", 0, 5, 54, (1, 1, 1)); c.set_source_rgb(0.92, 0.92, 0.92); rrect(c, -185, -230, 370, 40, 12); c.fill()
    c.restore()

def bottle(c, x, y):
    c.save(); c.translate(x, y)
    c.set_source_rgb(0.85, 0.9, 0.95); rrect(c, -130, -220, 260, 470, 50); c.fill()
    c.set_source_rgb(0.98, 0.6, 0.25); rrect(c, -115, -60, 230, 295, 40); c.fill()
    c.set_source_rgb(0.3, 0.6, 0.3); rrect(c, -60, -300, 120, 90, 18); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -110, -10, 220, 110, 14); c.fill()
    text(c, "SUPER", 0, 40, 40, GREEN); text(c, "SMOOTHIE", 0, 85, 36, GREEN)
    c.restore()

def label_card(c, x, y, word, sc=1, col=GREEN):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_source_rgb(1, 1, 1); rrect(c, -330, -120, 660, 240, 30); c.fill()
    c.set_source_rgb(*col); c.set_line_width(10); rrect(c, -330, -120, 660, 240, 30); c.stroke()
    text(c, word, 0, 35, 96, col); c.restore()

def big_x(c, x, y, p, s=260):
    if p <= 0: return
    c.save(); c.set_source_rgba(*RED, 0.95); c.set_line_width(38); c.set_line_cap(cairo.LINE_CAP_ROUND)
    a = clamp(p*2); b = clamp(p*2-1)
    c.move_to(x-s, y-s); c.line_to(x-s+2*s*a, y-s+2*s*a); c.stroke()
    if b > 0: c.move_to(x+s, y-s); c.line_to(x+s-2*s*b, y-s+2*s*b); c.stroke()
    c.restore()

def check(c, x, y, p, s=40, col=GREEN):
    if p <= 0: return
    c.save(); c.set_source_rgb(*col); c.arc(x, y, s, 0, 2*math.pi); c.fill()
    c.set_source_rgb(1, 1, 1); c.set_line_width(s*0.22); c.set_line_cap(cairo.LINE_CAP_ROUND)
    a = clamp(p*2); b = clamp(p*2-1)
    c.move_to(x-s*0.45, y); c.line_to(x-s*0.45+s*0.3*a, y+s*0.3*a); c.stroke()
    if b > 0: c.move_to(x-s*0.15, y+s*0.3); c.line_to(x-s*0.15+s*0.6*b, y+s*0.3-s*0.7*b); c.stroke()
    c.restore()

def meal_prep(c, x, y, t, sc=1):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_source_rgba(0, 0, 0, 0.12); rrect(c, -330, -190, 680, 400, 50); c.fill()
    c.set_source_rgb(0.2, 0.22, 0.24); rrect(c, -340, -210, 680, 400, 50); c.fill()
    comps = [(-320, -190, 360, 360), (55, -190, 265, 170), (55, -5, 265, 175)]
    for (cx, cy, cw, ch) in comps:
        c.set_source_rgb(0.28, 0.3, 0.32); rrect(c, cx, cy, cw, ch, 30); c.fill()
    r = random.Random(5)
    # greens / veg (big compartment)
    p = ease(t/0.5)
    for i in range(int(26*p)):
        c.set_source_rgb(*r.choice([(0.25, 0.62, 0.28), (0.36, 0.72, 0.3), (0.95, 0.4, 0.3), (0.98, 0.75, 0.2)]))
        c.arc(r.uniform(-290, 10), r.uniform(-160, 140), r.uniform(18, 34), 0, 2*math.pi); c.fill()
    # protein (grilled chicken)
    p = ease((t-0.4)/0.5)
    if p > 0:
        c.set_source_rgb(0.85, 0.6, 0.35); rrect(c, 80, -170+(1-p)*-80, 215, 130, 40); c.fill()
        c.set_source_rgb(0.55, 0.35, 0.18)
        for i in range(4): c.rectangle(100+i*50, -165+(1-p)*-80, 12, 120); c.fill()
    # carbs (rice)
    p = ease((t-0.8)/0.5)
    if p > 0:
        r2 = random.Random(9)
        for i in range(int(70*p)):
            c.set_source_rgb(0.97, 0.96, 0.92); c.save(); c.translate(r2.uniform(85, 290), r2.uniform(20, 145)); c.rotate(r2.uniform(0, 3))
            rrect(c, -10, -4, 20, 8, 4); c.fill(); c.restore()
    c.restore()

def truck(c, x, y, sc=1):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_source_rgb(*CREAM); rrect(c, -380, -220, 600, 320, 30); c.fill()
    c.set_source_rgb(*ORANGE); rrect(c, 210, -120, 190, 220, 30); c.fill()
    c.set_source_rgb(0.75, 0.9, 1); rrect(c, 250, -95, 120, 90, 14); c.fill()
    c.set_source_rgb(1, 1, 1); rrect(c, -330, -170, 420, 130, 16); c.fill()
    c.set_source_rgb(*ORANGE); c.rectangle(-360, -235, 560, 30); c.fill()
    text(c, "FIT FAST", -120, -115, 52, DKGREEN); text(c, "FOOD", -120, -60, 52, ORANGE)
    for wx in (-250, 270):
        c.set_source_rgb(0.15, 0.15, 0.15); c.arc(wx, 110, 62, 0, 2*math.pi); c.fill()
        c.set_source_rgb(0.7, 0.7, 0.7); c.arc(wx, 110, 26, 0, 2*math.pi); c.fill()
    c.restore()

# ---------- scenes (t = local time, d = scene duration, dur = spoken duration) ----------
def S_hook(c, t, d, dur, L):
    background(c, t)
    p = back(t/0.35); label_card(c, W/2, 640, L["healthy"]+"?", sc=p, col=GREEN)
    # magnifier sweeping
    mx = W/2 - 200 + 400*ease((t-0.4)/1.4)
    c.set_source_rgb(*INK); c.set_line_width(22); c.arc(mx, 640, 120, 0, 2*math.pi); c.stroke()
    c.move_to(mx+85, 725); c.line_to(mx+180, 820); c.stroke()

def S_granola(c, t, d, dur, L):
    background(c, t, ORANGE)
    granola_bar(c, W/2, 430, back(t/0.35))
    a = ease((t-0.5)/0.3)
    text(c, "=", W/2, 650, 140, INK, a=a)
    if t > 0.7: candy_bar(c, W/2, 820, back((t-0.7)/0.35))
    cubes_falling(c, t, 1.2, 8, 260, 820, 300, 1180, 52)

def S_yogurt(c, t, d, dur, L):
    background(c, t, (0.95, 0.45, 0.55))
    yogurt(c, W/2, 760)
    cubes_falling(c, t, 0.4, 10, 420, 660, 200, 560, 50)

def S_fatfree(c, t, d, dur, L):
    background(c, t)
    label_card(c, W/2, 520, L["fatfree"], sc=back(t/0.35), col=GREEN)
    # fat drop leaves, sugar + additives enter
    p = ease((t-0.6)/0.8)
    c.set_source_rgba(0.98, 0.82, 0.25, 1-p); c.arc(W/2-260-200*p, 780-120*p, 55, 0, 2*math.pi); c.fill()
    text(c, L["fat"], W/2-260-200*p, 880-120*p, 40, INK, a=1-p)
    q = ease((t-1.3)/0.6)
    if q > 0:
        sugar_cube(c, W/2+120, 760+300*(1-q), 80)
        for i, code in enumerate(("E-???", "E-???", "E-???")):
            c.save(); c.set_source_rgba(*RED, q); rrect(c, W/2+230, 700+i*90+200*(1-q), 200, 70, 35); c.fill(); c.restore()
            text(c, code, W/2+330, 748+i*90+200*(1-q), 38, (1, 1, 1), a=q)
    big_x(c, W/2, 520, ease((t-2.2)/0.5), 140) if False else None

def S_smoothie(c, t, d, dur, L):
    background(c, t, ORANGE)
    bottle(c, W/2-150, 760)
    cubes_falling(c, t, 0.5, 9, 640, 900, 300, 1060, 54)

def S_label(c, t, d, dur, L):
    background(c, t, RED)
    label_card(c, W/2, 700, L["healthy"], sc=back(t/0.35), col=GREEN)
    big_x(c, W/2, 700, ease((t-0.9)/0.6), 300)

def S_meal(c, t, d, dur, L):
    background(c, t)
    meal_prep(c, W/2, 640, t, 1.15)
    for (tx, ty, word, st) in ((W/2-215, 390, "VEGGIES", 0.3), (W/2+215, 390, "PROTEIN", 0.7), (W/2+215, 905, "CARBS", 1.1)):
        p = back((t-st)/0.3)
        if t < st: continue
        c.save(); c.translate(tx, ty); c.scale(p, p)
        c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(40); w = c.text_extents(word)[4]
        c.set_source_rgb(*ORANGE); rrect(c, -w/2-24, -36, w+48, 62, 31); c.fill()
        text(c, word, 0, 10, 40, (1, 1, 1)); c.restore()
    items = L["benefits"]
    for i, s in enumerate(items):
        st = BEN_T0 + i*BEN_DT; p = ease((t-st)/0.35)
        if p <= 0: continue
        check(c, 170, 1010+i*105, p, 36); text(c, s, 230, 1027+i*105, 52, INK, align="l", a=p)

BEN_T0, BEN_DT = 1.6, 0.6   # when the meal-prep checklist items appear (scene seconds)
LOGO = None
def S_end(c, t, d, dur, L):
    global LOGO
    if LOGO is None: LOGO = cairo.ImageSurface.create_from_png("logo.png")
    c.set_source_rgb(1, 1, 1); c.paint(); background(c, t)
    lw, lh = LOGO.get_width(), LOGO.get_height(); sc = 760/lw * (0.9 + 0.1*back(t/0.5))
    a = ease(t/0.4)
    c.save(); c.translate(W/2 - lw*sc/2, 560 - lh*sc/2); c.scale(sc, sc); c.set_source_surface(LOGO, 0, 0); c.paint_with_alpha(a); c.restore()
    a = ease((t-0.6)/0.4)
    text(c, "MEAL PREPS  ·  MIAMI", W/2, 1000, 50, INK, a=a)
    text(c, L["order"], W/2, 1090, 40, INK, bold=False, a=a)
    c.set_source_rgba(*ORANGE, a); rrect(c, 170, 1120, 740, 115, 57); c.fill()
    text(c, "fitfastfood.us", W/2, 1198, 64, (1, 1, 1), a=a)
    text(c, L["pickup"], W/2, 1320, 44, INK, a=a)
    text(c, "Above & Beyond Fitness", W/2, 1380, 50, INK, a=a)
    text(c, "@miamifitfastfood", W/2, 1470, 40, DKGREEN, bold=False, a=a)
    if L.get("question"):   # comment bait + soft follow line
        q = back((t-1.2)/0.35)
        if t > 1.2:
            c.save(); c.translate(W/2, 1610); c.scale(q, q)
            c.select_font_face(SANS, 0, cairo.FONT_WEIGHT_BOLD); c.set_font_size(54); w = c.text_extents(L["question"])[4]
            c.set_source_rgb(*INK); rrect(c, -w/2-40, -70, w+80, 105, 52); c.fill()
            text(c, L["question"], 0, 0, 54, (1, 1, 1)); c.restore()
            # little down arrow (emoji-free)
            c.save(); c.set_source_rgba(*INK, q); c.move_to(W/2-26, 1690); c.line_to(W/2+26, 1690); c.line_to(W/2, 1725); c.close_path(); c.fill(); c.restore()
        if L.get("follow"): text(c, L["follow"], W/2, 1800, 40, INK, bold=False, a=ease((t-1.6)/0.4))

SCENES = [S_hook, S_granola, S_yogurt, S_fatfree, S_smoothie, S_label, S_meal, S_end]
LANG = {
 "en": {"order": "Order online", "pickup": "In front of", "healthy": "HEALTHY", "fatfree": "FAT-FREE", "fat": "fat", "infront": "In front of",
        "benefits": ["Balanced for your goals", "Real ingredients", "No additives"],
        "caps": ["You think you're eating healthy? Let's check.", "Granola bars? Many have as much sugar as a candy bar.",
                 "Flavored yogurt? Often loaded with added sugar.", "\"Fat-free\"? Fat out... sugar and additives in.",
                 "Bottled smoothies? Lots of sugar, little that fills you up.", "\"Healthy\" on the label doesn't mean healthy for you.",
                 "Our meal preps: real ingredients, no additives, balanced.", "Order your meal prep @miamifitfastfood"],
        "keys": ["HEALTHY", "SUGAR", "CANDY", "ADDITIVES", "FAT-FREE", "REAL", "BALANCED", "NO"]},
 "es": {"order": "Pide online", "pickup": "Solo pick-up en", "healthy": "SALUDABLE", "fatfree": "SIN GRASA", "fat": "grasa", "infront": "Frente a",
        "benefits": ["Ingredientes reales", "Sin aditivos", "Balanceado para ti"],
        "caps": ["¿Crees que comes sano? Vamos a ver.", "¿Barras de granola? Muchas tienen tanta azúcar como un chocolate.",
                 "¿Yogur de sabores? Cargado de azúcar añadida.", "¿\"Sin grasa\"? Le quitan la grasa... y le agregan azúcar y aditivos.",
                 "¿Smoothies embotellados? Mucha azúcar, y casi nada que te llene.", "Que diga \"saludable\" no significa que lo sea.",
                 "Nuestros meal preps: ingredientes reales, sin aditivos, balanceados.", "Pide tu meal prep @miamifitfastfood"],
        "keys": ["SALUDABLE", "AZÚCAR", "CHOCOLATE", "ADITIVOS", "GRASA", "REALES", "BALANCEADOS", "SIN"]},
}

def render(lang, tl, idx, out):
    L = LANG[lang]; KEYWORDS.clear(); KEYWORDS.update(L["keys"])
    d = tl["scenes"][idx]; dur = tl["spoken"][idx]; lead = tl["lead"][idx]
    n = int(round(d*FPS)); tmp = out + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        t = i/FPS; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
        SCENES[idx](c, t, d, dur, L)
        if idx in CAP_PAGES: caption_pages(c, CAP_PAGES[idx], t)
        elif idx < len(L["caps"]) and L["caps"][idx]: caption(c, L["caps"][idx], max(0, t-lead), dur, y=1430)
        # quick slide-in from white at start (not on the first scene: frame 0 is the feed preview)
        if t < 0.12 and idx > 0: c.set_source_rgba(1, 1, 1, 1-t/0.12); c.paint()
        s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

def still(lang, idx, t, out):
    L = LANG[lang]; KEYWORDS.clear(); KEYWORDS.update(L["keys"])
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    SCENES[idx](c, t, 4, 3, L)
    if idx in CAP_PAGES: caption_pages(c, CAP_PAGES[idx], t)
    elif idx < len(L["caps"]) and L["caps"][idx]: caption(c, L["caps"][idx], t, 3, y=1430)
    s.write_to_png(out)

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        lang = sys.argv[2]
        for a in sys.argv[3:]:
            i, t = a.split(":"); still(lang, int(i), float(t), f"st_{lang}_{i}.png")
    else:
        lang = sys.argv[2]; tl = json.load(open(f"tl_{lang}.json"))
        for i in map(int, sys.argv[3:]): render(lang, tl, i, f"{lang}_s{i}.mp4")
