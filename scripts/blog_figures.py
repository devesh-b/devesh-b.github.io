#!/usr/bin/env python3
"""Generate the inline SVG figures used in content/posts/*.md.

Every figure is drawn from the numbers and formulas stated in its post.
Run `python3 scripts/blog_figures.py` to rewrite each
`<figure id="fig-...">...</figure>` block in place. Standard library only.

Theming: ink is currentColor, the two series colours are CSS variables that
switch with [data-theme], and type inherits the page font.
"""
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "content" / "posts"
W = 560

CSS = (
    ".bf{font-size:13px;--a:#1c5aa0;--b:#b0450c;font-variant-numeric:tabular-nums}"
    '[data-theme="academic-dark"] .bf{--a:#7fb5ec;--b:#f0a35e}'
    ".bf text{fill:currentColor;stroke:none}"
    ".bf .w{fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}"
    ".bf .t{stroke-width:1}.bf .k{stroke-width:2.2}.bf .d{stroke-dasharray:5 4}"
    ".bf .g{fill:none;stroke:currentColor;stroke-width:1;opacity:.13}"
    ".bf .f{fill:currentColor;stroke:none}"
    ".bf .ca{stroke:var(--a)}.bf .cb{stroke:var(--b)}"
    ".bf .fa{fill:var(--a)}.bf .fb{fill:var(--b)}"
    ".bf text.fa{fill:var(--a)}.bf text.fb{fill:var(--b)}"
    ".bf .lt{fill-opacity:.16}.bf .m{opacity:.72}"
    ".bf .i{font-style:italic}.bf .s{font-size:.86em}.bf .u{font-size:.72em}.bf .h{font-weight:600}"
    "@media (max-width:560px){.bf{font-size:15px}}"
)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fmt(s):
    """Mini markup: *x* italic, _{x} subscript, ^{x} superscript."""
    out, cur = [], 0
    for m in re.finditer(r"\*(.+?)\*|_\{(.+?)\}|\^\{(.+?)\}|([^*_^]+|[_^*])", s):
        it, sub, sup, plain = m.groups()
        if it is not None:
            cls, txt, off = "i", it, 0
        elif sub is not None:
            cls, txt, off = "u", sub, 3.5
        elif sup is not None:
            cls, txt, off = "u", sup, -5
        else:
            cls, txt, off = "", plain, 0
        dy = off - cur
        cur = off
        attrs = (f' class="{cls}"' if cls else "") + (f' dy="{dy:g}"' if dy else "")
        out.append(f"<tspan{attrs}>{esc(txt)}</tspan>" if attrs else esc(txt))
    return "".join(out)


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


class Fig:
    def __init__(self, fid, h, label, w=W, maxw=640):
        self.fid, self.h, self.w, self.label, self.maxw = fid, h, w, label, maxw
        self.el = []
        self.nclip = 0

    def raw(self, s):
        self.el.append(s)

    # --- primitives -------------------------------------------------
    def path(self, d, cls="w"):
        self.raw(f'<path class="{cls}" d="{d}"/>')

    def poly(self, pts, cls="w", close=False):
        d = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + ("Z" if close else "")
        self.path(d, cls)

    def line(self, x1, y1, x2, y2, cls="w"):
        self.path(f"M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}", cls)

    def rect(self, x, y, w, h, cls="w", rx=0):
        r = f' rx="{rx}"' if rx else ""
        self.raw(f'<rect class="{cls}" x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"{r}/>')

    def circle(self, x, y, r, cls="w"):
        self.raw(f'<circle class="{cls}" cx="{n(x)}" cy="{n(y)}" r="{n(r)}"/>')

    def text(self, x, y, s, anchor="start", cls="", rot=None):
        a = {"start": "", "middle": ' text-anchor="middle"', "end": ' text-anchor="end"'}[anchor]
        c = f' class="{cls}"' if cls else ""
        t = f' transform="rotate({rot} {n(x)} {n(y)})"' if rot is not None else ""
        self.raw(f'<text x="{n(x)}" y="{n(y)}"{a}{c}{t}>{fmt(s)}</text>')

    def arrow(self, x, y, ang, size=7, cls="f"):
        """Filled arrowhead with its tip at (x, y), pointing along ang degrees (0 = right, 90 = down)."""
        a = math.radians(ang)
        pts = []
        for da, r in ((0, 0), (math.radians(157), size), (math.radians(-157), size)):
            pts.append((x + r * math.cos(a + da), y + r * math.sin(a + da)))
        self.poly(pts, cls, close=True)

    def dot(self, x, y):
        self.circle(x, y, 2.6, "f")

    def term(self, x, y):
        self.circle(x, y, 3, "w")

    # --- circuit symbols -------------------------------------------
    def res_h(self, x1, x2, y):
        a = (x1 + x2) / 2 - 15
        pts = [(x1, y), (a, y)] + [(a + 2.5 + 5 * i, y + (-5 if i % 2 == 0 else 5)) for i in range(6)] + [(a + 30, y), (x2, y)]
        self.poly(pts)

    def res_v(self, x, y1, y2):
        a = (y1 + y2) / 2 - 15
        pts = [(x, y1), (x, a)] + [(x + (5 if i % 2 == 0 else -5), a + 2.5 + 5 * i) for i in range(6)] + [(x, a + 30), (x, y2)]
        self.poly(pts)

    def cap_v(self, x, y1, y2, hw=9):
        c = (y1 + y2) / 2
        lo, hi = (c - 3, c + 3) if y2 > y1 else (c + 3, c - 3)
        self.line(x, y1, x, lo)
        self.line(x - hw, lo, x + hw, lo)
        self.line(x - hw, hi, x + hw, hi)
        self.line(x, hi, x, y2)

    def gnd(self, x, y):
        for i, hw in enumerate((9, 6, 3)):
            self.line(x - hw, y + 4 * i, x + hw, y + 4 * i)

    def tri(self, x, y, w=42, h=44, label=None):
        """Amplifier triangle, input side at x, pointing right, centred on y."""
        self.poly([(x, y - h / 2), (x + w, y), (x, y + h / 2)], close=True)
        if label:
            self.text(x + w * 0.36, y + 4.5, label, "middle")

    def switch(self, cx, cy, ang=0, half=10):
        """SPST switch centred at (cx, cy); terminals at +-half along ang. Returns its two wire ends."""
        self.raw(f'<g transform="translate({n(cx)} {n(cy)}) rotate({n(ang)})">')
        self.circle(-half, 0, 2.6, "w")
        self.circle(half, 0, 2.6, "w")
        self.line(-half + 2.3, -1.3, half - 1, -9)
        self.raw("</g>")
        a = math.radians(ang)
        r = half + 2.6
        return (cx - r * math.cos(a), cy - r * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))

    def switch_h(self, x1, x2, y):
        p, q = self.switch((x1 + x2) / 2, y)
        self.line(x1, y, p[0], y)
        self.line(q[0], y, x2, y)

    def mixer(self, x, y, r=13):
        self.circle(x, y, r)
        k = r * 0.5
        self.line(x - k, y - k, x + k, y + k, "w t")
        self.line(x - k, y + k, x + k, y - k, "w t")

    def summer(self, x, y, r=11):
        self.circle(x, y, r)
        k = r * 0.55
        self.line(x - k, y, x + k, y, "w t")
        self.line(x, y - k, x, y + k, "w t")

    def bjt(self, xb, yc, side=1, kind="npn"):
        """Bipolar transistor, base bar at x = xb, collector/emitter leads on `side`.
        NPN: collector on top. PNP: emitter on top. Returns (top, bottom) lead ends."""
        self.line(xb, yc - 12, xb, yc + 12, "w k")
        top = (xb + side * 20, yc - 18)
        bot = (xb + side * 20, yc + 18)
        self.line(xb, yc - 6, *top)
        self.line(xb, yc + 6, *bot)
        if kind == "npn":  # arrow on the emitter (bottom), pointing away from the base
            ang = math.degrees(math.atan2(12, side * 20))
            self.arrow(xb + side * 17, yc + 16.2, ang, 7.5)
        else:  # arrow on the emitter (top), pointing into the base
            ang = math.degrees(math.atan2(12, -side * 20))
            self.arrow(xb + side * 5, yc - 9, ang, 7.5)
        return top, bot

    def badge(self, x, y, num):
        self.circle(x, y, 8.5, "w t")
        self.raw(f'<text x="{n(x)}" y="{n(y + 4)}" text-anchor="middle" class="s h">{num}</text>')

    # --- output -------------------------------------------------------
    def svg(self):
        body = "\n    ".join(self.el)
        return (
            f'<svg class="bf" viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" role="img" '
            f'aria-label="{esc(self.label)}" style="width:100%;max-width:{self.maxw}px;height:auto;display:block;margin:0 auto;overflow:visible">\n'
            f"    <style>{CSS}</style>\n    {body}\n  </svg>"
        )


