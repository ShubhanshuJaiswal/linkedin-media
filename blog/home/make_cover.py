"""Cover for a home-network post: the path from your device to the internet, with the broken part marked.
Usage: python3 blog/home/make_cover.py <draft.json> <out.jpg>
draft["cover"] = {"text": "short symptom, max ~34 characters", "path": [3-4 of NODES], "bad": index of the broken link (0 = between
the first two nodes) or null, "names": optional own labels, one per node}. Colors: the blog's orange theme. Needs cairocffi, Pillow, font Inter.
"""
import io, json, math, sys
import cairocffi as cairo
from PIL import Image
OR, DK, CR, WH, INK, GR, RED = "#cc6611", "#7a3c08", "#fdf3e6", "#ffffff", "#222222", "#e9c79c", "#c62828"
W, H = 1200, 675
def rgb(h): return tuple(int(h[i:i+2], 16)/255 for i in (1, 3, 5))
def f(c, k): c.set_source_rgb(*rgb(k)); c.fill()
def st(c, k, w): c.set_source_rgb(*rgb(k)); c.set_line_width(w); c.set_line_cap(1); c.set_line_join(1); c.stroke()
def rr(c, x, y, w, h, r):
    c.new_path()
    for cx, cy, a in ((x+w-r, y+r, -90), (x+w-r, y+h-r, 0), (x+r, y+h-r, 90), (x+r, y+r, 180)): c.arc(cx, cy, r, math.radians(a), math.radians(a+90))
    c.close_path()
def dot(c, x, y, r, k): c.new_path(); c.arc(x, y, r, 0, 7); f(c, k)
def arcs(c, x, y, k, w=9, n=3, s=17):
    for i in range(1, n+1): c.new_path(); c.arc(x, y, i*s, math.radians(-135), math.radians(-45)); st(c, k, w)
    dot(c, x, y, w*.8, k)
def phone(c, x, y): rr(c, x-42, y-78, 84, 156, 16); f(c, INK); rr(c, x-34, y-64, 68, 128, 6); f(c, WH); arcs(c, x, y+20, OR, 8, 3, 15)
def laptop(c, x, y): rr(c, x-82, y-62, 164, 106, 10); f(c, INK); c.rectangle(x-72, y-52, 144, 86); f(c, WH); arcs(c, x, y+16, OR, 8, 3, 15); rr(c, x-104, y+48, 208, 18, 9); f(c, DK)
def slowpc(c, x, y):
    rr(c, x-82, y-62, 164, 106, 10); f(c, INK); c.rectangle(x-72, y-52, 144, 86); f(c, WH); rr(c, x-104, y+48, 208, 18, 9); f(c, DK)
    for i in range(8): t = i*math.pi/4; dot(c, x+26*math.cos(t), y-9+26*math.sin(t), 6.5, OR if i < 4 else GR)
def tv(c, x, y): rr(c, x-98, y-66, 196, 118, 10); f(c, INK); c.rectangle(x-88, y-56, 176, 98); f(c, WH); c.move_to(x-18, y-32); c.line_to(x+24, y-7); c.line_to(x-18, y+18); c.close_path(); f(c, OR); rr(c, x-46, y+62, 92, 12, 6); f(c, INK)
def console(c, x, y):
    rr(c, x-88, y-42, 176, 88, 44); f(c, INK); c.rectangle(x-60, y-7, 44, 14); f(c, WH); c.rectangle(x-45, y-22, 14, 44); f(c, WH)
    dot(c, x+34, y+12, 10, OR); dot(c, x+58, y-10, 10, GR)
def router(c, x, y, on=OR):
    for d in (-52, 52): c.move_to(x+d, y+10); c.line_to(x+d*1.25, y-62); st(c, INK, 11)
    rr(c, x-88, y+4, 176, 58, 14); f(c, DK)
    for i, k in enumerate((WH, WH, on)): dot(c, x-50+i*30, y+33, 8, k)
    arcs(c, x, y-14, OR, 9, 3, 18)
def modem(c, x, y): rr(c, x-44, y-74, 88, 140, 12); f(c, DK); [dot(c, x, y-48+i*28, 8, WH if i < 3 else OR) for i in range(4)]; rr(c, x-58, y+60, 116, 12, 6); f(c, INK)
def globe(c, x, y):
    dot(c, x, y, 72, WH); c.new_path(); c.arc(x, y, 72, 0, 7); st(c, OR, 9)
    c.save(); c.translate(x, y); c.scale(.45, 1); c.new_path(); c.arc(0, 0, 72, 0, 7); c.restore(); st(c, OR, 7)
    for d, w in ((0, 72), (-34, 63), (34, 63)): c.move_to(x-w, y+d); c.line_to(x+w, y+d); st(c, OR, 7)
