"""Gera os SVGs do perfil do GitHub (estilo cel-shading, tema drones).

Uso:  python tools/gen.py      (a partir da raiz do repositório)
Edite as listas CARDS, ARSENAL e LOG abaixo para mudar textos.
"""
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

FONT = "Impact, Haettenschweiler, 'Arial Narrow Bold', 'Arial Black', sans-serif"
INK = "#0b0b0b"
YELLOW = "#f5c518"
TEAL = "#5ce8e0"
GREEN = "#62e07c"

# ---------------------------------------------------------------- textos
NAME = ("ARTHUR", "KLEBER")
TAGLINE = ("e as", "ROTAS DE ENERGIA")
COURSE = "ENG. DE CONTROLE E AUTOMAÇÃO  ·  UNIFEI ITABIRA"
TAGS = "DRONES  ·  CONTROLE PID  ·  TRAJETÓRIAS  ·  DATA SCIENCE"

CARDS = [
    # arquivo, desenho, título, conectivo, subtítulo, nº, status
    ("project-01", "drone", "SKYROUTE", "e a", "FROTA DE BAIXA ENERGIA", "01", "EM CONSTRUÇÃO"),
    ("project-02", "tablet", "TRAJETÓRIA", "e o", "VOO EFICIENTE", "02", "TCC · EM ANDAMENTO"),
    ("project-03", "battery", "SINTONIA PID", "e o", "CRITÉRIO ENERGÉTICO", "03", "TCC · PESQUISA"),
    ("project-04", "crate", "DATA SCIENCE", "e o", "LABORATÓRIO DE DADOS", "04", "ARQUIVO"),
]

ARSENAL = [("PY", "PYTHON"), ("C++", "C / C++"), ("TEX", "LATEX"),
           ("AP", "ARDUPILOT"), ("PX", "PIXHAWK"), ("PD", "PANDAS")]

LOG = [
    ("01", "TCC 2", "Trajetórias energeticamente eficientes", "EM ANDAMENTO · FEV/2027"),
    ("02", "SKYROUTE", "MVP do painel de frota de drones", "EM CONSTRUÇÃO"),
    ("03", "BANCADA", "Pixhawk 2.4.8 + ExpressLRS (CRSF)", "EM TESTES"),
]


# ---------------------------------------------------------------- utilidades
def f(v):
    return f"{v:.1f}"


def pts(lst):
    return " ".join(f"{f(x)},{f(y)}" for x, y in lst)