class Ax:
    """Cartesian axes with a full frame, inward ticks and optional log scales."""

    def __init__(self, fig, x, y, w, h, xlim, ylim, xlog=False, ylog=False):
        self.f, self.x, self.y, self.w, self.h = fig, x, y, w, h
        self.xlim, self.ylim, self.xlog, self.ylog = xlim, ylim, xlog, ylog

    def _m(self, v, lim, log):
        if log:
            return (math.log10(v) - math.log10(lim[0])) / (math.log10(lim[1]) - math.log10(lim[0]))
        return (v - lim[0]) / (lim[1] - lim[0])

    def X(self, v):
        return self.x + self.w * self._m(v, self.xlim, self.xlog)

    def Y(self, v):
        return self.y + self.h * (1 - self._m(v, self.ylim, self.ylog))

    def frame(self):
        self.f.rect(self.x, self.y, self.w, self.h, "w t")

    def xticks(self, vals, labels=None, grid=True, minor=(), top=True):
        f, yb = self.f, self.y + self.h
        for v in minor:
            px = self.X(v)
            if grid:
                f.line(px, self.y, px, yb, "g")
            f.line(px, yb, px, yb - 3, "w t")
        for i, v in enumerate(vals):
            px = self.X(v)
            if grid and self.x + 1 < px < self.x + self.w - 1:
                f.line(px, self.y, px, yb, "g")
            f.line(px, yb, px, yb - 5, "w t")
            if top:
                f.line(px, self.y, px, self.y + 5, "w t")
            if labels is None or labels[i] is not None:
                f.text(px, yb + 17, labels[i] if labels else n(v), "middle", "s")

    def yticks(self, vals, labels=None, grid=True, minor=()):
        f, xr = self.f, self.x + self.w
        for v in minor:
            py = self.Y(v)
            if grid:
                f.line(self.x, py, xr, py, "g")
            f.line(self.x, py, self.x + 3, py, "w t")
        for i, v in enumerate(vals):
            py = self.Y(v)
            if grid and self.y + 1 < py < self.y + self.h - 1:
                f.line(self.x, py, xr, py, "g")
            f.line(self.x, py, self.x + 5, py, "w t")
            f.line(xr, py, xr - 5, py, "w t")
            if labels is None or labels[i] is not None:
                f.text(self.x - 7, py + 4.5, labels[i] if labels else n(v), "end", "s")

    def xlabel(self, s, dy=38):
        self.f.text(self.x + self.w / 2, self.y + self.h + dy, s, "middle")

    def ylabel(self, s, dx=44):
        self.f.text(self.x - dx, self.y + self.h / 2, s, "middle", rot=-90)

    def pts(self, xs, ys):
        return [(self.X(a), self.Y(b)) for a, b in zip(xs, ys)]

    def clip(self):
        f = self.f
        f.nclip += 1
        cid = f"{f.fid}-c{f.nclip}"
        f.raw(f'<clipPath id="{cid}"><rect x="{n(self.x)}" y="{n(self.y)}" width="{n(self.w)}" height="{n(self.h)}"/></clipPath>')
        return cid

    def curve(self, xs, ys, cls="w k ca", fill=None):
        cid = self.clip()
        p = self.pts(xs, ys)
        self.f.raw(f'<g clip-path="url(#{cid})">')
        if fill:
            base = self.y + self.h
            self.f.poly([(p[0][0], base)] + p + [(p[-1][0], base)], fill, close=True)
        self.f.poly(p, cls)
        self.f.raw("</g>")

    def marker(self, xv, yv, shape="o", cls="fa", r=4):
        px, py = self.X(xv), self.Y(yv)
        if shape == "o":
            self.f.circle(px, py, r, cls)
        else:
            self.f.rect(px - r, py - r, 2 * r, 2 * r, cls)


def logspace(a, b, num):
    la, lb = math.log10(a), math.log10(b)
    return [10 ** (la + (lb - la) * i / (num - 1)) for i in range(num)]


def linspace(a, b, num):
    return [a + (b - a) * i / (num - 1) for i in range(num)]


def decade_minor(lo, hi):
    out, d = [], 10 ** math.floor(math.log10(lo))
    while d < hi:
        out += [k * d for k in range(2, 10) if lo < k * d < hi]
        d *= 10
    return out