def extender(c, x, y): rr(c, x-40, y-30, 80, 92, 14); f(c, DK); dot(c, x, y+36, 8, WH); arcs(c, x, y-42, OR, 9, 3, 16)
def house(c, x, y): c.rectangle(x-62, y-12, 124, 82); f(c, WH); c.rectangle(x-62, y-12, 124, 82); st(c, DK, 8); c.move_to(x-88, y-8); c.line_to(x, y-80); c.line_to(x+88, y-8); st(c, OR, 14); arcs(c, x, y+50, OR, 8, 3, 15)
def wall(c, x, y):
    for r in range(5):
        for k in range(-1, 2): c.rectangle(x-46+k*46+(23 if r % 2 else 0)-12, y-76+r*31, 42, 27); f(c, GR if (r+k) % 2 else OR)
def lock(c, x, y): c.new_path(); c.arc(x, y-22, 34, math.pi, 0); st(c, DK, 15); rr(c, x-56, y-22, 112, 88, 14); f(c, OR); dot(c, x, y+14, 12, WH); c.rectangle(x-5, y+16, 10, 26); f(c, WH)
def gauge(c, x, y):
    c.new_path(); c.arc(x, y+26, 78, math.pi, 0); st(c, GR, 22); c.new_path(); c.arc(x, y+26, 78, math.pi, math.pi*1.45); st(c, OR, 22)
    c.move_to(x, y+26); c.line_to(x-22, y-32); st(c, INK, 10); dot(c, x, y+26, 13, INK)
def cable(c, x, y): rr(c, x-34, y-60, 68, 70, 8); f(c, GR); [(c.rectangle(x-24+i*13, y-60, 6, 26), f(c, DK)) for i in range(4)]; rr(c, x-20, y+10, 40, 28, 6); f(c, DK); c.move_to(x, y+38); c.line_to(x, y+78); st(c, OR, 15)
def printer(c, x, y): c.rectangle(x-46, y-74, 92, 60); f(c, WH); c.rectangle(x-46, y-74, 92, 60); st(c, DK, 6); rr(c, x-84, y-22, 168, 72, 12); f(c, DK); dot(c, x+60, y+2, 8, OR); c.rectangle(x-50, y+22, 100, 48); f(c, GR)
def battery(c, x, y): rr(c, x-78, y-40, 146, 80, 14); f(c, INK); c.rectangle(x+68, y-16, 14, 32); f(c, INK); rr(c, x-66, y-28, 122, 56, 6); f(c, WH); c.rectangle(x-60, y-22, 34, 44); f(c, OR)
def plug(c, x, y):
    for d in (-20, 20): c.move_to(x+d, y-70); c.line_to(x+d, y-36); st(c, INK, 13)
    rr(c, x-46, y-36, 92, 66, 16); f(c, OR); c.move_to(x, y+30); c.line_to(x, y+74); st(c, DK, 14)
def disk(c, x, y): rr(c, x-72, y-50, 144, 100, 14); f(c, DK); rr(c, x-54, y-26, 108, 24, 6); f(c, WH); rr(c, x-54, y-26, 96, 24, 6); f(c, OR); dot(c, x+48, y+26, 8, WH)
def heat(c, x, y):
    for d in (-40, 0, 40): c.move_to(x+d, y+60); c.curve_to(x+d-36, y+20, x+d+36, y-20, x+d, y-60); st(c, OR, 14)
def speaker(c, x, y):
    c.move_to(x-62, y-24); c.line_to(x-30, y-24); c.line_to(x+8, y-60); c.line_to(x+8, y+60); c.line_to(x-30, y+24); c.line_to(x-62, y+24); c.close_path(); f(c, DK)
    for r in (34, 60): c.new_path(); c.arc(x+10, y, r, -.75, .75); st(c, OR, 10)
def gear(c, x, y):
    for i in range(8): c.save(); c.translate(x, y); c.rotate(i*math.pi/4); c.rectangle(-13, -70, 26, 34); f(c, DK); c.restore()
    dot(c, x, y, 52, DK); dot(c, x, y, 22, CR)
