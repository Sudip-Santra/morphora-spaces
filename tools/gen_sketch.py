"""Generate a clean architectural perspective line drawing of an office interior (SVG).
Usage: python tools/gen_sketch.py assets/hero-sketch.svg
"""
import math, random, sys

random.seed(4)
W, H = 1920, 720
VX, VY, F, EYE = 960, 300, 760, 1.6
XL, XR, YC, ZN, ZB = -7.0, 7.0, 4.0, 0.8, 13.0
out = []


def P(x, y, z):
    return (VX + F * x / z, VY - F * (y - EYE) / z)


def wfor(z):
    return max(0.55, min(1.5, 9.0 / z))


def emit(d, w, o):
    out.append(f'<path d="{d}" stroke-width="{w:.2f}"' + (f' opacity="{o:.2f}"' if o < 1 else '') + '/>')


def seg(a, b, w=1.0, o=1.0):
    (x1, y1), (x2, y2) = a, b
    if max(x1, x2) < -50 or min(x1, x2) > W + 50 or max(y1, y2) < -50 or min(y1, y2) > H + 50:
        return
    emit(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}", w, o)


def L3(a, b, w=None, o=1.0):
    seg(P(*a), P(*b), w if w else wfor(min(a[2], b[2])), o)


def path3(pts, w=None, o=1.0, closed=False):
    pp = [P(*q) for q in pts]
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pp) + ("Z" if closed else "")
    emit(d, w if w else wfor(min(q[2] for q in pts)), o)


def box(x0, x1, y0, y1, z0, z1, w=None, o=1.0):
    """Wireframe box (only edges that read well from the aisle)."""
    c = lambda x, y, z: (x, y, z)
    for y in (y0, y1):
        path3([c(x0, y, z0), c(x1, y, z0), c(x1, y, z1), c(x0, y, z1)], w=w, o=o, closed=True)
    for x in (x0, x1):
        for z in (z0, z1):
            L3((x, y0, z), (x, y1, z), w=w, o=o)


