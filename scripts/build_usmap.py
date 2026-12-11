"""Build data/usmap.js: the lower 48 states as one pre-projected SVG path (Albers equal-area conic), for the Mega Conferences map.

Usage: python -I scripts/build_usmap.py ../cfb-cross-era-sim .
Reads states.json (TopoJSON) from the Cross-Era Simulator. The page projects team dots with the same numbers (window.USMAP).
"""
import json, math, os, sys

src, out = sys.argv[1], sys.argv[2]
topo = json.load(open(os.path.join(src, "states.json"), encoding="utf-8"))
sx, sy = topo["transform"]["scale"]; tx, ty = topo["transform"]["translate"]
arcs = []
for a in topo["arcs"]:
    x = y = 0; pts = []
    for dx, dy in a:
        x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
    arcs.append(pts)

P1, P2, L0, F0 = 29.5, 45.5, -96.0, 37.5
r = math.radians
n = (math.sin(r(P1)) + math.sin(r(P2))) / 2
C = math.cos(r(P1)) ** 2 + 2 * n * math.sin(r(P1))
rho0 = math.sqrt(C - 2 * n * math.sin(r(F0))) / n
def proj(lon, lat):
    rho = math.sqrt(C - 2 * n * math.sin(r(lat))) / n
    th = n * r(lon - L0)
    return rho * math.sin(th), rho0 - rho * math.cos(th)

SKIP = {"02", "15", "60", "66", "69", "72", "78"}   # Alaska, Hawaii and the territories
rings = []
for g in topo["objects"]["states"]["geometries"]:
    if g.get("id") in SKIP: continue
    polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
    for poly in polys:
        for ring in poly:
            pts = []
            for i in ring:
                a = arcs[i] if i >= 0 else arcs[~i][::-1]
                pts.extend(a if not pts else a[1:])
            rings.append([proj(*p) for p in pts])
xs = [p[0] for rg in rings for p in rg]; ys = [p[1] for rg in rings for p in rg]
W, H, PAD = 960, 600, 12
s = min((W - 2 * PAD) / (max(xs) - min(xs)), (H - 2 * PAD) / (max(ys) - min(ys)))
ox = PAD - min(xs) * s + ((W - 2 * PAD) - (max(xs) - min(xs)) * s) / 2
oy = PAD + max(ys) * s + ((H - 2 * PAD) - (max(ys) - min(ys)) * s) / 2
d = []
for rg in rings:
    last = None; seg = []
    for x, y in rg:
        X, Y = round(ox + x * s, 1), round(oy - y * s, 1)
        if last and abs(X - last[0]) + abs(Y - last[1]) < 1.2: continue
        seg.append(f"{X:g},{Y:g}"); last = (X, Y)
    if len(seg) >= 3: d.append("M" + "L".join(seg) + "Z")
data = {"w": W, "h": H, "s": s, "ox": ox, "oy": oy, "p1": P1, "p2": P2, "l0": L0, "f0": F0, "d": "".join(d)}
open(os.path.join(out, "data", "usmap.js"), "w", encoding="utf-8").write("window.USMAP=" + json.dumps(data, separators=(",", ":")) + ";\n")
print("usmap.js", len(data["d"]) // 1024, "KB path,", len(d), "rings")