# =====================================================================
# Chopper stabilisation
# =====================================================================
def chopper_1():
    f = Fig("fig-chopper-1", 308, "Chopper switch network and chopper amplifier signal chain")
    f.text(8, 18, "(a)", cls="h")
    yt, yb, xl, xr = 42, 122, 72, 202
    # input and output terminals
    for y in (yt, yb):
        f.term(42, y)
        f.line(45, y, xl, y)
        f.dot(xl, y)
        f.dot(xr, y)
        f.line(xr, y, 229, y)
        f.term(232, y)
        p, q = f.switch(152, y)
        f.line(xl, y, p[0], y)
        f.line(q[0], y, xr, y)
    f.text(152, yt - 14, "φ_{1}", "middle")
    f.text(152, yb + 22, "φ_{1}", "middle")
    ang = math.degrees(math.atan2(yb - yt, xr - xl))
    for (y0, y1, a) in ((yt, yb, ang), (yb, yt, -ang)):
        cx, cy = xl + 0.26 * (xr - xl), y0 + 0.26 * (y1 - y0)
        p, q = f.switch(cx, cy, a)
        f.line(xl, y0, *p)
        f.line(*q, xr, y1)
    f.text(92, 86.5, "φ_{2}", "middle")
    f.text(30, yt + 4.5, "+", "end")
    f.text(30, yb + 4.5, "−", "end")
    f.text(24, 87, "*V*_{in}", "middle")
    f.text(244, yt + 4.5, "+")
    f.text(244, yb + 4.5, "−")
    f.text(252, 87, "*V*_{out}", "middle")
    # equivalent square wave
    x0, hp = 332, 39
    yh, yl, y0 = 52, 112, 82
    f.text(x0 - 6, 22, "*V*_{out} = *m*(*t*) · *V*_{in}")
    f.line(x0, y0, x0 + 5 * hp + 8, y0, "g")
    pts, x = [], x0
    for i in range(5):
        y = yh if i % 2 == 0 else yl
        pts += [(x, y), (x + hp, y)]
        x += hp
    f.poly(pts, "w k ca")
    f.text(x0 - 8, yh + 4.5, "+1", "end", "s")
    f.text(x0 - 8, yl + 4.5, "−1", "end", "s")
    f.text(x0 - 8, y0 + 4.5, "*m*", "end")
    for i in range(5):
        cx = x0 + hp * (i + 0.5)
        if i % 2 == 0:
            f.text(cx, yh - 8, "φ_{1}", "middle", "s")
        else:
            f.text(cx, yl + 17, "φ_{2}", "middle", "s")
    yd = 140
    f.line(x0, yd, x0 + 2 * hp, yd, "w t")
    f.arrow(x0, yd, 180, 6)
    f.arrow(x0 + 2 * hp, yd, 0, 6)
    f.text(x0 + hp, yd + 16, "1/*f*_{chop}", "middle", "s")

    # (b) signal chain
    f.text(8, 196, "(b)", cls="h")
    y = 240
    f.text(14, y + 4.5, "*V*_{in}")
    f.line(40, y, 82, y)
    f.mixer(95, y)
    f.line(108, y, 150, y)
    f.summer(161, y)
    f.line(172, y, 208, y)
    f.tri(208, y, label="*A*")
    f.line(250, y, 302, y)
    f.mixer(315, y)
    f.line(328, y, 372, y)
    f.rect(372, y - 20, 70, 40, "w", 3)
    # low-pass glyph
    f.path(f"M384 {y-8}H408C420 {y-8} 420 {y+9} 432 {y+9}", "w t")
    f.line(442, y, 492, y)
    f.arrow(498, y, 0)
    f.text(505, y + 4.5, "*V*_{out}")
    f.text(95, y - 22, "CH_{1}", "middle", "s")
    f.text(315, y - 22, "CH_{2}", "middle", "s")
    f.text(407, y - 28, "Low-pass", "middle", "s")
    # offset injection
    f.text(161, 186, "*V*_{os} + 1/*f* noise", "middle", "fb")
    f.line(161, 193, 161, y - 18, "w cb")
    f.arrow(161, y - 11, 90, cls="fb")
    # clock
    f.path(f"M95 {y+20}V{y+44}H315V{y+20}", "w t d")
    f.arrow(95, y + 13, -90, 6)
    f.arrow(315, y + 13, -90, 6)
    f.text(205, y + 60, "clock, *f*_{chop}", "middle", "s")
    # probe points referred to in the spectra
    f.badge(61, y - 16, 1)
    f.badge(277, y - 16, 2)
    f.badge(350, y - 16, 3)
    cap = ("<strong>Fig. 1.</strong> (a) A chopper is four switches that swap the two wires of a differential signal on alternate clock phases, "
           "which multiplies it by a ±1 square wave <em>m</em>(<em>t</em>). (b) Chopper amplifier. Offset and 1/<em>f</em> noise enter after the first chopper CH<sub>1</sub>, "
           "so only the second chopper CH<sub>2</sub> acts on them. Points 1 to 3 are the spectra shown in Fig. 2.")
    return f, cap


def chopper_2():
    f = Fig("fig-chopper-2", 346, "Spectra at three points in a chopper amplifier")
    x0, w, ph, gap, top = 44, 490, 68, 34, 26
    fmax, fc, floor = 1.5, 0.22, 0.13
    fs = linspace(0.0005, fmax, 320)

    def sig(c):
        return [0.78 * math.exp(-(((x - c) / 0.055) ** 2)) for x in fs]

    def amp_noise(x):
        x = max(abs(x), 1e-4)
        return floor * (1 + fc / x)

    def chopped(x):  # square-wave demodulation: odd harmonics weighted (2/(k pi))^2
        tot = 0.0
        for k in range(1, 40, 2):
            tot += (2 / (k * math.pi)) ** 2 * (amp_noise(x - k) + amp_noise(x + k))
        return tot

    titles = ["Input", "Inside the amplifier", "After the second chopper"]
    for i in range(3):
        y = top + i * (ph + gap)
        ax = Ax(f, x0, y, w, ph, (0, fmax), (0, 1))
        f.line(ax.X(1), y, ax.X(1), y + ph, "g")
        if i == 0:
            ax.curve(fs, sig(0), "w ca", "fa lt")
            f.text(ax.X(0.09), ax.Y(0.5), "signal", cls="fa")
        if i == 1:
            ax.curve(fs, sig(1), "w ca", "fa lt")
            ax.curve(fs, [amp_noise(x) for x in fs], "w k cb")
            f.text(ax.X(1.09), ax.Y(0.5), "signal", cls="fa")
            f.text(ax.X(0.085), ax.Y(0.7), "offset + 1/*f* noise", cls="fb")
            f.text(ax.X(0.52), ax.Y(0.3), "thermal floor", cls="fb s")
        if i == 2:
            ax.curve(fs, sig(0), "w ca", "fa lt")
            ax.curve(fs, [chopped(x) for x in fs], "w k cb")
            ax.curve(fs, [0.92 / math.sqrt(1 + (x / 0.26) ** 6) for x in fs], "w t d")
            f.text(ax.X(0.09), ax.Y(0.5), "signal", cls="fa")
            f.text(ax.X(0.3), ax.Y(0.74), "low-pass", cls="s")
            f.text(ax.X(0.945), ax.Y(0.52), "offset + 1/*f* noise", "end", "fb")
        ax.frame()
        f.badge(x0 + 9, y - 13, i + 1)
        f.text(x0 + 24, y - 8.5, titles[i], cls="s")
        for v in (0, 1):
            f.line(ax.X(v), y + ph, ax.X(v), y + ph - 5, "w t")
    yb = top + 3 * ph + 2 * gap
    f.text(x0, yb + 17, "0", "middle", "s")
    f.text(x0 + w / 1.5, yb + 17, "*f*_{chop}", "middle", "s")
    f.text(x0 + w, yb + 36, "Frequency", "end")
    f.text(22, top + (3 * ph + 2 * gap) / 2, "Power spectral density", "middle", rot=-90)
    cap = ("<strong>Fig. 2.</strong> Spectra at points 1 to 3 of Fig. 1(b). The first chopper moves the signal to the chopping frequency, clear of the amplifier's offset and 1/<em>f</em> noise. "
           "The second chopper brings the signal back and moves the offset and 1/<em>f</em> noise up to <em>f</em><sub>chop</sub>, where the low-pass filter removes them. "
           "Schematic: linear axes, arbitrary units, not to scale.")
    return f, cap


