import sys
import time
import numpy as np
from numpy import sin, cos, pi, clip, sqrt

COLORS = ['#ff4d8b', '#ffe0eb', '#c22e68']
GOLD, SNOW = '#ffc777', '#fff3e8'

def turn(x, y, z, a, u=0.0):
    x, z = x * cos(u) + z * sin(u), z * cos(u) - x * sin(u)
    return (x * cos(a) - y * sin(a),
            x * sin(a) + y * cos(a), z)

def shapes(bloom=1.0):
    s, q = np.mgrid[0:1:24j, -1:1:21j]
    out = []
    for k in range(18):
        a, R = 2.4 * k - 1.2, 0.74 * sqrt(k / 18)
        b = 0.08 + 0.14 * k
        for j in range(24):
            f = j / 24
            r = (0.3 + 0.39 * f * bloom) * (0.4 + 0.6 * R**0.8)
            h = -0.02 * f**2 * bloom * cos(9 * q + j)
            w = q * (0.42 + 0.34 * bloom) * sin(pi * f**0.8)
            z = 0.2 - 0.18 * f**2 * bloom**1.7
            p = (r * sin(w) * cos(h), r * sin(w) * sin(h),
                 1.45 + z + r * cos(w))
            out.append((*turn(*p, a, b), COLORS[k % 2]))
    for k in range(16):
        u = 0.13 * sin(pi * s**0.8)
        p = (u * sin(pi * q), 1.75 + 0.35 * s - 0.2 * abs(q),
             0.55 * s**0.7)
        out.append((*turn(*p, 2.4 * k, 0.55 + 0.02 * k), GOLD))
    for k in range(200):
        g = k / 200
        p = (0.13 * sin(4 * k), 0.13 * cos(7 * k), 2.1 + 0.17 * sin(9 * k))
        out.append((*turn(*p, 2.4 * g + 0.7,
                          0.52 * sqrt(g / 70)), SNOW))
    h, c = np.mgrid[-1:1:12j, 0:2*pi:150j]
    r = 0.08 + 1.12 * clip(h, 0, 1) + 0.36 * clip(-h, 0, 1)
    z = 1.48 - 1.38 * clip(h, 0, 1) - 0.15 * h
    r *= (1 + 0.05 * abs(h) * cos(15 * c))
    out.append((r * cos(c), r * sin(c), z, COLORS[2]))
    t, w = np.mgrid[0:2*pi:160j, -1:1:11j]
    out.append((0.68 * sin(t), 1.1 * w - 0.28 - 0.1 * sin(t)**2,
                -0.88 - 0.12 * cos(t) + 0.09 * w + 0.03, SNOW))
    for side in (-1, 1):
        u = t / (2 * pi)
        out.append((side * (0.42 * u + 0.3 * sin(2 * u)) + 0.08 * w,
                    -0.27 - 0.32 * sin(4 * u) + 0.05 * w, -1.05 * u, SNOW))
    t, w = np.mgrid[0:2*pi:120j, 0:1:2j]
    a, R = 5.2 * w * t, 1.18 + 0.42 * sin(5 * t + 0.4)
    out.append((R * cos(a), R * sin(a),
                -1.15 + 0.75 * t + 0.08 * w, GOLD))
    return out

ANSI_COLOR = {
    '#ff4d8b': '\033[38;2;255;77;139m@',
    '#ffe0eb': '\033[38;2;255;224;235m*',
    '#c22e68': '\033[38;2;194;46;104m#',
    '#ffc777': '\033[38;2;255;199;119m+',
    '#fff3e8': '\033[38;2;255;243;232m.',
}

def render_frame(bloom, angle, width=80, height=34):
    canvas = [[' '] * width for _ in range(height)]
    zbuf = [[-1e9] * width for _ in range(height)]
    ca, sa = cos(angle), sin(angle)

    for x, y, z, color in shapes(bloom):
        rx = np.ravel(x * ca - y * sa)
        ry = np.ravel(z - 0.4)
        rz = np.ravel(x * sa + y * ca)

        depth = rz + 4.5
        valid = depth > 0.2
        rx, ry, depth = rx[valid], ry[valid], depth[valid]

        px = (width / 2 + (rx / depth) * width * 0.65).astype(int)
        py = (height / 2 - (ry / depth) * height * 0.75).astype(int)

        in_bounds = (px >= 0) & (px < width) & (py >= 0) & (py < height)
        px, py, depth = px[in_bounds], py[in_bounds], depth[in_bounds]

        glyph = ANSI_COLOR.get(color, '*')
        for ix, iy, d in zip(px, py, depth):
            if -d > zbuf[iy][ix]:
                zbuf[iy][ix] = -d
                canvas[iy][ix] = glyph

    return '\n'.join(''.join(row) for row in canvas) + '\033[0m'

sys.stdout.write('\033[?25l\033[2J')
t0 = time.perf_counter()
try:
    while True:
        t = time.perf_counter() - t0
        bloom = min(1.0, t / 6.0)
        sys.stdout.write('\033[H' + render_frame(bloom, t * 0.7))
        sys.stdout.flush()
        time.sleep(1 / 30)
except KeyboardInterrupt:
    pass
finally:
    sys.stdout.write('\033[?25h\033[0m\n')