def shade(hexc, k):
    """k>0 clareia, k<0 escurece."""
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if k >= 0:
        r, g, b = (int(c + (255 - c) * k) for c in (r, g, b))
    else:
        r, g, b = (int(c * (1 + k)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


class Iso:
    C = math.cos(math.radians(30))

    def __init__(self, cx, cy, k):
        self.cx, self.cy, self.k = cx, cy, k

    def __call__(self, x, y, z):
        return (self.cx + (x - y) * self.C * self.k,
                self.cy + (x + y) * 0.5 * self.k - z * self.k)

    def top_matrix(self, z):
        k, C = self.k, self.C
        return f"matrix({f(C*k)},{f(.5*k)},{f(-C*k)},{f(.5*k)},{f(self.cx)},{f(self.cy - z*k)})"

    def left_matrix(self, y0):
        """Face voltada para +y (lado inferior esquerdo). u=x, v=-z."""
        k, C = self.k, self.C
        return f"matrix({f(C*k)},{f(.5*k)},0,{f(k)},{f(self.cx - y0*C*k)},{f(self.cy + y0*.5*k)})"


def poly(p, fill, stroke=INK, sw=2.4, extra=""):
    s = f'stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke != "none" else 'stroke="none"'
    return f'<polygon points="{pts(p)}" fill="{fill}" {s} {extra}/>'


def inset(p, t):
    cx = sum(x for x, _ in p) / len(p)
    cy = sum(y for _, y in p) / len(p)
    return [(x + (cx - x) * t, y + (cy - y) * t) for x, y in p]


def box(I, x, y, z, w, d, h, color, hatch=True, sw=2.4, panel=True, rim=True):
    top, mid, dark = shade(color, .18), color, shade(color, -.38)
    t = [I(x, y, z + h), I(x + w, y, z + h), I(x + w, y + d, z + h), I(x, y + d, z + h)]
    r = [I(x + w, y, z), I(x + w, y + d, z), I(x + w, y + d, z + h), I(x + w, y, z + h)]
    l = [I(x, y + d, z), I(x + w, y + d, z), I(x + w, y + d, z + h), I(x, y + d, z + h)]
    o = poly(l, mid, sw=sw) + poly(r, dark, sw=sw)
    if hatch:
        o += poly(r, "url(#hatch)", stroke="none")
    o += poly(t, top, sw=sw)
    if rim:  # faixa clara de cel-shading nas arestas frontais do topo
        e = min(w, d) * 0.07
        o += poly([I(x, y + d - e, z + h), I(x + w - e, y + d - e, z + h), I(x + w - e, y, z + h),
                   I(x + w, y, z + h), I(x + w, y + d, z + h), I(x, y + d, z + h)],
                  shade(color, .5), stroke="none", extra='opacity=".75"')
    if panel and min(w, d) > 0.9:
        o += poly(inset(t, .22), "none", sw=1.3, extra='opacity=".7"')
    if panel and min(w, h) > 0.9:
        o += poly(inset(l, .2), "none", sw=1.3, extra='opacity=".6"')
    return o


def cyl(I, x, y, z, r, h, color, sw=2.4):
    bx, by = I(x, y, z)
    tx, ty = I(x, y, z + h)
    rx, ry = r * 1.2247 * I.k, r * 0.7071 * I.k
    body = (f'<path d="M{f(bx-rx)},{f(by)} A{f(rx)},{f(ry)} 0 0 0 {f(bx+rx)},{f(by)} '
            f'L{f(tx+rx)},{f(ty)} L{f(tx-rx)},{f(ty)} Z" fill="{shade(color,-.3)}" '
            f'stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"/>')
    hl = (f'<rect x="{f(bx-rx*.55)}" y="{f(ty)}" width="{f(rx*.25)}" height="{f(by-ty)}" '
          f'fill="{shade(color,.35)}" opacity=".7"/>')
    top = (f'<ellipse cx="{f(tx)}" cy="{f(ty)}" rx="{f(rx)}" ry="{f(ry)}" fill="{shade(color,.15)}" '
           f'stroke="{INK}" stroke-width="{sw}"/>')
    return body + hl + top


def ellipse_iso(I, x, y, z, r):
    cx, cy = I(x, y, z)
    return cx, cy, r * 1.2247 * I.k, r * 0.7071 * I.k


def glow_dot(x, y, r, color):
    return (f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r*2.4)}" fill="{color}" opacity=".35" filter="url(#glow)"/>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{shade(color,.6)}" stroke="{INK}" stroke-width="1.5"/>')


# ---------------------------------------------------------------- defs comuns
def defs(seed=3):
    return f"""<defs>
<pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(38)">
  <line x1="0" y1="0" x2="0" y2="7" stroke="{INK}" stroke-width="1.7" opacity=".5"/></pattern>
<filter id="ink" x="-15%" y="-15%" width="130%" height="130%">
  <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="{seed}" result="w"/>
  <feDisplacementMap in="SourceGraphic" in2="w" scale="3.2" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feMorphology in="d" operator="dilate" radius="3.2" result="fat"/>
  <feFlood flood-color="{INK}"/><feComposite in2="fat" operator="in" result="outline"/>
  <feMerge><feMergeNode in="outline"/><feMergeNode in="d"/></feMerge></filter>
<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="softglow" x="-20%" y="-20%" width="140%" height="140%">
  <feGaussianBlur in="SourceGraphic" stdDeviation="3.5" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="grit" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" seed="{seed+4}"/>
  <feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -2.4 0 0 0 1.35"/></filter>
<filter id="mottle" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="4" seed="{seed+9}"/>
  <feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.4 0 0 0 -.55"/></filter>
<filter id="brush" x="-5%" y="-30%" width="110%" height="160%">
  <feTurbulence type="fractalNoise" baseFrequency="0.04 0.25" numOctaves="2" seed="{seed+2}" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="1" seed="{seed+5}" result="g"/>
  <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -4 0 0 0 3.15" result="gm"/>
  <feComposite in="d" in2="gm" operator="in"/></filter>
<filter id="drop" x="-10%" y="-30%" width="120%" height="160%">
  <feGaussianBlur in="SourceAlpha" stdDeviation="5"/><feOffset dx="3" dy="5"/>
  <feComponentTransfer><feFuncA type="linear" slope=".85"/></feComponentTransfer>
  <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>"""


def textures(w, h, light=.10, dark=.28):
    return (f'<rect width="{w}" height="{h}" fill="#fff" opacity="{light}" filter="url(#mottle)"/>'
            f'<rect width="{w}" height="{h}" fill="#000" opacity="{dark}" filter="url(#grit)"/>')


def big_text(x, y, s, size, fill="#fff", sw=None, maxw=None, anchor="middle", extra=""):
    sw = sw if sw is not None else size * 0.13
    est = len(s) * size * 0.5
    tl = f'textLength="{maxw}" lengthAdjust="spacingAndGlyphs"' if maxw and est > maxw else ""
    return (f'<text x="{f(x)}" y="{f(y)}" font-family="{FONT}" font-size="{size}" fill="{fill}" '
            f'stroke="{INK}" stroke-width="{f(sw)}" paint-order="stroke" stroke-linejoin="round" '
            f'text-anchor="{anchor}" {tl} {extra}>{esc(s)}</text>')


# ---------------------------------------------------------------- desenhos
def draw_drone(I, led=TEAL, body="#c9b48a"):
    o = []
    hb = "#3a3f44"

    def arm(x, y, w, d):
        return box(I, x, y, 0.35, w, d, 0.35, "#8d8f86", panel=False, sw=2.2)

    def motor(x, y):
        s = cyl(I, x, y, 0.2, 0.5, 0.75, hb)
        cx, cy = I(x, y, 0.95)
        s += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(.12*I.k)}" fill="#ddd" stroke="{INK}" stroke-width="1.5"/>'
        return s

    def prop(x, y):
        cx, cy, rx, ry = ellipse_iso(I, x, y, 1.05, 2.0)
        return (f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="#e9f3f1" opacity=".16" '
                f'stroke="#e9f3f1" stroke-opacity=".55" stroke-width="1.6"/>'
                f'<path d="M{f(cx-rx*.92)},{f(cy-ry*.35)} A{f(rx)},{f(ry)} 0 0 1 {f(cx+rx*.2)},{f(cy-ry*.99)}" '
                f'fill="none" stroke="#f4fbfa" stroke-width="3.2" stroke-linecap="round" opacity=".75"/>'
                f'<path d="M{f(cx+rx*.92)},{f(cy+ry*.35)} A{f(rx)},{f(ry)} 0 0 1 {f(cx-rx*.2)},{f(cy+ry*.99)}" '
                f'fill="none" stroke="#f4fbfa" stroke-width="3.2" stroke-linecap="round" opacity=".6"/>')

    def led_at(x, y):
        cx, cy = I(x, y, 0.72)
        return glow_dot(cx, cy, .09 * I.k, led)

    # traseira
    o.append(arm(-3.9, -0.25, 2.7, 0.5)); o.append(arm(-0.25, -3.9, 0.5, 2.7))
    o.append(motor(-4.1, 0)); o.append(motor(0, -4.1))
    o.append(led_at(-2.6, 0)); o.append(led_at(0, -2.6))
    # pacote pendurado
    for (a, b) in ((-0.6, -0.6), (0.6, -0.6), (0.6, 0.6), (-0.6, 0.6)):
        x1, y1 = I(a, b, 0.0); x2, y2 = I(a * 1.15, b * 1.15, -0.85)
        o.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{INK}" stroke-width="2.4"/>')
    o.append(box(I, -0.95, -0.95, -2.35, 1.9, 1.9, 1.5, "#c48a4a"))
    o.append(poly([I(-0.25, 0.95, -2.35), I(0.25, 0.95, -2.35), I(0.25, 0.95, -0.85), I(-0.25, 0.95, -0.85)],
                  "#e2cf9a", sw=1.4))
    o.append(poly([I(0.95, -0.25, -2.35), I(0.95, 0.25, -2.35), I(0.95, 0.25, -0.85), I(0.95, -0.25, -0.85)],
                  "#a98a55", sw=1.4))
    # corpo
    o.append(box(I, -1.3, -1.3, 0, 2.6, 2.6, 0.95, body))
    o.append(box(I, -0.85, -0.85, 0.95, 1.7, 1.7, 0.42, "#4a5a5e", panel=False))
    cx, cy = I(0, 0, 1.37)
    o.append(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(.55*I.k)}" ry="{f(.3*I.k)}" fill="{led}" '
             f'opacity=".45" filter="url(#glow)"/>')
    o.append(poly(inset([I(-0.85, -0.85, 1.37), I(0.85, -0.85, 1.37), I(0.85, 0.85, 1.37), I(-0.85, 0.85, 1.37)], .45),
                  shade(led, .3), sw=1.6))
    # luz frontal
    fx, fy = I(-0.2, 1.3, 0.48)
    o.append(glow_dot(fx, fy, .11 * I.k, led))
    fx, fy = I(0.6, 1.3, 0.48)
    o.append(glow_dot(fx, fy, .07 * I.k, "#ff5a3c"))
    # frente
    o.append(arm(1.2, -0.25, 2.7, 0.5)); o.append(arm(-0.25, 1.2, 0.5, 2.7))
    o.append(led_at(2.6, 0)); o.append(led_at(0, 2.6))
    o.append(motor(4.1, 0)); o.append(motor(0, 4.1))
    for (x, y) in ((-4.1, 0), (0, -4.1), (4.1, 0), (0, 4.1)):
        o.append(prop(x, y))
    return "".join(o)