def chopper_3():
    f = Fig("fig-chopper-3", 268, "Input resistance of a capacitively coupled chopper amplifier against chopping frequency")
    ax = Ax(f, 78, 14, 452, 200, (100, 1e5), (1e5, 1e9), True, True)
    ax.xticks([100, 1e3, 1e4, 1e5], ["100", "1 k", "10 k", "100 k"], minor=decade_minor(100, 1e5))
    ax.yticks([1e5, 1e6, 1e7, 1e8, 1e9], ["100 kΩ", "1 MΩ", "10 MΩ", "100 MΩ", "1 GΩ"], minor=decade_minor(1e5, 1e9))
    cin = 15e-12
    xs = logspace(100, 1e5, 60)
    ax.curve(xs, [1 / (2 * x * cin) for x in xs])
    r4k = 1 / (2 * 4000 * cin)
    ax.marker(4000, r4k)
    f.text(ax.X(4000) + 10, ax.Y(r4k) - 8, "4 kHz, %.1f MΩ" % (r4k / 1e6))
    f.text(ax.x + ax.w - 12, ax.y + 24, "*R*_{in} ≈ 1 / (2 *f*_{chop} *C*_{in})", "end")
    f.text(ax.x + ax.w - 12, ax.y + 44, "*C*_{in} = 15 pF", "end", "s")
    ax.frame()
    ax.xlabel("Chopping frequency *f*_{chop} (Hz)")
    ax.ylabel("Input resistance", 62)
    cap = ("<strong>Fig. 3.</strong> Input resistance set by the chopped input capacitors, from the switched-capacitor expression in the text with the 15 pF input capacitors of [1]. "
           "The marker is the 4 kHz operating point, about 8 MΩ. Calculated, not measured.")
    return f, cap


# =====================================================================
# SAR ADC
# =====================================================================
def sar_1():
    f = Fig("fig-sar-1", 266, "Four-bit successive approximation of an input at 0.6 of the reference")
    ax = Ax(f, 96, 14, 430, 172, (0, 4), (0, 1))
    trials = [0.5, 0.75, 0.625, 0.5625]
    ranges = [(0, 1), (0.5, 1), (0.5, 0.75), (0.5, 0.625)]
    vin = 0.6
    ax.yticks([0, 0.25, 0.5, 0.75, 1], ["0", "0.25", "0.5", "0.75", "1"])
    for i, (lo, hi) in enumerate(ranges):
        f.rect(ax.X(i) + 0.5, ax.Y(hi), ax.w / 4 - 1, ax.Y(lo) - ax.Y(hi), "fa lt")
    for i in (1, 2, 3):
        f.line(ax.X(i), ax.y, ax.X(i), ax.y + ax.h, "g")
    f.line(ax.x, ax.Y(vin), ax.x + ax.w, ax.Y(vin), "w cb d")
    f.text(ax.X(0.08), ax.Y(vin) - 7, "*V*_{in} = 0.6 *V*_{ref}", cls="fb")
    xs, ys = [], []
    for i, t in enumerate(trials):
        xs += [i, i + 1]
        ys += [t, t]
    ax.curve(xs, ys)
    f.text(ax.X(1.5), ax.Y(0.75) - 8, "DAC level", "middle", "fa")
    ax.frame()
    ax.ylabel("*V*_{DAC} / *V*_{ref}", 50)
    rows = [("Comparison", ["1", "2", "3", "4"]), ("Trial level", ["1/2", "3/4", "5/8", "9/16"]),
            ("Bit", ["1", "0", "0", "1"])]
    yb = ax.y + ax.h
    for r, (name, vals) in enumerate(rows):
        yy = yb + 20 + 20 * r
        f.text(ax.x - 8, yy, name, "end", "s")
        for i, v in enumerate(vals):
            f.text(ax.X(i + 0.5), yy, v, "middle", "h" if r == 2 else "")
    bits = [1 if t <= vin else 0 for t in trials]
    assert bits == [1, 0, 0, 1]
    cap = ("<strong>Fig. 1.</strong> A 4-bit conversion of <em>V</em><sub>in</sub> = 0.6 <em>V</em><sub>ref</sub>. Each comparison tests the middle of the remaining search range (shaded) and halves it. "
           "The bit is 1 when the trial level is below the input. Result: 1001, or 9/16 of full scale.")
    return f, cap


def sar_2():
    f = Fig("fig-sar-2", 300, "Simplified differential SAR ADC with a switched capacitor array, comparator and logic")
    yp, yn = 138, 162
    xs = [150, 215, 280, 345]
    labels = ["4*C*", "2*C*", "*C*", "*C*"]
    for sgn, yr in ((-1, yp), (1, yn)):
        ycom = yr + sgn * 53       # switch common terminal
        ythr = yr + sgn * 76       # throws
        ygnd = yr + sgn * 92
        yref = yr + sgn * 108
        f.line(95, yr, 425, yr)
        for x, lab in zip(xs, labels):
            f.dot(x, yr)
            f.cap_v(x, yr, ycom - sgn * 3)
            f.term(x, ycom)
            f.term(x - 10, ythr)
            f.term(x + 10, ythr)
            f.line(x - 1.5 * 1, ycom + sgn * 2.8, x - 9.2, ythr - sgn * 2.6)  # blade to the V_ref throw
            f.line(x - 10, ythr + sgn * 3, x - 10, yref)
            f.dot(x - 10, yref)
            f.line(x + 10, ythr + sgn * 3, x + 10, ygnd)
            f.dot(x + 10, ygnd)
            f.text(x + 14, yr + sgn * 29 + 4.5, lab)
        f.line(xs[0] - 22, yref, xs[-1] + 4, yref)
        f.text(xs[0] - 28, yref + 4.5, "*V*_{ref}", "end")
        f.line(xs[0] - 4, ygnd, xs[-1] + 40, ygnd)
        if sgn < 0:
            f.gnd(xs[-1] + 40, ygnd)
        else:
            f.gnd(xs[-1] + 40, ygnd)
        # sampling switch
        f.term(42, yr)
        f.switch_h(45, 95, yr)
    f.text(34, yp + 2, "*V*_{ip}", "end")
    f.text(34, yn + 9, "*V*_{in}", "end")
    f.text(70, yp - 16, "φ_{s}", "middle")
    f.text(70, yn + 22, "φ_{s}", "middle")
    # comparator
    f.poly([(425, 124), (469, 150), (425, 176)], close=True)
    f.text(431, yp + 4.5, "+", cls="s")
    f.text(431, yn + 4.5, "−", cls="s")
    f.line(469, 150, 490, 150)
    f.rect(490, 128, 60, 44, "w", 3)
    f.text(520, 147, "SAR", "middle", "s")
    f.text(520, 163, "logic", "middle", "s")
    # outputs
    f.line(538, 172, 538, 196)
    f.arrow(538, 203, 90)
    f.text(538, 219, "*D*_{out}", "middle")
    for sgn, y0, yy in ((-1, 128, 138 - 64), (1, 172, 162 + 64)):
        f.path(f"M505 {y0}V{yy}H380", "w t d")
        f.arrow(373, yy, 180, 6)
    f.text(440, 67, "switch control", "middle", "s")
    cap = ("<strong>Fig. 2.</strong> Simplified differential SAR ADC with top-plate sampling, drawn for 4 bits. The sampling switches (φ<sub>s</sub>) put the input directly on the top plates. "
           "After each comparison the logic moves bottom plates between <em>V</em><sub>ref</sub> and ground, and the comparator sees the new difference. "
           "The capacitor sizes are for a scheme that takes its first decision before any capacitor is switched.")
    return f, cap


