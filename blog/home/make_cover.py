"""Cover for a home-network post: the path from your device to the internet, with the broken part marked.
Usage: python3 blog/home/make_cover.py <draft.json> <out.jpg>
draft["cover"] = {"text": "short symptom, max ~34 characters", "path": [3-4 of NODES], "bad": index of the broken link (0 = between
the first two nodes) or null}. Colors: the blog's orange theme. Needs cairocffi, Pillow, font Inter.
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
NODES = {k: globals()[k] for k in "phone laptop tv console router modem globe extender house wall lock gauge cable".split()}
NAMES = dict(phone="Phone", laptop="Computer", tv="TV", console="Console", router="Router", modem="Modem", globe="Internet", extender="Extender", house="Home", wall="Walls", lock="Password", gauge="Speed", cable="Ethernet")

def draw(cover, out):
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
    for x, n in zip(xs, p):
        NODES[n](c, x, y); c.new_path(); c.select_font_face("Inter SemiBold"); c.set_font_size(32); e = c.text_extents(NAMES[n]); c.set_source_rgb(*rgb(INK)); c.move_to(x-e[4]/2, 540); c.show_text(NAMES[n])
    c.select_font_face("Inter SemiBold"); c.set_font_size(24); c.set_source_rgb(*rgb(DK)); c.move_to(48, H-36); c.show_text("Network Enthusiast  |  Home network help")
    b = io.BytesIO(); s.write_to_png(b); Image.open(b).convert("RGB").save(out, quality=92)
if __name__ == "__main__": draw(json.load(open(sys.argv[1]))["cover"], sys.argv[2])