def circle3(cx, y, cz, r, n=30):
    return [(cx + r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def chair(x, z, face):
    """Task chair. face=+1 -> sitter faces +x, -1 -> faces -x."""
    path3(circle3(x, 0.48, z, 0.24), w=0.7, closed=True)
    bx = x - face * 0.24
    path3([(bx, 0.62, z - 0.22), (bx, 1.05, z - 0.2), (bx, 1.05, z + 0.2), (bx, 0.62, z + 0.22)], w=0.7, closed=True)
    L3((x, 0.48, z), (x, 0.12, z), w=0.7)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        L3((x, 0.1, z), (x + 0.28 * math.cos(a), 0.04, z + 0.28 * math.sin(a)), w=0.5)


# ================= ROOM SHELL =================
for x in (XL, XR):
    L3((x, 0, ZN), (x, 0, ZB))
    L3((x, YC, ZN), (x, YC, ZB))
path3([(XL, 0, ZB), (XR, 0, ZB), (XR, YC, ZB), (XL, YC, ZB)], w=1.0, closed=True)

# ================= CEILING GRID =================
z = 1.6
while z < ZB:
    L3((XL, YC, z), (XR, YC, z), w=0.5, o=0.45)
    z += 1.2
x = XL + 1.2
while x < XR:
    L3((x, YC, ZN), (x, YC, ZB), w=0.5, o=0.45)
    x += 1.2

# ================= BACK WALL: floor-to-ceiling glazing + skyline =================
x = XL
while x <= XR + 0.01:
    L3((x, 0, ZB), (x, YC, ZB), w=0.9)
    x += 1.4
for y in (0.25, YC - 0.35):
    L3((XL, y, ZB), (XR, y, ZB), w=0.8)
# skyline seen through the glass (2D, inside the window band)
gx0, gy_top = P(XL, YC - 0.35, ZB)
gx1, gy_bot = P(XR, 0.25, ZB)
hz = VY + 4                                  # distant ground ≈ horizon
x = gx0 + 6
while x < gx1 - 20:
    bw = random.uniform(28, 70)
    top = random.uniform(VY - 120, VY - 25)
    top = max(top, gy_top + 8)
    x2 = min(x + bw, gx1 - 6)
    emit(f"M{x:.1f} {hz:.1f}V{top:.1f}H{x2:.1f}V{hz:.1f}", 0.6, 0.55)
    yy = top + 10
    while yy < hz - 6:
        emit(f"M{x + 4:.1f} {yy:.1f}H{x2 - 4:.1f}", 0.4, 0.3)
        yy += 9
    x = x2 + random.uniform(4, 16)
emit(f"M{gx0:.1f} {hz:.1f}H{gx1:.1f}", 0.6, 0.5)

# ================= LEFT: glass meeting room =================
mx, mz0, mz1, mh = -4.4, 6.0, 11.0, YC
# front glass face (plane z = mz0) and side glass face (plane x = mx)
path3([(XL, 0, mz0), (mx, 0, mz0), (mx, mh, mz0), (XL, mh, mz0)], w=1.1)
L3((mx, 0, mz0), (mx, 0, mz1)); L3((mx, mh, mz0), (mx, mh, mz1))
L3((mx, 0, mz1), (mx, mh, mz1))
L3((mx, 0, mz1), (XL, 0, mz1), o=0.7)
z = mz0 + 1.4
while z < mz1 - 0.1:
    L3((mx, 0, z), (mx, mh, z), w=0.8)
    z += 1.4
for y in (1.0, 1.12):                                  # frosted manifestation band
    L3((mx, y, mz0), (mx, y, mz1), w=0.5, o=0.8)
    L3((XL, y, mz0), (mx, y, mz0), w=0.5, o=0.8)
# glass door on side face
L3((mx, 2.2, mz0 + 0.2), (mx, 2.2, mz0 + 1.2), w=0.7)
L3((mx, 0.9, mz0 + 1.05), (mx, 1.3, mz0 + 1.05), w=1.0)
# meeting table + chairs inside
box(-6.2, -5.2, 0.72, 0.76, 7.2, 10.0, w=0.7, o=0.8)
for xx in (-6.0, -5.4):
    L3((xx, 0.72, 7.5), (xx, 0, 7.5), w=0.6, o=0.8)
    L3((xx, 0.72, 9.7), (xx, 0, 9.7), w=0.6, o=0.8)
for zz in (7.8, 8.6, 9.4):
    path3([(-4.9, 0.45, zz - 0.22), (-4.9, 0.45, zz + 0.22), (-4.9, 0.95, zz + 0.22), (-4.9, 0.95, zz - 0.22)], w=0.6, o=0.8, closed=True)
# wall screen inside meeting room
path3([(XL, 1.3, 7.8), (XL, 1.3, 9.4), (XL, 2.2, 9.4), (XL, 2.2, 7.8)], w=0.8, closed=True)
# left wall in front of meeting room: tall windows
for a, b in ((1.4, 2.6), (3.2, 4.4), (5.0, 5.8)):
    path3([(XL, 0.5, a), (XL, 0.5, b), (XL, 3.6, b), (XL, 3.6, a)], w=None, closed=True)
    L3((XL, 0.5, (a + b) / 2), (XL, 3.6, (a + b) / 2), w=0.7)
    for yy in (1.5, 2.5):
        L3((XL, yy, a), (XL, yy, b), w=0.7)

# ================= RIGHT WALL: open shelving =================
sx, s0, s1 = XR - 0.45, 3.0, 11.6
for y in (0.1, 0.55, 1.05, 1.55, 2.05, 2.5):
    L3((sx, y, s0), (sx, y, s1), w=0.8)
z = s0
while z <= s1 + 0.01:
    L3((sx, 0.1, z), (sx, 2.5, z), w=0.8)
    L3((sx, 2.5, z), (XR, 2.5, z), w=0.6, o=0.7)
    z += 1.2
L3((sx, 2.5, s0), (XR, 2.5, s0)); L3((sx, 0.1, s0), (XR, 0.1, s0))
# books / boxes in cells
for row, (ya, yb) in enumerate(((0.1, 0.55), (0.55, 1.05), (1.05, 1.55), (1.55, 2.05), (2.05, 2.5))):
    z = s0 + 0.08
    while z < s1 - 0.1:
        cell_end = s0 + (math.floor((z - s0) / 1.2) + 1) * 1.2 - 0.06
        if random.random() < 0.55:
            n = random.randint(3, 7)
            for k in range(n):
                zz = z + k * 0.07
                if zz > cell_end:
                    break
                L3((sx, ya, zz), (sx, ya + random.uniform(0.28, 0.4), zz), w=0.45, o=0.7)
        elif random.random() < 0.4:
            path3([(sx, ya, z + 0.2), (sx, ya, z + 0.5), (sx, ya + 0.25, z + 0.5), (sx, ya + 0.25, z + 0.2)], w=0.5, o=0.7, closed=True)
        z = cell_end + 0.08
# plants on top of shelving
for zz in (4.2, 7.8, 10.2):
    path3(circle3(sx + 0.2, 2.5, zz, 0.16), w=0.6, closed=True)
    for k in range(6):
        a = -1.2 + k * 0.48
        path3([(sx + 0.2, 2.5, zz), (sx + 0.2 + 0.15 * math.sin(a), 2.75, zz + 0.25 * math.sin(a * 1.3)),
               (sx + 0.2 + 0.3 * math.sin(a), 2.9 - abs(a) * 0.1, zz + 0.45 * math.sin(a))], w=0.5, o=0.8)

# ================= WORKSTATIONS: two benching rows =================
for cx in (-2.2, 2.2):
    x0, x1 = cx - 0.85, cx + 0.85
    zs, ze = 6.2, 11.6
    path3([(x0, 0.74, zs), (x1, 0.74, zs), (x1, 0.74, ze), (x0, 0.74, ze)], w=None, closed=True)
    L3((x0, 0.7, zs), (x1, 0.7, zs), w=0.7)
    for zz in (zs, ze):
        for xx in (x0 + 0.06, x1 - 0.06):
            L3((xx, 0.7, zz), (xx, 0, zz), w=0.8)
    # centre privacy screen
    L3((cx, 0.74, zs), (cx, 1.1, zs), w=0.8)
    L3((cx, 1.1, zs), (cx, 1.1, ze), w=0.8)
    # monitors back-to-back + chairs on both sides
    z = zs + 0.7
    while z < ze - 0.3:
        for side in (-1, 1):
            mxp = cx + side * 0.25
            path3([(mxp, 0.95, z - 0.3), (mxp, 0.95, z + 0.3), (mxp, 1.32, z + 0.3), (mxp, 1.32, z - 0.3)], w=0.7, closed=True)
            L3((mxp, 0.95, z), (mxp, 0.74, z), w=0.6)
            chair(cx + side * 1.25, z, -side)
        z += 1.4

# ================= LINEAR PENDANT LIGHTS over desks =================
for cx in (-2.2, 2.2):
    yb = 2.75
    for dx in (-0.08, 0.08):
        L3((cx + dx, yb, 6.0), (cx + dx, yb, 11.8), w=0.9)
    L3((cx - 0.08, yb, 6.0), (cx + 0.08, yb, 6.0), w=0.9)
    for zz in (6.4, 9.0, 11.6):
        L3((cx, yb, zz), (cx, YC, zz), w=0.5, o=0.8)

# ================= FOREGROUND DESK SETUPS (fill the sides) =================
def setup(xc, zc, mirror=1, w=1.7, d=0.75):
    x0, x1, z0, z1 = xc - w / 2, xc + w / 2, zc, zc + d
    ty = 0.74
    path3([(x0, ty, z0), (x1, ty, z0), (x1, ty, z1), (x0, ty, z1)], closed=True)
    L3((x0, ty - 0.04, z0), (x1, ty - 0.04, z0), w=0.7)
    for xx in (x0 + 0.05, x1 - 0.05):
        L3((xx, ty - 0.04, z0 + 0.05), (xx, 0, z0 + 0.05))
        L3((xx, ty - 0.04, z1 - 0.05), (xx, 0, z1 - 0.05), o=0.7)
    # drawer pedestal
    px0 = x1 - 0.5 if mirror > 0 else x0 + 0.05
    path3([(px0, 0.05, z0 + 0.05), (px0 + 0.45, 0.05, z0 + 0.05), (px0 + 0.45, ty - 0.06, z0 + 0.05), (px0, ty - 0.06, z0 + 0.05)], w=0.7, closed=True)
    for yy in (0.27, 0.5):
        L3((px0, yy, z0 + 0.05), (px0 + 0.45, yy, z0 + 0.05), w=0.5)
    # monitor (screen faces viewer)
    mz = z1 - 0.18
    path3([(xc - 0.36, 0.95, mz), (xc + 0.36, 0.95, mz), (xc + 0.36, 1.36, mz), (xc - 0.36, 1.36, mz)], closed=True)
    path3([(xc - 0.33, 0.98, mz), (xc + 0.33, 0.98, mz), (xc + 0.33, 1.33, mz), (xc - 0.33, 1.33, mz)], w=0.5, o=0.7, closed=True)
    L3((xc, 0.95, mz), (xc, ty, mz), w=0.8)
    L3((xc - 0.12, ty, mz), (xc + 0.12, ty, mz), w=0.8)
    # second (portrait) monitor or laptop
    lx = xc - mirror * 0.62
    path3([(lx - 0.17, ty, z0 + 0.3), (lx + 0.17, ty, z0 + 0.3), (lx + 0.17, ty, z0 + 0.52), (lx - 0.17, ty, z0 + 0.52)], w=0.6, closed=True)
    path3([(lx - 0.17, ty, z0 + 0.52), (lx - 0.17, ty + 0.24, z0 + 0.6), (lx + 0.17, ty + 0.24, z0 + 0.6), (lx + 0.17, ty, z0 + 0.52)], w=0.6)
    # keyboard + mouse
    path3([(xc - 0.22, ty, z0 + 0.15), (xc + 0.22, ty, z0 + 0.15), (xc + 0.22, ty, z0 + 0.3), (xc - 0.22, ty, z0 + 0.3)], w=0.5, closed=True)
    path3(circle3(xc + 0.34, ty, z0 + 0.22, 0.04, 12), w=0.5, closed=True)
    # desk lamp
    bx = xc + mirror * 0.62
    path3(circle3(bx, ty, z1 - 0.2, 0.08, 14), w=0.6, closed=True)
    path3([(bx, ty, z1 - 0.2), (bx - mirror * 0.05, ty + 0.38, z1 - 0.25), (bx - mirror * 0.25, ty + 0.5, z1 - 0.32)], w=0.7)
    path3([(bx - mirror * 0.18, ty + 0.5, z1 - 0.32), (bx - mirror * 0.34, ty + 0.42, z1 - 0.32), (bx - mirror * 0.2, ty + 0.44, z1 - 0.32)], w=0.7, closed=True)
    # mug + small plant
    path3(circle3(bx - mirror * 0.15, ty + 0.1, z0 + 0.2, 0.04, 12), w=0.5, closed=True)
    L3((bx - mirror * 0.19, ty, z0 + 0.2), (bx - mirror * 0.19, ty + 0.1, z0 + 0.2), w=0.5)
    L3((bx - mirror * 0.11, ty, z0 + 0.2), (bx - mirror * 0.11, ty + 0.1, z0 + 0.2), w=0.5)
    pxp = x0 + 0.12 if mirror > 0 else x1 - 0.12
    path3(circle3(pxp, ty + 0.14, z1 - 0.15, 0.07, 12), w=0.5, closed=True)
    for k in range(5):
        a = -1 + k * 0.5
        path3([(pxp, ty + 0.14, z1 - 0.15), (pxp + 0.12 * math.sin(a), ty + 0.32, z1 - 0.15 + 0.05 * math.cos(a))], w=0.5)
    # chair in front, back to the viewer
    cz = z0 - 0.35
    path3(circle3(xc, 0.48, cz, 0.26), w=0.8, closed=True)
    path3([(xc - 0.25, 0.62, cz - 0.24), (xc + 0.25, 0.62, cz - 0.24), (xc + 0.23, 1.1, cz - 0.26), (xc - 0.23, 1.1, cz - 0.26)], w=0.9, closed=True)
    L3((xc, 0.48, cz), (xc, 0.12, cz), w=0.8)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.6
        L3((xc, 0.1, cz), (xc + 0.3 * math.cos(a), 0.04, cz + 0.3 * math.sin(a)), w=0.6)
    for s_ in (-1, 1):
        L3((xc + s_ * 0.27, 0.48, cz), (xc + s_ * 0.27, 0.68, cz), w=0.6)


for xc in (-2.5, -4.3):
    setup(xc, 4.0, mirror=1)
    setup(-xc, 4.0, mirror=-1)

# ================= CENTRE LOUNGE (fills the aisle below the text) =================
# rug
path3([(-1.45, 0.005, 3.0), (1.45, 0.005, 3.0), (1.45, 0.005, 5.6), (-1.45, 0.005, 5.6)], closed=True, o=0.9)
path3([(-1.28, 0.005, 3.15), (1.28, 0.005, 3.15), (1.28, 0.005, 5.45), (-1.28, 0.005, 5.45)], w=0.5, o=0.6, closed=True)
# low sofa facing the viewer
fz, bz = 4.85, 5.4
path3([(-1.25, 0.1, fz), (1.25, 0.1, fz), (1.25, 0.42, fz), (-1.25, 0.42, fz)], closed=True)
L3((-1.0, 0.42, bz - 0.2), (1.0, 0.42, bz - 0.2), w=0.8)
path3([(-1.0, 0.42, bz - 0.2), (-1.0, 0.82, bz - 0.2), (1.0, 0.82, bz - 0.2), (1.0, 0.42, bz - 0.2)], w=0.9)
L3((-1.25, 0.82, bz), (1.25, 0.82, bz), w=0.8)
for sgn in (-1, 1):
    xa, xi = sgn * 1.25, sgn * 1.0
    path3([(xa, 0.1, fz), (xa, 0.62, fz), (xi, 0.62, fz), (xi, 0.42, fz)], w=0.9)
    L3((xa, 0.62, fz), (xa, 0.62, bz), w=0.8)
    L3((xa, 0.62, bz), (xa, 0.82, bz), w=0.8)
    L3((xi, 0.62, fz), (xi, 0.62, bz - 0.2), w=0.6)
L3((0, 0.1, fz), (0, 0.42, fz), w=0.5, o=0.7)
L3((0, 0.42, fz), (0, 0.42, bz - 0.2), w=0.5, o=0.7)
L3((0, 0.42, bz - 0.2), (0, 0.82, bz - 0.2), w=0.5, o=0.7)
for xc in (-0.55, 0.55):
    path3([(xc - 0.2, 0.48, bz - 0.25), (xc - 0.22, 0.78, bz - 0.27), (xc + 0.22, 0.78, bz - 0.27), (xc + 0.2, 0.48, bz - 0.25)], w=0.6, closed=True)
# round coffee table
path3(circle3(0, 0.38, 4.15, 0.45), w=0.9, closed=True)
path3(circle3(0, 0.34, 4.15, 0.45), w=0.5, o=0.6, closed=True)
L3((-0.12, 0.34, 3.95), (-0.12, 0.0, 3.95), w=0.7); L3((0.12, 0.34, 3.95), (0.12, 0.0, 3.95), w=0.7)
path3(circle3(0, 0.0, 4.15, 0.25), w=0.5, closed=True)
# books + vase on the table
path3([(-0.25, 0.38, 4.05), (0.05, 0.38, 4.05), (0.05, 0.44, 4.05), (-0.25, 0.44, 4.05)], w=0.5, closed=True)
path3([(0.18, 0.38, 4.1), (0.15, 0.5, 4.1), (0.2, 0.6, 4.1), (0.28, 0.6, 4.1), (0.33, 0.5, 4.1), (0.3, 0.38, 4.1)], w=0.6)
# two round poufs in front
for xc in (-0.75, 0.75):
    path3(circle3(xc, 0.4, 3.45, 0.22), w=0.8, closed=True)
    path3([(xc - 0.22 + 0.44 * i / 12, 0.0, 3.45 - 0.22 * math.sin(math.pi * i / 12)) for i in range(13)], w=0.6)
    L3((xc - 0.22, 0.4, 3.45), (xc - 0.22, 0.0, 3.45), w=0.8)
    L3((xc + 0.22, 0.4, 3.45), (xc + 0.22, 0.0, 3.45), w=0.8)
# arc floor lamp over the lounge
L3((1.35, 0.0, 5.5), (1.35, 1.9, 5.5), w=0.8)
path3([(1.35 - 1.0 * (1 - math.cos(t * math.pi / 2)), 1.9 + 0.45 * math.sin(t * math.pi), 5.5 - 0.6 * t) for t in [i / 12 for i in range(13)]], w=0.8)
path3([(0.35 + 0.22 * math.cos(math.pi * i / 12), 1.68 + 0.22 * math.sin(math.pi * i / 12), 4.9) for i in range(13)], w=0.8)
path3(circle3(1.35, 0.0, 5.5, 0.2), w=0.6, closed=True)

# tall floor plants between setups
for px, pz in ((-6.1, 3.6), (6.1, 3.6)):
    path3(circle3(px, 0.55, pz, 0.28), w=0.8, closed=True)
    L3((px - 0.28, 0.55, pz), (px - 0.2, 0, pz)); L3((px + 0.28, 0.55, pz), (px + 0.2, 0, pz))
    for k in range(9):
        ang = -1.0 + k * 0.25
        hgt = 1.2 + 0.4 * math.cos(k * 1.7)
        stem = [(px + math.sin(ang) * 0.55 * t * t, 0.55 + hgt * t, pz) for t in [i / 10 for i in range(11)]]
        path3(stem, w=0.6, o=0.85)
        (x1, y1), (x2, y2) = P(*stem[-4]), P(*stem[-1])
        nx, ny = -(y2 - y1) * 0.35, (x2 - x1) * 0.35
        emit(f"M{x1:.1f} {y1:.1f}Q{(x1+x2)/2+nx:.1f} {(y1+y2)/2+ny:.1f} {x2:.1f} {y2:.1f}"
             f"Q{(x1+x2)/2-nx:.1f} {(y1+y2)/2-ny:.1f} {x1:.1f} {y1:.1f}", 0.6, 0.85)

# floor guides (very light)
for x in (-4.0, 0.0, 4.0):
    L3((x, 0, ZN), (x, 0, ZB), w=0.5, o=0.3)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" '
       'fill="none" stroke="#3d3228" stroke-linecap="round" stroke-linejoin="round">' + "".join(out) + "</svg>")
open(sys.argv[1], "w").write(svg)
print(len(out), "paths,", len(svg) // 1024, "KB")