def apps(c, x, y):
    for i in range(9): rr(c, x-66+(i%3)*47, y-66+(i//3)*47, 38, 38, 9); f(c, (OR, DK, GR)[(i*2+i//3) % 3])
def key(c, x, y): dot(c, x-34, y, 40, OR); dot(c, x-34, y, 16, CR); c.move_to(x+4, y); c.line_to(x+72, y); st(c, OR, 16); c.move_to(x+46, y); c.line_to(x+46, y+26); st(c, OR, 14); c.move_to(x+70, y); c.line_to(x+70, y+26); st(c, OR, 14)
def shield(c, x, y): c.move_to(x, y-74); c.line_to(x+60, y-50); c.curve_to(x+60, y+20, x+36, y+54, x, y+76); c.curve_to(x-36, y+54, x-60, y+20, x-60, y-50); c.close_path(); f(c, DK); c.move_to(x-26, y); c.line_to(x-6, y+22); c.line_to(x+28, y-22); st(c, WH, 13)
def spark(c, x, y):
    for a, b, r in ((x-8, y+6, 62), (x+56, y-50, 26)):
        c.move_to(a, b-r)
        for i in range(1, 9): t = -math.pi/2+i*math.pi/4; q = r if i % 2 == 0 else r*.3; c.line_to(a+q*math.cos(t), b+q*math.sin(t))
        c.close_path(); f(c, OR)
def satellite(c, x, y): c.save(); c.translate(x, y-8); c.rotate(-.5); [(c.rectangle(d, -24, 52, 48), f(c, OR)) for d in (-88, 36)]; rr(c, -26, -32, 52, 64, 8); f(c, DK); c.restore(); arcs(c, x, y+78, OR, 7, 2, 15)
def cookie(c, x, y):
    dot(c, x, y, 72, OR); dot(c, x+58, y-52, 30, CR); dot(c, x+76, y-14, 15, CR)
    for a, b, r in ((-34, -26, 11), (6, -34, 9), (-6, 6, 12), (-38, 24, 9), (34, 10, 10), (12, 42, 11)): dot(c, x+a, y+b, r, DK)
def keyboard(c, x, y):
    rr(c, x-104, y-46, 208, 96, 14); f(c, INK)
    for r in range(2):
        for i in range(7): rr(c, x-91+i*27, y-33+r*26, 20, 19, 4); f(c, OR if (r, i) == (0, 4) else WH)
    rr(c, x-91, y+19, 20, 19, 4); f(c, WH); rr(c, x-64, y+19, 128, 19, 4); f(c, WH); rr(c, x+71, y+19, 20, 19, 4); f(c, WH)
def screen(c, x, y):
    rr(c, x-92, y-68, 184, 118, 10); f(c, INK); c.rectangle(x-82, y-58, 164, 98); f(c, WH); c.rectangle(x-14, y+50, 28, 18); f(c, DK); rr(c, x-50, y+66, 100, 12, 6); f(c, DK)
    for d, w in ((-36, 118), (-10, 84)): rr(c, x-64, y+d, w, 11, 5); f(c, GR)
    rr(c, x-64, y+13, 8, 20, 3); f(c, OR)
NODES = {k: globals()[k] for k in "phone laptop slowpc tv console router modem globe extender house wall lock gauge cable printer battery plug disk heat speaker gear apps key shield spark satellite cookie keyboard screen".split()}
NAMES = dict(phone="Phone", laptop="Computer", slowpc="Computer", tv="TV", console="Console", router="Router", modem="Modem", globe="Internet", extender="Extender", house="Home", wall="Walls", lock="Password", gauge="Speed", cable="Ethernet", printer="Printer", battery="Battery", plug="Charger", disk="Storage", heat="Heat", speaker="Sound", gear="Settings", apps="Apps", key="Passkey", shield="Security", spark="AI", satellite="Satellite", cookie="Cookies", keyboard="Keyboard", screen="Screen")

def draw(cover, out, series="Home network help"):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    c.set_source_rgb(*rgb(CR)); c.paint(); c.rectangle(0, 0, W, 190); f(c, OR)
    size = 68
    while True:
        c.select_font_face("Inter Display ExtraBold"); c.set_font_size(size); w = c.text_extents(cover["text"])[4]
        if w <= 1080: break
        size -= 2
    c.set_source_rgb(*rgb(WH)); c.move_to((W-w)/2, 95+size*.35); c.show_text(cover["text"])
    p, bad = cover["path"], cover.get("bad")
    xs = [W*(i+.5)/len(p) for i in range(len(p))]; y = 395
    for i in range(len(p)-1):
        a, b = xs[i]+118, xs[i+1]-118
        if b-a < 40: a, b = (xs[i]+xs[i+1])/2-30, (xs[i]+xs[i+1])/2+30
        m = (a+b)/2
        if i == bad:
            c.set_dash([4, 20]); c.move_to(a, y); c.line_to(b, y); st(c, RED, 10); c.set_dash([])
            dot(c, m, y, 34, RED)
            for d in (1, -1): c.move_to(m-13, y-13*d); c.line_to(m+13, y+13*d); st(c, WH, 9)
        else: c.move_to(a, y); c.line_to(b, y); st(c, OR, 10)
    for x, n, lab in zip(xs, p, cover.get("names") or [NAMES[n] for n in p]):
        NODES[n](c, x, y); c.new_path(); c.select_font_face("Inter SemiBold"); c.set_font_size(32); e = c.text_extents(lab); c.set_source_rgb(*rgb(INK)); c.move_to(x-e[4]/2, 540); c.show_text(lab)
    c.select_font_face("Inter SemiBold"); c.set_font_size(24); c.set_source_rgb(*rgb(DK)); c.move_to(48, H-36); c.show_text("Network Enthusiast  |  " + series)
    b = io.BytesIO(); s.write_to_png(b); Image.open(b).convert("RGB").save(out, quality=92)
if __name__ == "__main__": draw(json.load(open(sys.argv[1]))["cover"], sys.argv[2])