def sar_3():
    f = Fig("fig-sar-3", 196, "Average DAC switching energy of four switching schemes for a 10-bit SAR ADC")
    data = [("Conventional", 1363.3), ("Monotonic", 255.5), ("V_{cm}-based", 170.2), ("Capacitor-splitting [2]", 85.1)]
    ax = Ax(f, 172, 10, 340, 134, (0, 1500), (0, 1))
    ax.xticks([0, 500, 1000, 1500], ["0", "500", "1000", "1500"], top=False)
    ref = data[0][1]
    for i, (name, v) in enumerate(data):
        yc = ax.y + 20 + 31.5 * i
        f.text(ax.x - 8, yc + 4.5, name.replace("V_{cm}", "*V*_{cm}"), "end")
        f.rect(ax.x, yc - 8.5, ax.X(v) - ax.x, 17, "fb" if i == 3 else "fa")
        lab = f"{v:.1f}" if i == 0 else f"{v:.1f}  (−{round(100 * (1 - v / ref))}%)"
        if i == 0:
            f.text(ax.X(v) - 8, yc + 4.5, lab, "end", "s h")
            f.raw(f.el.pop().replace('class="s h"', 'class="s h" style="fill:var(--color-base-100)"'))
        else:
            f.text(ax.X(v) + 7, yc + 4.5, lab, cls="s")
    f.line(ax.x, ax.y, ax.x, ax.y + ax.h, "w t")
    f.line(ax.x, ax.y + ax.h, ax.x + ax.w, ax.y + ax.h, "w t")
    ax.xlabel("Average switching energy (*C*·*V*_{ref}^{2})", 40)
    cap = ("<strong>Fig. 3.</strong> Average DAC switching energy for a 10-bit SAR ADC, in units of <em>C</em>·<em>V</em><sub>ref</sub><sup>2</sup>, with the saving against conventional switching. "
           "Data from Table 2 of [2].")
    return f, cap


# =====================================================================
# HRV / RMSSD
# =====================================================================
RR = [812, 845, 790, 830, 805]


def rmssd(rr):
    d = [b - a for a, b in zip(rr, rr[1:])]
    return math.sqrt(sum(x * x for x in d) / len(d))


def hrv_1():
    f = Fig("fig-hrv-1", 318, "Synthetic ECG with RR intervals, with all beats detected and with one beat missed")
    t0 = 0.30
    beats = [t0]
    for r in RR:
        beats.append(beats[-1] + r / 1000)
    tmax = 4.7
    comps = [(-0.20, 0.11, 0.028), (-0.030, -0.10, 0.009), (0, 1.0, 0.011), (0.032, -0.20, 0.010), (0.24, 0.26, 0.045)]

    def ecg(t):
        v = 0.0
        for b in beats:
            for dt, a, s in comps:
                v += a * math.exp(-(((t - b - dt) / s) ** 2) / 2)
        return v

    ts = linspace(0, tmax, 1100)
    vs = [ecg(t) for t in ts]
    x0, w = 30, 500
    X = lambda t: x0 + w * t / tmax
    panels = [("(a)", "All beats detected", RR, None, 30), ("(b)", "One beat missed", [812, 845, 790 + 830, 805], 3, 168)]
    for tag, title, rr, miss, top in panels:
        base, amp = top + 52, 44
        f.text(x0 - 22, top - 12, tag, cls="h")
        f.text(x0 + 4, top - 12, title)
        f.text(x0 + w, top - 12, "RMSSD ≈ %d ms" % (round(rmssd(rr) / 10) * 10 if miss else round(rmssd(rr))), "end",
               "fb h" if miss else "h")
        f.poly([(X(t), base - amp * v) for t, v in zip(ts, vs)], "w")
        det = [b for i, b in enumerate(beats) if i != miss]
        for i, b in enumerate(beats):
            px, py = X(b), base - amp - 5
            if i == miss:
                f.line(px - 4, py - 8, px + 4, py, "w cb")
                f.line(px - 4, py, px + 4, py - 8, "w cb")
                f.text(px + 9, py - 1, "missed", cls="fb s")
            else:
                f.arrow(px, py, 90, 7, "fa")
        yd = base + 30
        for a, b, r in zip(det, det[1:], rr):
            merged = miss is not None and r > 1200
            c = "w t cb" if merged else "w t"
            f.line(X(a) + 1, yd, X(b) - 1, yd, c)
            f.line(X(a), yd - 4, X(a), yd + 4, c)
            f.line(X(b), yd - 4, X(b), yd + 4, c)
            f.text((X(a) + X(b)) / 2, yd + 17, f"{r} ms", "middle", "fb h" if merged else "")
    ya = 282
    f.line(x0, ya, x0 + w, ya, "w t")
    for s in range(5):
        f.line(X(s), ya, X(s), ya + 5, "w t")
        f.text(X(s), ya + 19, str(s), "middle", "s")
    for s in range(47):
        f.line(X(s / 10), ya, X(s / 10), ya + 2.5, "w t")
    f.text(x0 + w, ya + 34, "Time (s)", "end")
    assert round(rmssd(RR)) == 40 and round(rmssd([812, 845, 1620, 805]), -1) == 650
    cap = ("<strong>Fig. 1.</strong> RR intervals from a synthetic ECG. Triangles mark detected R-peaks. (a) All six beats detected. (b) The same recording with the fourth R-peak missed, "
           "so two intervals merge into one of 1620 ms. Illustrative numbers and waveform, not measured data.")
    return f, cap


def hrv_2():
    f = Fig("fig-hrv-2", 172, "Share of correct RR intervals for a chest strap and a Holter ECG")
    ax = Ax(f, 138, 34, 388, 92, (88, 100), (0, 1))
    ax.xticks([88, 90, 92, 94, 96, 98, 100], ["88", "90", "92", "94", "96", "98", "100"], top=False)
    rows = [("All activities", 99.6, 94.6), ("High intensity", 99.4, 89.8)]
    for i, (name, strap, holter) in enumerate(rows):
        y = ax.y + 30 + 40 * i
        f.text(ax.x - 10, y + 4.5, name, "end")
        f.line(ax.X(holter), y, ax.X(strap), y, "w t")
        f.rect(ax.X(holter) - 4.5, y - 4.5, 9, 9, "fb")
        f.circle(ax.X(strap), y, 5, "fa")
        f.text(ax.X(holter), y - 11, f"{holter}", "middle", "fb s h")
        f.text(ax.X(strap) - 3, y - 11, f"{strap}", "middle", "fa s h")
    f.line(ax.x, ax.y + ax.h, ax.x + ax.w, ax.y + ax.h, "w t")
    f.line(ax.x, ax.y, ax.x, ax.y + ax.h, "w t")
    f.circle(ax.x + 8, 16, 5, "fa")
    f.text(ax.x + 19, 20.5, "Chest strap")
    f.rect(ax.x + 127.5, 11.5, 9, 9, "fb")
    f.text(ax.x + 144, 20.5, "Three-lead Holter ECG")
    ax.xlabel("Correct RR intervals (%)", 39)
    cap = ("<strong>Fig. 2.</strong> Share of RR intervals judged correct against visual inspection of the raw ECG, over all five activities and during the high-intensity ones. "
           "Data from [1], ten volunteers. The axis starts at 88%.")
    return f, cap


