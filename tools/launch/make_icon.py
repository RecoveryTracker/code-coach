"""Draw the Code Coach icon with nothing but the standard library: a rounded blue square with a white < > and an amber /.

Writes `code-coach.ico` (16-256 px, PNG-in-ICO) beside this file for the desktop / taskbar shortcut, and
`web/public/favicon.ico` + `web/public/icon-192.png` so the app's own window shows the same mark.
Run: .venv/Scripts/python.exe tools/launch/make_icon.py
"""

from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

TOP = (37, 99, 235)      # blue-600
BOTTOM = (30, 41, 59)    # slate-800
WHITE = (255, 255, 255)
AMBER = (251, 191, 36)


def _seg_dist(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _rounded_rect_inside(x: float, y: float, r: float) -> float:
    """Signed distance (negative inside) to a unit square [0,1]^2 with corner radius r."""
    qx = abs(x - 0.5) - (0.5 - r)
    qy = abs(y - 0.5) - (0.5 - r)
    outside = math.hypot(max(qx, 0.0), max(qy, 0.0))
    return outside + min(max(qx, qy), 0.0) - r


# Strokes in unit coordinates: (points of a polyline, colour, half-width).
STROKES = (
    (((0.36, 0.30), (0.18, 0.50), (0.36, 0.70)), WHITE, 0.055),   # <
    (((0.64, 0.30), (0.82, 0.50), (0.64, 0.70)), WHITE, 0.055),   # >
    (((0.56, 0.24), (0.44, 0.76)), AMBER, 0.045),                  # /
)


def render(size: int) -> bytes:
    """RGBA pixels, 4x4 supersampled."""
    ss = 4
    out = bytearray()
    for j in range(size):
        for i in range(size):
            acc = [0.0, 0.0, 0.0, 0.0]
            for sj in range(ss):
                for si in range(ss):
                    x = (i + (si + 0.5) / ss) / size
                    y = (j + (sj + 0.5) / ss) / size
                    if _rounded_rect_inside(x, y, 0.2) > 0:
                        continue
                    t = y
                    col = [TOP[k] * (1 - t) + BOTTOM[k] * t for k in range(3)]
                    for pts, colour, hw in STROKES:
                        d = min(_seg_dist(x, y, *pts[n], *pts[n + 1]) for n in range(len(pts) - 1))
                        if d <= hw:
                            col = list(colour)
                    acc[0] += col[0]; acc[1] += col[1]; acc[2] += col[2]; acc[3] += 255
            n = ss * ss
            a = acc[3] / n
            if a:
                out += bytes((round(acc[0] / (acc[3] / 255)), round(acc[1] / (acc[3] / 255)),
                              round(acc[2] / (acc[3] / 255)), round(a)))
            else:
                out += b"\x00\x00\x00\x00"
    return bytes(out)


def png(size: int, rgba: bytes) -> bytes:
    raw = b"".join(b"\x00" + rgba[r * size * 4:(r + 1) * size * 4] for r in range(size))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def ico(images: list[tuple[int, bytes]]) -> bytes:
    head = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries, blobs = b"", b""
    for size, data in images:
        dim = 0 if size >= 256 else size
        entries += struct.pack("<BBBBHHII", dim, dim, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
        blobs += data
    return head + entries + blobs


def main() -> None:
    sizes = (16, 24, 32, 48, 64, 128, 256)
    pngs = {s: png(s, render(s)) for s in sizes}
    data = ico([(s, pngs[s]) for s in sizes])
    (HERE / "code-coach.ico").write_bytes(data)
    public = ROOT / "web" / "public"
    public.mkdir(exist_ok=True)
    (public / "favicon.ico").write_bytes(ico([(s, pngs[s]) for s in (16, 32, 48)]))
    (public / "icon-192.png").write_bytes(png(192, render(192)))
    print("wrote", HERE / "code-coach.ico", "and web/public/favicon.ico, icon-192.png")


if __name__ == "__main__":
    main()