def draw_tablet(I):
    o = []
    o.append(box(I, -4.2, -3.1, 0, 8.4, 6.2, 0.7, "#6d7268"))
    for (x, y) in ((-4.4, -3.3), (3.4, -3.3), (-4.4, 2.3), (3.4, 2.3)):
        o.append(box(I, x, y, -0.05, 1.0, 1.0, 0.85, "#d9a441", panel=False))
    zt = 0.7
    scr = [I(-3.3, -2.3, zt), I(3.3, -2.3, zt), I(3.3, 2.3, zt), I(-3.3, 2.3, zt)]
    o.append(poly(scr, "#0d2a1f", sw=2.2))
    for gx in range(-3, 4):
        a, b = I(gx, -2.3, zt), I(gx, 2.3, zt)
        o.append(f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="{GREEN}" stroke-width="1" opacity=".3"/>')
    for gy in range(-2, 3):
        a, b = I(-3.3, gy, zt), I(3.3, gy, zt)
        o.append(f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="{GREEN}" stroke-width="1" opacity=".3"/>')
    # zona proibida
    o.append(poly([I(-0.6, -2.0, zt), I(0.9, -2.0, zt), I(1.2, -0.6, zt), I(-0.3, -0.2, zt)],
                  "#ff5a3c", stroke="#ff5a3c", sw=1.5, extra='fill-opacity=".25"'))
    # trajetória 3D (holograma)
    path3 = []
    for i in range(41):
        t = i / 40
        x = -2.8 + 5.6 * t
        y = 1.6 - 3.0 * t + 1.6 * math.sin(math.pi * t) * 1.1
        z = zt + 0.25 + 2.6 * math.sin(math.pi * t) ** 1.3
        path3.append((x, y, z))
    ground = [I(x, y, zt) for x, y, _ in path3]
    o.append(f'<polyline points="{pts(ground)}" fill="none" stroke="{GREEN}" stroke-width="2" stroke-dasharray="5 4" opacity=".8"/>')
    for i in range(0, 41, 8):
        x, y, z = path3[i]
        a, b = I(x, y, zt), I(x, y, z)
        o.append(f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="{TEAL}" stroke-width="1.4" stroke-dasharray="3 3" opacity=".8"/>')
    sp = [I(*p) for p in path3]
    o.append(f'<polyline points="{pts(sp)}" fill="none" stroke="{TEAL}" stroke-width="9" opacity=".35" filter="url(#glow)"/>')
    o.append(f'<polyline points="{pts(sp)}" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
    o.append(f'<polyline points="{pts(sp)}" fill="none" stroke="{shade(TEAL,.4)}" stroke-width="3" stroke-linecap="round"/>')
    for i in range(0, 41, 8):
        x, y = I(*path3[i])
        r = 7
        o.append(f'<polygon points="{f(x)},{f(y-r)} {f(x+r)},{f(y)} {f(x)},{f(y+r)} {f(x-r)},{f(y)}" fill="{YELLOW}" stroke="{INK}" stroke-width="2"/>')
    # textos gravados
    o.append(f'<g transform="{I.top_matrix(zt)}"><text x="-3.25" y="-2.45" font-family="{FONT}" font-size=".42" fill="{GREEN}" opacity=".85">WP-07 · 312 Wh → 241 Wh</text></g>')
    o.append(f'<g transform="{I.left_matrix(3.1)}"><text x="-3.6" y="-0.18" font-family="{FONT}" font-size=".42" fill="#1c1f1a" opacity=".8">QVANT · GROUND STATION</text></g>')
    return "".join(o)


def draw_battery(I):
    o = []
    # cabos atrás
    a = I(1.6, -0.6, 2.6); b = I(3.6, -2.6, 3.2)
    o.append(f'<path d="M{f(a[0])},{f(a[1])} C{f(a[0]+20)},{f(a[1]-70)} {f(b[0]-40)},{f(b[1]-60)} {f(b[0])},{f(b[1])}" '
             f'fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
             f'<path d="M{f(a[0])},{f(a[1])} C{f(a[0]+20)},{f(a[1]-70)} {f(b[0]-40)},{f(b[1]-60)} {f(b[0])},{f(b[1])}" '
             f'fill="none" stroke="#c23a2e" stroke-width="6" stroke-linecap="round"/>')
    a2 = I(2.1, -0.2, 2.6)
    o.append(f'<path d="M{f(a2[0])},{f(a2[1])} C{f(a2[0]+30)},{f(a2[1]-50)} {f(b[0]-20)},{f(b[1]-30)} {f(b[0]+8)},{f(b[1]+6)}" '
             f'fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
             f'<path d="M{f(a2[0])},{f(a2[1])} C{f(a2[0]+30)},{f(a2[1]-50)} {f(b[0]-20)},{f(b[1]-30)} {f(b[0]+8)},{f(b[1]+6)}" '
             f'fill="none" stroke="#2b2b2b" stroke-width="6" stroke-linecap="round"/>')
    o.append(box(I, 3.2, -3.0, 2.9, 0.9, 0.7, 0.6, "#e8c547", panel=False))
    # bateria
    o.append(box(I, -3.2, -1.7, 0, 6.4, 3.4, 2.7, "#b8483b"))
    # faixa preta do rótulo
    y0 = 1.7
    o.append(poly([I(-3.2, y0, 0.25), I(3.2, y0, 0.25), I(3.2, y0, 0.55), I(-3.2, y0, 0.55)], "#2a2a2a", sw=1.6))
    # tela PID
    sx0, sx1, sz0, sz1 = -2.7, 1.0, 0.85, 2.35
    o.append(poly([I(sx0, y0, sz0), I(sx1, y0, sz0), I(sx1, y0, sz1), I(sx0, y0, sz1)], "#0f2f1c", sw=2.2))
    o.append(poly([I(sx0, y0, sz0), I(sx1, y0, sz0), I(sx1, y0, sz1), I(sx0, y0, sz1)], GREEN, stroke="none",
                  extra='opacity=".18" filter="url(#glow)"'))
    sp = sz0 + 0.2 + 0.9
    a, b = I(sx0 + .1, y0, sp), I(sx1 - .1, y0, sp)
    o.append(f'<line x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}" stroke="{YELLOW}" stroke-width="1.6" stroke-dasharray="5 4"/>')
    curve = []
    for i in range(61):
        u = i / 60
        r = 1 - math.exp(-5.5 * u) * (math.cos(13 * u) + 0.42 * math.sin(13 * u))
        curve.append(I(sx0 + .15 + (sx1 - sx0 - .3) * u, y0, sz0 + 0.2 + 0.9 * r))
    o.append(f'<polyline points="{pts(curve)}" fill="none" stroke="{GREEN}" stroke-width="6" opacity=".4" filter="url(#glow)"/>')
    o.append(f'<polyline points="{pts(curve)}" fill="none" stroke="{shade(GREEN,.45)}" stroke-width="2.6" stroke-linejoin="round"/>')
    # textos da face
    o.append(f'<g transform="{I.left_matrix(y0)}">'
             f'<text x="1.25" y="-1.55" font-family="{FONT}" font-size=".95" fill="#f3e4c8" stroke="{INK}" stroke-width=".06" paint-order="stroke">4S</text>'
             f'<text x="1.25" y="-1.0" font-family="{FONT}" font-size=".42" fill="#f3e4c8">5000 mAh</text>'
             f'<text x="1.25" y="-0.62" font-family="{FONT}" font-size=".32" fill="{YELLOW}">Kp · Ki · Kd</text>'
             f'<text x="-3.05" y="-0.3" font-family="{FONT}" font-size=".24" fill="{YELLOW}">J = ∫ (e² + λ·P) dt</text>'
             f'</g>')
    o.append(f'<g transform="{I.top_matrix(2.7)}"><text x="-2.6" y="0.35" font-family="{FONT}" font-size=".8" fill="#f3d5c8" opacity=".9" stroke="{INK}" stroke-width=".04" paint-order="stroke">LIPO · HIGH VOLTAGE</text></g>')
    # medidor de carga no topo
    for i in range(5):
        x = -2.4 + i * 0.55
        col = GREEN if i < 4 else "#3a3a3a"
        o.append(poly([I(x, -1.2, 2.7), I(x + 0.4, -1.2, 2.7), I(x + 0.4, -0.7, 2.7), I(x, -0.7, 2.7)], col, sw=1.4))
    return "".join(o)


def draw_crate(I):
    o = []
    col = "#b9a77f"
    o.append(box(I, -3.3, -2.1, 0, 6.6, 4.2, 2.2, col))
    o.append(box(I, -3.5, -2.3, 2.2, 7.0, 4.6, 0.5, shade(col, -.1), panel=False))
    # alças laterais
    o.append(box(I, 3.3, -0.9, 1.0, 0.3, 1.8, 0.35, "#5b5e58", panel=False, rim=False))
    # cantoneiras
    for x in (-3.3, 2.7):
        o.append(poly([I(x, 2.1, 0), I(x + 0.6, 2.1, 0), I(x + 0.6, 2.1, 2.2), I(x, 2.1, 2.2)], "#d9a441", sw=1.8))
    # tela com gráfico na face frontal
    y0 = 2.1
    sx0, sx1, sz0, sz1 = -2.3, 1.6, 0.35, 1.85
    o.append(poly([I(sx0, y0, sz0), I(sx1, y0, sz0), I(sx1, y0, sz1), I(sx0, y0, sz1)], "#0b2430", sw=2.2))
    heights = [0.35, 0.6, 0.5, 0.85, 1.05, 1.25]
    for i, hgt in enumerate(heights):
        x = sx0 + 0.25 + i * 0.6
        o.append(poly([I(x, y0, sz0 + .12), I(x + .38, y0, sz0 + .12), I(x + .38, y0, sz0 + .12 + hgt), I(x, y0, sz0 + .12 + hgt)],
                      TEAL, stroke="none", extra='opacity=".85"'))
    trend = [I(sx0 + .44 + i * .6, y0, sz0 + .12 + hgt + .08) for i, hgt in enumerate(heights)]
    o.append(f'<polyline points="{pts(trend)}" fill="none" stroke="{YELLOW}" stroke-width="2.4"/>')
    o.append(f'<g transform="{I.left_matrix(y0)}"><text x="-2.25" y="-1.92" font-family="{FONT}" font-size=".3" fill="#1c1f1a">DATA_SCIENCE // PORTFÓLIO</text></g>')
    # holograma de barras 3D sobre a tampa
    zt = 2.7
    hol = [(-2.0, -0.9, 1.2), (-0.7, -0.9, 2.0), (0.6, -0.9, 1.5), (1.9, -0.9, 2.7)]
    beam = [I(-2.6, -1.6, zt), I(2.9, -1.6, zt), I(2.9, 0.4, zt), I(-2.6, 0.4, zt)]
    o.append(poly(beam, TEAL, stroke=TEAL, sw=1.5, extra='fill-opacity=".15"'))
    for x, y, hgt in hol:
        w = 0.8
        t = [I(x, y, zt + hgt), I(x + w, y, zt + hgt), I(x + w, y + w, zt + hgt), I(x, y + w, zt + hgt)]
        r = [I(x + w, y, zt), I(x + w, y + w, zt), I(x + w, y + w, zt + hgt), I(x + w, y, zt + hgt)]
        l = [I(x, y + w, zt), I(x + w, y + w, zt), I(x + w, y + w, zt + hgt), I(x, y + w, zt + hgt)]
        for face, op in ((l, .35), (r, .22), (t, .55)):
            o.append(poly(face, TEAL, stroke=shade(TEAL, .5), sw=1.4, extra=f'fill-opacity="{op}"'))
    o.append(f'<g opacity=".5" filter="url(#glow)">' + poly(beam, TEAL, stroke="none") + '</g>')
    return "".join(o)


DRAW = {
    "drone": (draw_drone, (300, 246, 35)),
    "tablet": (draw_tablet, (300, 262, 38)),
    "battery": (draw_battery, (290, 250, 42)),
    "crate": (draw_crate, (295, 262, 40)),
}


# ---------------------------------------------------------------- peças
def card(fname, kind, title, conj, sub, num, status, seed):
    W = H = 600
    fn, (cx, cy, k) = DRAW[kind]
    I = Iso(cx, cy, k)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', defs(seed)]
    s.append(f"""<clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<radialGradient id="bg" cx="50%" cy="40%" r="75%"><stop offset="0" stop-color="#9c9a94"/>
<stop offset=".6" stop-color="#5f5e5a"/><stop offset="1" stop-color="#2c2c2b"/></radialGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/>
<stop offset="1" stop-color="#000" stop-opacity=".7"/></linearGradient>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#bg)"/>{textures(W, H, .12, .2)}""")
    s.append(f'<ellipse cx="{cx}" cy="{cy+150}" rx="190" ry="34" fill="#000" opacity=".35" filter="url(#glow)"/>')
    s.append(f'<g filter="url(#ink)">{fn(I)}</g>')
    s.append(f'<rect y="360" width="{W}" height="240" fill="url(#fade)"/>')
    s.append(textures(W, H, 0, .16))
    # selo de status
    s.append(f'<g transform="translate(22,22)"><rect width="{len(status)*10.5+34}" height="34" fill="{INK}" '
             f'stroke="{YELLOW}" stroke-width="2"/><text x="17" y="24" font-family="{FONT}" font-size="19" '
             f'fill="{YELLOW}" letter-spacing="1">{esc(status)}</text></g>')
    # bloco de título
    s.append(f'<g filter="url(#drop)">')
    s.append(big_text(300, 462, title, 80, maxw=520, extra='letter-spacing="1"'))
    s.append(f'<text x="300" y="491" font-family="{FONT}" font-size="22" fill="#fff" font-style="italic" '
             f'stroke="{INK}" stroke-width="4" paint-order="stroke" text-anchor="middle">{esc(conj)}</text>')
    s.append(f'<g filter="url(#brush)" transform="translate(300,545) skewX(-12)">'
             + big_text(0, 0, sub, 46, maxw=500) + "</g>")
    s.append(f'<text x="300" y="574" font-family="{FONT}" font-size="15" fill="{YELLOW}" stroke="{INK}" '
             f'stroke-width="3.5" paint-order="stroke" text-anchor="end" letter-spacing="1">ARTHUR KLEBER</text>')
    s.append(f'<text x="308" y="575" font-family="{FONT}" font-size="20" fill="#fff" stroke="{INK}" '
             f'stroke-width="4" paint-order="stroke" letter-spacing="1">MISSÃO {num}</text>')
    s.append("</g>")
    s.append(f'<rect width="{W}" height="{H}" rx="22" fill="none" stroke="{INK}" stroke-width="6"/></g></svg>')
    write(fname, "".join(s))


def header():
    W, H = 1200, 470
    I = Iso(320, 232, 39)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', defs(21)]
    s.append(f"""<clipPath id="c"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<radialGradient id="bg" cx="28%" cy="42%" r="80%"><stop offset="0" stop-color="#2f6a86"/>
<stop offset=".5" stop-color="#173a50"/><stop offset="1" stop-color="#070f16"/></radialGradient>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#bg)"/>{textures(W, H, .14, .3)}""")
    # raios de luz e linhas de radar
    for i, r in enumerate((120, 200, 290, 390)):
        s.append(f'<ellipse cx="320" cy="370" rx="{r*1.6}" ry="{r*.5}" fill="none" stroke="{TEAL}" '
                 f'stroke-width="1.5" opacity="{.35-i*.07:.2f}" stroke-dasharray="6 8"/>')
    s.append(f'<ellipse cx="320" cy="380" rx="220" ry="40" fill="#000" opacity=".45" filter="url(#glow)"/>')
    s.append(f'<g filter="url(#ink)">{draw_drone(I, led="#ff5a3c")}</g>')
    s.append(textures(W, H, 0, .14))
    tx = 840
    s.append(f'<g filter="url(#drop)">')
    s.append(big_text(tx, 92, COURSE, 25, fill=YELLOW, sw=5, maxw=600, extra='letter-spacing="1"'))
    s.append(big_text(tx, 205, NAME[0], 112, maxw=560, extra='letter-spacing="2"'))
    s.append(big_text(tx, 312, NAME[1], 112, maxw=560, extra='letter-spacing="2"'))
    s.append(f'<text x="{tx}" y="345" font-family="{FONT}" font-size="28" fill="#fff" font-style="italic" '
             f'stroke="{INK}" stroke-width="5" paint-order="stroke" text-anchor="middle">{esc(TAGLINE[0])}</text>')
    s.append(f'<g filter="url(#brush)" transform="translate({tx},402) skewX(-12)">'
             + big_text(0, 0, TAGLINE[1], 66, fill="#e8452c", sw=11, maxw=560) + "</g>")
    s.append(big_text(tx, 446, TAGS, 21, fill="#d6e3e6", sw=4, maxw=560, extra='letter-spacing="1"'))
    s.append("</g>")
    s.append(f'<rect width="{W}" height="{H}" rx="22" fill="none" stroke="{INK}" stroke-width="8"/></g></svg>')
    write("profile.svg", "".join(s))


def section(fname, label, seed):
    W, H = 1200, 110
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', defs(seed)]
    s.append(f'<rect x="4" y="18" width="{W-8}" height="74" rx="14" fill="#1b1d1f" stroke="{INK}" stroke-width="6"/>')
    s.append(f'<rect x="4" y="18" width="{W-8}" height="74" rx="14" fill="#000" opacity=".35" filter="url(#grit)"/>')
    s.append(f'<rect x="30" y="40" width="12" height="30" fill="{YELLOW}" stroke="{INK}" stroke-width="2"/>')
    s.append(f'<g filter="url(#brush)" transform="translate(60,74) skewX(-10)">'
             + big_text(0, 0, label, 50, anchor="start", extra='letter-spacing="2"') + "</g>")
    s.append(f'<line x1="{60+len(label)*30}" y1="55" x2="1160" y2="55" stroke="{YELLOW}" stroke-width="3" stroke-dasharray="18 10" opacity=".8"/>')
    s.append("</svg>")
    write(fname, "".join(s))


def arsenal():
    W, H = 1200, 300
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', defs(31)]
    s.append(f'<radialGradient id="bg" cx="50%" cy="45%" r="80%"><stop offset="0" stop-color="#8f8d88"/>'
             f'<stop offset="1" stop-color="#3a3a38"/></radialGradient>')
    s.append(f'<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="20" fill="#1b1d1f" stroke="{INK}" stroke-width="6"/>')
    s.append(f'<g filter="url(#brush)" transform="translate(40,66) skewX(-10)">'
             + big_text(0, 0, "ARSENAL", 50, anchor="start", extra='letter-spacing="2"') + "</g>")
    s.append(f'<text x="1160" y="62" font-family="{FONT}" font-size="20" fill="{YELLOW}" text-anchor="end" letter-spacing="1">LINGUAGENS · FERRAMENTAS · HARDWARE</text>')
    tw, gap, x0, y0, th = 172, 16, 40, 92, 178
    for i, (ab, lab) in enumerate(ARSENAL):
        x = x0 + i * (tw + gap)
        s.append(f'<g transform="translate({x},{y0})"><rect width="{tw}" height="{th}" rx="14" fill="url(#bg)" stroke="{INK}" stroke-width="5"/>'
                 f'<rect width="{tw}" height="{th}" rx="14" fill="#000" opacity=".3" filter="url(#grit)"/>'
                 f'<rect x="0" y="{th-50}" width="{tw}" height="50" fill="#000" opacity=".45"/>'
                 + big_text(tw / 2, 100, ab, 66, fill=YELLOW, sw=9, maxw=tw - 30)
                 + big_text(tw / 2, th - 16, lab, 24, sw=5, maxw=tw - 20, extra='letter-spacing="1"')
                 + "</g>")
    s.append(f'<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="20" fill="#000" opacity=".2" filter="url(#grit)"/></svg>')
    write("arsenal.svg", "".join(s))


def mission_log():
    W = 1200
    H = 120 + 78 * len(LOG)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">', defs(41)]
    s.append(f'<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="20" fill="#1b1d1f" stroke="{INK}" stroke-width="6"/>')
    s.append(f'<g filter="url(#brush)" transform="translate(40,66) skewX(-10)">'
             + big_text(0, 0, "DIÁRIO DE MISSÕES", 50, anchor="start", extra='letter-spacing="2"') + "</g>")
    for i, (n, name, desc, st) in enumerate(LOG):
        y = 96 + i * 78
        s.append(f'<rect x="36" y="{y}" width="{W-72}" height="64" rx="10" fill="#2a2c2e" stroke="{INK}" stroke-width="3"/>')
        s.append(big_text(80, y + 46, n, 40, fill=YELLOW, sw=6))
        s.append(big_text(130, y + 42, name, 30, anchor="start", sw=5, extra='letter-spacing="1"'))
        s.append(f'<text x="{130+len(name)*17+24}" y="{y+41}" font-family="Consolas, Menlo, monospace" font-size="21" fill="#c9d4d6">{esc(desc)}</text>')
        sw = len(st) * 11 + 30
        s.append(f'<rect x="{W-60-sw}" y="{y+15}" width="{sw}" height="34" fill="{INK}" stroke="{TEAL}" stroke-width="2"/>'
                 f'<text x="{W-60-sw/2}" y="{y+40}" font-family="{FONT}" font-size="19" fill="{TEAL}" text-anchor="middle" letter-spacing="1">{esc(st)}</text>')
    s.append(f'<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="20" fill="#000" opacity=".25" filter="url(#grit)"/></svg>')
    write("mission-log.svg", "".join(s))


def write(name, text):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(text)
    print("ok", name)


if __name__ == "__main__":
    header()
    arsenal()
    section("missions.svg", "MISSÕES", 51)
    for i, c in enumerate(CARDS):
        card(c[0] + ".svg", *c[1:], seed=11 + i * 7)
    mission_log()