def hrv_3():
    f = Fig("fig-hrv-3", 168, "Range across consumer devices of agreement and error for resting heart rate and RMSSD")
    rows = [("Resting HR", "fa", (0.86, 0.98), (1.7, 3.0)), ("HRV (RMSSD)", "fb", (0.82, 0.99), (6.0, 16.3))]
    panels = [(Ax(f, 116, 30, 180, 88, (0.70, 1.0), (0, 1)), [0.70, 0.80, 0.90, 1.0], ["0.7", "0.8", "0.9", "1.0"], 2,
               "(a) Lin's CCC against ECG", "%.2f"),
              (Ax(f, 352, 30, 180, 88, (0, 20), (0, 1)), [0, 5, 10, 15, 20], ["0", "5", "10", "15", "20"], 3,
               "(b) Mean absolute error (%)", "%.1f")]
    for ax, ticks, labs, col, title, fm in panels:
        ax.xticks(ticks, labs, top=False)
        f.line(ax.x, ax.y + ax.h, ax.x + ax.w, ax.y + ax.h, "w t")
        f.line(ax.x, ax.y, ax.x, ax.y + ax.h, "w t")
        f.text(ax.x, 18, title, cls="s h")
        for i, row in enumerate(rows):
            y = ax.y + 30 + 36 * i
            lo, hi = row[col]
            f.rect(ax.X(lo), y - 5.5, ax.X(hi) - ax.X(lo), 11, row[1], 2)
            if ax.X(lo) - ax.x > 34:
                f.text(ax.X(lo) - 5, y + 4.5, fm % lo, "end", "s")
                f.text(ax.X(hi) + 5, y + 4.5, fm % hi, cls="s")
            else:
                f.text(ax.X(hi) + 5, y + 4.5, (fm % lo) + " to " + (fm % hi), cls="s")
    for i, row in enumerate(rows):
        f.text(108, 30 + 30 + 36 * i + 4.5, row[0], "end")
    cap = ("<strong>Fig. 3.</strong> Range across devices of nightly agreement with an ECG chest strap: (a) Lin's concordance correlation coefficient, where 1 is perfect agreement, "
           "and (b) mean absolute percentage error. Resting heart rate covers four devices and RMSSD five. Data from [3].")
    return f, cap


# =====================================================================
# Current-feedback op-amps
# =====================================================================
RF, CZ, RN = 1000.0, 2e-12, 30.0
GAINS = [1, 2, 5, 10]


def bw_cfa(g):
    return 1 / (2 * math.pi * (RF + RN * g) * CZ)


GBW = bw_cfa(1)  # the comparison VFA has the same bandwidth at unity gain


def bw_vfa(g):
    return GBW / g


def cfa_1():
    f = Fig("fig-cfa-1", 250, "Small-signal model of a current-feedback amplifier in the non-inverting configuration")
    f.rect(135, 28, 320, 150, "w t d", 6)
    f.text(445, 168, "CFA", "end", "s m")
    # non-inverting input and input buffer
    f.term(48, 60)
    f.text(40, 64.5, "*V*_{in}", "end")
    f.line(51, 60, 185, 60)
    f.line(185, 60, 185, 78)
    f.poly([(167, 78), (203, 78), (185, 104)], close=True)
    f.text(210, 94, "×1")
    f.res_v(185, 104, 140)
    f.text(197, 126, "*r*_{n}")
    f.text(142, 55, "+", cls="s")
    f.text(142, 135, "−", cls="s")
    # inverting node and feedback network
    f.line(185, 140, 70, 140)
    f.dot(105, 140)
    f.arrow(116, 140, 180, 7)
    f.text(121, 131, "*i*_{n}", "middle")
    f.res_v(70, 140, 196)
    f.gnd(70, 196)
    f.text(57, 172, "*R*_{g}", "end")
    f.line(105, 140, 105, 222)
    f.res_h(105, 490, 222)
    f.text(297, 210, "*R*_{f}", "middle")
    f.line(490, 222, 490, 70)
    # transimpedance stage
    f.poly([(300, 88), (320, 108), (300, 128), (280, 108)], close=True)
    f.text(300, 103, "+", "middle", "s")
    f.text(300, 122, "−", "middle", "s")
    f.line(300, 128, 300, 150)
    f.gnd(300, 150)
    f.path("M300 88V70H352")
    f.text(328, 113, "*Z*(*s*) · *i*_{n}")
    # output buffer
    f.tri(352, 70, 36, 36, "×1")
    f.line(388, 70, 522, 70)
    f.dot(490, 70)
    f.term(525, 70)
    f.text(533, 74.5, "*V*_{o}")
    cap = ("<strong>Fig. 1.</strong> Model of a current-feedback amplifier with its feedback network. A unity-gain buffer with output resistance <em>r</em><sub>n</sub> drives the inverting input from the non-inverting one. "
           "The error current <em>i</em><sub>n</sub> that flows out of the inverting input sets the voltage <em>Z</em>(<em>s</em>)·<em>i</em><sub>n</sub> at the gain node, and a second buffer drives the output.")
    return f, cap


def cfa_2():
    f = Fig("fig-cfa-2", 330, "Simplified transistor-level current-feedback amplifier")
    yt, yb = 25, 305
    f.line(88, yt, 420, yt)
    f.line(88, yb, 420, yb)
    f.text(428, yt + 4.5, "+*V*_{CC}")
    f.text(428, yb + 4.5, "−*V*_{EE}")
    # first followers Q1 (PNP) and Q2 (NPN), each with its own bias current source
    q1e, q1c = f.bjt(85, 112, 1, "pnp")
    q2c, q2e = f.bjt(85, 218, 1, "npn")
    f.path("M85 112H70V218H85")
    f.term(45, 165)
    f.line(48, 165, 70, 165)
    f.dot(70, 165)
    f.text(38, 169.5, "In+", "end")
    for (x, y), ys, yr in ((q1e, 58, yt), (q2e, 272, yb)):
        f.circle(x, ys, 11)
        f.line(x, ys - 5.5, x, ys + 3, "w t")
        f.arrow(x, ys + 6.5, 90, 5.5)
        lo, hi = sorted((y, yr))
        f.line(x, lo, x, ys - 11)
        f.line(x, ys + 11, x, hi)
        f.dot(x, y)
        f.text(x + 17, ys + 4.5, "*I*", cls="s")
    # collectors of the first followers go straight to the opposite supply
    f.line(*q1c, 105, 142)
    f.line(98, 142, 112, 142, "w k")
    f.text(117, 146, "−*V*_{EE}", cls="s")
    f.line(*q2c, 105, 188)
    f.line(98, 188, 112, 188, "w k")
    f.text(117, 190, "+*V*_{CC}", cls="s")
    # second followers Q3 (NPN) and Q4 (PNP): joined emitters are the inverting input
    q3t, q3b = f.bjt(165, 130, 1, "npn")
    q4t, q4b = f.bjt(165, 200, 1, "pnp")
    f.path(f"M{n(q1e[0])} {n(q1e[1])}H140V130H165")
    f.path(f"M{n(q2e[0])} {n(q2e[1])}H140V200H165")
    f.line(*q3b, 185, 165)
    f.line(*q4t, 185, 165)
    f.dot(185, 165)
    f.line(185, 165, 262, 165)
    f.term(265, 165)
    f.text(273, 169.5, "In−")
    f.arrow(240, 165, 0, 7)
    f.text(228, 157, "*i*_{n}", "middle")
    # top mirror (PNP)
    q5t, q5b = f.bjt(205, 62, -1, "pnp")
    q6t, q6b = f.bjt(360, 62, 1, "pnp")
    f.line(*q5t, 185, yt)
    f.line(*q6t, 380, yt)
    f.line(205, 62, 360, 62)
    f.path("M228 62V96H185")
    f.dot(228, 62)
    f.dot(185, 96)
    f.line(*q5b, *q3t)
    # bottom mirror (NPN)
    q7t, q7b = f.bjt(205, 268, -1, "npn")
    q8t, q8b = f.bjt(360, 268, 1, "npn")
    f.line(*q7b, 185, yb)
    f.line(*q8b, 380, yb)
    f.line(205, 268, 360, 268)
    f.path("M228 268V234H185")
    f.dot(228, 268)
    f.dot(185, 234)
    f.line(*q7t, *q4b)
    # gain node, compensation and output buffer
    f.line(*q6b, *q8t)
    f.dot(380, 165)
    f.line(380, 165, 442, 165)
    f.dot(411, 165)
    f.cap_v(411, 165, 214)
    f.gnd(411, 214)
    f.text(425, 194, "*C*")
    f.text(396, 156, "*Z*", "middle")
    f.tri(442, 165, 36, 36, "×1")
    f.line(478, 165, 512, 165)
    f.term(515, 165)
    f.text(523, 169.5, "Out")
    for name, x, y, a in (("Q_{1}", 79, 103, "end"), ("Q_{2}", 79, 236, "end"), ("Q_{3}", 194, 133, "start"), ("Q_{4}", 194, 205, "start"),
                          ("Q_{5}", 176, 66, "end"), ("Q_{6}", 389, 66, "start"), ("Q_{7}", 176, 272, "end"), ("Q_{8}", 389, 272, "start")):
        f.text(x, y, name, a, "s")
    f.text(294, 52, "current mirror", "middle", "s m")
    f.text(294, 288, "current mirror", "middle", "s m")
    cap = ("<strong>Fig. 2.</strong> Simplified current-feedback amplifier. Followers Q<sub>1</sub> and Q<sub>2</sub>, each biased by a current source <em>I</em>, shift In+ up and down by one base-emitter drop "
           "and drive Q<sub>3</sub> and Q<sub>4</sub>, a push-pull follower whose joined emitters are In−. "
           "The mirrors Q<sub>5</sub>/Q<sub>6</sub> and Q<sub>7</sub>/Q<sub>8</sub> copy the collector currents of Q<sub>3</sub> and Q<sub>4</sub> to the gain node Z, whose capacitance <em>C</em> sets the dominant pole. "
           "The output buffer, drawn as a triangle, is usually a second copy of the input stage.")
    return f, cap


def cfa_3():
    f = Fig("fig-cfa-3", 402, "Calculated gain against frequency at closed-loop gains of 1, 2, 5 and 10: voltage feedback above, current feedback below, on the same frequency axis")
    flo, fhi = 1e5, 1e9
    fs = logspace(flo, fhi, 220)
    lim = (-8, 36)
    x0, w, h = 70, 460, 145
    xt = [1e5, 1e6, 1e7, 1e8, 1e9]
    xl = ["100 k", "1 M", "10 M", "100 M", "1 G"]
    panels = ((30, "(a) Voltage feedback", bw_vfa, "b"), (209, "(b) Current feedback", bw_cfa, "a"))
    for k, (y0, title, bw, col) in enumerate(panels):
        ax = Ax(f, x0, y0, w, h, (flo, fhi), lim, True, False)
        ax.xticks(xt, xl if k == 1 else [None] * 5, minor=decade_minor(flo, fhi))
        ax.yticks([0, 10, 20, 30], ["0", "10", "20", "30"])
        # open-loop gain of the voltage-feedback amplifier, |A| = GBW / f
        ol = ([GBW / 10 ** (lim[1] / 20), GBW / 10 ** (lim[0] / 20)], [lim[1], lim[0]])
        ax.curve(*ol, "w" if k == 0 else "w t d")
        fl = GBW / 10 ** (30 / 20)
        f.text(ax.X(fl) + 12, ax.Y(30) + 4, "open-loop gain, GBW / *f*" if k == 0 else "GBW / *f* line of (a)", cls="s")
        for g in GAINS:
            f3, gdb = bw(g), 20 * math.log10(g)
            ax.curve(fs, [20 * math.log10(g / math.sqrt(1 + (x / f3) ** 2)) for x in fs], f"w k c{col}")
            f.line(ax.X(f3), ax.Y(gdb - 3.01) + 4, ax.X(f3), y0 + h, f"w t d c{col} m")
            ax.marker(f3, gdb - 3.01, "o", f"f{col}", 3.4)
            f.text(x0 + 8, ax.Y(gdb) - 5, f"*G* = {g}:  −3 dB at {round(f3 / 1e6)} MHz", cls="s")
        ax.frame()
        f.text(x0, y0 - 9, title, cls="h")
        ax.ylabel("Gain (dB)", 38)
    ax.xlabel("Frequency (Hz)", 38)
    cap = ("<strong>Fig. 3.</strong> Gain against frequency, calculated from the single-pole models with the values in the table. Each closed-loop curve is labelled with its gain <em>G</em> and its −3 dB frequency; "
           "the dot and the dashed drop line mark that frequency. "
           "(a) Voltage feedback. The thin straight line is the amplifier's open-loop gain, GBW / <em>f</em>. No closed-loop curve can rise above it, so each one leaves its flat part where it meets that line: "
           "ten times the gain gives a tenth of the bandwidth. "
           "(b) Current feedback, on the same axes, with the GBW / <em>f</em> line of (a) repeated dashed for reference. The −3 dB points stay bunched between 61 MHz and 77 MHz, "
           "and at gains above 1 the curves run to the right of that line.")
    return f, cap


def cfa_4():
    f = Fig("fig-cfa-4", 266, "Calculated bandwidth against closed-loop gain for current-feedback and voltage-feedback amplifiers")
    ax = Ax(f, 70, 14, 460, 198, (1, 100), (0.5, 200), True, True)
    ax.xticks([1, 2, 5, 10, 20, 50, 100], ["1", "2", "5", "10", "20", "50", "100"])
    ax.yticks([1, 10, 100], ["1", "10", "100"], minor=decade_minor(0.5, 200))
    gs = logspace(1, 100, 80)
    ax.curve(gs, [bw_vfa(g) / 1e6 for g in gs], "w k cb")
    ax.curve(gs, [bw_cfa(g) / 1e6 for g in gs], "w k ca")
    table = {1: (77, 77), 2: (75, 39), 5: (69, 15), 10: (61, 8)}
    for g in GAINS:
        c, v = bw_cfa(g) / 1e6, bw_vfa(g) / 1e6
        assert (round(c), round(v)) == table[g], (g, c, v)
        if g > 1:
            ax.marker(g, v, "s", "fb")
            f.text(ax.X(g) + 8, ax.Y(v) - 6, f"{round(v)}", "start", "fb s h")
        ax.marker(g, c, "o", "fa")
        f.text(ax.X(g) + (8 if g == 1 else 0), ax.Y(c) - 10, f"{round(c)}", "start" if g == 1 else "middle", "fa s h")
    f.text(ax.X(22), ax.Y(bw_cfa(22) / 1e6) - 12, "Current feedback", cls="fa")
    f.text(ax.X(21), ax.Y(bw_vfa(21) / 1e6) - 14, "Voltage feedback", cls="fb")
    ax.frame()
    ax.xlabel("Closed-loop gain *G*")
    ax.ylabel("−3 dB bandwidth (MHz)", 38)
    cap = ("<strong>Fig. 4.</strong> Bandwidth against gain from the two formulas, with <em>R</em><sub>f</sub> = 1 kΩ, <em>C</em> = 2 pF and <em>r</em><sub>n</sub> = 30 Ω. Markers are the rows of the table. "
           "Beyond the table the same formulas are extended to a gain of 100, where the <em>r</em><sub>n</sub>·<em>G</em> term starts to pull the current-feedback curve down. Calculated, not measured.")
    return f, cap


# =====================================================================
# SATCOM
# =====================================================================
def satcom_1():
    f = Fig("fig-satcom-1", 196, "Ka-band receive chain with the local oscillator")
    y = 78
    # antenna
    f.path(f"M40 {y}V30M28 30H52L40 50L28 30")
    f.line(40, y, 84, y)
    f.tri(84, y, label=None)
    f.line(126, y, 162, y)
    f.mixer(176, y, 14)
    f.line(190, y, 228, y)
    f.tri(228, y)
    f.line(222, y + 24, 258, y - 26, "w t")
    f.arrow(258, y - 26, math.degrees(math.atan2(-50, 36)), 6)
    f.line(270, y, 308, y)
    f.rect(308, y - 20, 58, 40, "w", 3)
    f.text(337, y + 4.5, "ADC", "middle")
    f.line(366, y, 398, y)
    f.arrow(404, y, 0)
    f.rect(404, y - 26, 122, 52, "w", 3)
    f.text(465, y - 3, "Digital", "middle")
    f.text(465, y + 14, "baseband", "middle")
    f.text(100, y - 30, "LNA", "middle")
    f.text(176, y - 24, "Mixer", "middle")
    f.text(240, y - 30, "VGA", "middle")
    # LO
    f.rect(132, 144, 88, 38, "w", 3)
    f.text(176, 167.5, "LO (PLL)", "middle")
    f.line(176, 144, 176, y + 22)
    f.arrow(176, y + 15, -90)
    f.line(92, 163, 124, 163)
    f.arrow(131, 163, 0)
    f.text(86, 167.5, "Reference", "end", "s")
    f.text(14, y + 42, "Ka-band RF", cls="s m")
    f.text(232, y + 44, "IF or baseband", cls="s m")
    cap = ("<strong>Fig. 1.</strong> Ka-band receive chain. The low-noise amplifier largely sets the noise figure, the mixer translates the signal to IF or baseband with the local oscillator, "
           "and a variable-gain amplifier scales it for the ADC. Every receive and transmit path depends on the same LO.")
    return f, cap


def satcom_2():
    f = Fig("fig-satcom-2", 240, "Low Earth orbit and geostationary orbit drawn to scale")
    km = 1 / 96.0  # px per km
    re, leo, geo = 6371 * km, (6371 + 550) * km, (6371 + 35786) * km
    cx, cy = 84, 120
    f.raw(f'<circle cx="{cx}" cy="{cy}" r="{n(re)}" class="f" style="opacity:.1"/>')
    f.circle(cx, cy, re, "w")
    f.text(cx, cy + 4.5, "Earth", "middle")
    f.circle(cx, cy, leo, "w t ca")
    # GEO orbit arc
    a = math.radians(14.5)
    x1, y1 = cx + geo * math.cos(a), cy - geo * math.sin(a)
    f.path(f"M{n(x1)} {n(y1)}A{n(geo)} {n(geo)} 0 0 1 {n(x1)} {n(2 * cy - y1)}", "w t d cb")
    # terminal, satellites and links
    tx = cx + re
    gx = cx + geo
    th = math.radians(15)
    lx, ly = cx + leo * math.cos(th), cy - leo * math.sin(th)
    f.line(tx, cy, gx - 9, cy, "w t cb")
    f.line(tx, cy, lx, ly, "w t ca")
    f.rect(tx - 3, cy - 3, 6, 6, "f")
    f.rect(gx - 4, cy - 4, 8, 8, "fb")
    f.line(gx, cy - 15, gx, cy - 5, "w k cb")
    f.line(gx, cy + 5, gx, cy + 15, "w k cb")
    f.circle(lx, ly, 3, "fa")
    # LEO motion arrow
    t2 = math.radians(52)
    f.arrow(cx + leo * math.cos(t2), cy - leo * math.sin(t2), -90 - 52, 7, "fa")
    f.path(f"M{n(lx + 2)} {n(ly - 3)}L204 62", "w t")
    f.text(208, 60, "LEO satellite, ~550 km up,", cls="fa")
    f.text(208, 77, "moving at 7.5 km/s", cls="fa")
    f.text((tx + gx) / 2 + 20, cy - 9, "35,786 km", "middle", "fb")
    f.text(gx - 12, cy + 34, "GEO satellite,", "end", "fb")
    f.text(gx - 12, cy + 51, "fixed in the sky", "end", "fb")
    f.path(f"M{n(tx + 3)} {n(cy + 4)}L176 168", "w t")
    f.text(180, 177, "Ground terminal")
    # scale bar
    sb = 10000 * km
    f.line(210, 216, 210 + sb, 216, "w t")
    f.line(210, 212, 210, 220, "w t")
    f.line(210 + sb, 212, 210 + sb, 220, "w t")
    f.text(210 + sb + 8, 220.5, "10,000 km", cls="s")
    cap = ("<strong>Fig. 2.</strong> The two orbits drawn to scale, with an Earth radius of 6371 km. A geostationary satellite sits 35,786 km up and holds its place in the sky, so the beam is pointed once. "
           "A LEO satellite at about 550 km crosses the sky at 7.5 km/s, so the terminal has to steer its beam continuously.")
    return f, cap


FIGS = {
    "2026-10-14-chopper-stabilisation.md": [chopper_1, chopper_2, chopper_3],
    "2026-11-18-sar-adc-energy.md": [sar_1, sar_2, sar_3],
    "2026-12-16-heart-rate-variability-rmssd.md": [hrv_1, hrv_2, hrv_3],
    "2026-12-28-current-feedback-op-amps.md": [cfa_1, cfa_2, cfa_3, cfa_4],
    "2025-05-01-satcom-transceivers.md": [satcom_1, satcom_2],
}


def block(fn):
    f, cap = fn()
    return f.fid, f'<figure id="{f.fid}">\n  {f.svg()}\n  <figcaption style="text-align:left">{cap}</figcaption>\n</figure>'


def main():
    preview = len(sys.argv) > 1 and sys.argv[1] == "--preview"
    out = []
    for post, fns in FIGS.items():
        path = POSTS / post
        src = path.read_text(encoding="utf-8")
        for fn in fns:
            fid, html = block(fn)
            out.append(html)
            pat = re.compile(r'<figure id="%s">.*?</figure>' % re.escape(fid), re.S)
            if preview:
                continue
            if not pat.search(src):
                print(f"  missing placeholder for {fid} in {post}")
                continue
            src = pat.sub(lambda m: html, src, count=1)
        if not preview:
            path.write_text(src, encoding="utf-8")
            print("updated", post)
    if preview:
        sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main()
